"""Full-layer joint assignment with an independent sparse MILP reference.

No candidate labels, fitting or 14-summary representation is used here.
Every factor acts on explanation-node decisions before the score is reduced.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
import itertools
import json
import math
from numbers import Integral
from pathlib import Path
import sys
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

WORK=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
if str(WORK) not in sys.path:sys.path.insert(0,str(WORK))
from casmi.fragment_score import Graph, Node

UNKNOWN={'','unknown','<unknown>','none','null','nan','na','n/a','<na>','unspecified','not available'}
SCALE=1e6
# HiGHS presolve in this environment reported an invalid bound on an archived
# full-layer case. Disabled without changing objective, budgets or tolerances.
# See test_certificate_regression and local-work/certification-incident.
PRESOLVE=False


@dataclass(frozen=True)
class Factor:
    kind: str
    coefficient: float
    left_indices: tuple
    left_values: tuple
    right_indices: tuple
    right_values: tuple

    def __post_init__(self):
        if not math.isfinite(self.coefficient) or self.coefficient<0:
            raise ValueError('min factors require nonnegative finite coefficients')
        for side in ('left','right'):
            ids=tuple(getattr(self,side+'_indices'));values=tuple(float(v) for v in getattr(self,side+'_values'))
            if len(ids)!=len(values) or len(set(ids))!=len(ids) or not ids:
                raise ValueError('nonempty unique factor coordinates required')
            if any(isinstance(i,bool) or not isinstance(i,Integral) or i<0 for i in ids):
                raise ValueError('factor indices must be nonnegative integers')
            if any(not math.isfinite(v) or v<=0 for v in values):
                raise ValueError('factor weights must be positive finite values')
            object.__setattr__(self,side+'_indices',tuple(map(int,ids)))
            object.__setattr__(self,side+'_values',values)


class JointProblem:
    def __init__(self,node_ids,peaks,unary,factors=(),metadata=None):
        self.node_ids=tuple(node_ids)
        raw_peaks=np.asarray(peaks)
        if raw_peaks.ndim!=1 or any(isinstance(x,(bool,np.bool_)) or not isinstance(x,Integral) or x<0 for x in raw_peaks.tolist()):
            raise ValueError('nonnegative integer peak coordinates required')
        self.peaks=np.array(raw_peaks,dtype=np.int64,copy=True)
        self.unary=np.array(unary,dtype=float,copy=True)
        self.factors=tuple(factors);self.metadata=dict(metadata or {})
        if len(self.node_ids)!=len(set(self.node_ids)) or self.unary.shape!=(len(self.node_ids),) or len(self.peaks)!=len(self.node_ids):
            raise ValueError('aligned unique node, peak and unary coordinates required')
        if not np.isfinite(self.unary).all():raise ValueError('finite unary required')
        if any(not isinstance(f,Factor) or max(f.left_indices+f.right_indices)>=len(self.node_ids) for f in self.factors):
            raise ValueError('factor index outside node universe')
        self.peaks.flags.writeable=False;self.unary.flags.writeable=False

    def score(self,selected):
        chosen=tuple(selected)
        if any(isinstance(i,(bool,np.bool_)) or not isinstance(i,Integral) or not 0<=i<len(self.node_ids) for i in chosen):
            raise ValueError('selected node indices invalid')
        if len(chosen)!=len(set(chosen)):raise ValueError('duplicate selected node')
        if len(set(self.peaks[list(chosen)]))!=len(chosen):raise ValueError('peak exclusivity violated')
        chosen=set(chosen)
        value=math.fsum(float(self.unary[i]) for i in sorted(chosen))
        contributions=[]
        for factor in self.factors:
            left=math.fsum(v for i,v in zip(factor.left_indices,factor.left_values) if i in chosen)
            right=math.fsum(v for i,v in zip(factor.right_indices,factor.right_values) if i in chosen)
            contributions.append(factor.coefficient*min(left,right))
        return value+math.fsum(contributions)

    @property
    def digest(self):
        payload=dict(nodes=self.node_ids,peaks=self.peaks.tolist(),unary=self.unary.tolist(),
                     factors=[vars(f) for f in self.factors],metadata=self.metadata)
        return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def _energy(raw):
    if raw is None or len(raw)==0:return None
    try:values=[float(v) for v in raw]
    except (ValueError,TypeError):return None
    if any(not math.isfinite(v) or v<0 for v in values) or any(v!=values[0] for v in values):return None
    return values[0]


def _known(stratum):
    return len(stratum)==4 and all(isinstance(v,str) and v.strip().casefold() not in UNKNOWN for v in stratum)


def _token(n):
    try:parts=tuple(map(int,n.id.split(':')))
    except (ValueError,AttributeError):raise ValueError('invalid fragment token') from None
    if len(parts)!=3 or parts[0]!=n.peak or parts[1]<0 or not 0<=parts[2]<=4:
        raise ValueError('fragment token disagrees with node coordinates')
    return parts[1:]


def build(observations,beta=.25,gamma=.25,kappa=.5,lambda_m=.5):
    """Joint variables over every supplied measured spectrum and explanation.

    Missing graphs refuse rather than acquire a candidate-dependent denominator.
    P/Q depend only on measured condition/energy metadata, never token counts.
    """
    if any(not math.isfinite(v) or v<0 for v in (beta,gamma)) or not 0<=kappa<=1 or not 0<=lambda_m<=1:
        raise ValueError('invalid nonnegative joint objective parameters')
    observations=list(observations)
    if not observations or any(row.get('graph') is None for row in observations):
        raise ValueError('joint score unavailable: all declared spectrum graphs required')
    count=len(observations);graphs=[];ids=[];peaks=[];unary=[];factors=[];tokens=[];allowed=[];starts=[];peak_offset=0
    for si,row in enumerate(observations):
        raw=row['graph'];g=Graph(tuple(raw['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in raw['nodes']),raw.get('provenance',''))
        graphs.append(g);starts.append(len(ids));lookup={n.id:len(ids)+i for i,n in enumerate(g.nodes)}
        token_map=defaultdict(list);token_by_node={n.id:_token(n) for n in g.nodes}
        for n in g.nodes:
            i=lookup[n.id];w=g.weights[n.peak]
            ids.append(f'{si}:{n.id}');peaks.append(peak_offset+n.peak)
            unary.append(w*(1-lambda_m*n.rho*n.rho-(0 if n.root else kappa))/count)
            if w>0:token_map[token_by_node[n.id]].append((i,w))
            if not n.root and n.parents and kappa*w>0:
                factors.append(Factor('within_parent',kappa*w/count,(i,),(1.,),tuple(lookup[p] for p in n.parents),tuple(1. for _ in n.parents)))
        tokens.append(dict(token_map));allowed.append({(token_by_node[p],token_by_node[n.id]) for n in g.nodes for p in n.parents})
        peak_offset+=len(g.weights)
    pairs=[];ordered=[]
    for i in range(count):
        for j in range(i+1,count):
            a=observations[i].get('stratum',());b=observations[j].get('stratum',())
            if not _known(a) or not _known(b) or tuple(a)!=tuple(b):continue
            pairs.append((i,j));ei=_energy(observations[i].get('raw_energy'));ej=_energy(observations[j].get('raw_energy'))
            if ei is not None and ej is not None and ei!=ej:ordered.append((i,j) if ei<ej else (j,i))
    def add(kind,coefficient,left,right):
        if coefficient<=0 or not left or not right:return
        li,lv=zip(*left);ri,rv=zip(*right)
        factors.append(Factor(kind,coefficient,li,lv,ri,rv))
    if pairs:
        for i,j in pairs:
            for token in sorted(tokens[i].keys()&tokens[j].keys()):
                add('identity',beta/len(pairs),tokens[i][token],tokens[j][token])
    if ordered:
        for low,high in ordered:
            parents=defaultdict(set)
            for p,c in allowed[low]|allowed[high]:parents[c].add(p)
            for child in sorted(parents):
                right=[item for parent in sorted(parents[child]) for item in tokens[low].get(parent,())]
                add('energy',gamma/len(ordered),tokens[high].get(child,()),right)
    return JointProblem(tuple(ids),np.array(peaks,dtype=np.int64),np.array(unary),tuple(factors),
        dict(spectra=count,comparable_pairs=len(pairs),energy_pairs=len(ordered),pairs=pairs,ordered_pairs=ordered,
             graph_sha256=[g.digest for g in graphs],beta=beta,gamma=gamma,kappa=kappa,lambda_m=lambda_m,
             factor_counts=dict(Counter(f.kind for f in factors))))


def components(problem):
    """Exact factor-graph components including exclusivity and all min factors."""
    n=len(problem.node_ids);parent=list(range(n))
    def find(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    def union(a,b):
        a=find(a);b=find(b)
        if a!=b:parent[max(a,b)]=min(a,b)
    peaks={}
    for i,peak in enumerate(problem.peaks):
        if int(peak) in peaks:union(i,peaks[int(peak)])
        else:peaks[int(peak)]=i
    for factor in problem.factors:
        if factor.coefficient==0:continue
        variables=factor.left_indices+factor.right_indices
        for j in variables[1:]:union(variables[0],j)
    grouped=defaultdict(list)
    for i in range(n):grouped[find(i)].append(i)
    return [tuple(ids) for _,ids in sorted(grouped.items())]


def restrict(problem,indices):
    indices=tuple(indices);lookup={old:i for i,old in enumerate(indices)};factors=[]
    for f in problem.factors:
        if f.coefficient==0:continue
        involved=set(f.left_indices+f.right_indices)
        if involved&lookup.keys():
            if not involved<=lookup.keys():raise ValueError('component cuts an active factor')
            factors.append(Factor(f.kind,f.coefficient,tuple(lookup[i] for i in f.left_indices),f.left_values,
                                  tuple(lookup[i] for i in f.right_indices),f.right_values))
    return JointProblem(tuple(problem.node_ids[i] for i in indices),problem.peaks[list(indices)],problem.unary[list(indices)],factors,{}),indices


def exhaustive(problem,max_assignments=1000000):
    groups=defaultdict(list)
    for i,peak in enumerate(problem.peaks):groups[int(peak)].append(i)
    choices=[[None]+v for _,v in sorted(groups.items())]
    calls=math.prod(map(len,choices))
    if calls>max_assignments:raise ValueError('exhaustive work limit')
    best=[];value=problem.score(best)
    for row in itertools.product(*choices):
        selected=sorted(i for i in row if i is not None);trial=problem.score(selected)
        # A local tolerance is not an optimality certificate: tiny positive
        # gains accumulate across analytic components. Tie only exact scores.
        if trial>value or (trial==value and (len(selected),selected)<(len(best),best)):
            best=selected;value=trial
    return dict(assignment=best,score=value,evaluations=calls)


def _unary_incumbent(problem):
    groups=defaultdict(list)
    for i,peak in enumerate(problem.peaks):groups[int(peak)].append(i)
    chosen=[]
    for _,ids in sorted(groups.items()):
        best=max(ids,key=lambda i:(problem.unary[i],-i))
        if problem.unary[best]>0:chosen.append(best)
    return sorted(chosen)


def upper_bound(problem):
    groups=defaultdict(list)
    for i,peak in enumerate(problem.peaks):groups[int(peak)].append(float(problem.unary[i]))
    total=math.fsum(max(0.,max(v)) for v in groups.values())
    def mass(ids,values):
        best=defaultdict(float)
        for i,v in zip(ids,values):best[int(problem.peaks[i])]=max(best[int(problem.peaks[i])],v)
        return math.fsum(best.values())
    return total+math.fsum(f.coefficient*min(mass(f.left_indices,f.left_values),mass(f.right_indices,f.right_values)) for f in problem.factors)


def _diagnostic_value(value):
    if isinstance(value,np.generic):value=value.item()
    if isinstance(value,float) and not math.isfinite(value):return {'nonfinite':str(value)}
    if isinstance(value,np.ndarray):return [_diagnostic_value(v) for v in value.tolist()]
    if isinstance(value,dict):return {str(k):_diagnostic_value(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [_diagnostic_value(v) for v in value]
    return value


def numerical_refusal(problem,reason,raw_diagnostics=None,nodes=0):
    """Refuse a known invalid native certificate, retaining only safe bounds.

    This is explicit numerical failure handling, not a catch-all exception path.
    The canonical incumbent and upper bound are computed without native output.
    """
    chosen=_unary_incumbent(problem);score=problem.score(chosen);bound=upper_bound(problem)
    if not math.isfinite(score) or not math.isfinite(bound) or bound<score-1e-8:
        raise ValueError('independent analytic refusal bound invalid')
    bound=max(bound,score)
    return dict(assignment=chosen,score=score,bound=bound,gap=bound-score,certified=False,
        status='numerical_refusal',reason=str(reason),raw_diagnostics=_diagnostic_value(raw_diagnostics or {}),nodes=int(nodes),
        bound_kind='independent_analytic_upper_bound',incumbent_kind='canonical_unary_feasible')


def _milp_component(problem,time_limit,node_limit):
    n=len(problem.node_ids);factors=problem.factors;m=len(factors)
    objective=-SCALE*np.r_[problem.unary,[f.coefficient for f in factors]]
    rr=[];cc=[];vv=[];hi=[]
    def row(terms,upper):
        r=len(hi);hi.append(upper)
        for c,v in terms:rr.append(r);cc.append(c);vv.append(v)
    groups=defaultdict(list)
    for i,peak in enumerate(problem.peaks):groups[int(peak)].append(i)
    for ids in groups.values():row([(i,1.) for i in ids],1.)
    for j,f in enumerate(factors):
        row([(n+j,1.)]+[(i,-v) for i,v in zip(f.left_indices,f.left_values)],0.)
        row([(n+j,1.)]+[(i,-v) for i,v in zip(f.right_indices,f.right_values)],0.)
    matrix=coo_matrix((vv,(rr,cc)),shape=(len(hi),n+m)).tocsc()
    bounds=Bounds(np.zeros(n+m),np.r_[np.ones(n),[min(sum(f.left_values),sum(f.right_values)) for f in factors]])
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected')
        result=milp(objective,integrality=np.r_[np.ones(n),np.zeros(m)],bounds=bounds,
            constraints=LinearConstraint(matrix,-np.inf,np.array(hi)),
            options=dict(presolve=PRESOLVE,time_limit=max(.001,time_limit),node_limit=node_limit,mip_rel_gap=0.,mip_abs_gap=0.,
                         primal_feasibility_tolerance=1e-9,dual_feasibility_tolerance=1e-9,mip_feasibility_tolerance=1e-9,threads=1))
    incumbent=_unary_incumbent(problem);score=problem.score(incumbent);bound=upper_bound(problem)
    used_nodes=int(getattr(result,'mip_node_count',0) or 0)
    diagnostics=dict(native_status=int(result.status),native_message=str(result.message),
        native_fun=getattr(result,'fun',None),native_dual_bound=getattr(result,'mip_dual_bound',None),
        native_gap=getattr(result,'mip_gap',None),canonical_score=score,presolve=PRESOLVE,objective_scale=SCALE)
    # Empty assignment is feasible and every variable has finite bounds.
    if result.status in (2,3):
        return numerical_refusal(problem,'impossible_native_status',diagnostics,nodes=used_nodes)
    if result.status==4:
        return numerical_refusal(problem,'native_solver_failure',diagnostics,nodes=used_nodes)
    if result.x is None and result.status==0:
        return numerical_refusal(problem,'missing_optimal_incumbent',diagnostics,nodes=used_nodes)
    if result.x is not None:
        if np.asarray(result.x).shape!=(n+m,) or not np.isfinite(result.x).all():
            return numerical_refusal(problem,'invalid_primal_values',diagnostics,nodes=used_nodes)
        fractionality=float(np.max(np.abs(result.x[:n]-np.round(result.x[:n]))))
        diagnostics['fractionality']=fractionality
        if fractionality>1e-8:
            return numerical_refusal(problem,'fractional_incumbent',diagnostics,nodes=used_nodes)
        selected=np.flatnonzero(result.x[:n]>.5).tolist()
        if len(set(problem.peaks[selected]))!=len(selected):
            return numerical_refusal(problem,'invalid_primal_exclusivity',diagnostics,nodes=used_nodes)
        value=problem.score(selected);diagnostics['decoded_score']=value
        if result.fun is None or not math.isfinite(float(result.fun)):
            return numerical_refusal(problem,'invalid_native_objective',diagnostics,nodes=used_nodes)
        # The direct assignment ledger, not auxiliary z, defines the score.
        if abs(value+float(result.fun)/SCALE)>1e-8:
            return numerical_refusal(problem,'objective_ledger_mismatch',diagnostics,nodes=used_nodes)
        violation=max(0.,float(np.max(result.x-bounds.ub)),float(np.max(bounds.lb-result.x)),float(np.max(matrix@result.x-np.array(hi))))
        diagnostics['primal_violation']=violation
        if violation>1e-8:
            return numerical_refusal(problem,'native_primal_constraint_violation',diagnostics,nodes=used_nodes)
        if value>score or (value==score and (len(selected),selected)<(len(incumbent),incumbent)):incumbent=selected;score=value
        dual=getattr(result,'mip_dual_bound',None)
        if result.status==0 and (dual is None or not math.isfinite(dual)):
            return numerical_refusal(problem,'missing_optimal_bound',diagnostics,nodes=used_nodes)
        if dual is not None and math.isfinite(dual):bound=min(bound,-float(dual)/SCALE)
    if bound<score-1e-8:
        diagnostics.update(claimed_bound=bound,known_feasible_score=score)
        return numerical_refusal(problem,'bound_below_feasible_score',diagnostics,nodes=used_nodes)
    bound=max(bound,score)
    return dict(assignment=incumbent,score=score,bound=bound,gap=bound-score,
                certified=bool(result.status==0 and bound-score<=1e-8),status=int(result.status),
                nodes=used_nodes)


def certify(problem,time_limit=2.,node_limit=100000):
    """One shared candidate budget across exact components, no hidden warm starts.

    Time is a cooperative solver budget, not a hard process-kill deadline;
    construction and native-call overhead are measured in elapsed_seconds.
    """
    if not math.isfinite(time_limit) or time_limit<=0 or isinstance(node_limit,bool) or not isinstance(node_limit,Integral) or node_limit<1:
        raise ValueError('positive finite time and integer node limits required')
    started=time.perf_counter();deadline=started+time_limit;chosen=[];bound=0.;used=0;all_certified=True;receipts=[]
    for ids in components(problem):
        sub,mapping=restrict(problem,ids)
        if len(set(sub.peaks))<=1:
            exact=exhaustive(sub,max_assignments=len(ids)+1)
            r=dict(assignment=exact['assignment'],score=exact['score'],bound=exact['score'],gap=0.,certified=True,status='analytic',nodes=0)
        else:
            remaining=deadline-time.perf_counter()
            if remaining<=0 or used>=node_limit:
                a=_unary_incumbent(sub);score=sub.score(a);b=upper_bound(sub)
                r=dict(assignment=a,score=score,bound=b,gap=max(0.,b-score),certified=False,status='candidate_limit',nodes=0)
            else:r=_milp_component(sub,remaining,node_limit-used)
        chosen.extend(mapping[i] for i in r['assignment']);bound+=r['bound'];used+=r['nodes'];all_certified&=r['certified']
        receipts.append({k:v for k,v in r.items() if k!='assignment'})
    chosen.sort();score=problem.score(chosen)
    if bound<score-1e-8:raise ValueError('component bound below global ledger')
    bound=max(bound,score);gap=bound-score;certified=bool(all_certified and gap<=1e-8)
    refused=any(r.get('status')=='numerical_refusal' for r in receipts)
    return dict(assignment=chosen,score=score,bound=bound,gap=gap,certified=certified,
                status='numerical_refusal' if refused else 'optimal' if certified else 'unresolved',
                numerical_refusal=refused,elapsed_seconds=time.perf_counter()-started,
                nodes=used,time_limit=time_limit,node_limit=int(node_limit),components=len(receipts),component_receipts=receipts,
                problem_sha256=problem.digest)
