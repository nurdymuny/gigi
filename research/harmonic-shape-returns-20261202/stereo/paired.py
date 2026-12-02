"""Hash-pinned two-camera axis audit; run from any directory."""
from fractions import Fraction
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from audit import BASE, HASHES, THRESHOLDS, moments, segment  # noqa: E402

SIDE = (
    '378edb462ebc174e6605139fedead10aa2fe4223ca89aa061f89e0d22746c369',
    'a3897630756db17733289132204741ef3975d185d190952037bec166fff0c616',
    '80a1e354d34cc69a2d85c417429cf36fb2c450971b3839d0a779e7586f5c26b2',
    'a7505035a87c4c5763d075f4288f4811eff5aa2df87eaf6526d9949afe137cc3',
    'e13ab09501b18f27288e111b7f5c569f9d5de063259e9a9a31cc69c4c9efb910',
)
ASPECTS = (.54, .56, .58)
SIGNS = np.array(list(itertools.product((-1.,1.), repeat=3)))
TOL = .10


def camera_block(p):
    x, y = np.moveaxis(p, -1, 0)
    return np.stack((x*x, y*y, x*y), axis=-1)


def sync_scores(top, side):
    if len(top) != len(side):
        return {'pass':False,'status':'frame count mismatch','blocks':[]}
    n = len(top)
    def audit(a,b):
        i = np.arange(a+4, b-4, dtype=int)
        if len(i):
            common = np.isfinite(top[i]) & np.isfinite(side[i[:,None]+np.arange(-4,5)]).all(axis=1)
            i = i[common]
        scores = {}
        for lag in range(-4,5):
            x,y = top[i],side[i+lag]
            scores[lag] = float(np.corrcoef(x,y)[0,1]) if len(i) >= 25 and x.std()>1e-9 and y.std()>1e-9 else None
        available = sorted((v,k) for k,v in scores.items() if v is not None)
        best = available[-1][1] if available else None
        margin = available[-1][0]-available[-2][0] if len(available)>1 else None
        return dict(begin=int(a),end=int(b),common_frames=len(i),scores=scores,best=best,margin=margin)
    bounds = np.linspace(0,n,4,dtype=int)
    blocks = [audit(0,n)] + [audit(a,b) for a,b in zip(bounds,bounds[1:])]
    ok = all(b['best']==0 and b['margin'] is not None and b['margin']>=.015 for b in blocks) and blocks[0]['scores'][0]>=.90
    return {'pass':bool(ok),'blocks':blocks,'status':'aligned' if ok else 'content timing unresolved'}


def dirs(top, side):
    diag = np.stack(((top[:,0]+side[:,0])/2,top[:,1],side[:,1]), axis=-1)
    mag = np.sqrt(np.clip(diag,0.,1.))
    norm = np.linalg.norm(mag,axis=1)
    if np.any(norm==0):
        return None,None,None
    states = mag[:,None,:]*SIGNS[None]/norm[:,None,None]
    diff = np.concatenate((camera_block(states[:,:,[0,1]])-top[:,None],
                           camera_block(states[:,:,[0,2]])-side[:,None]),axis=-1)
    cost = (diff**2).sum(axis=-1)
    maxerr = abs(diff).max(axis=-1)
    # A second, looser check retains every feasible sign pattern of the two
    # off-diagonal intervals even if the nominal magnitudes put it off-center.
    low = np.maximum(0.,np.stack((np.maximum(top[:,0],side[:,0]),top[:,1],side[:,1]),axis=1)-TOL)
    high = np.minimum(1.,np.stack((np.minimum(top[:,0],side[:,0]),top[:,1],side[:,1]),axis=1)+TOL)
    viable = np.broadcast_to((low<=high).all(axis=1)[:,None],cost.shape).copy()
    for j,obs in [(1,top[:,2]),(2,side[:,2])]:
        l = np.sqrt(np.maximum(0,low[:,0]*low[:,j]))
        h = np.sqrt(np.maximum(0,high[:,0]*high[:,j]))
        positive = SIGNS[:,0]*SIGNS[:,j] > 0
        minv,maxv = np.where(positive,l[:,None],-h[:,None]),np.where(positive,h[:,None],-l[:,None])
        viable &= (minv <= obs[:,None]+TOL) & (maxv >= obs[:,None]-TOL)
    return states, cost, (maxerr,viable)


def slerp(a,b,f):
    c = np.clip(a@b,-1.,1.)
    if c>1-1e-14:
        n = (1-f)*a+f*b
    else:
        theta = np.arccos(c)
        n = (np.sin(theta*(1-f))*a+np.sin(theta*f)*b)/np.sin(theta)
    return n/np.linalg.norm(n)


def endpoint(n, local):
    lo,hi = int(np.floor(local)),int(np.ceil(local))
    return slerp(n[lo],n[hi],local-lo)


def classification(dot):
    line = float(np.rad2deg(np.arccos(np.clip(abs(dot),0,1))))
    status = ('odd return' if dot<0 else 'even return') if line<=10 else ('open in 3D' if line>=15 else 'closure unresolved')
    return status,line


def fit_window(top,side,start,end,stride=1,diagnostic=False):
    lo,hi = int(np.floor(start)),int(np.ceil(end))
    if not (np.isfinite(top[lo:hi+1]).all() and np.isfinite(side[lo:hi+1]).all()):
        return dict(status='missing paired silhouette')
    ix = np.unique(np.r_[lo:hi+1:stride,int(np.ceil(start)),int(np.floor(end)),hi])
    a,b = top[ix],side[ix]
    if not (np.isfinite(a).all() and np.isfinite(b).all()):
        return dict(status='missing paired silhouette')
    states,cost,errors = dirs(a,b)
    if states is None:
        return dict(status='unresolved lift')
    maxerr,viable = errors
    step = np.einsum('nij,nkj->nik',states[:-1],states[1:])
    connected = step > np.cos(np.deg2rad(30))
    # Solve for a continuous lift, retaining the least-squares path as a witness.
    # Sign changes are allowed only via nearby vectors, not at each endpoint by fiat.
    usable = np.ones_like(maxerr,dtype=bool) if diagnostic else maxerr<=TOL
    energy = np.where(usable[0],cost[0],np.inf)
    parent = []
    for k,edges in enumerate(connected):
        trial = np.where(edges,energy[:,None],np.inf)
        parent.append(np.argmin(trial,axis=0))
        energy = np.min(trial,axis=0)+np.where(usable[k+1],cost[k+1],np.inf)
    j = int(np.argmin(energy))
    if not np.isfinite(energy[j]):
        return dict(status='unresolved lift')
    chain = [j]
    for back in parent[::-1]:
        j=int(back[j]); chain.append(j)
    chain=chain[::-1]
    n=states[np.arange(len(ix)),chain]
    if n[0,np.argmax(abs(n[0]))]<0:
        n=-n
    start_ix=np.interp(start,ix,np.arange(len(ix)))
    end_ix=np.interp(end,ix,np.arange(len(ix)))
    u,v=endpoint(n,start_ix),endpoint(n,end_ix)
    dot=float(np.clip(u@v,-1,1)); status,line=classification(dot)
    steps = np.rad2deg(np.arccos(np.clip((n[1:]*n[:-1]).sum(axis=1),-1,1)))
    errors_path = maxerr[np.arange(len(ix)),chain]
    if diagnostic:
        return dict(status='diagnostic only', line_deg=line,directed_deg=float(np.rad2deg(np.arccos(dot))),
                    max_step_deg=float(max(steps)),max_residual=float(max(errors_path)),frames=ix.tolist(),
                    axis=n.tolist(), endpoint_axis=np.stack((u,v)).tolist(),residuals=errors_path.tolist())

    # At fractional endpoints retain each feasible entrance/exit edge, not just
    # the vector of the nearest frame. Propagate reachability through all signs.
    matrices = connected & viable[:-1,:,None] & viable[1:,None,:]
    if len(ix)<=2:
        return dict(status='unresolved lift')
    reach=np.eye(8,dtype=bool)
    for edges in matrices[1:-1]:
        reach=(reach.astype(int)@edges.astype(int))>0
    alternatives=set(); alt_angles=[]
    for p,q in np.argwhere(matrices[0]):
        left=slerp(states[0,p],states[1,q],start_ix)
        for s,t in np.argwhere(matrices[-1]):
            if reach[q,s]:
                right=slerp(states[-2,s],states[-1,t],end_ix-(len(ix)-2))
                name,angle=classification(left@right); alternatives.add(name); alt_angles.append(angle)
    stress=sorted(alternatives)
    return dict(status=status if stress==[status] else 'octant ambiguity', nominal=status, line_deg=line,
                directed_deg=float(np.rad2deg(np.arccos(dot))), dot=dot, octant_outcomes=stress,
                octant_angle_range=[min(alt_angles),max(alt_angles)] if alt_angles else None,
                max_residual=float(max(errors_path)),
                max_step_deg=float(max(steps)), frames=ix.tolist(), axis=n.tolist(),
                endpoint_axis=np.stack((u,v)).tolist())


def decode(run, camera, keep_frames=False):
    is_top = camera=='above'
    path = ROOT.parent/f'run-{run}.avi' if is_top else ROOT/f'side-{run}.avi'
    with path.open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    if digest != (HASHES if is_top else SIDE)[run-1]:
        raise ValueError(f'unexpected hash: {path}')
    obj=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_streams',
            '-show_entries','frame=best_effort_timestamp:stream=width,height,nb_frames,time_base,avg_frame_rate',
            '-of','json',str(path)]))
    info=obj['streams'][0]
    clock=[int(f['best_effort_timestamp']) for f in obj['frames']]
    timebase=Fraction(info['time_base'])
    regular=(len(clock)==int(info['nb_frames']) and clock[0]==0 and
             Fraction(info['avg_frame_rate'])==Fraction(15,2) and
             all((t-clock[0])*timebase==Fraction(2*i,15) for i,t in enumerate(clock)))
    info.update(sha256=digest,regular=regular,source=BASE.replace('/above',f'/{camera}')+f'/outpy_9_{run}.avi')
    if not keep_frames:
        return info,None
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-fps_mode','passthrough',
                                 '-pix_fmt','gray','-f','rawvideo','-'])
    frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,info['height'],info['width'])
    if len(frames)!=int(info['nb_frames']):
        raise ValueError('decode dropped frames')
    return info,frames


def observations(frames):
    blocks=np.full((3,len(frames),3),np.nan)
    for i,frame in enumerate(frames):
        for j,threshold in enumerate(THRESHOLDS):
            m=segment(frame,threshold)
            if m is not None:
                c=moments(m)['cov']; lmax=np.linalg.eigvalsh(c)[-1]
                p=np.eye(2)-c/lmax
                blocks[j,i]=p[0,0],p[1,1],p[0,1]
    return blocks


def variants(a,b,start,end):
    base=fit_window(a[1]/(1-.56**2),b[1]/(1-.56**2),start,end)
    outcomes=[]
    for j,t in enumerate(THRESHOLDS):
        for r in ASPECTS:
            trial=fit_window(a[j]/(1-r*r),b[j]/(1-r*r),start,end)
            outcomes.append(dict(threshold=t,aspect=r,**{k:v for k,v in trial.items()
                                  if k not in {'axis','frames','endpoint_axis'}}))
    for stride in (2,3):
        trial=fit_window(a[1]/(1-.56**2),b[1]/(1-.56**2),start,end,stride)
        outcomes.append(dict(threshold=100,aspect=.56,stride=stride,**{k:v for k,v in trial.items()
                              if k not in {'axis','frames','endpoint_axis'}}))
    statuses={o['status'] for o in outcomes if 'stride' not in o or o['status']!='unresolved lift'}
    base.update(variants=outcomes, verdict=base['status'] if statuses=={base['status']} else 'variant disagreement')
    return base


def main():
    previous=json.loads((ROOT.parent/'results.json').read_text())
    output=[]
    for item in previous:
        r=item['run']; top,_=decode(r,'above'); side,_=decode(r,'side'); n=int(top['nb_frames']); m=int(side['nb_frames'])
        loops=[p for p in item['candidates'] if p['status']=='passed']
        row=dict(run=r,top=top,side=side,projected_pass=len(loops),windows=[],
                 projected_windows=[{k:p[k] for k in ('start_frame','end_frame','winding')} for p in loops])
        if n!=m or not (top['regular'] and side['regular']):
            row['sync']={'pass':False,'status':'frame count mismatch' if n!=m else 'irregular container clock','blocks':[]}
        else:
            _,f=decode(r,'above',True); _,g=decode(r,'side',True)
            a,b=observations(f),observations(g)
            row['sync']=sync_scores(a[1,:,0],b[1,:,0]); np.savez(ROOT/f'pair-{r}-observations.npz',above=a,side=b)
            if row['sync']['pass']:
                for p in loops+([item['first_double']] if item.get('first_double') else []):
                    s,e=p['start_frame'],p['end_frame']
                    row['windows'].append(dict(start_frame=s,end_frame=e,projected_winding=p['winding'],**variants(a,b,s,e)))
            if r==1:
                # Always show the same previously identified two returns, even on a no-go.
                p,q,d=loops[0],loops[1],item['first_double']
                if not (p['end_frame']==q['start_frame'] and d['start_frame']==p['start_frame'] and d['end_frame']==q['end_frame']):
                    raise ValueError('expected contiguous two-return control')
                row['diagnostic'] = dict(first_third=sync_scores(a[1,:115,0],b[1,:115,0]),
                          projected_return_frames=[p['start_frame'], p['end_frame'], q['end_frame']],
                          intervals=[dict(start=f['start_frame'],end=f['end_frame'],
                                          gated_fit=variants(a,b,f['start_frame'],f['end_frame']),
                                          display=fit_window(a[1]/(1-.56**2),b[1]/(1-.56**2),
                                                             f['start_frame'],f['end_frame'],diagnostic=True))
                                     for f in (p,q,d)])
        output.append(row)
        print(r,n,m,row['sync']['status'],[(x['verdict'],round(x.get('line_deg',0),2)) for x in row['windows']],flush=True)
    (ROOT/'stereo-results.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main()
