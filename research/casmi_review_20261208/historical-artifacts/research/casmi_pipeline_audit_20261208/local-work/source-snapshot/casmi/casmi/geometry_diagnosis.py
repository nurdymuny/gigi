"""Diagnostics only: finite support enumeration and stage-wise geometry losses."""
from itertools import combinations
import numpy as np


def exhaust_supports(problem,incumbent,budget=2):
    if budget!=2 or problem.x.shape[1]>16:raise ValueError('diagnostic is bounded to 16 coordinates and budget two')
    supports=[s for size in range(budget+1) for s in combinations(range(problem.x.shape[1]),size)]
    problem.max_fits=max(problem.max_fits,problem.work['fits']+len(supports))
    records=[];losses={}
    for support in supports:
        fit=problem.fit(support)
        gap=problem.certificates[support]['gap_bound'] if support else 0.
        records.append(dict(support=list(support),loss=fit.loss,gap_bound=gap,coefficients=fit.coefficients.tolist()))
        losses[support]=fit.loss
    best=min(records,key=lambda r:(r['loss'],len(r['support']),r['support']))
    incumbent_loss=problem.evaluate(incumbent.coefficients,incumbent.support,False)[0]
    np.testing.assert_allclose(incumbent_loss,incumbent.loss,rtol=0,atol=1e-9)
    lower=min(r['loss']-r['gap_bound'] for r in records)
    synergy=[losses[(a,)]+losses[(b,)]-losses[(a,b)]-losses[()] for a,b in combinations(range(problem.x.shape[1]),2)]
    return dict(supports_checked=len(records),best_support=best['support'],best_loss=best['loss'],
                incumbent_support=list(incumbent.support),incumbent_loss=incumbent_loss,
                measured_improvement=max(0.,incumbent_loss-best['loss']),
                possible_improvement_upper_bound=max(0.,incumbent_loss-lower),
                positive_pair_interactions=sum(v>1e-8 for v in synergy),maximum_pair_interaction=max(synergy),
                all_support_fits=records,maximum_gap_bound=max(r['gap_bound'] for r in records))


def pair_geometry(correct,wrong,probability,projection,head,bias,logits):
    correct=np.asarray(correct,float);wrong=np.asarray(wrong,float)
    probability=np.asarray(probability,float);logits=np.asarray(logits,float)
    delta=correct-wrong
    q=np.asarray(projection.T@probability).ravel()
    c=np.asarray(projection.T@correct).ravel();w=np.asarray(projection.T@wrong).ravel()
    sketch_delta=c-w;head_delta=sketch_delta@head
    c_head=(c-q-bias)@head;w_head=(w-q-bias)@head
    qhead=np.linalg.qr(head,mode='reduced')[0]
    squared_separation=float(sketch_delta@sketch_delta)
    return dict(raw_squared_separation=float(delta@delta),sketch_squared_separation=squared_separation,
                head_squared_separation=float(head_delta@head_delta),
                head_span_fraction=float(np.sum((sketch_delta@qhead)**2)/squared_separation) if squared_separation>1e-20 else None,
                logit_margin=float(delta@logits),probability_distance_margin=float(delta@(2*probability-1)),
                sketch_distance_margin=float(np.sum((w-q)**2)-np.sum((c-q)**2)),
                aligned_sketch_distance_margin=float(np.sum((w-q-bias)**2)-np.sum((c-q-bias)**2)),
                learned_distance_margin=float(np.sum(w_head**2)-np.sum(c_head**2)),
                energy_difference_norm=float(np.linalg.norm(w_head**2-c_head**2)))
