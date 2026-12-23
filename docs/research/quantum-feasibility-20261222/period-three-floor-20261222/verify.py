"""Independent exact kernel/rank and finite pencil replay."""
from itertools import combinations,product
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import sympy as sp

HERE=Path(__file__).resolve().parent
PRIMES=(1000003,1000033)


def read(name):return json.loads((HERE/name).read_text())


def bitstates(n,k):return [b for b in range(1<<n) if b.bit_count()==k]


def reconstruct(n,k,x):
    st=bitstates(n,k);ix={b:i for i,b in enumerate(st)};out=[]
    for a in range(n):
        pos=(a,(a+1)%n,(a+2)%n);mask=sum(1<<i for i in pos)
        # Pick the row once, using the first site's unique occupation.
        for b in st:
            code=b&mask
            if code not in (1<<a,mask^(1<<a)):continue
            v=b^code;up=code==1<<a
            b1=v|(1<<pos[1] if up else mask^(1<<pos[1]));b2=v|(1<<pos[2] if up else mask^(1<<pos[2]))
            out.append({ix[b]:x[(a+1)%n],ix[b1]:-x[a]-x[(a+1)%n],ix[b2]:x[a]})
    return st,out


def reverse_rank(rows,p):
    piv={}
    for src in reversed(rows):
        d={i:v%p for i,v in src.items()}
        while d:
            col=max(d);a=d[col]
            if not a:del d[col];continue
            if col not in piv:
                inv=pow(a,p-2,p);piv[col]={j:v*inv%p for j,v in d.items() if v};break
            for j,z in piv[col].items():
                w=(d.get(j,0)-a*z)%p
                if w:d[j]=w
                else:d.pop(j,None)
    return len(piv)


def act(n,k,v,a,t):
    st=bitstates(n,k);index={q:i for i,q in enumerate(st)};out=[F(0)]*len(st)
    # Scatter the (I-swap) action on each configuration independently.
    for j,b in enumerate(st):
        for offset,weights in ((1,a),(2,[-t]*n)):
            for i,w in enumerate(weights):
                m=(i+offset)%n
                if (b>>i&1)==(b>>m&1):continue
                target=index[b^((1<<i)|(1<<m))];out[j]+=2*w*v[j];out[target]-=2*w*v[j]
    return out


def raise_vec(n,k,v):
    st=bitstates(n,k);lo=bitstates(n,k-1);ix={b:i for i,b in enumerate(lo)};r=[F(0)]*len(lo)
    for b,z in zip(st,v):
        for j in range(n):
            if b>>j&1:r[ix[b^(1<<j)]]+=z
    return r


def verify_kernel(r):
    n=r['n'];k=n//2;x=r['x'];a=r['a'];t=F(r['t']);st,R=reconstruct(n,k,x);d=len(st)
    assert len(R)==r['rows'] and d==r['dimension']
    ranks=[reverse_rank(R,p) for p in PRIMES];assert ranks==r['ranks']
    vectors=[list(map(F,z)) for z in r['null_basis']];W=sp.Matrix(vectors)
    assert W.rank()==len(vectors)==d-max(ranks)
    for v in vectors:
        assert all(sum(v[i]*c for i,c in eq.items())==0 for eq in R) and not any(act(n,k,v,a,t))
    raised=[raise_vec(n,k,v) for v in vectors]
    G=sp.Matrix([[sum(a*b for a,b in zip(v,w)) for w in vectors] for v in vectors])
    K=sp.Matrix([[sum(a*b for a,b in zip(v,w)) for w in raised] for v in raised]);C=G.inv()*K
    spins=[]
    for e,m in C.eigenvals().items():spins.extend([next(s for s in range(k+1) if s*(s+1)==e)]*m)
    assert sorted(spins)==r['spins'] and len(r['singlets'])==spins.count(0)
    for v in r['singlets']:
        v=list(map(F,v));assert any(v) and not any(raise_vec(n,k,v)) and not any(act(n,k,v,a,t))
    return spins


def links(n,p):
    st=bitstates(n,p);ix={b:i for i,b in enumerate(st)};vs=[]
    for right in combinations(range(n),p):
        stack=[];pairs=[]
        for j in range(n):
            if j not in right:stack.append(j)
            elif stack:pairs.append((stack.pop(),j))
            else:break
        else:
            v=[0]*len(st)
            for z in product((0,1),repeat=p):v[ix[sum(1<<pair[b] for pair,b in zip(pairs,z))]]=(-1)**sum(z)
            assert not any(raise_vec(n,p,v));vs.append(v)
    return sp.Matrix(vs).T


def verify_pencil(data):
    t=sp.Symbol('t');n=data['n'];a=[7,4,3]*(n//3);intervals=[]
    for row in data['sectors']:
        s=row['spin'];p=n//2-s;B=links(n,p);assert B.cols==B.rank()==row['dimension']
        # Derive the polynomial by exact interpolation of determinants in
        # an independent noncrossing link basis and scatter action.
        points=[]
        for k in range(B.cols+1):
            W=sp.Matrix.hstack(*(sp.Matrix(act(n,p,list(v),a,F(k))) for v in (B[:,j] for j in range(B.cols))))
            points.append((k,(B.T*W).det()))
        q=sp.Poly(sp.interpolate(points,t),t);r=sp.Poly.from_list([sp.Rational(c) for c in row['coefficients']],gens=t)
        assert q.monic()==r.monic()
        roots=[]
        for (l,h),mul in row['intervals']:
            l,h=sp.Rational(l),sp.Rational(h)
            assert l>0
            if l==h:assert r.eval(l)==0
            else:assert r.count_roots(l,h)==1 and r.eval(l)*r.eval(h)!=0
            roots.append((F(l),F(h)))
        assert len(roots)==len(r.sqf_part().intervals())
        intervals.append((s,*roots[0]))
    first=min(intervals,key=lambda x:x[1]);assert data['first_interval']==[str(first[1]),str(first[2])]
    contenders=[s for s,l,h in intervals if l<=first[2]];assert data['contenders']==contenders
    assert data['first_spin']==(contenders[0] if len(contenders)==1 else None)
    return len(intervals)


def main():
    info=read('results.json');ctl=read('controls.json');assert ctl['planted_violation'];count=0
    for r in ctl['controls']:
        n=r['n']
        if r['name']=='MG':
            assert sp.Matrix(r['witnesses']).rank()==2
            for v in r['witnesses']:
                assert not any(raise_vec(n,n//2,v)) and act(n,n//2,v,[-1]*n,F(1,2))==[-3*n*z for z in v]
        else:
            assert sorted(verify_kernel(r))==[0,n//2]
            v=list(map(F,r['singlets'][0]));t=F(r['t'])
            for delta,key in ((F(1,100),'above_energy_numerator'),(F(-1,100),'below_energy_numerator')):
                val=sum(a*b for a,b in zip(v,act(n,n//2,v,r['a'],t+delta)));assert val==F(r[key]) and val*delta<0
        count+=1
    for case in info['cases']:
        r=read(f"period3-n{case['n']}.json");verify_kernel(r)
        assert all(r[k]==v for k,v in case.items())
    sectors=verify_pencil(info['n6_handoff']) if info['n6_handoff'] else 0
    receipt=dict(passed=True,known_controls=count,new_cases=len(info['cases']),pencil_sectors=sectors,
                 results_sha256=hashlib.sha256((HERE/'results.json').read_bytes()).hexdigest())
    with (HERE/'verification.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(receipt,f,indent=1);f.write('\n')
    print(receipt,flush=True)


if __name__=='__main__':main()
