"""Same-baseline, same-catalog bounded ranking comparison, with explicit coverage."""
from dataclasses import dataclass,field
import numpy as np
from .rank_certified import RankProblem,Fit,rank_search,accept_move


@dataclass
class CatalogResult:
    fit: Fit
    trace: list
    blocks_total: int
    blocks_visited: int
    complete: bool
    visited_coordinates: list
    reference: dict = field(default_factory=dict)


def training_view(data,x,scores,ids):
    available=[i for i in ids if data.groups[i]['key'] in data.groups[i]['candidates']]
    if not available:raise ValueError('no available training answers')
    rows=data.rows(available);lengths=data.lengths[available]
    starts=np.r_[0,np.cumsum(lengths)[:-1]]
    truth=np.array([s+data.groups[i]['candidates'].index(data.groups[i]['key']) for s,i in zip(starts,available)])
    return x[rows].tocsr(),scores[rows],starts,truth,available


def _catalog_path(x,offset,starts,truth,bank,budget=2,method='v2',penalty=.1,
                   block_width=64,max_blocks=None,max_fits=1024):
    if not budget+2<=block_width<=64:raise ValueError('block width must reserve space for incumbent and a pair')
    blocks=bank.blocks(block_width-budget)
    if max_blocks is not None and max_blocks<1:raise ValueError('positive block work budget required')
    limit=len(blocks) if max_blocks is None else min(max_blocks,len(blocks))
    incumbent=None;trace=[];visited=set();complete=True
    for block_index,block in enumerate(blocks[:limit]):
        columns=list(dict.fromkeys(block+([] if incumbent is None else list(incumbent.support))))
        allowed=max_fits[block_index] if isinstance(max_fits,list) else max_fits
        p=RankProblem(bank.materialize(x,columns),offset,starts,truth,penalty,max_fits=allowed)
        mapping={j:i for i,j in enumerate(columns)}
        groups=[tuple(mapping[j] for j in pair['columns']) for pair in bank.pairs if all(j in mapping for j in pair['columns']) and len(pair['columns'])<=budget]
        old=p.fit(()) if incumbent is None else Fit(tuple(mapping[j] for j in incumbent.support),incumbent.coefficients,incumbent.loss)
        result=rank_search(p,budget,method,groups)
        best=accept_move(p,old,result.fit)
        global_coeff=sorted((columns[j],float(c)) for j,c in zip(best.support,best.coefficients))
        incumbent=Fit(tuple(j for j,c in global_coeff),np.array([c for j,c in global_coeff]),best.loss)
        visited.update(block);complete &= result.complete
        trace.append(dict(columns=columns,selected=list(incumbent.support),loss=incumbent.loss,work=result.work,complete=result.complete,notes=result.notes))
    return CatalogResult(incumbent,trace,len(blocks),limit,complete and limit==len(blocks),sorted(visited))


def retain_catalog_fit(x,offset,starts,truth,bank,penalty,greedy,candidate):
    columns=sorted(set(greedy.support)|set(candidate.support))
    if not columns:return greedy
    p=RankProblem(bank.materialize(x,columns),offset,starts,truth,penalty)
    mapping={j:i for i,j in enumerate(columns)}
    old=Fit(tuple(mapping[j] for j in greedy.support),greedy.coefficients,greedy.loss)
    proposed=Fit(tuple(mapping[j] for j in candidate.support),candidate.coefficients,candidate.loss)
    best=accept_move(p,old,proposed)
    return Fit(tuple(columns[j] for j in best.support),best.coefficients,best.loss)


def search_catalog(x,offset,starts,truth,bank,budget=2,method='v2',penalty=.1,
                   block_width=64,max_blocks=None,max_fits=1024):
    args=(x,offset,starts,truth,bank)
    policy=dict(budget=budget,penalty=penalty,block_width=block_width,max_blocks=max_blocks)
    if method!='v2':return _catalog_path(*args,method=method,max_fits=max_fits,**policy)
    greedy=_catalog_path(*args,method='forward',max_fits=max_fits,**policy)
    used=[t['work']['fits'] for t in greedy.trace];remaining=[max_fits-n for n in used]
    if any(n<1 for n in remaining):
        greedy.complete=False;greedy.reference=dict(route='greedy_only_work_exhausted',reference_fits=used)
        return greedy
    result=_catalog_path(*args,method='v2',max_fits=remaining,**policy)
    candidate=result.fit
    result.fit=retain_catalog_fit(*args[:4],bank,penalty,greedy.fit,candidate)
    for trace,count in zip(result.trace,used):
        trace['work']['search_fits']=trace['work']['fits'];trace['work']['reference_fits']=count
        trace['work']['fits']+=count
    result.reference=dict(greedy_fit=greedy.fit,advanced_fit=candidate,reference_fits=used,
                          retained_greedy=result.fit.support==greedy.fit.support and abs(result.fit.loss-greedy.fit.loss)<1e-10)
    result.complete &= greedy.complete
    return result


def predict_catalog(bank,x,baseline,fit):
    return baseline+bank.materialize(x,fit.support)@fit.coefficients
