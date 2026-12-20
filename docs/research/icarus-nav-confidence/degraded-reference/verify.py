"""Rebuild the synthetic packets, replay exact scalars, and check frozen gates."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from degrade import run as generate,load,CASES,PRIMARY,arms
from evaluate_degraded import run as evaluate


def equal(a,b):
    if isinstance(a,dict):return a.keys()==b.keys() and all(equal(a[k],b[k]) for k in a)
    if isinstance(a,list):return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
    if isinstance(a,(int,float)) and not isinstance(a,bool):return isinstance(b,(int,float)) and not isinstance(b,bool) and math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10)
    return a==b


def csv_rows(path):
    with path.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))


def verify(source,evidence,scratch):
    if (evidence/'SHA256SUMS').is_file():
        for line in (evidence/'SHA256SUMS').read_text().splitlines():
            digest,name=line.split('  ',1);assert hashlib.sha256((evidence/name).read_bytes()).hexdigest()==digest,name
        print('PASS evidence SHA256 manifest')
    dest=scratch/'generated';generate(source,dest)
    files=list(dest.glob('*.json.gz'));assert len(files)==42
    for p in files:assert p.read_bytes()==(evidence/p.name).read_bytes(),p.name
    print('PASS original SHA256 manifest and all 42 generated ledgers byte-identical')
    shared=[load(dest/f'gps_bias-frame_{k}-observations.json.gz') for k in ('disclosed','hidden','audited')]
    for d,h,a in zip(*shared):
        core=lambda r:{k:v for k,v in r['request'].items() if k not in ('frame_trusted','frame_offset_cm','frame_bound_cm')}
        assert core(d)==core(h)==core(a)
        assert h['request']['frame_trusted'] and a['request']['frame_trusted']
    print('PASS shared-frame arms have identical range, relative-motion and clock requests; only frame declaration/audit changes')
    repro=scratch/'scalar';evaluate(source,evidence,repro)
    expected=json.loads((evidence/'RESULTS.json').read_text());actual=json.loads((repro/'RESULTS.json').read_text());assert equal(expected,actual)
    count=0
    for case in CASES:
        for arm in arms(case):
            n=f'{case}-{arm}.csv';x,y=csv_rows(evidence/n),csv_rows(repro/n)
            assert len(x)==len(y)==115
            for a,b in zip(x,y):
                assert a.keys()==b.keys()
                for k in a:
                    if a[k]==b[k]:continue
                    try:assert math.isclose(float(a[k]),float(b[k]),rel_tol=1e-10,abs_tol=1e-10)
                    except (ValueError,AssertionError):raise AssertionError((n,k,a[k],b[k])) from None
            count+=len(x)
    assert count==2415
    print(f'PASS independent scalar and exact geometry replay, {count} scored rows and all summaries')
    for r in expected['results']:
        if r['arm'] not in PRIMARY:continue
        assert r['matched']==115 and r['rules']['fused']['incorrect']==0 and r['rules']['speed']['incorrect']==0
        assert r['rules']['fused']['healthy_coverage']>=.95 and r['rules']['prior_fused']['prior_healthy_retention']>=.95
        assert all(r['checks'][k]['False']==0 for k in ('anchor_bound_valid','frame_bound_valid','clock_bound_valid','endpoint_speed_valid','odom_bound_valid','physical_range_valid','nominal_range_valid','world_acq_contains','speed_contains_current','fused_contains_current'))
        if r['arm'] in ('delay600','combined'):assert r['rules']['fused']['healthy_coverage']-r['rules']['speed']['healthy_coverage']>=.20
        if r['arm']=='control':
            original=csv_rows(source/f"{r['case']}-honest.csv")
            current=csv_rows(evidence/f"{r['case']}-control.csv")
            assert [v['certificate'] for v in original]==[v['fused'] for v in current]
            assert [v['certificate_prior'] for v in original]==[v['prior_fused'] for v in current]
    print('PASS fixed primary coverage, containment and delay gates on all 15 arms')
    missing=csv_rows(evidence/'gps_bias-odom_missing.csv')
    assert all(r['speed_verdict']==r['fused_verdict'] and r['speed_rectangle_cm']==r['fused_rectangle_cm'] and r['odom_mode']=='speed_fallback' for r in missing)
    print('PASS missing relative packet falls back exactly to the speed enclosure')
    hidden=csv_rows(evidence/'gps_bias-frame_hidden.csv');audit=csv_rows(evidence/'gps_bias-frame_audited.csv');disclosed=csv_rows(evidence/'gps_bias-frame_disclosed.csv')
    assert all(q['fused_verdict']=='refused' for q in disclosed if q['frame_trusted']=='False')
    assert any(r['fused']=='True' and float(r['error_m'])>2 for r in hidden)
    assert all(r['fused']!='True' or float(r['error_m'])<=2 for r in audit)
    audited=next(r for r in expected['results'] if r['arm']=='frame_audited')
    assert audited['rules']['fused']['healthy_coverage']>=.95 and audited['checks']['fused_contains_current']['False']==0
    under=next(r for r in expected['results'] if r['arm']=='anchor_underdeclared')
    assert under['checks']['anchor_bound_valid']['False']==115 and under['checks']['nominal_range_valid']['False']>0
    yaw=csv_rows(evidence/'nominal-yaw_disclosed.csv');assert all(r['fused_verdict']=='refused' for r in yaw if r['translation_only']=='False')
    print('PASS registered frame and unknown-yaw controls (hidden false trust exposed)')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('evidence',type=Path);p.add_argument('scratch',type=Path);a=p.parse_args();verify(a.source,a.evidence,a.scratch)
