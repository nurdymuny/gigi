import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[key]='1'
import argparse,csv,hashlib,json,platform,time
from pathlib import Path
from itertools import combinations
import numpy as np, scipy
from scipy.linalg import lstsq
from algorithm import Problem,Solver,solve,discover
from fixtures import Case,cohort,two_case,new_cases
from rc import compose
SOURCE_HASH='d503f71b9fd03570bbbb5eac13cbff94922c24f245eb9a7acb463c95105610d7'
ARCHIVE_HASH='5ac82e59cb9f6a37616bb230c429a2f16136e18fffa5aafa925166eb74a7ec9f'
METHODS=('greedy','omp','block_pursuit','voracity','rc','rc_no_composition','pair_seeded','subspace_pursuit','oracle')
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def oracle(p):
    s=Solver(p);best=();loss=float(p.observation@p.observation);calls=0;tol=1e-12*max(1.,loss)
    for k in range(1,p.budget+1):
        for S in combinations(range(p.dictionary.shape[1]),k):
            a=p.dictionary[:,S];coef=lstsq(a,p.observation,cond=1e-12,lapack_driver='gelsy')[0];r=p.observation-a@coef;val=float(r@r);calls+=1
            if val<loss-tol:best,loss=S,val
    from algorithm import Fit
    a=p.dictionary[:,best];coef=lstsq(a,p.observation,cond=1e-12,lapack_driver='gelsy')[0] if best else np.empty(0);pred=a@coef;r=p.observation-pred
    s.work['least_squares']=calls+bool(best);return s.result(Fit(best,coef,pred,r,float(r@r)))
def subspace_pursuit(p):
    s=Solver(p);k=p.budget
    def top(values,k):return np.argsort(-np.abs(values),kind='stable')[:k]
    if not k:return s.result(s.fit(()))
    cur=s.fit(tuple(top(p.dictionary.T@p.observation,k)))
    for _ in range(20):
        merged=tuple(sorted(set(cur.support)|set(top(p.dictionary.T@cur.residual,k))));f=s.fit(merged);trial=s.fit(tuple(merged[i] for i in top(f.coefficients,k)))
        if trial.loss>=cur.loss-1e-12*max(1.,float(p.observation@p.observation)):break
        cur=trial
    return s.result(cur)
def dispatch(p,m):
    if m=='rc':return compose(p)
    if m=='rc_no_composition':return compose(p,compose_groups=False)
    if m=='oracle':return oracle(p)
    if m=='subspace_pursuit':return subspace_pursuit(p)
    return solve(p,m)
def load_archive(path):
    assert digest(path)==ARCHIVE_HASH,'archive hash mismatch'
    with np.load(path,allow_pickle=False) as a:
        return [Case(str(name),str(a['families'][i]),int(a['seeds'][i]),Problem(a['dictionary'][i],a['observation'][i],int(a['budgets'][i]),float(a['noise_bounds'][i])),a['clean'][i],tuple(np.flatnonzero(a['coefficients'][i])),a['coefficients'][i]) for i,name in enumerate(a['names'])]
def score(case,result):
    f=result.fit;S=f.support;d=case.problem.dictionary[:,S];true=set(case.truth);chosen=set(S);sv=np.linalg.svd(d,compute_uv=False);rank=int(np.sum(sv>sv[0]*1e-12)) if len(sv) else 0
    cond=float(sv[0]/sv[-1]) if len(sv) and rank==len(S) else None;inv=float(1/sv[-1]) if len(sv) and rank==len(S) else None
    full=np.zeros(len(case.coefficients));full[list(S)]=f.coefficients
    return dict(support=list(map(int,S)),loss=f.loss,clean_error=float(np.sum((f.prediction-case.clean)**2)/(case.clean@case.clean)),recall=len(true&chosen)/len(true),precision=len(true&chosen)/max(1,len(chosen)),exact=chosen==true,condition=cond,inverse_sigma_min=inv,rank=rank,coefficient_norm=float(np.linalg.norm(f.coefficients)),coefficient_error=float(np.linalg.norm(full-case.coefficients)/np.linalg.norm(case.coefficients)),route=result.route,**result.work)
def run(cases,label,reps):
    rng=np.random.default_rng(71003);rows=[]
    for case in cases:
        results={m:dispatch(case.problem,m) for m in METHODS};timings={m:[] for m in METHODS}
        for _ in range(reps):
            for m in rng.permutation(METHODS):
                start=time.perf_counter_ns();dispatch(case.problem,m);timings[m].append((time.perf_counter_ns()-start)/1e6)
        for m,r in results.items():rows.append(dict(cohort=label,case=case.name,family=case.family,seed=case.seed,method=m,**score(case,r),median_ms=float(np.median(timings[m]))))
        assert results['rc'].fit.loss<=results['voracity'].fit.loss+1e-12
    return rows
def summary(rows):
    out=[]
    for label in sorted(set(r['cohort'] for r in rows)):
        pool=[r for r in rows if r['cohort']==label]
        for family in ['ALL',*sorted(set(r['family'] for r in pool))]:
            for m in METHODS:
                rr=[r for r in pool if r['method']==m and (family=='ALL' or r['family']==family)]
                med=lambda f:float(np.median([r[f] for r in rr if r[f] is not None])) if any(r[f] is not None for r in rr) else None
                mean=lambda f:float(np.mean([r[f] for r in rr]))
                out.append(dict(cohort=label,family=family,method=m,n=len(rr),mean_loss=mean('loss'),mean_clean_error=mean('clean_error'),mean_recall=mean('recall'),mean_precision=mean('precision'),exact=sum(r['exact'] for r in rr),median_condition=med('condition'),max_condition=max((r['condition'] for r in rr if r['condition'] is not None),default=None),rank_deficient=sum(r['rank']<len(r['support']) for r in rr),median_inverse_sigma_min=med('inverse_sigma_min'),median_coefficient_error=med('coefficient_error'),median_ms=med('median_ms'),median_fits=med('least_squares'),median_svd=med('svd')))
    return out
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--archive',type=Path);ap.add_argument('--reps',type=int,default=3);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    assert digest(Path(__file__).with_name('algorithm.py'))==SOURCE_HASH
    original=load_archive(a.archive) if a.archive else cohort();label='exact_archived' if a.archive else 'regenerated_140'
    counter=two_case();counter.problem=Problem(counter.problem.dictionary,np.eye(6)[1]+np.eye(6)[4],4);counter.clean=counter.problem.observation.copy()
    receipt={m:score(counter,dispatch(counter.problem,m)) for m in METHODS};receipt['rc_trace']=compose(counter.problem).trace;receipt['dictionary']=counter.problem.dictionary.tolist();receipt['observation']=counter.problem.observation.tolist();receipt['edges']=discover(counter.problem.dictionary)[0]
    assert abs(receipt['voracity']['loss']-.3581434)<1e-7 and receipt['oracle']['loss']<1e-20 and receipt['rc']['loss']<1e-20 and receipt['rc_no_composition']['loss']>.35
    (a.output/'counterexample.json').write_text(json.dumps(receipt,indent=2));rows=run(original,label,a.reps)+run(new_cases(),'new_70',a.reps)
    (a.output/'rows.json').write_text(json.dumps(rows,indent=2));sm=summary(rows)
    for name,records in [('summary',sm),('rows',rows)]:
        with (a.output/(name+'.csv')).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    (a.output/'environment.json').write_text(json.dumps(dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,platform=platform.platform(),source_sha256=SOURCE_HASH,cohort=label,reps=a.reps,threads=1),indent=2));print('completed',len(rows),'outcomes')
if __name__=='__main__':main()
