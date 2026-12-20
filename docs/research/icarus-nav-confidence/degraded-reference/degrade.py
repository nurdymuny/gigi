"""Generate registered degraded packets and separate scoring/model truth."""
import argparse
from fractions import Fraction as F
import hashlib
import math
from pathlib import Path
import random
import sys

PARENT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(PARENT/'independent-range'))
from generate import load, save, ANCHORS_CM, CASES

PRIMARY=('control','delay200','delay600','anchor20','combined')
NORTH=('anchor_underdeclared','odom_missing','frame_disclosed','frame_hidden','frame_audited')
OFFSETS=((12,16),(-16,12),(16,-12),(-12,-16))
ODOM_SEEDS=dict(zip(CASES,(74101,74102,74103)))
AUDIT_SEEDS=dict(zip(CASES,(74201,74202,74203)))


def arms(case): return PRIMARY+(NORTH if case=='gps_bias' else ('yaw_disclosed',) if case=='nominal' else ())


def verify_parent(source):
    for line in (source/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ',1)
        assert hashlib.sha256((source/name).read_bytes()).hexdigest()==digest,name


def get_parent(source,case):
    return load(source/f'{case}-honest-observations.json.gz'),load(source/f'{case}-honest-truth.json.gz')


def round_cm(mm): return round(F(mm,10))


def generate(obs,truth,case,arm):
    offset_arm=arm in ('anchor20','anchor_underdeclared','combined','odom_missing','frame_disclosed','frame_hidden','frame_audited')
    delay=1 if arm=='delay200' else 3 if arm in ('delay600','combined','odom_missing','frame_disclosed','frame_hidden','frame_audited') else 0
    clock=50_000 if delay==3 and arm!='delay600' else 0
    offsets=OFFSETS if offset_arm else ((0,0),)*4
    anchor_bound=20 if offset_arm and arm!='anchor_underdeclared' else 0
    odom_rng=random.Random(ODOM_SEEDS[case]); audit_rng=random.Random(AUDIT_SEEDS[case])
    observed=[];actual=[]
    for i,(now,world) in enumerate(zip(obs,truth)):
        odom_noise=[odom_rng.randint(-5,5) for _ in range(2)]
        audit_noise=[audit_rng.randint(-3,3) for _ in range(2)]
        j=i-delay; acquired=truth[j] if j>=0 else None
        true_age=None if acquired is None or world['sample_us'] is None or acquired['sample_us'] is None else world['sample_us']-acquired['sample_us']
        old=None if acquired is None else acquired['truth_mm']; current=world['truth_mm']
        affected=j>=25 and arm in ('frame_disclosed','frame_hidden','frame_audited','yaw_disclosed')
        shift=[1500,0] if affected and arm.startswith('frame_') else [0,0]
        yaw=affected and arm=='yaw_disclosed'
        source=None if old is None else [old[k]+10*shift[k] for k in range(2)]
        if source is not None and yaw: source=[round(F(399*old[0]-40*old[1],401)),round(F(40*old[0]+399*old[1],401))]
        ranges=[None]*4
        if source is not None:
            ranges=[(math.isqrt(sum((source[k]-10*(a[k]+b[k]))**2 for k in range(2)))+5)//10+n
                    for a,b,n in zip(ANCHORS_CM,offsets,acquired['noise_cm'])]
        translation=[shift[k]+audit_noise[k] for k in range(2)] if affected and arm=='frame_audited' else [0,0]
        bound=4 if affected and arm=='frame_audited' else 0
        displacement=None if current is None or old is None else [current[k]-old[k] for k in range(2)]
        odom=None
        if displacement is not None and arm!='odom_missing':
            odom=dict(displacement_cm=[round_cm(v)+n for v,n in zip(displacement,odom_noise)] if delay else [0,0],matched=True,independent=True)
        request=dict(p_cm=now['request']['p_cm'],ranges_cm=ranges,anchor_bound_cm=anchor_bound,
                     age_report_us=None if true_age is None else true_age-(40_000 if clock else 0),clock_bound_us=clock,
                     frame_trusted=not(affected and arm=='frame_disclosed'),translation_only=not yaw,
                     frame_offset_cm=translation,frame_bound_cm=bound,odom=odom)
        nav={k:now[k] for k in ('d','age','frequency','recent','conventional','p_xy_m','elapsed','sample_us','i','gps_ok','sp')}
        observed.append(dict(nav=nav,request=request,acquisition_index=j if acquired is not None else None))
        actual.append(dict(i=i,sample_us=world['sample_us'],true_xy_m=world['true_xy_m'],current_mm=current,acq_mm=old,
            acq_xy_m=None if acquired is None else acquired['true_xy_m'],true_age_us=true_age,actual_anchor_offsets_cm=offsets,
            source_ref_mm=source,frame_true_cm=shift,yaw=yaw,range_noise_cm=None if acquired is None else acquired['noise_cm'],
            odom_noise_cm=odom_noise,audit_noise_cm=audit_noise))
        if arm=='control': assert ranges==now['request']['ranges_cm']
    return observed,actual


def run(source,dest):
    verify_parent(source);dest.mkdir(parents=True,exist_ok=True)
    for case in CASES:
        obs,truth=get_parent(source,case)
        assert len(obs)==len(truth)==125
        for arm in arms(case):
            packets,labels=generate(obs,truth,case,arm)
            save(dest/f'{case}-{arm}-observations.json.gz',packets)
            save(dest/f'{case}-{arm}-truth.json.gz',labels)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('dest',type=Path);a=p.parse_args();run(a.source,a.dest)
