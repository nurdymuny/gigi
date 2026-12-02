"""Observer-only control; the author-run stereo evidence remains separate."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from audit import certify, interval, ray_crossings

H = .32
RETURN_TOL = 1e-9
VISIBILITY_TOL = 1e-10


def half_circle(height):
    phi = np.linspace(0., np.pi, 361)
    radius = np.sqrt(1.-height**2)
    return np.column_stack((radius*np.cos(phi),radius*np.sin(phi),np.full(len(phi),height)))


def view(tilt):
    a = np.deg2rad(tilt)
    return np.array([[np.cos(a),0.], [0.,1.], [-np.sin(a),0.]])


def inspect(path, basis):
    if not np.allclose(basis.T@basis,np.eye(2)) or not np.allclose(np.linalg.norm(path,axis=1),1):
        raise ValueError('unit path and orthonormal camera axes required')
    p = path@basis
    # Verify the same projection in the original three coordinates.
    normal = np.cross(basis[:,0],basis[:,1])
    independent = path@(np.eye(3)-np.outer(normal,normal))
    if not np.allclose(p@basis.T,independent,rtol=0,atol=1e-14):
        raise ArithmeticError('projection paths disagree')
    visibility = np.linalg.norm(p,axis=1)
    gap = np.degrees(np.arccos(np.clip(abs(path[0]@path[-1]),0,1)))
    result = dict(spatial_gap_deg=float(gap),min_sampled_projection=float(visibility.min()))
    if visibility.min()<=VISIBILITY_TOL:
        return dict(result,projected='axis unresolved')
    q = p/visibility[:,None]
    if np.any((q[1:]*q[:-1]).sum(axis=1) <= .5):
        return dict(result,projected='sampled lift unresolved')
    dot = float(q[0]@q[-1])
    if abs(dot)<1.-RETURN_TOL:
        status = 'open projection'
    else:
        status = 'odd return' if dot<0 else 'even return'
    return dict(result,projected=status,endpoint_arrow_dot=dot)


def same_view_data():
    frozen = json.loads((ROOT.parent/'verification.json').read_text())['sha256']
    recorded = ROOT.parent/'measured-1.csv'
    actual_hash = hashlib.sha256(recorded.read_bytes()).hexdigest()
    if actual_hash != frozen[recorded.name]:
        raise ValueError('the measured parent trace does not match its receipt')
    raw = np.genfromtxt(recorded,names=True,delimiter=',')
    z = raw['w_real']+1j*raw['w_imag']
    a,b = list(ray_crossings(z))[:2]
    p,e,f,t = interval(z,raw['threshold_spread'],raw['trace_px2'],a,b)
    # Freeze the already accepted interval; relabel the axes, not the endpoints.
    candidates = {'original':p,'rotated_37_deg':p*np.exp(-2j*np.deg2rad(37)),
                  'reflected':np.conj(p)}
    results = {k:certify(w,e,f,t) for k,w in candidates.items()}
    assert [r['winding'] for r in results.values()]==[-1,-1,1]
    assert all(r['reverses'] for r in results.values())
    return results


def render(path,tilts,results):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.right':False,'axes.spines.top':False,
                         'axes.titleweight':'normal'})
    fig,axes = plt.subplots(1,3,figsize=(11.8,4.4),layout='constrained')
    fig.suptitle('Same spatial path. Three viewing angles.',fontsize=22,x=.015,ha='left')
    for ax,idx in zip(axes,[0,2,3]):
        tilt,answer = tilts[idx],results[idx]['projected']
        p = path@view(tilt)
        seg = np.stack((p[:-1],p[1:]),axis=1)
        colours = np.linspace(0,1,len(seg))
        ax.add_collection(LineCollection(seg,cmap='viridis',array=colours,linewidths=2.65))
        ax.axhline(0.,color='.82',zorder=0,lw=.8); ax.axvline(0.,color='.82',zorder=0,lw=.8)
        ax.scatter([0],[0],color='#a04b2c',marker='+',s=65,zorder=4)
        for j,label,color in [(0,'Start','#314b82'),(-1,'End','#756419')]:
            x,y=p[j]
            if np.hypot(x,y)>VISIBILITY_TOL:
                ax.annotate('',(x,y),(0,0),arrowprops={'arrowstyle':'-|>','lw':1.5,'color':color})
                # Preserve the distinction when both endpoints point almost the same way.
                off = (0,10) if j==0 else (0,-16)
                ax.annotate(label,(x,y),xytext=off,textcoords='offset points',ha='center',fontsize=9,color=color)
            else:
                ax.annotate('Start has no\nprojected axis',(0,0),xytext=(14,-32),
                            textcoords='offset points',fontsize=9,color='#a04b2c')
        ax.set_aspect('equal'); ax.set(xlim=(-1.15,1.15),ylim=(-.35,1.08),xlabel='First view-plane coordinate')
        ax.set_title(f'{tilt:.2f} degrees  /  {answer}',loc='left',fontsize=11)
    axes[0].set_ylabel('Second view-plane coordinate')
    fig.supxlabel('Analytic control, not camera data. The 3D endpoint lines are 37.33 degrees apart in all three views.',fontsize=9.5)
    fig.savefig(ROOT/'view-only.png',dpi=170); plt.close(fig)


def main():
    path = half_circle(H)
    tilts = (0,60,float(np.degrees(np.arccos(H))),80,90)
    results = [inspect(path,view(a)) for a in tilts]
    assert [x['projected'] for x in results]==['odd return','odd return','axis unresolved','even return','even return']
    render(path,tilts,results)
    actual = same_view_data()
    stereo = ROOT.parent/'stereo'
    files = ['SPEC.md','paired.py','stereo-results.json']
    prior = {name: hashlib.sha256((stereo/name).read_bytes()).hexdigest() for name in files}
    manifest = json.loads((stereo/'verification.json').read_text())['sha256']
    assert all(manifest[k]==v for k,v in prior.items())
    assert all(not a['sync']['pass'] for a in json.loads((stereo/'stereo-results.json').read_text()))
    result = dict(experiment='unchanged: no 3D verdict',original_timing_files=prior,synthetic_height=H,
                  observer_control=[dict(tilt_deg=a,**x) for a,x in zip(tilts,results)],measured_same_view=actual,
                  figure_sha256=hashlib.sha256((ROOT/'view-only.png').read_bytes()).hexdigest())
    (ROOT/'observer-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print([(round(a,4),r['projected']) for a,r in zip(tilts,results)])
    print('Measured same-view winding:',[a['winding'] for a in actual.values()])


if __name__ == '__main__':
    main()
