"""Rebuild the observation ledgers and independently replay the archive."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

from generate import run as regenerate, load, CASES, ARMS
from evaluate import run as evaluate


def equivalent(a,b):
    if isinstance(a,dict): return a.keys()==b.keys() and all(equivalent(a[k],b[k]) for k in a)
    if isinstance(a,list): return len(a)==len(b) and all(equivalent(x,y) for x,y in zip(a,b))
    if isinstance(a,(int,float)) and not isinstance(a,bool):
        return isinstance(b,(int,float)) and not isinstance(b,bool) and math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10)
    return a==b


def compare_csv(path_a,path_b):
    with path_a.open(newline='',encoding='utf-8') as a,path_b.open(newline='',encoding='utf-8') as b:
        x,y=list(csv.DictReader(a)),list(csv.DictReader(b))
    assert len(x)==len(y)
    for p,q in zip(x,y):
        assert p.keys()==q.keys()
        for k in p:
            if p[k]==q[k]: continue
            try: assert math.isclose(float(p[k]),float(q[k]),rel_tol=1e-10,abs_tol=1e-10)
            except (ValueError,AssertionError): raise AssertionError((path_a.name,k,p[k],q[k])) from None
    return len(x)


def main(evidence,scratch):
    manifest=evidence/'SHA256SUMS'
    if manifest.is_file():
        for line in manifest.read_text().splitlines():
            digest,name=line.split('  ',1)
            assert hashlib.sha256((evidence/name).read_bytes()).hexdigest()==digest,name
        print('PASS archive SHA256 manifest')
    generation=scratch/'generation';scores=scratch/'scalar'
    regenerate(evidence,generation,archived=True)
    regenerated=list(generation.glob('*.json.gz'))
    assert len(regenerated)==len(list(evidence.glob('*.json.gz')))
    for path in regenerated:
        assert path.read_bytes()==(evidence/path.name).read_bytes(),path.name
    print(f'PASS {len(regenerated)} compressed channel/observation/truth ledgers byte identical')
    declared=load(generation/'gps_bias-declared_shared-observations.json.gz')
    hidden=load(generation/'gps_bias-hidden_shared-observations.json.gz')
    for a,b in zip(declared,hidden):
        x,y=dict(a['request']),dict(b['request'])
        assert y.pop('independent') is True and x.pop('independent')==(a['elapsed']<5)
        assert x==y
    print('PASS declared versus hidden shared reference requests differ only in the independence flag after fault')
    evaluate(evidence,scores)
    actual=json.loads((scores/'RESULTS.json').read_text());expected=json.loads((evidence/'RESULTS.json').read_text())
    assert equivalent(actual,expected)
    count=0
    for case in CASES:
        for arm in ARMS if case=='gps_bias' else ('honest',):
            name=f'{case}-{arm}.csv'
            if not (evidence/name).is_file(): continue
            count+=compare_csv(evidence/name,scores/name)
    assert count==sum(r['total'] for r in expected['results'])
    print(f'PASS independent scalar replay, {count} scored rows and every summary field')
    # Registration-specific controls checked without relying on headline sums.
    for r in expected['results']:
        if r['arm']=='honest':
            assert r['true_in_annuli']==r['matched'] and r['true_outside_annuli']==0
            assert r['rules']['certificate']['incorrect']==0
    print('PASS every honest scored truth in the declared range envelopes; no hazardous certified-within call')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('evidence',type=Path);p.add_argument('scratch',type=Path);a=p.parse_args();main(a.evidence,a.scratch)
