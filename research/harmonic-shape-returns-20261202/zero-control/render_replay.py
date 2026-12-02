"""Replay measured orientation on rendered, explicitly non-measured views."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent
POSE_HASH = '5195714e7eb3dca88fc9223e15b5edc3ea5ecf4fd740f904071768be4a888898'
ASPECT = .56
LIMIT = .012
ROUND = .02
VIEWS = {'XY': (0,1,2), 'XZ': (0,2,1), 'YZ': (1,2,0)}


def pixel_geometry(size):
    t = (np.arange(size)-(size-1)/2)*(2.3/size)
    return np.meshgrid(t,t)


def masks(axis, size):
    """Minimize the ray's ellipsoid quadratic over depth, for each pixel."""
    x,y = pixel_geometry(size)
    d = 1/ASPECT**2-1
    a,b,c = axis.T[...,None,None]
    reduced = x*x+y*y+d*(a*x+b*y)**2/(1+d*c*c)
    return reduced<=1


def projected_pixel_w(axis,size):
    x,y = pixel_geometry(size)
    # This centered render is exactly invariant under (x,y) -> (-x,-y).
    # Hence its first moments are zero, including on this symmetric grid.
    weights = np.stack((x*x-y*y,2*x*y,x*x+y*y),axis=-1).reshape(-1,3)
    out = []
    for j in range(0,len(axis),64):
        pix = masks(axis[j:j+64],size)
        moments = pix.reshape(len(pix),-1).astype(float) @ weights
        out.append((moments[:,0]+1j*moments[:,1])/moments[:,2])
    return np.concatenate(out)


def exact_w(axis):
    z = axis[:,0]+1j*axis[:,1]
    k = 1-ASPECT**2
    return -k*z*z/(2-k*abs(z)**2)


def figure(axes):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    f, pane = plt.subplots(1,3,figsize=(10,3.7),layout='constrained')
    f.suptitle('A coordinate crossing is not the loss of an axis',fontsize=19,ha='left',x=.02)
    samples = [
        ('Measured crossing, rendered from XY',axes[0]),
        ('Roundest rendered view in the replay',axes[1]),
        ('Head-on calibration control',np.array([0.,0.,1.])),
    ]
    for ax,(title,n) in zip(pane,samples):
        im=masks(n[None],128)[0]
        ax.contourf(im,levels=[.5,1.5],colors=['#c4e4db'])
        ax.contour(im,levels=[.5],linewidths=1.3,colors=['#245b61'])
        ax.axhline(63.5,color='#c7c7c7',linewidth=.6); ax.axvline(63.5,color='#c7c7c7',linewidth=.6)
        if np.linalg.norm(n[:2])>1e-12:
            scale = 34/max(np.linalg.norm(n[:2]),.1)
            ax.arrow(63.5,63.5,n[0]*scale,n[1]*scale,color='#a8552c',width=1.15,
                     head_width=7,length_includes_head=True)
        else:
            ax.text(63.5,62,'No projected direction',ha='center',va='center',fontsize=9,color='#a8552c')
        ax.set(xlim=(4,123),ylim=(4,123),aspect='equal')
        ax.set_title(title,fontsize=10)
        ax.set_axis_off()
    f.supxlabel('Rendered silhouettes; arrows use the known pose. The last panel is a planted control.',fontsize=9)
    f.savefig(ROOT/'zero-views.png',dpi=160)
    plt.close(f)


def main():
    old = ROOT.parent/'stereo'
    baseline = json.loads((old/'verification.json').read_text())['sha256']
    assert all(hashlib.sha256((old/k).read_bytes()).hexdigest()==baseline[k]
               for k in ('SPEC.md','paired.py','stereo-results.json'))
    pose = ROOT.parent/'tum-rgbd-candidate'/'groundtruth.txt'
    assert hashlib.sha256(pose.read_bytes()).hexdigest()==POSE_HASH
    rows = np.loadtxt(pose)
    ts = rows[:,0]
    assert len(ts)==2870 and (np.diff(ts)>0).all()
    n = Rotation.from_quat(rows[:,4:]).apply([0,0,1])
    columns = [ts,n[:,0],n[:,1],n[:,2]]
    names = ['epoch_s','nx','ny','nz']
    checks = {}
    candidates = []
    for label,perm in VIEWS.items():
        path = n[:,perm]
        oracle = exact_w(path)
        record = dict(min_model_elongation=float(abs(oracle).min()),model_near_round_frames=int(sum(abs(oracle)<=ROUND)))
        k = int(np.argmin(abs(oracle)))
        candidates.append((record['min_model_elongation'],label,k,path[k]))
        for size in (96,128):
            observed = projected_pixel_w(path,size)
            maximum = float(abs(observed-oracle).max())
            assert maximum<=LIMIT
            disagreements = (abs(observed)<=ROUND)!=(abs(oracle)<=ROUND)
            assert not np.any(disagreements & (abs(abs(oracle)-ROUND)>LIMIT))
            record[f'grid{size}'] = dict(max_complex_error=maximum,near_round_frames=int(sum(abs(observed)<=ROUND)),
                                        ambiguous_threshold_count=int(sum(disagreements)))
            columns.extend([observed.real,observed.imag])
            names.extend([f'{label}_{size}_re',f'{label}_{size}_im'])
        checks[label] = record
    k = int(np.where(n[:-1,0]*n[1:,0]<0)[0][0])
    frac = -n[k,0]/(n[k+1,0]-n[k,0])
    at = (1-frac)*n[k]+frac*n[k+1]
    at /= np.linalg.norm(at)
    assert abs(at[0])<1e-14
    assert abs(at[1])>.2
    head = np.array([[0.,0.,1.]])
    assert exact_w(head)[0]==0 and abs(projected_pixel_w(head,128)[0])<1e-14
    minw,which,m,near = min(candidates,key=lambda x:x[0])
    report = dict(rows=len(n),source_pose_sha256=POSE_HASH,views=checks,
                  coordinate_zero=dict(source_rows=[k,k+1],elapsed_s=float(ts[k]-ts[0]+frac*(ts[k+1]-ts[k])),
                                       xy_components=at[:2].tolist(),model_elongation=float(abs(exact_w(at[None])[0]))),
                  roundest=dict(view=which,source_row=m,elapsed_s=float(ts[m]-ts[0]),model_elongation=minw),
                  head_on=dict(model_elongation=0,projected_vector=[0,0]),prior_timing='unchanged')
    np.savetxt(ROOT/'rendered-observer-data.csv',np.column_stack(columns),fmt=['%.4f']+['%.12g']*(len(columns)-1),
               delimiter=',',header=','.join(names),comments='')
    figure([at,near])
    (ROOT/'zero-results.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
