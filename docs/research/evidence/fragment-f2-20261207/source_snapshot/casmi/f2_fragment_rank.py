"""Candidate features and training-only listwise corrections for F2."""
import numpy as np
from .fragment_score import Problem
from .rank_certified import RankProblem


def features(graph,assignment,mz,unique_count,kappa):
    p=Problem(graph,kappa);ledger=p.ledger(assignment)
    best={}
    for n in graph.nodes:best[n.peak]=max(best.get(n.peak,0.),p.unary(n))
    u=sum(best.values());counts=np.bincount([n.peak for n in graph.nodes],minlength=len(graph.weights))
    w=np.asarray(graph.weights);coverage=float(w[counts>0].sum())
    b=[u,np.log1p(unique_count),np.log1p(len(graph.nodes)),float(w[counts>1].sum())]
    selected=[p.nodes[i] for i in assignment]
    dispersion=0.
    if len(selected)>1:
        weights=np.array([w[n.peak] for n in selected]);peaks=np.array([mz[n.peak] for n in selected])
        ppm=np.array([n.rho for n in selected])*np.maximum(.01,15e-6*peaks)/peaks*1e6
        mean=float(weights@ppm/weights.sum());dispersion=float(np.sqrt(weights@((ppm-mean)**2)/weights.sum()))
    r=[ledger['score']-u,coverage-ledger['selected_weight'],ledger['supported_weight'],dispersion]
    return np.array(b+r)


def center_and_scale(data,matrix,training,available):
    x=np.array(matrix,copy=True,dtype=float)
    for i in range(len(data.groups)):
        start,end=data.starts[i:i+2]
        if end>start:x[start:end]-=x[start:end].mean(axis=0)
        if not available[i]:x[start:end]=0.
    ids=[i for i in training if available[i] and data.lengths[i]>0]
    scale=np.ones(x.shape[1])
    if ids:
        mean=np.mean([np.mean(x[data.starts[i]:data.starts[i+1]]**2,axis=0) for i in ids],axis=0)
        scale=np.maximum(np.sqrt(mean),1e-6)
    return x/scale,scale


def fit_rank(data,matrix,offset,training,external,available,penalty):
    if set(training)&set(external):raise ValueError('ranking training/external overlap')
    x,scale=center_and_scale(data,matrix,training,available)
    ids=[i for i in training if available[i] and data.lengths[i]>1 and data.groups[i]['key'] in data.groups[i]['candidates']]
    if not ids:return dict(coefficients=np.zeros(x.shape[1]),scale=scale,scores=offset.copy(),certificate=None,training_ids=[])
    rows=data.rows(ids);lengths=data.lengths[ids];starts=np.r_[0,np.cumsum(lengths)[:-1]]
    truth=np.array([s+data.groups[i]['candidates'].index(data.groups[i]['key']) for s,i in zip(starts,ids)])
    problem=RankProblem(x[rows],offset[rows],starts,truth,penalty)
    fitted=problem.fit(range(x.shape[1]));scores=offset.copy()
    targets=data.rows(external);scores[targets]+=x[targets]@fitted.coefficients
    # Unavailable queries must be byte-identical to the original baseline.
    for i in external:
        if not available[i]:scores[data.starts[i]:data.starts[i+1]]=offset[data.starts[i]:data.starts[i+1]]
    return dict(coefficients=fitted.coefficients,scale=scale,scores=scores,
                certificate=problem.certificates[fitted.support],training_ids=ids)


def choose(options):
    # Explicit zero correction wins ties; then stronger regularization, smaller kappa.
    return max(options,key=lambda o:(o['mrr'],o['zero'],o.get('penalty',0),-o.get('kappa',0)))
