"""Independent scalar replay of the archived scientific channels, no Rust or SITL required."""
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

from score import Series, CASES, causal_observations, independent_class, independent_w2, score, summarize


def close(a,b):
    if isinstance(a,dict):
        return a.keys()==b.keys() and all(close(a[k],b[k]) for k in a)
    if isinstance(a,(int,float)) and not isinstance(a,bool):
        return isinstance(b,(int,float)) and not isinstance(b,bool) and math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10)
    if isinstance(a,list): return len(a)==len(b) and all(close(x,y) for x,y in zip(a,b))
    return a==b


def scalar_outputs(rows,ref):
    for r in rows:
        a,d,f,window=(r[k] for k in ('age','d','frequency','recent'))
        w2=shift=None
        if d is not None and len(window)>=5 and len(ref)>=5:
            w2=independent_w2(window,ref)
            rms=lambda x:math.sqrt(sum(v*v for v in x)/len(x))
            shift=abs(rms(window)-rms(ref))
        yield dict(aware=independent_class(d,a,f,True),ablated=independent_class(d,a,f,False),limited=f<2,w2=w2,rms_shift=shift)


def check_csv(path,rows):
    with path.open(newline='',encoding='utf-8') as f:
        saved=list(csv.DictReader(f))
    assert len(saved)==len(rows)
    for actual,expected in zip(rows,saved):
        for k,v in actual.items():
            if isinstance(v,float): assert close(v,float(expected[k])), (path.name,k,v,expected[k])
            else: assert ('' if v is None else str(v))==expected[k], (path.name,k,v,expected[k])


def run(root):
    original=json.loads((root/'RESULTS.json').read_text())
    reference=None
    n=0
    for case in CASES:
        path=root/f'{case}-observations.json.gz'
        if not path.exists(): continue
        export=json.loads(gzip.decompress(path.read_bytes()))
        streams={k:Series(v) for k,v in export['channels'].items()}
        obs={k:v for k,v in streams.items() if k!='SIM'}
        for arm in ('native','1hz'):
            rows=causal_observations(obs,export['start_s'],arm)
            if case=='nominal' and arm=='native':
                reference=[r['d'] for r in rows if 2<=r['elapsed']<5 and r['d'] is not None]
                assert close(reference,original['reference_m'])
            assert reference is not None
            expected=next(r for r in original['results'] if (r['case'],r['arm'])==(case,arm))
            pin=''.join(json.dumps(dict(d=r['d'],age=r['age'],frequency=r['frequency'],recent=r['recent'],reference=reference),allow_nan=False)+'\n' for r in rows)
            assert hashlib.sha256(pin.encode()).hexdigest()==expected['input_sha256']
            outputs=list(scalar_outputs(rows,reference))
            decoded=score(rows,outputs,streams['SIM'])
            check_csv(root/f'{case}-{arm}.csv',decoded)
            s=summarize(decoded)
            assert close(s,{k:expected[k] for k in s})
            n+=len(decoded)
            print(f'PASS {case}/{arm}: {len(decoded)} rows, every CSV field and summary count')
    assert n==sum(r['total'] for r in original['results'])
    print(f'PASS independent scalar replay: {n} scored rows')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);a=p.parse_args();run(a.evidence)
