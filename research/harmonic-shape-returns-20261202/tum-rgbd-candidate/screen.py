"""Inspect the original timestamped pose table without changing stereo gates."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

ROOT = Path(__file__).resolve().parent
BASE = 'https://webshare.cvg.cit.tum.de/g/rgbd/dataset/freiburg1/rgbd_dataset_freiburg1_360'
POSE_DIGEST = '5195714e7eb3dca88fc9223e15b5edc3ea5ecf4fd740f904071768be4a888898'
MAX_POSE_GAP = .025


def sha(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file, 'sha256').hexdigest()


def pose_observations(data):
    if data.ndim != 2 or data.shape[1] != 8 or len(data) < 3 or not np.isfinite(data).all():
        raise ValueError('expected finite timestamp, translation and quaternion rows')
    t = data[:, 0]
    dt = np.diff(t)
    if np.any(dt <= 0) or np.max(dt) > MAX_POSE_GAP:
        raise ValueError('nonmonotone pose clock or gap above 25 ms')
    q = data[:, 4:]
    norms = np.linalg.norm(q, axis=1)
    norm_error = float(abs(norms-1).max())
    if norm_error > .005:
        raise ValueError('raw quaternion norm error exceeds the screen')
    axis = Rotation.from_quat(q).apply(np.array([0,0,1]))
    x,y,z,w = (q/norms[:,None]).T
    independent_axis = np.column_stack((2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)))
    axis_error = float(abs(axis-independent_axis).max())
    if axis_error > 1e-13:
        raise ValueError('quaternion rotation checks disagree')
    az = np.unwrap(np.arctan2(axis[:,1], axis[:,0]))
    degrees = np.rad2deg(az-az[0])
    visibility = float(np.linalg.norm(axis[:,:2], axis=1).min())
    largest = float(abs(degrees).max())
    return t,axis,degrees,dict(
        rows=len(t),duration_s=float(t[-1]-t[0]),median_pose_dt_ms=float(np.median(dt)*1000),
        max_pose_dt_ms=float(dt.max()*1000),max_raw_norm_error=norm_error,axis_oracle_error=axis_error,
        optical_axis_max_azimuth_change_deg=largest,xy_projection_min=visibility,
        optical_axis_max_sample_turn_deg=float(np.degrees(np.arccos(np.clip((axis[1:]*axis[:-1]).sum(axis=1),-1,1))).max()),
        status='suitable for an observer control' if largest>=180 and visibility>.2 else 'turn coverage insufficient',
    )


def frame_time(t, records):
    if records.ndim!=1 or not np.isfinite(records).all() or np.any(np.diff(records)<=0):
        raise ValueError('nonmonotone or nonfinite frame index')
    right = np.searchsorted(t,records,side='right')
    # The last pose itself is covered; never extrapolate.
    right = np.where(records==t[-1],len(t)-1,right)
    inside = (right>0)&(right<len(t))
    upper = right[inside]
    gaps = t[upper]-t[upper-1]
    return dict(frames=len(records),bracketed=int((gaps<=MAX_POSE_GAP).sum()),
                outside_pose_span=int((~inside).sum()),long_brackets=int((gaps>MAX_POSE_GAP).sum()),
                largest_bracket_ms=float(gaps.max()*1000) if len(gaps) else None)


def checked_index(t, filename):
    path = ROOT/'rgbd_dataset_freiburg1_360'/filename
    if not path.is_file():
        return None
    return dict(sha256=sha(path),**frame_time(t,np.loadtxt(path,usecols=(0,))))


def make_figure(t,axis,az):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    f,axs=plt.subplots(2,1,figsize=(10,6),layout='constrained',sharex=True)
    f.suptitle('A real turn, measured independently of the Kinect images',fontsize=18,ha='left',x=.024)
    for col,label,color in [(0,'World x','#26547b'),(1,'World y','#187564'),(2,'World z','#ae5a26')]:
        axs[0].plot(t-t[0],axis[:,col],label=label,color=color,lw=1.35)
    axs[0].set_ylabel('Optical-forward unit vector')
    axs[0].legend(loc='upper right',ncols=3,frameon=False,fontsize=8)
    axs[1].plot(t-t[0],az,color='#26547b',lw=1.5)
    for value in (-180,180):
        axs[1].axhline(value,color='#ae5a26',ls='--',lw=.9)
    axs[1].set(xlabel='Motion-capture clock: seconds since first pose',
               ylabel='Unwrapped heading change (degrees)\nin the published XY plane')
    for ax in axs:
        ax.grid(axis='y',color='.88')
        ax.spines[['right','top']].set_visible(False)
    f.supxlabel('Dataset intake only. A large heading excursion is not a 3D closure or parity result.',fontsize=9)
    f.savefig(ROOT/'motion-coverage.png',dpi=150)
    plt.close(f)


def main():
    pose = ROOT/'groundtruth.txt'
    if sha(pose) != POSE_DIGEST:
        raise ValueError('wrong author pose export')
    t,axis,az,stats = pose_observations(np.loadtxt(pose))
    old_root=ROOT.parent/'stereo'
    old = json.loads((old_root/'verification.json').read_text())['sha256']
    baseline = {n:sha(old_root/n) for n in ('SPEC.md','paired.py','stereo-results.json')}
    if any(old[n]!=h for n,h in baseline.items()):
        raise ValueError('the archived stereo protocol or its result changed')
    make_figure(t,axis,az)
    archived_pose = ROOT/'rgbd_dataset_freiburg1_360'/'groundtruth.txt'
    archive = ROOT/'freiburg1_360.tgz'
    if archive.is_file():
        stats['archive_sha256'] = sha(archive)
    if archived_pose.is_file():
        if not np.array_equal(np.loadtxt(archived_pose),np.loadtxt(pose)):
            raise ValueError('standalone and packaged author poses disagree')
        stats['archive_pose_rows_match'] = True
    data=dict(source=BASE+'-groundtruth.txt',sha256=POSE_DIGEST,**stats,
              rgb=checked_index(t,'rgb.txt'),depth=checked_index(t,'depth.txt'),
              original_stereo_baseline=baseline,figure_sha256=sha(ROOT/'motion-coverage.png'))
    (ROOT/'screen-results.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data,indent=2))


if __name__ == '__main__':
    main()
