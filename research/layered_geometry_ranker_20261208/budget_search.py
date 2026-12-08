"""Fair total-budget search with guaranteed single/pair refinement reservations.

Sparse delta kernels originate from the frozen audited search.py (SHA256
82078b017686d198fb452f5b5468a94e456ddb74f1bd19ccf3eeff535b529cbc).
The objective is unchanged. G uses the full proposal cap; V gets a half-budget
greedy seed and alternates separately capped single/pair scans. V retains its
own seed, not an uncharged full-budget G oracle. No measurements are read here.
"""
from time import perf_counter
import numpy as np
from numba import njit

EPS = 1e-12


def _pack(problem):
    n=len(problem.node_ids)
    order=np.array(sorted(range(n),key=lambda i:problem.node_ids[i]),dtype=np.int64)
    inverse=np.empty(n,dtype=np.int64)
    inverse[order]=np.arange(n)
    original_peaks=np.asarray(problem.peaks,dtype=np.int64)[order]
    _,peaks=np.unique(original_peaks,return_inverse=True)
    unary=np.ascontiguousarray(np.asarray(problem.unary,dtype=float)[order])
    adjacency=[{} for _ in range(n)]
    left=[];right=[];lo=[0];ro=[0];coefficients=[]
    for fi,factor in enumerate(problem.factors):
        coefficients.append(float(factor.coefficient))
        for side,indices,values in ((0,factor.left_indices,factor.left_values),(1,factor.right_indices,factor.right_values)):
            for old,value in zip(indices,values):
                node=int(inverse[int(old)])
                pair=adjacency[node].setdefault(fi,[0.,0.]);pair[side]+=float(value)
                (left if side==0 else right).append(node)
        lo.append(len(left));ro.append(len(right))
    af=[];al=[];ar=[];offsets=[0]
    for entries in adjacency:
        for factor,(l,r) in sorted(entries.items()):af.append(factor);al.append(l);ar.append(r)
        offsets.append(len(af))
    integer=lambda x:np.ascontiguousarray(x,dtype=np.int64)
    floating=lambda x:np.ascontiguousarray(x,dtype=np.float64)
    return (order,integer(peaks),unary,floating(coefficients),integer(offsets),integer(af),floating(al),floating(ar),
            integer(lo),integer(left),integer(ro),integer(right))


@njit(cache=True)
def _delta(a,b,old_a,old_b,unary,coefficients,offsets,af,al,ar,left_mass,right_mass,
           scratch_l,scratch_r,stamps,mark,touched,work):
    work[8]+=1
    mark[0]+=1;stamp=mark[0];count=0;delta=0.
    for node,sign in ((old_a,-1.),(old_b,-1.),(a,1.),(b,1.)):
        if node<0:continue
        delta+=sign*unary[node]
        for j in range(offsets[node],offsets[node+1]):
            factor=af[j]
            if stamps[factor]!=stamp:
                stamps[factor]=stamp;scratch_l[factor]=0.;scratch_r[factor]=0.
                touched[count]=factor;count+=1
            scratch_l[factor]+=sign*al[j];scratch_r[factor]+=sign*ar[j]
    for j in range(count):
        factor=touched[j]
        delta+=coefficients[factor]*(min(left_mass[factor]+scratch_l[factor],right_mass[factor]+scratch_r[factor])
                                    -min(left_mass[factor],right_mass[factor]))
    work[3]+=count
    return delta


@njit(cache=True)
def _commit(a,b,old_a,old_b,selected,by_peak,peaks,offsets,af,al,ar,left_mass,right_mass):
    for node,sign in ((old_a,-1.),(old_b,-1.),(a,1.),(b,1.)):
        if node<0:continue
        selected[node]=sign>0
        by_peak[peaks[node]]=node if sign>0 else -1
        for j in range(offsets[node],offsets[node+1]):
            factor=af[j];left_mass[factor]+=sign*al[j];right_mass[factor]+=sign*ar[j]


@njit(cache=True)
def _greedy(peaks,unary,coefficients,offsets,af,al,ar,selected,by_peak,left_mass,right_mass,
            scratch_l,scratch_r,stamps,mark,touched,work,limit):
    value=0.
    while True:
        best=-1;gain=EPS;complete=True
        for node in range(len(unary)):
            if by_peak[peaks[node]]>=0:continue
            if work[7]>=limit:work[6]=1;complete=False;break
            delta=_delta(node,-1,-1,-1,unary,coefficients,offsets,af,al,ar,left_mass,right_mass,
                         scratch_l,scratch_r,stamps,mark,touched,work)
            work[0]+=1;work[7]+=1
            if delta>gain:best=node;gain=delta
        if best>=0:
            _commit(best,-1,-1,-1,selected,by_peak,peaks,offsets,af,al,ar,left_mass,right_mass)
            value+=gain
        if not complete or best<0:return value


@njit(cache=True)
def _refine(peaks,unary,coefficients,offsets,af,al,ar,lo,left,ro,right,
            selected,by_peak,left_mass,right_mass,scratch_l,scratch_r,stamps,mark,touched,work,single_limit,pair_limit,value):
    n=len(unary)
    while True:
        previous=value
        # Exactly one singleton sweep then one pair sweep, each with its own
        # reservation. No number of singleton improvements can spend pair work.
        if work[1]<single_limit:
            ba=-1;boa=-1;gain=EPS;complete=True
            for node in range(n):
                if not selected[node]:continue
                if work[1]>=single_limit:complete=False;break
                delta=_delta(-1,-1,node,-1,unary,coefficients,offsets,af,al,ar,left_mass,right_mass,
                             scratch_l,scratch_r,stamps,mark,touched,work)
                work[1]+=1;work[7]+=1
                if delta>gain:ba=-1;boa=node;gain=delta
            if complete:
                for node in range(n):
                    old=by_peak[peaks[node]]
                    if old==node:continue
                    if work[1]>=single_limit:complete=False;break
                    delta=_delta(node,-1,old,-1,unary,coefficients,offsets,af,al,ar,left_mass,right_mass,
                                 scratch_l,scratch_r,stamps,mark,touched,work)
                    work[1]+=1;work[7]+=1
                    if delta>gain:ba=node;boa=old;gain=delta
            if gain>EPS:
                _commit(ba,-1,boa,-1,selected,by_peak,peaks,offsets,af,al,ar,left_mass,right_mass)
                value+=gain;work[4]+=1
        if work[2]>=pair_limit:
            if value<=previous+EPS or work[1]>=single_limit:return value
            continue
        ba=-1;bb=-1;boa=-1;bob=-1;gain=EPS;complete=True
        # A set stores at most the evaluated pair proposals, not a dense N×N table.
        seen=set()
        for factor in range(len(coefficients)):
            if coefficients[factor]<=0:continue
            for li in range(lo[factor],lo[factor+1]):
                for ri in range(ro[factor],ro[factor+1]):
                    a=left[li];b=right[ri]
                    if a>b:a,b=b,a
                    if peaks[a]==peaks[b]:continue
                    if selected[a] and selected[b]:continue
                    key=a*n+b
                    if key in seen:continue
                    if work[2]>=pair_limit:complete=False;break
                    seen.add(key)
                    old_a=by_peak[peaks[a]];old_b=by_peak[peaks[b]]
                    delta=_delta(a,b,old_a,old_b,unary,coefficients,offsets,af,al,ar,left_mass,right_mass,
                                 scratch_l,scratch_r,stamps,mark,touched,work)
                    work[2]+=1;work[7]+=1
                    if delta>gain:
                        ba=a;bb=b;boa=old_a;bob=old_b;gain=delta
                if not complete:break
            if not complete:break
        if gain>EPS:
            _commit(ba,bb,boa,bob,selected,by_peak,peaks,offsets,af,al,ar,left_mass,right_mass)
            value+=gain;work[5]+=1
        if value<=previous+EPS:return value
        if work[1]>=single_limit and work[2]>=pair_limit:return value


def _result(problem,method,order,selected,value,work,limit,seed,stage_limits,seconds,seed_exhausted=False):
    assignment=sorted(int(order[i]) for i in np.flatnonzero(selected))
    authoritative=float(problem.score(assignment))
    if not np.isfinite(authoritative) or abs(authoritative-value)>1e-9:
        raise AssertionError('incremental objective differs from authoritative joint score')
    if authoritative<seed['score']-1e-10:
        raise AssertionError('Voracity lost its budgeted greedy seed')
    if int(work[7])!=int(work[0]+work[1]+work[2]) or int(work[8])+1!=int(work[7]):
        raise AssertionError('Uncharged objective proposal')
    if work[7]>limit:raise AssertionError('Total objective budget exceeded')
    single_exhausted=bool(stage_limits['single']>0 and work[1]>=stage_limits['single'])
    pair_exhausted=bool(stage_limits['pair']>0 and work[2]>=stage_limits['pair'])
    return dict(method=method,assignment=assignment,score=authoritative,work=int(work[7]),work_limit=limit,
                exhausted=bool(seed_exhausted or single_exhausted or pair_exhausted),
                seed_score=float(seed['score']),seed_assignment=seed['assignment'],seed_work=int(seed['work']),
                seed_exhausted=bool(seed_exhausted),single_quota_exhausted=single_exhausted,pair_quota_exhausted=pair_exhausted,
                stage_limits=stage_limits,measured_delta_calls=int(work[8]),dominates_full_budget_greedy_claim=False,
                stage_work=dict(greedy=int(work[0]),single=int(work[1]),pair=int(work[2])),
                factor_visits=int(work[3]),accepted_single_moves=int(work[4]),accepted_pair_moves=int(work[5]),
                budget_unit='candidate objective evaluations including repeated proposals and initial empty assignment',
                factor_visits_unit='affected factor minima recomputed during candidate evaluation',seconds=seconds,
                no_oracle_warm_start=True)


def _execute(problem,work_limit,refine):
    if isinstance(work_limit,(bool,np.bool_)) or not isinstance(work_limit,(int,np.integer)) or work_limit<4:
        raise ValueError('integer objective-evaluation work limit at least four required')
    limit=int(work_limit);started=perf_counter()
    order,peaks,unary,coefficients,offsets,af,al,ar,lo,left,ro,right=_pack(problem)
    n=len(unary);m=len(coefficients)
    selected=np.zeros(n,dtype=np.bool_);by_peak=np.full(int(peaks.max())+1 if n else 0,-1,dtype=np.int64)
    left_mass=np.zeros(m);right_mass=np.zeros(m);scratch_l=np.zeros(m);scratch_r=np.zeros(m)
    stamps=np.zeros(m,dtype=np.int64);mark=np.zeros(1,dtype=np.int64);touched=np.empty(m,dtype=np.int64)
    work=np.zeros(9,dtype=np.int64);work[0]=1;work[7]=1
    seed_limit=limit//2 if refine else limit
    value=_greedy(peaks,unary,coefficients,offsets,af,al,ar,selected,by_peak,left_mass,right_mass,
                  scratch_l,scratch_r,stamps,mark,touched,work,seed_limit)
    seed_exhausted=bool(work[6]);seed_selected=selected.copy()
    seed_assignment=sorted(int(order[i]) for i in np.flatnonzero(selected))
    seed=dict(score=float(problem.score(seed_assignment)),assignment=seed_assignment,work=int(work[7]))
    if not refine:
        return _result(problem,'greedy',order,selected,value,work,limit,seed,dict(greedy=limit,single=0,pair=0),perf_counter()-started,seed_exhausted)
    remaining=limit-int(work[7]);single_limit=remaining//2;pair_limit=remaining-single_limit
    stage_limits=dict(greedy=seed_limit,single=single_limit,pair=pair_limit)
    value=_refine(peaks,unary,coefficients,offsets,af,al,ar,lo,left,ro,right,selected,by_peak,left_mass,right_mass,
                  scratch_l,scratch_r,stamps,mark,touched,work,single_limit,pair_limit,value)
    # Preserve the best witnessed incumbent explicitly, including no-improvement
    # phases. This is not a promise to dominate G's separate full-budget run.
    if value<seed['score'] or not np.any(selected) and seed_assignment:
        selected=seed_selected;value=seed['score']
    return _result(problem,'voracity',order,selected,value,work,limit,seed,stage_limits,perf_counter()-started,seed_exhausted)


def solve_both(problem,work_limit=100000):
    """Independent G and V executions with equal total caps and identical graph."""
    return _execute(problem,work_limit,False),_execute(problem,work_limit,True)


def solve(problem,method='greedy',work_limit=100000):
    if method not in ('greedy','voracity'):raise ValueError('method must be greedy or voracity')
    return _execute(problem,work_limit,method=='voracity')
