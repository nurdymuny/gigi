"""Compiled execution of the frozen assignment search, without fastmath.

The budget counts the same distinct assignments. Cache-hit call counts and
debug traces are implementation details and are not used as work allowances.
"""
import numpy as np
from numba import njit
from .fragment_score import Problem


@njit(cache=True)
def key_of(x):
    w=np.zeros(32,np.uint64)
    for i in range(len(x)):
        if x[i]:w[i//64]|=np.uint64(1)<<np.uint64(i%64)
    return (w[0],w[1],w[2],w[3],w[4],w[5],w[6],w[7],w[8],w[9],w[10],w[11],w[12],w[13],w[14],w[15],
            w[16],w[17],w[18],w[19],w[20],w[21],w[22],w[23],w[24],w[25],w[26],w[27],w[28],w[29],w[30],w[31])


@njit(cache=True)
def better(a,va,b,vb):
    if va>vb+1e-10:return True
    if abs(va-vb)>1e-10:return False
    na=np.sum(a);nb=np.sum(b)
    if na!=nb:return na<nb
    for i in range(len(a)):
        if a[i]!=b[i]:return a[i]
    return False


@njit(cache=True)
def evaluate(x,unary,penalty,root,parents,offset,cache,work,limit,incumbent,incvalue):
    key=key_of(x)
    if key in cache:
        work[1]+=1
        return cache[key]
    if len(cache)>=limit:
        work[2]=1
        return 0.
    value=0.
    for i in range(len(x)):
        if not x[i]:continue
        supported=root[i]
        if not supported:
            for q in range(offset[i],offset[i+1]):
                if x[parents[q]]:supported=True;break
        value+=unary[i]-(0. if supported else penalty[i])
    cache[key]=value;work[0]+=1
    if better(x,value,incumbent,incvalue[0]):incumbent[:]=x;incvalue[0]=value
    return value


@njit(cache=True)
def walk(current,kind,peaks,links,unary,penalty,root,parents,offset,cache,work,limit,incumbent,incvalue):
    n=len(current)
    while True:
        before=evaluate(current,unary,penalty,root,parents,offset,cache,work,limit,incumbent,incvalue)
        if work[2]:return current
        best=current.copy();bestvalue=before
        # Deletion phase for backward and single-reassignment polishing.
        if kind==1 or kind==2:
            for j in range(n):
                if not current[j]:continue
                trial=current.copy();trial[j]=False
                v=evaluate(trial,unary,penalty,root,parents,offset,cache,work,limit,incumbent,incvalue)
                if work[2]:return current
                if v>before+1e-10 and better(trial,v,best,bestvalue):best=trial;bestvalue=v
        # Addition/reassignment phase; greedy refuses occupied peaks.
        if kind==0 or kind==2:
            for j in range(n):
                occupied=False
                for i in range(n):
                    if current[i] and peaks[i]==peaks[j]:occupied=True;break
                if kind==0 and occupied:continue
                trial=current.copy()
                for i in range(n):
                    if peaks[i]==peaks[j]:trial[i]=False
                trial[j]=True
                v=evaluate(trial,unary,penalty,root,parents,offset,cache,work,limit,incumbent,incvalue)
                if work[2]:return current
                if (kind==0 or v>before+1e-10) and better(trial,v,best,bestvalue):best=trial;bestvalue=v
        if kind==3:
            for priority in (True,False):
                for a in range(n):
                    for b in range(a+1,n):
                        if links[a,b]!=priority or peaks[a]==peaks[b]:continue
                        trial=current.copy()
                        for i in range(n):
                            if peaks[i]==peaks[a] or peaks[i]==peaks[b]:trial[i]=False
                        trial[a]=True;trial[b]=True
                        v=evaluate(trial,unary,penalty,root,parents,offset,cache,work,limit,incumbent,incvalue)
                        if work[2]:return current
                        if v>before+1e-10 and better(trial,v,best,bestvalue):best=trial;bestvalue=v
        if bestvalue<=before+1e-10:return current
        current=best


@njit(cache=True)
def execute(peaks,roots,parents,offset,unary,penalty,method,limit):
    n=len(peaks);empty=np.zeros(n,np.bool_);inc=empty.copy();value=np.array([0.]);work=np.zeros(3,np.int64)
    cache={key_of(empty):0.};work[0]=1
    links=np.zeros((n,n),np.bool_)
    for i in range(n):
        for p in parents[offset[i]:offset[i+1]]:links[min(i,p),max(i,p)]=True
    greedy=walk(empty,0,peaks,links,unary,penalty,roots,parents,offset,cache,work,limit,inc,value)
    complete=not bool(work[2]);reference=cache[key_of(greedy)]
    if not work[2] and method>0:
        refined=walk(greedy,2,peaks,links,unary,penalty,roots,parents,offset,cache,work,limit,inc,value)
        best=refined
        if not work[2] and method==2:
            alternate=empty.copy()
            for j in range(n):
                if unary[j]<=1e-10:continue
                old=-1
                for i in range(n):
                    if alternate[i] and peaks[i]==peaks[j]:old=i;break
                if old==-1 or unary[j]>unary[old]+1e-10:
                    if old>=0:alternate[old]=False
                    alternate[j]=True
            alternate=walk(alternate,1,peaks,links,unary,penalty,roots,parents,offset,cache,work,limit,inc,value)
            if not work[2]:alternate=walk(alternate,2,peaks,links,unary,penalty,roots,parents,offset,cache,work,limit,inc,value)
            if not work[2]:
                if better(alternate,cache[key_of(alternate)],best,cache[key_of(best)]):best=alternate
                walk(best,3,peaks,links,unary,penalty,roots,parents,offset,cache,work,limit,inc,value)
    return inc,value[0],work,complete,reference


def solve_fast(graph,method,kappa=.5,lambda_m=.5,limit=100000,expected_hash=None):
    p=Problem(graph,kappa,lambda_m,expected_hash)
    if len(graph.nodes)>2048 or limit<1:raise ValueError('compiled resource contract')
    if method not in ('greedy','greedy_swap','voracity'):raise ValueError('unknown method')
    index={n.id:i for i,n in enumerate(graph.nodes)}
    parents=np.array([index[q] for n in graph.nodes for q in n.parents],np.int64)
    offset=np.r_[0,np.cumsum([len(n.parents) for n in graph.nodes])].astype(np.int64)
    peaks=np.array([n.peak for n in graph.nodes],np.int64);roots=np.array([n.root for n in graph.nodes],bool)
    unary=np.array([p.unary(n) for n in graph.nodes]);penalty=np.array([kappa*graph.weights[n.peak] for n in graph.nodes])
    selected,value,work,complete,reference=execute(peaks,roots,parents,offset,unary,penalty,
        ('greedy','greedy_swap','voracity').index(method),limit)
    a=tuple(n.id for n,take in zip(graph.nodes,selected) if take)
    if abs(p.score(a)-value)>1e-10:raise ValueError('compiled score does not match independent ledger')
    return dict(method=method,assignment=a,score=float(value),evaluations=int(work[0]),cache_hits=int(work[1]),
                budget_exhausted=bool(work[2]),greedy_complete=bool(complete),greedy_score=float(reference) if complete else None,
                graph_sha256=graph.digest,work_limit=limit,kappa=kappa,lambda_m=lambda_m)
