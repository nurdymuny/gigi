"""Exact GIGI signed-lift adapter and independent rational screening."""
from fractions import Fraction as F
import hashlib
from pathlib import Path
import subprocess
from time import perf_counter

import numpy as np
import sympy as sp

from common import HERE

PIN="fb347d0c511e34193e2d5328ffa3c75b33df8798"
SOURCE="research/arithmetic-spectrum-20261219/lps-sequential-certification-20261219/engine/src/walks_original.rs"
ENGINE=HERE/"engine"
EXE=ENGINE/"target"/"release"/"quantum-walk-replay.exe"
LADDER=(2,4,6,8,10,12)


def prepare():
    source=subprocess.check_output(["git","show",f"{PIN}:{SOURCE}"],cwd=HERE)
    path=ENGINE/"src"/"walks_original.rs"
    if path.exists(): assert path.read_bytes()==source
    else: path.write_bytes(source)
    return hashlib.sha256(source).hexdigest()


def native_moments(a,k):
    n=len(a)
    request=f"{n} {k}\n"+" ".join(str(int(v)) for v in a.flat)+"\n"
    start=perf_counter()
    run=subprocess.run([str(EXE)],input=request,text=True,capture_output=True,check=True,timeout=60)
    elapsed=perf_counter()-start
    m=list(map(int,run.stdout.split()))
    assert len(m)==k+1 and m[0]==n
    return m,elapsed


def direct_moments(a,k):
    a=np.asarray(a,dtype=object)
    p=np.eye(len(a),dtype=object)
    out=[]
    for j in range(k+1):
        out.append(int(np.trace(p)))
        if j<k: p=p@a
    return out


def exact_pd(a):
    """Independent exact symmetric Gaussian elimination (positive pivots)."""
    b=[[F(x) for x in row] for row in a]
    for i in range(len(b)):
        if b[i][i]<=0: return False
        for j in range(i+1,len(b)):
            t=b[j][i]/b[i][i]
            for k in range(j,len(b)):
                b[j][k]-=t*b[i][k]
                if j!=k: b[k][j]=b[j][k]
    return True


def power(m,k,t): return t>0 and m[k]<t**k


def christoffel(m,k,t):
    if t<=0: return dict(excluded=False,status="nonpositive_threshold")
    s=k//2
    q=[[m[i+j] for j in range(s+1)] for i in range(s+1)]
    if not exact_pd(q): return dict(excluded=False,status="singular_hankel")
    inv=sp.Matrix(q).inv()
    coefficients=[sp.Rational(0) for _ in range(2*s+1)]
    coefficients[0]=-1
    for i in range(s+1):
        for j in range(s+1): coefficients[i+j]+=inv[i,j]
    t=sp.Rational(t.numerator,t.denominator)
    x=sp.Symbol("y")
    poly=sp.Poly.from_list(coefficients[::-1],gens=x,domain=sp.QQ)
    at_t=poly.eval(t)
    roots=None if at_t<=0 else int(poly.count_roots(t,sp.oo))
    return dict(excluded=bool(at_t>0 and roots==0),status="checked",at_threshold=str(at_t),
                real_roots_at_or_above=roots,coefficients=[str(c) for c in coefficients])


def screen(h,m_upper,u):
    a=m_upper*np.eye(len(h),dtype=np.int64)-h
    threshold=F(m_upper)-u
    start=perf_counter()
    gersh=min(int(h[i,i])-sum(abs(int(h[i,j])) for j in range(len(h)) if i!=j)
              for i in range(len(h)))
    native,ntime=native_moments(a,LADDER[-1])
    t0=perf_counter(); direct=direct_moments(a,LADDER[-1]); dtime=perf_counter()-t0
    assert native==direct
    p={k:power(native,k,threshold) for k in LADDER}
    c={k:christoffel(native,k,threshold) for k in LADDER}
    match_g=gersh>u
    # A positive-definite H-U I independently certifies strict exclusion.
    t0=perf_counter()
    shifted=[[F(int(h[i,j]))-(u if i==j else 0) for j in range(len(h))] for i in range(len(h))]
    pd=exact_pd(shifted)
    pdtime=perf_counter()-t0
    any_exclusion=match_g or any(p.values()) or any(x["excluded"] for x in c.values())
    assert not any_exclusion or pd
    return dict(shift=m_upper,threshold=str(threshold),m=[str(v) for v in native],
                moments_exact_match=True,native_calls=2*len(h),native_seconds=ntime,
                python_moment_seconds=dtime,gershgorin=gersh,gershgorin_excluded=match_g,
                power=p,christoffel=c,power_first=next((k for k in LADDER if p[k]),None),
                christoffel_first=next((k for k in LADDER if c[k]["excluded"]),None),
                pd_independent=pd,pd_seconds=pdtime,all_screen_seconds=perf_counter()-start)


def controls():
    a=np.array([[2,-1],[-1,2]],dtype=np.int64)
    m,_=native_moments(a,12)
    assert m==[1+3**k for k in range(13)]
    # A frustrated sign cycle detects a lost sign, unlike a single negative edge.
    b=np.array([[3,-1,1],[-1,3,1],[1,1,3]],dtype=np.int64)
    bm,_=native_moments(b,12)
    assert bm==direct_moments(b,12)
    assert bm[3]!=direct_moments(abs(b),12)[3]
    # The missed ground state in the negative-control probe must remain unresolved.
    z=np.diag([4,1]); zm,_=native_moments(z,12)
    assert not any(power(zm,k,F(2)) or christoffel(zm,k,F(2))["excluded"] for k in LADDER)
    # Singular moment matrix and exact threshold equality refuse strict exclusion.
    q=[2]*13
    assert not power(q,2,F(1)) and not christoffel(q,2,F(1))["excluded"]
    assert christoffel(q,2,F(1))["status"]=="singular_hankel"
    assert power(q,2,F(2))
    # Positive and negative fixtures for the exact atom removal test itself.
    assert christoffel(m,2,F(4))["excluded"]
    assert not christoffel(m,2,F(3))["excluded"]
    assert not exact_pd([[1,2],[2,1]]) and exact_pd([[2,-1],[-1,2]])
    return dict(signed_lift=m==[1+3**k for k in range(13)],
                triangle_mutant_fails=True,triangle_m3=bm[3],unsigned_m3=direct_moments(abs(b),3)[3],
                missed_mode_refused=True,singular_equality_refused=True,
                atom_removal_positive_negative=True,strict_pd_control=True)
