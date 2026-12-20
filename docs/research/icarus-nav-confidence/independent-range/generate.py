"""Build the virtual independent observation and truth ledgers from SITL logs.

The truth/model ledger is separate and is never passed to either native adapter.
All range generation is a synthetic measurement model, not a SITL sensor driver.
"""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from score import Series, age, distance, extract, R, LAT0

CASES=('nominal','gps_bias','gps_bias_east')
SEEDS=dict(zip(CASES,(73101,73102,73103)))
ANCHORS_CM=((-2000,-3000),(12000,-3000),(-2000,3000),(12000,3000))
ARMS=('honest','missing','declared_shared','hidden_shared')


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def json_bytes(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def save(path,value):
    path.write_bytes(gzip.compress(json_bytes(value),mtime=0))


def load(path): return json.loads(gzip.decompress(path.read_bytes()))


def xy(row):
    if row is None: return None
    return [R*math.radians(row['Lat']+35.363261),R*math.cos(LAT0)*math.radians(row['Lng']-149.165230)]


def synthetic_ranges(model_mm,noise_cm):
    return [(math.isqrt((model_mm[0]-10*ax)**2+(model_mm[1]-10*ay)**2)+5)//10+n
            for (ax,ay),n in zip(ANCHORS_CM,noise_cm)]


def raw_export(root,case):
    folder=root/'flights'/case
    receipt=json.loads((folder/'receipt.json').read_text())
    if not receipt['complete']: raise RuntimeError(f'{case}: incomplete collection')
    assert len(receipt['logs'])==1
    info=receipt['logs'][0]; path=folder/info['name']; assert sha(path)==info['sha256']
    assert receipt['end_s']-receipt['start_s']>=24.999
    if case!='nominal':
        f=receipt['fault']; assert abs(f['at_s']-receipt['start_s']-5)<=0.5
        expected=('SIM_GPS_GLITCH_X',math.degrees(15/R)) if case=='gps_bias' else ('SIM_GPS_GLITCH_Y',math.degrees(-12/(R*math.cos(LAT0))))
        assert f['param']==expected[0] and math.isclose(f['ack'],expected[1],rel_tol=1e-5)
    data=extract(path)
    return dict(case=case,start_s=receipt['start_s'],raw_sha256=info['sha256'],channels={k:v.rows for k,v in data.items()})


def generate(raw,arm):
    case,start=raw['case'],raw['start_s']
    data={k:Series(v) for k,v in raw['channels'].items()}
    pos,gps,ekf,sim=(data[k] for k in ('POS','GPS','XKF4','SIM'))
    rng=random.Random(SEEDS[case]); observed=[]; truth=[]
    for i in range(125):
        elapsed=i/5; grid_us=round((start+elapsed)*1e6)
        noises=[rng.randint(-8,8) for _ in ANCHORS_CM]
        true=sim.latest(grid_us/1e6); sample_lag=None if true is None else grid_us-true['TimeUS']
        if sample_lag is None or not 0<=sample_lag<=50_000: true=None
        sample_us=None if true is None else true['TimeUS']
        t=grid_us/1e6 if sample_us is None else sample_us/1e6
        p=pos.latest(t) if true is not None else None
        g=gps.latest(t) if true is not None else None
        e=ekf.latest(t) if true is not None else None
        a,ga,ea=age(p,t),age(g,t),age(e,t)
        gps_ok=g is not None and g['Status']>=3 and ga<=1
        d=distance(p,g) if p is not None and gps_ok else None
        recent=[r['d'] for r in observed if r['t']>t-2+1e-9 and r['d'] is not None]
        if d is not None: recent.append(d)
        frequency=pos.count(t-2,t)/2 if true is not None else 0
        conventional=bool(p is not None and gps_ok and a<=.4+1e-9 and e is not None and ea<=1 and e['SP']<=1)
        p_xy,truth_xy=xy(p),xy(true)
        model_mm=None if truth_xy is None else [round(v*1000) for v in truth_xy]
        source_mm=None if model_mm is None else model_mm[:]
        affected=elapsed>=5 and arm in ('declared_shared','hidden_shared')
        if source_mm is not None and affected: source_mm[0]+=15000
        ranges=[None]*4 if source_mm is None else synthetic_ranges(source_mm,noises)
        if arm=='missing' and 10<=elapsed<15: ranges=[None]*4
        independent=not (arm=='declared_shared' and affected)
        request=dict(p_cm=None if p_xy is None else [round(v*100) for v in p_xy],ranges_cm=ranges,
                     independent=independent,age_us=None if true is None else 0)
        observed.append(dict(i=i,elapsed=elapsed,t=t,sample_us=sample_us,grid_lag_us=sample_lag,
                            p_xy_m=p_xy,d=d,age=a,frequency=frequency,recent=recent,
                            gps_ok=gps_ok,gps_status=None if g is None else g['Status'],sp=None if e is None else e['SP'],
                            conventional=conventional,request=request))
        truth.append(dict(i=i,sample_us=sample_us,true_xy_m=truth_xy,truth_mm=model_mm,source_mm=source_mm,noise_cm=noises))
    return observed,truth


def run(root,output,archived=False):
    output.mkdir(parents=True,exist_ok=True)
    for case in CASES:
        if archived:
            path=root/f'{case}-channels.json.gz'
            if not path.is_file(): continue
            raw=load(path)
        else:
            path=root/'flights'/case/'receipt.json'
            if not path.is_file() or not json.loads(path.read_text())['complete']: continue
            raw=raw_export(root,case)
        save(output/f'{case}-channels.json.gz',raw)
        for arm in ARMS if case=='gps_bias' else ('honest',):
            obs,truth=generate(raw,arm)
            save(output/f'{case}-{arm}-observations.json.gz',obs)
            save(output/f'{case}-{arm}-truth.json.gz',truth)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('output',type=Path);p.add_argument('--archived',action='store_true');a=p.parse_args();run(a.root,a.output,a.archived)
