"""Independent binary formulation and direct enumeration for certification."""
import itertools
import math
import warnings
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import coo_matrix
from .fragment_score import Problem


def enumerate_exact(graph,kappa=.5,lambda_m=.5,max_assignments=1000000):
    options=[[None]+[n.id for n in graph.nodes if n.peak==i] for i in range(len(graph.weights))]
    count=math.prod(map(len,options))
    if count>max_assignments:raise ValueError('enumeration work limit')
    p=Problem(graph,kappa,lambda_m); best=(); score=0.
    for row in itertools.product(*options):
        a=tuple(sorted(i for i in row if i is not None)); v=p.score(a)
        if v>score+1e-10 or (abs(v-score)<=1e-10 and (len(a),a)<(len(best),best)):
            best=a; score=v
    return dict(assignment=best,score=score,evaluations=count)


def certify(graph,kappa=.5,lambda_m=.5,time_limit=60.,node_limit=100000):
    p=Problem(graph,kappa,lambda_m); nodes=graph.nodes; n=len(nodes)
    if not n:return dict(assignment=(),score=0.,bound=0.,gap=0.,certified=True,status=0,nodes=0)
    index={v.id:i for i,v in enumerate(nodes)}
    objective=np.array([-p.unary(v) for v in nodes]+[kappa*graph.weights[v.peak] for v in nodes])
    rr=[];cc=[];vv=[];upper=[]
    def row(terms,hi):
        r=len(upper);upper.append(hi)
        for col,val in terms:rr.append(r);cc.append(col);vv.append(val)
    for peak in range(len(graph.weights)):
        row([(i,1) for i,v in enumerate(nodes) if v.peak==peak],1)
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
                    options=dict(time_limit=time_limit,node_limit=node_limit,mip_rel_gap=0.,threads=1))
    if result.x is None:return dict(certified=False,status=int(result.status),message=result.message,score=None,bound=None,gap=None)
    if np.max(np.abs(result.x-np.round(result.x)))>1e-6:raise ValueError('oracle fractional incumbent')
    chosen=tuple(v.id for i,v in enumerate(nodes) if result.x[i]>.5)
    score=p.score(chosen)
    if abs(score+result.fun)>1e-7:raise ValueError('oracle objective disagrees with independent ledger')
    bound=-float(result.mip_dual_bound); gap=max(0.,bound-score)
    return dict(assignment=chosen,score=score,bound=bound,gap=gap,
                certified=bool(result.status==0 and gap<=1e-8),status=int(result.status),nodes=int(result.mip_node_count))
