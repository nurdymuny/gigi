"""Ideal LCU qubiterate signal simulation and finite-register QPE on local CUDA."""
from fractions import Fraction as F
from time import perf_counter
import math
import numpy as np
import cupy as cp
from cupyx.scipy.sparse import csr_matrix
from model import SHOTS


def sync():cp.cuda.Stream.null.synchronize()


def distribution(g):
    M=len(g);w=np.empty(M);w[0]=M*g[0];k=np.arange(1,M)
    w[1:]=(M-k)*g[1:]+k*g[:0:-1]
    a=np.fft.fft(w)/M**2
    assert np.max(abs(a.imag))<1e-9
    prob=a.real;minimum=float(prob.min());mass=float(prob.sum());neg=float(-prob[prob<0].sum())
    assert minimum>=-5e-9 and abs(mass-1)<1e-9 and neg<1e-7
    good=np.maximum(prob,0);good/=good.sum()
    return good,dict(raw_min=minimum,raw_mass=mass,removed_negative_mass=neg)


def qpe(H,seed,cert,rng_seed,output,limit=120):
    M=cert['M'];alpha=float(F(cert['alpha']));E0=float(F(cert['E0']));start=perf_counter()
    if M>65536:return dict(status='phase_budget',seconds=perf_counter()-start)
    A=csr_matrix(H);u=cp.asarray(seed,dtype=cp.float64);g=cp.empty(M,dtype=cp.float64);g[0]=cp.dot(u,u)
    def action(v):return (A@v-E0*v)/alpha
    prev=u;cur=action(u);g[1]=cp.dot(u,cur);sync();setup=perf_counter()-start
    for k in range(2,M):
        nex=2*action(cur)-prev;g[k]=cp.dot(u,nex);prev,cur=cur,nex
        if k%256==0:
            sync()
            if perf_counter()-start>limit:
                return dict(status='timeout',seconds=perf_counter()-start,moments_completed=k+1)
    sync();compute=perf_counter()-start-setup;mom=cp.asnumpy(g)
    prob,diag=distribution(mom);energies=E0+alpha*np.cos(np.arange(M)*2*np.pi/M)
    samples=np.random.default_rng(rng_seed).choice(M,size=SHOTS,p=prob);values=energies[samples]
    seconds=perf_counter()-start
    t=perf_counter();np.savez_compressed(output,moments=mom,probability=prob,samples=samples);archive_seconds=perf_counter()-t
    return dict(status='ok',seconds=seconds,setup_seconds=setup,recurrence_seconds=compute,
                readout_seconds=seconds-setup-compute,archive_seconds=archive_seconds,estimate=float(np.median(values)),M=M,
                queries_per_shot=M-1,queries_registered=(M-1)*SHOTS,phase_bits=int(math.log2(M)),
                rng_seed=rng_seed,probability_checks=diag,file=output.name)


def explicit_walk(seed,maps,weights,cert,moments):
    alpha=float(F(cert['alpha']));identity=float(F(cert['identity']));dim=len(seed)
    perms=list(maps);w=list(weights)
    if identity:perms.append(np.arange(dim));w.append(identity)
    assert abs(sum(abs(z) for z in w)-alpha)<1e-12
    P=cp.asarray(np.stack(perms));sign=cp.asarray(np.sign(w))[:,None]
    G=cp.asarray(np.sqrt(np.abs(w)/alpha));init=G[:,None]*cp.asarray(seed)[None,:];v=init.copy()
    actual=[];ids=cp.arange(len(w))[:,None]
    for k in range(16):
        actual.append(float(cp.sum(init*v).get()));a=sign*v[ids,P]
        v=2*G[:,None]*(G@a)[None,:]-a
    error=float(np.max(abs(np.asarray(actual)-moments[:16])))
    assert error<1e-10
    return dict(moments=actual,maximum_error=error,terms=len(w))
