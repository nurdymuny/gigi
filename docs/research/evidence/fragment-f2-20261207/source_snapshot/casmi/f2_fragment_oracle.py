"""Scaled F2 MILP. Certificates are numerical bounds, not interval arithmetic."""
import warnings
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import coo_matrix
from .fragment_score import Problem
OBJECTIVE_SCALE=1e6


def certify_strict(graph,kappa=.5,lambda_m=.5,time_limit=60.,node_limit=100000):
    p=Problem(graph,kappa,lambda_m);nodes=graph.nodes;n=len(nodes)
    if not n:return dict(assignment=(),score=0.,bound=0.,gap=0.,certified=True,status=0,nodes=0,objective_scale=OBJECTIVE_SCALE)
    index={v.id:i for i,v in enumerate(nodes)}
    objective=OBJECTIVE_SCALE*np.array([-p.unary(v) for v in nodes]+[kappa*graph.weights[v.peak] for v in nodes])
    rr=[];cc=[];vv=[];upper=[]
    def row(terms,hi):
        r=len(upper);upper.append(hi)
        for col,val in terms:rr.append(r);cc.append(col);vv.append(val)
    for peak in range(len(graph.weights)):row([(i,1) for i,v in enumerate(nodes) if v.peak==peak],1)
    for i,v in enumerate(nodes):
        if v.root:row([(n+i,1)],0)
        else:
            row([(i,1),(n+i,-1)]+[(index[a],-1) for a in v.parents],0)
            row([(n+i,1),(i,-1)],0)
            for parent in v.parents:row([(n+i,1),(index[parent],1)],1)
    a=coo_matrix((vv,(rr,cc)),shape=(len(upper),2*n)).tocsc()
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='Unrecognized options detected')
        result=milp(objective,integrality=np.ones(2*n),bounds=Bounds(0,1),
            constraints=LinearConstraint(a,-np.inf,np.array(upper)),
            options=dict(time_limit=time_limit,node_limit=node_limit,mip_rel_gap=0.,mip_abs_gap=0.,
                         mip_feasibility_tolerance=1e-9,primal_feasibility_tolerance=1e-9,
                         dual_feasibility_tolerance=1e-9,threads=1))
    if result.x is None:return dict(certified=False,status=int(result.status),message=result.message,score=None,bound=None,gap=None)
    if np.max(np.abs(result.x-np.round(result.x)))>1e-8:raise ValueError('strict oracle fractional incumbent')
    chosen=tuple(v.id for i,v in enumerate(nodes) if result.x[i]>.5);score=p.score(chosen)
    if abs(score+result.fun/OBJECTIVE_SCALE)>1e-9:raise ValueError('strict oracle independent ledger mismatch')
    bound=-float(result.mip_dual_bound)/OBJECTIVE_SCALE;gap=max(0.,bound-score)
    return dict(assignment=chosen,score=score,bound=bound,gap=gap,certified=bool(result.status==0 and gap<=1e-8),
                status=int(result.status),nodes=int(result.mip_node_count),objective_scale=OBJECTIVE_SCALE)
