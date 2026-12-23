"""Isolated tensor-network competitor using the exact same Pauli MPO."""
from fractions import Fraction as F
from pathlib import Path
from time import perf_counter
import json
import sys
import numpy as np
import quimb
import quimb.operator as qop
import quimb.tensor as qtn


def dense_direct(c):
    n=c['n'];I=np.eye(2);ops=(np.array([[0,1],[1,0]]),np.array([[0,-1j],[1j,0]]),np.diag([1,-1]))
    H=np.zeros((2**n,2**n),dtype=complex)
    for a,b,w in c['H']:
        for P in ops:
            v=np.array([[1.]])
            for i in range(n):v=np.kron(v,P if i in (a,b) else I)
            H+=float(F(w))*v
    return H


def seed(n):
    arrays=[]
    for i in range(n//2):
        A=np.zeros((1,2,2));A[0,0,0]=A[0,1,1]=1
        B=np.zeros((2,1,2));B[0,0,1]=1/np.sqrt(2);B[1,0,0]=-1/np.sqrt(2)
        arrays.extend((A[0] if i==0 else A,B[:,0,:] if i==n//2-1 else B))
    return qtn.MatrixProductState(arrays,shape='lrp')


def run(c):
    start=perf_counter();n=c['n'];builder=qop.SparseOperatorBuilder(hilbert_space=qop.HilbertSpace(sites=range(n)))
    for i,j,w in c['H']:
        for op in ('x','y','z'):builder.add_term(float(F(w)),(op,i),(op,j))
    mpo=builder.build_mpo();p0=seed(n);setup=perf_counter()-start
    err=None
    if n==8:
        err=float(np.max(abs(mpo.to_dense()-dense_direct(c))));assert err<1e-11
    energy0=complex(p0.overlap(mpo.apply(p0)))
    assert abs(energy0+3*c['dimers'])<1e-9
    t=perf_counter();alg=qtn.DMRG2(mpo,bond_dims=[16,32,64,128],cutoffs=1e-12,p0=p0)
    converged=alg.solve(tol=1e-8,max_sweeps=8,verbosity=0)
    energy=complex(alg.energy);assert abs(energy.imag)<1e-8
    return dict(status='ok',seconds=perf_counter()-start,setup_seconds=setup,solve_seconds=perf_counter()-t,
                energy=energy.real,converged=bool(converged),sweeps=len(alg.energies),
                sweep_energies=[complex(e).real for e in alg.energies],mpo_check=err,
                seed_energy=energy0.real,quimb_version=quimb.__version__)


if __name__=='__main__':
    c=json.loads(Path(sys.argv[1]).read_text());r=run(c)
    with Path(sys.argv[2]).open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=1);f.write('\n')
