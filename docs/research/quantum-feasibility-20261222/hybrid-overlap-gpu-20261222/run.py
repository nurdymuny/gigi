"""Registered six-case local hybrid experiment, no outcome feedback."""
from pathlib import Path
from time import perf_counter
from fractions import Fraction as F
import json
import math
import os
import subprocess
import sys
import numpy as np
from scipy.sparse.linalg import eigsh
import cupy as cp
from cupyx.scipy.sparse import csr_matrix
from cupyx.scipy.sparse.linalg import eigsh as gpu_eigsh
from model import panel,certify,control,sparse_case,DELTA,SHOTS
from quantum_gpu import qpe,explicit_walk,sync

HERE=Path(__file__).resolve().parent


def save(name,r):
    with (HERE/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=1,allow_nan=False);f.write('\n')


def phase_proof(cases):
    bounds=[];checks=[]
    for c in cases:
        t=perf_counter();cert=certify(c);check=control(c,cert);cert['analytic_seconds']=perf_counter()-t
        if c['id'].endswith('weak'):
            assert cert['global_ok'] and F(cert['overlap_lower'])>=F(9,10) and cert['median_failure']<=.01
        else:assert not cert['global_ok']
        bounds.append(cert);checks.append(dict(id=c['id'],**check))
    # A state with zero overlap has no spectral signal from a lower eigenstate.
    H=np.diag([-1.,1.]);v=np.array([0.,1.]);assert v@H@v==1 and v[0]==0
    save('certificates.json',bounds);save('controls.json',dict(passed=True,checks=checks,unseen_lower_state=True))
    print('Exact preparation gates passed before simulations.',[(c['id'],c['overlap_lower'],c['global_ok'],c['M']) for c in bounds],flush=True)
    return bounds


def classical_cpu(H,initial):
    start=perf_counter();w,v=eigsh(H,k=1,which='SA',v0=initial,tol=1e-10,maxiter=2000)
    sec=perf_counter()-start;res=np.linalg.norm(H@v[:,0]-w[0]*v[:,0]);assert res<1e-6
    return dict(status='ok',energy=float(w[0]),seconds=sec,residual=float(res))


def classical_gpu(H,initial):
    start=perf_counter()
    try:
        A=csr_matrix(H);u=cp.asarray(initial);w,v=gpu_eigsh(A,k=1,which='SA',v0=u,tol=1e-10,maxiter=2000)
        sync();sec=perf_counter()-start;res=float(cp.linalg.norm(A@v[:,0]-w[0]*v[:,0]).get());energy=float(w[0].get())
        assert res<1e-6
        return dict(status='ok',energy=energy,seconds=sec,residual=res)
    except Exception as e:
        return dict(status='refused',seconds=perf_counter()-start,error=type(e).__name__,message=str(e)[:500])


def clean(s):
    if isinstance(s,bytes):s=s.decode('utf-8',errors='replace')
    for p in (str(HERE),os.environ.get('QUIMB_TARGET',''),str(Path.home())):
        if p:s=(s or '').replace(p,'<local-study>').replace(p.replace('\\','/'),'<local-study>')
    return s or ''


def dmrg(c):
    name=c['id'];env=os.environ.copy();target=env.get('QUIMB_TARGET')
    if target:env['PYTHONPATH']=target
    out=HERE/(name+'-dmrg.json');t=perf_counter()
    try:
        pr=subprocess.run([sys.executable,str(HERE/'dmrg_worker.py'),str(HERE/(name+'-input.json')),str(out)],
                          cwd=HERE,env=env,capture_output=True,timeout=60)
        wall=perf_counter()-t
        if pr.returncode or not out.exists():return dict(status='refused',seconds=wall,code=pr.returncode,stderr=clean(pr.stderr)[-2000:])
        r=json.loads(out.read_text());r['internal_seconds']=r['seconds'];r['seconds']=wall
        return r
    except subprocess.TimeoutExpired as e:return dict(status='timeout',seconds=perf_counter()-t,stderr=clean(e.stderr)[-2000:])


def spin_readout(st,n,psi):
    lo=[b for b in range(1<<n) if b.bit_count()==n//2-1];idx=np.full(1<<n,-1,dtype=np.int64);idx[lo]=np.arange(len(lo));v=np.zeros(len(lo))
    for i in range(n):
        mask=((st>>i)&1).astype(bool);np.add.at(v,idx[st[mask]^(1<<i)],psi[mask])
    C=float(v@v);s=min(range(n//2+1),key=lambda s:abs(s*(s+1)-C))
    return dict(casimir=C,spin=s if abs(C-s*(s+1))<1e-6 else None)


def reference(H,st,c,seed,neel,random_vector):
    w,v=eigsh(H,k=2,which='SA',v0=random_vector,tol=1e-12,maxiter=4000);ix=np.argsort(w);w=w[ix];v=v[:,ix];psi=v[:,0]
    res=float(np.linalg.norm(H@psi-w[0]*psi));assert res<1e-7
    if c['n']==8:assert abs(np.linalg.eigvalsh(H.toarray())[0]-w[0])<1e-9
    r=spin_readout(st,c['n'],psi);gap=float(w[1]-w[0]);r.update(energy=float(w[0]),gap=gap,residual=res,
        overlap=dict(dimer=float(abs(seed@psi)**2),neel=float(abs(neel@psi)**2)),unique_numerical=gap>1e-8)
    return r


def scores(q,cert,truth):
    if q['status']!='ok':return q
    p=np.load(HERE/q['file'])['probability'];M=len(p);E=float(F(cert['E0']))+float(F(cert['alpha']))*np.cos(np.arange(M)*2*np.pi/M)
    good=float(p[abs(E-truth)<=float(DELTA)].sum());q['in_tolerance_probability']=good;q['error']=abs(q['estimate']-truth);q['accurate']=q['error']<=float(DELTA)
    q['shots_for_one_99pct']=1 if good>=.99 else int(math.ceil(math.log(.01)/math.log1p(-good))) if good>0 else None
    return q


def analyze(c,cert,i):
    name=c['id'];save(name+'-input.json',c);t=perf_counter();H,st,index,seed,neel,maps,weights=sparse_case(c);assembly=perf_counter()-t
    q={}
    for arm,v in (('dimer',seed),('neel',neel)):
        output=HERE/(name+'-'+arm+'.npz');q[arm]=qpe(H,v,cert,2026122220+i,output)
    walk=None
    if i==0:
        assert q['dimer']['status']=='ok';walk=explicit_walk(seed,maps,weights,cert,np.load(HERE/q['dimer']['file'])['moments'])
    save(name+'-pretruth.json',dict(quantum=q,walk=walk))

    random_vector=np.random.default_rng(2026122219+i).normal(size=len(st))
    classics={}
    for arm,v in (('random',random_vector),('dimer',seed),('neel',neel)):
        classics['cpu-'+arm]=classical_cpu(H,v)
    for arm,v in (('dimer',seed),('neel',neel)):
        classics['gpu-'+arm]=classical_gpu(H,v)
    classics['dmrg']=dmrg(c)
    ref=reference(H,st,c,seed,neel,random_vector)
    truth=ref['energy']
    assert abs(classics['cpu-random']['energy']-truth)<1e-7
    cert_tol=False
    if cert['global_ok']:
        p=F(cert['overlap_lower']);lo=F(cert['energy_lower']);E0=F(cert['E0']);assert ref['spin']==0 and ref['unique_numerical']
        assert ref['overlap']['dimer']+1e-8>=float(p) and float(lo)-1e-8<=truth<=float(E0)+1e-8
        cert_tol=(E0-lo)/2<=DELTA
        classics['temple-midpoint']=dict(status='ok' if cert_tol else 'wide',seconds=cert['analytic_seconds'],energy=float((lo+E0)/2),certified_accuracy=cert_tol)
    classics['seed']=dict(status='diagnostic',seconds=cert['analytic_seconds'],energy=float(F(cert['E0'])))
    for arm,r in classics.items():
        if 'energy' in r:
            r['error']=abs(r['energy']-truth);r['accurate']=r['error']<=float(DELTA)
            # charge common matrix assembly for sparse methods, not to a
            # tensor network or analytic-only energy bound.
            r['total_seconds']=r['seconds']+(assembly if arm.startswith(('cpu-','gpu-')) else 0)
    best=min(((k,v['total_seconds']) for k,v in classics.items() if v['status']=='ok' and v.get('accurate')),key=lambda p:p[1])
    for v in q.values():scores(v,cert,truth)
    hybrid_seconds=q['dimer']['seconds']+assembly+cert['analytic_seconds']
    return dict(id=name,dimension=len(st),nnz=H.nnz,assembly_seconds=assembly,certificate=cert,quantum=q,walk=walk,
                classical=classics,reference=ref,fastest_classical=best,hybrid_seconds=hybrid_seconds,
                runtime_win=q['dimer']['status']=='ok' and q['dimer']['accurate'] and hybrid_seconds<best[1])


def main():
    cases=panel();save('panel.json',cases);certs=phase_proof(cases)
    start=perf_counter();rows=[]
    for i,(c,cert) in enumerate(zip(cases,certs)):
        if perf_counter()-start>1200:break
        r=analyze(c,cert,i);save(c['id']+'-result.json',r);rows.append(r)
        print(c['id'],'p',round(r['reference']['overlap']['dimer'],6),'QPE',r['quantum']['dimer'].get('error'),
              'hybrid seconds',round(r['hybrid_seconds'],3),'best LC',r['fastest_classical'],flush=True)
    weak=[r for r in rows if r['id'].endswith('weak')]
    complete=len(rows)==6;gates=dict(mathematical=complete and len(weak)==3 and all(r['certificate']['global_ok'] for r in weak),
                gpu=complete and all(r['quantum']['dimer'].get('accurate',False) for r in weak) and rows[0]['walk'] is not None
                    and all(any(x['status']=='ok' and x.get('accurate') for x in r['classical'].values()) for r in weak),
                runtime=sum(r['runtime_win'] for r in weak)>=2,competition=False)
    out=dict(registration='41152df9',cases=len(rows),complete=complete,delta=str(DELTA),shots=SHOTS,
             weak_results=[r['id'] for r in weak],gates=gates,results=[r['id'] for r in rows],elapsed_seconds=perf_counter()-start)
    save('results.json',out);print(out,flush=True)


if __name__=='__main__':main()
