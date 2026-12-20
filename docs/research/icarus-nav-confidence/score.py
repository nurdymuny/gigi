"""Causal replay and separate truth scoring for registered SITL pilot."""
import argparse
from bisect import bisect_left, bisect_right
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import statistics
import subprocess

from pymavlink import mavutil

R = 6371000.0
LAT0 = math.radians(-35.363261)
CASES = ('nominal','gps_loss','gps_bias')
RULES = ('gps_age','conventional','ablated','aware','gigi','rms')


def distance(a,b):
    return R*math.hypot(math.radians(a['Lat']-b['Lat']), math.cos(LAT0)*math.radians(a['Lng']-b['Lng']))


def haversine(a,b):
    a1,b1 = math.radians(a['Lat']),math.radians(b['Lat'])
    x = math.sin((a1-b1)/2)**2 + math.cos(a1)*math.cos(b1)*math.sin(math.radians(a['Lng']-b['Lng'])/2)**2
    return 2*R*math.asin(math.sqrt(min(1,x)))


class Series:
    def __init__(self, rows):
        self.rows = sorted(rows,key=lambda r:r['TimeUS'])
        self.times = [r['TimeUS']/1e6 for r in self.rows]

    def latest(self,t):
        i=bisect_right(self.times,t+1e-9)-1
        return self.rows[i] if i>=0 else None

    def nearest(self,t):
        i=bisect_left(self.times,t)
        candidates=[j for j in (i-1,i) if 0<=j<len(self.rows)]
        if not candidates: return None
        return self.rows[min(candidates,key=lambda j:abs(self.times[j]-t))]

    def count(self,left,right):
        return bisect_right(self.times,right+1e-9)-bisect_right(self.times,left+1e-9)


def extract(path):
    streams={x:[] for x in ('GPS','POS','SIM','XKF4')}
    reader=mavutil.mavlink_connection(str(path))
    while (msg:=reader.recv_match(type=list(streams))) is not None:
        typ=msg.get_type(); row=msg.to_dict()
        if typ=='GPS' and row.get('I',0)!=0: continue
        if typ=='XKF4' and row.get('C')!=row.get('PI'): continue
        streams[typ].append(row)
    reader.close()
    for k in ('GPS','POS','SIM'):
        if not streams[k]: raise RuntimeError('missing '+k)
        for row in streams[k]:
            assert all(math.isfinite(row[v]) for v in ('Lat','Lng','TimeUS'))
            assert abs(row['Lat'])<=90 and abs(row['Lng'])<=180
    return {k:Series(v) for k,v in streams.items()}


def age(row,t):
    return None if row is None else max(0.0,t-row['TimeUS']/1e6)


def causal_observations(observed,start,arm):
    """Does not accept SIM, scenario labels, or ground-truth error."""
    assert set(observed)=={'POS','GPS','XKF4'}
    native,gps,ekf=(observed[k] for k in ('POS','GPS','XKF4'))
    if arm=='native':
        delivery=native
    else:
        available=[]
        previous=None
        for n in range(25):
            t=start+n; row=native.latest(t)
            if row is not None and row['TimeUS']!=previous:
                previous=row['TimeUS']
                available.append(dict(row,source_time_us=row['TimeUS'],TimeUS=round(t*1e6)))
        delivery=Series(available)
    rows=[]
    for i in range(125):
        t=start+i/5
        p=delivery.latest(t); g=gps.latest(t); e=ekf.latest(t)
        if p is not None: p=dict(p,TimeUS=p.get('source_time_us',p['TimeUS']))
        a=age(p,t); ga=age(g,t); ea=age(e,t)
        gps_ok=g is not None and g['Status']>=3 and ga<=1
        d=distance(p,g) if gps_ok and p is not None else None
        valid=p is not None and gps_ok
        # For the conventional comparator, GPS and position age plus native EKF ratio.
        simple=bool(valid and a<=0.4+1e-9)
        full=bool(simple and e is not None and ea<=1 and e['SP']<=1)
        recent=[r['d'] for r in rows if r['t']>t-2+1e-9 and r['d'] is not None]
        if d is not None: recent.append(d)
        f=delivery.count(t-2,t)/2
        rows.append(dict(t=t,elapsed=i/5,p=p,gps_ok=gps_ok,d=d,age=a,frequency=f,recent=recent,
                         gps_age=simple,conventional=full,sp=None if e is None else e['SP'],gps_status=None if g is None else g['Status']))
    return rows


def independent_w2(a,b):
    # Integrate on an integer common grid; no shared Rust implementation.
    a,b=sorted(a),sorted(b)
    n=math.lcm(len(a),len(b))
    return math.sqrt(sum((a[i*len(a)//n]-b[i*len(b)//n])**2 for i in range(n))/n)


def independent_class(d,a,f,aware):
    if d is None or a is None: return 'observe'
    k=min(4,max(1,2/max(f,1e-6))) if aware and f<2 else 1
    r=16*k; eg=.05*r*k; zeta=.5*r*(k-1); indep=.01*(eg+d)
    budget=math.sqrt(eg**2+d**2+(4*a)**2+indep**2)+zeta
    return 'observe' if (aware and f<2) or budget>.5*r else 'caution' if budget>.2*r else 'confident'


def infer(rows,ref,bridge):
    inputs=[dict(d=r['d'],age=r['age'],frequency=r['frequency'],recent=r['recent'],reference=ref) for r in rows]
    raw=''.join(json.dumps(x,allow_nan=False)+'\n' for x in inputs)
    output=subprocess.run([str(bridge)],input=raw,text=True,capture_output=True,check=True).stdout
    vals=[json.loads(x) for x in output.splitlines()]
    assert len(vals)==len(rows)
    for x,y in zip(inputs,vals):
        assert y['non_actuation'] and y['limited']==(x['frequency']<2)
        assert y['aware']==independent_class(x['d'],x['age'],x['frequency'],True)
        assert y['ablated']==independent_class(x['d'],x['age'],x['frequency'],False)
        if y['w2'] is not None:
            assert abs(y['w2']-independent_w2(x['recent'],ref))<1e-10
    return vals,hashlib.sha256(raw.encode()).hexdigest()


def score(rows,outputs,truth):
    decoded=[]
    for r,o in zip(rows,outputs):
        if r['elapsed']<2: continue
        t=r['t']; true=truth.nearest(t)
        clock_dt=abs(true['TimeUS']/1e6-t) if true else None
        err=None if r['p'] is None or clock_dt is None or clock_dt>0.15 else distance(r['p'],true)
        gap=None if err is None else abs(err-haversine(r['p'],true))
        s=dict(elapsed=r['elapsed'],t=t,truth_dt=clock_dt,error_m=err,haversine_difference_m=gap,
               d=r['d'],age=r['age'],frequency=r['frequency'],gps_ok=r['gps_ok'],gps_status=r['gps_status'],sp=r['sp'],
               gps_age=r['gps_age'],conventional=r['conventional'],ablated=o['ablated']=='confident',aware=o['aware']=='confident',
               limited=o['limited'],gigi=o['aware']=='confident' and o['w2'] is not None and o['w2']<=1,
               rms=o['aware']=='confident' and o['rms_shift'] is not None and o['rms_shift']<=1,w2=o['w2'],rms_shift=o['rms_shift'])
        if true is not None: s.update(true_lat=true['Lat'],true_lon=true['Lng'])
        if r['p'] is not None: s.update(pos_lat=r['p']['Lat'],pos_lon=r['p']['Lng'])
        decoded.append(s)
    return decoded


def summarize(rows):
    valid=[r for r in rows if r['error_m'] is not None]
    errors=[r['error_m'] for r in valid]
    maximum=lambda x: max(x) if x else None
    hazard=lambda r,k: r['error_m']>k
    result=dict(total=len(rows),matched=len(valid),invalid=len(rows)-len(valid),limited=sum(r['limited'] for r in rows),
                gps_unavailable=sum(not r['gps_ok'] for r in rows),w2_available=sum(r['w2'] is not None for r in rows),
                max_clock_gap_s=maximum([r['truth_dt'] for r in valid]),max_haversine_difference_m=maximum([r['haversine_difference_m'] for r in valid]),
                median_error_m=statistics.median(errors) if errors else None,max_error_m=maximum(errors),
                p95_error_m=sorted(errors)[math.ceil(.95*len(errors))-1] if errors else None,
                net_true_displacement_m=distance({'Lat':valid[0]['true_lat'],'Lng':valid[0]['true_lon']},
                                                {'Lat':valid[-1]['true_lat'],'Lng':valid[-1]['true_lon']}) if valid else None,
                hazard_counts={str(k):sum(hazard(r,k) for r in valid) for k in (1,2,3)},rules={})
    first_hazard=next((r['elapsed'] for r in valid if hazard(r,2)),None)
    result['first_hazard_s']=first_hazard
    for rule in RULES:
        called=[r for r in valid if r[rule]]
        first_no=next((r['elapsed'] for r in valid if not r[rule]),None)
        counts={str(k):sum(hazard(r,k) for r in called) for k in (1,2,3)}
        result['rules'][rule]=dict(calls=len(called),hazardous_calls=counts,healthy_abstentions=sum(not r[rule] and not hazard(r,2) for r in valid),
            coverage=len(called)/len(valid) if valid else None,hazardous_fraction=counts['2']/len(called) if called else None,
            first_abstention_s=first_no,first_abstention_minus_first_hazard_s=None if first_hazard is None or first_no is None else first_no-first_hazard)
    return result


def main(root,bridge,output,archived=False):
    output.mkdir(parents=True,exist_ok=True)
    prepared=[]
    reports=[]
    for case in CASES:
        if archived:
            saved=root/f'{case}-observations.json.gz'
            if not saved.exists(): continue
            export=json.loads(gzip.decompress(saved.read_bytes()))
            assert export['case']==case
            streams={k:Series(v) for k,v in export['channels'].items()}
            start=export['start_s']
            (output/saved.name).write_bytes(saved.read_bytes())
        else:
            folder=root/'flights'/case
            if not (folder/'receipt.json').is_file(): continue
            receipt=json.loads((folder/'receipt.json').read_text())
            if not receipt['complete']: continue
            logs=[folder/x['name'] for x in receipt['logs'] if x['name'].upper().endswith('.BIN')]
            if len(logs)!=1: raise RuntimeError(f'{case}: expected one flight log, got {logs}')
            expected=next(x for x in receipt['logs'] if x['name']==str(logs[0].relative_to(folder)).replace('\\','/'))
            assert hashlib.sha256(logs[0].read_bytes()).hexdigest()==expected['sha256']
            streams=extract(logs[0]); start=receipt['start_s']
            # Publish only the registered scientific channels; full raw BIN logs may
            # contain unrelated device identifiers. Their SHA-256 stays in receipts.
            export={'case':case,'start_s':start,'raw_sha256':expected['sha256'],
                    'channels':{k:v.rows for k,v in streams.items()}}
            (output/f'{case}-observations.json.gz').write_bytes(gzip.compress(json.dumps(export,sort_keys=True,separators=(',',':'),allow_nan=False).encode(),mtime=0))
        observed={k:v for k,v in streams.items() if k!='SIM'}
        for arm in ('native','1hz'):
            rows=causal_observations(observed,start,arm)
            prepared.append((case,arm,rows,streams['SIM'],{k:len(v.rows) for k,v in streams.items()}))
    if not prepared or prepared[0][0:2]!=('nominal','native'): raise RuntimeError('no complete nominal flight')
    ref=[r['d'] for r in prepared[0][2] if 2<=r['elapsed']<5 and r['d'] is not None]
    if len(ref)<5: raise RuntimeError('insufficient nominal reference; no fault scores')
    for case,arm,rows,truth,counts in prepared:
        values,pin=infer(rows,ref,bridge)
        record=score(rows,values,truth)
        # Planted truth mutation can change scoring but not advisory inputs.
        changed=Series([dict(r,Lat=r['Lat']+0.001) for r in truth.rows])
        mutated=score(rows,values,changed)
        assert [tuple(r[k] for k in RULES) for r in record]==[tuple(r[k] for k in RULES) for r in mutated]
        assert any(r['error_m']!=s['error_m'] for r,s in zip(record,mutated))
        s=summarize(record); s.update(case=case,arm=arm,input_sha256=pin,log_counts=counts)
        reports.append(s)
        with (output/f'{case}-{arm}.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in record for k in r)));w.writeheader();w.writerows(record)
    (output/'RESULTS.json').write_text(json.dumps(dict(reference_m=ref,results=reports),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    for s in reports:
        print(s['case'],s['arm'],s['matched'],s['hazard_counts']['2'],[(k,v['calls'],v['hazardous_calls']['2']) for k,v in s['rules'].items()])


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('bridge',type=Path);p.add_argument('output',type=Path);p.add_argument('--archived',action='store_true')
    a=p.parse_args();main(a.root,a.bridge,a.output,a.archived)
