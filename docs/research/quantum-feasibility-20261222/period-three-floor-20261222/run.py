"""Frozen finite controls and two critical-kernel checks."""
from pathlib import Path
from fractions import Fraction as F
from time import perf_counter
import json
import sympy as sp
from exact import PRIMES,kernel,mg,rows,shifted_action,pencil,basis

HERE=Path(__file__).resolve().parent


def save(name,val):
    with (HERE/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(val,f,indent=1);f.write('\n')


def main():
    assert all(sp.isprime(p) for p in PRIMES)
    ctl=[]
    for n in (6,8):
        for name,x,a,t in (("uniform",[1]*n,[4]*n,F(1)),("alternating",[2,1]*(n//2),[1,2]*(n//2),F(1,3))):
            r=kernel(n,x,a,t);assert r['spins']==[0,n//2] and r['singlets']
            st=basis(n,n//2);v=list(map(F,r['singlets'][0]));above=shifted_action(n,st,v,a,t+F(1,100))
            assert sum(b*z for b,z in zip(v,above))<0
            below=shifted_action(n,st,v,a,t-F(1,100));assert sum(b*z for b,z in zip(v,below))>0
            r.update(name=name,above_energy_numerator=str(sum(b*z for b,z in zip(v,above))),
                     below_energy_numerator=str(sum(b*z for b,z in zip(v,below))))
            ctl.append(r);print(name,n,r['spins'],flush=True)
        d=mg(n);d['name']='MG';ctl.append(d);print('MG',n,d['energy'],flush=True)
    st,R=rows(6,3,[1]*6);assert R[0]
    planted=[0]*len(st);planted[next(iter(R[0]))]=1;assert sum(planted[i]*v for i,v in R[0].items())!=0
    save('controls.json',dict(controls=ctl,planted_violation=True))
    out=[]
    for n in (6,12):
        start=perf_counter();r=kernel(n,[1,2,3]*(n//3),[7,4,3]*(n//3),F(1));r['seconds']=perf_counter()-start
        save(f'period3-n{n}.json',r);out.append(dict(n=n,dimension=r['dimension'],rows=r['rows'],ranks=r['ranks'],spins=r['spins'],seconds=r['seconds']))
        print('period3',n,r['ranks'],r['spins'],flush=True)
    edge=None
    if out[0]['spins']==[3]:
        start=perf_counter();edge=pencil(6,[7,4,3]*2);edge['seconds']=perf_counter()-start
        save('n6-handoff.json',edge);print('n6',edge['first_spin'],edge['first_interval'],flush=True)
    save('results.json',dict(registration='2399da45',controls_pass=True,cases=out,n6_handoff=edge))


if __name__=='__main__':main()
