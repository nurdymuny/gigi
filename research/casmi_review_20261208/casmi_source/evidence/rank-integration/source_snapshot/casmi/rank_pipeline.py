"""Same-baseline, same-catalog bounded ranking comparison, with explicit coverage."""
from dataclasses import dataclass
import numpy as np
from .rank_voracity import RankProblem,Fit,rank_search,accept_move


@dataclass
class CatalogResult:
    fit: Fit
    trace: list
    blocks_total: int
    blocks_visited: int
    complete: bool
    visited_coordinates: list


def training_view(data,x,scores,ids):
    available=[i for i in ids if data.groups[i]['key'] in data.groups[i]['candidates']]
    if not available:raise ValueError('no available training answers')
    rows=data.rows(available);lengths=data.lengths[available]
    starts=np.r_[0,np.cumsum(lengths)[:-1]]
    truth=np.array([s+data.groups[i]['candidates'].index(data.groups[i]['key']) for s,i in zip(starts,available)])
    return x[rows].tocsr(),scores[rows],starts,truth,available


def search_catalog(x,offset,starts,truth,bank,budget=2,method='v2',penalty=.1,
                   block_width=64,max_blocks=None,max_fits=1024):
    if not budget+2<=block_width<=64:raise ValueError('block width must reserve space for incumbent and a pair')
    blocks=bank.blocks(block_width-budget)
    if max_blocks is not None and max_blocks<1:raise ValueError('positive block work budget required')
    limit=len(blocks) if max_blocks is None else min(max_blocks,len(blocks))
    incumbent=None;trace=[];visited=set();complete=True
    for block in blocks[:limit]:
        columns=list(dict.fromkeys(block+([] if incumbent is None else list(incumbent.support))))
        p=RankProblem(bank.materialize(x,columns),offset,starts,truth,penalty,max_fits=max_fits)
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


def predict_catalog(bank,x,baseline,fit):
    return baseline+bank.materialize(x,fit.support)@fit.coefficients
