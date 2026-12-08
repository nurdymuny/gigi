"""Numerical and mechanism controls, separate from scored cohorts."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
import json
from pathlib import Path
import numpy as np
from algorithm import Problem,Solver,solve,discover
from rc import compose
from benchmark import oracle,score,dispatch,digest,SOURCE_HASH
from fixtures import two_case,cohort,new_cases

def check():
    assert digest(Path(__file__).with_name('algorithm.py'))==SOURCE_HASH
    rng=np.random.default_rng(63202);errors=[]
    for _ in range(100):
        d=rng.normal(size=(16,6));d/=np.linalg.norm(d,axis=0);y=rng.normal(size=16)
        s=Solver(Problem(d,y,4)); S=(0,1);G=(1,2,3);T=(2,3)
        q=np.linalg.qr(d[:,S])[0];w=d[:,T]-q@(q.T@d[:,T]);u=np.linalg.svd(w,full_matrices=False)[0];r=s.fit(S).residual
        delta=float(np.sum((u.T@r)**2));actual=s.fit(S).loss-s.fit((0,1,2,3)).loss
        np.testing.assert_allclose(delta,actual,atol=1e-11,rtol=1e-11);errors.append(abs(delta-actual))
    # Overlap and exact aliases: no additional gain for an already represented direction.
    e=np.eye(4);d=np.column_stack([e[0],e[0],e[1],e[2]]);s=Solver(Problem(d,e[0]+e[1],3));np.testing.assert_allclose(s.fit((0,)).loss,s.fit((0,1)).loss,atol=1e-12)
    alias=compose(s.p);assert alias.fit.loss<1e-20 and len(alias.ambiguity)>0
    zero=compose(Problem(d,np.zeros(4),3));assert zero.fit.support==() and zero.fit.loss==0
    # Exact six-dimensional diagnostic and actual mechanism toggle.
    case=two_case();p=Problem(case.problem.dictionary,np.eye(6)[1]+np.eye(6)[4],4)
    assert compose(p).fit.loss<1e-20 and compose(p,compose_groups=False).fit.loss>.35
    # Invariance of objective (not tie-specific indices) under orthogonal/sign change.
    q=np.linalg.qr(rng.normal(size=(6,6)))[0];sign=np.array([1,-1,1,-1,1,-1]);changed=Problem(q@p.dictionary*sign,q@p.observation,4)
    assert compose(changed).fit.loss<1e-20
    # Fixed-support sensitivity for a perturbation aligned with smallest singular vector.
    sweep=[]
    for eps in [.12,1e-3,1e-6,1e-10,1e-12,1e-13]:
        d=two_case(eps=eps).problem.dictionary;y=np.eye(6)[1]+np.eye(6)[4];S=(0,1,3,4);a=d[:,S];u,sv,v=np.linalg.svd(a,full_matrices=False)
        f=np.linalg.lstsq(a,y,rcond=1e-12)[0];pert=1e-6*u[:,-1];g=np.linalg.lstsq(a,y+pert,rcond=1e-12)[0]
        rc=compose(Problem(d,y,4));sweep.append(dict(epsilon=eps,condition=float(sv[0]/sv[-1]),retained_rank=int(sum(sv>sv[0]*1e-12)),fixed_support_loss=float(np.linalg.norm(y-a@f)**2),perturbation_norm=float(np.linalg.norm(pert)),coefficient_change=float(np.linalg.norm(g-f)),theoretical_full_rank_change=float(1e-6/sv[-1]),rc_loss=rc.fit.loss,rc_support=rc.fit.support))
    # Adversarial decoys with high coverage of both contrasts: graph contains both true pairs.
    d=np.zeros((10,10));d[:6,:6]=p.dictionary;y=np.zeros(10);y[:6]=p.observation
    for j in range(6,10):d[:,j]=.9*y/np.linalg.norm(y)+np.sqrt(1-.9**2)*np.eye(10)[j]
    hard=Problem(d,y,4);wide=[]
    for width in [1,2,4,8,16,32]:
        r=compose(hard,width=width);wide.append(dict(width=width,loss=r.fit.loss,support=r.fit.support,fits=r.work['least_squares']))
    exact=oracle(hard);assert exact.fit.loss<1e-20 and wide[1]['loss']>1e-5 and (0,1) in discover(d)[0] and (3,4) in discover(d)[0]
    result=dict(source_hash=SOURCE_HASH,projection_identity_cases=100,projection_max_abs_error=max(errors),alias_control=True,zero_control=True,rotation_sign_objective_control=True,composition_removal_control=True,conditioning_sweep=sweep,beam_failure=dict(dictionary=d.tolist(),observation=y.tolist(),edges=discover(d)[0],oracle_loss=exact.fit.loss,oracle_support=exact.fit.support,width_sweep=wide))
    Path('results/checks.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':check()
