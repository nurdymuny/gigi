"""Sparse explicit RDM dual with exact integer residual repair."""
from fractions import Fraction as F
from itertools import combinations
from time import perf_counter
import math
import cvxpy as cp
import numpy as np
import scipy.linalg as la
from scipy.sparse import coo_matrix

from rdm_maps import maps,windows,overlaps,observables,allowed,pair_adjoints,overlap_adjoints
from lower import constraints,compress,D
from exact import pd_minors


class Block:
    def __init__(self,key,dim,den,constant=None,metric=None):
        self.key=key;self.d=dim;self.den=den;self.metric=metric
        self.constant=np.zeros((dim,dim),dtype=np.int64) if constant is None else constant
        self.row=[];self.col=[];self.data=[]
    def entry(self,i,j,var,value):
        if value:
            self.row.append(i*self.d+j);self.col.append(var);self.data.append(int(value))
    def matrix(self,var,a,sign=1):
        for i,j in zip(*np.nonzero(a)):self.entry(int(i),int(j),var,sign*int(a[i,j]))
    def finish(self,count):
        self.row=np.array(self.row,dtype=np.int64)
        self.col=np.array(self.col,dtype=np.int64)
        self.data=np.array(self.data,dtype=np.int64)
        self.numeric=coo_matrix((self.data.astype(float)/self.den,(self.row,self.col)),
                                shape=(self.d*self.d,count)).tocsc()
    def expression(self,x):
        return cp.reshape(self.constant.ravel().astype(float)/self.den+self.numeric@x,(self.d,self.d),order="C")
    def exact(self,theta):
        out=self.constant.ravel().astype(object)*D
        values=self.data.astype(object)*theta[self.col]
        np.add.at(out,self.row,values)
        return out.reshape(self.d,self.d)


class Layout:
    def __init__(self,case,cuts,spin,overlap):
        n=case["n"];self.case=case;self.n=n;self.spin=spin;self.overlap=overlap;self.win=windows(n)
        self.labels=[];self.objective=[];self.nonnegative=[];self.y=[];self.a=[]
        self.blocks={};self.local_p=allowed(n,spin)
        assert self.local_p
        C=np.zeros((n,n),dtype=np.int64)
        for a,b,j in case["edges"]:C[a,b]=C[b,a]=j
        X=Block("X",n,2,C);self.blocks["X"]=X
        for i in range(n):
            q=self.var(f"y:{i}",F(3));self.y.append(q);X.entry(i,i,q,-2)
        if spin is not None and spin>0:
            q=self.var("eta",F(4*spin*(spin+1)))
            X.matrix(q,-2*np.ones((n,n),dtype=np.int64))
        for l,(coef,beta) in enumerate(constraints(n,cuts)):
            q=self.var(f"lambda:{l}",beta,True)
            for a,b,c in coef:X.entry(a,b,q,-c);X.entry(b,a,q,-c)
        for i,w in enumerate(self.win):
            a=self.var(f"trace:{i}",F(1));self.a.append(a)
            for p in self.local_p:
                m=maps(6)[p];key=f"w{i}:p{p}"
                block=Block(key,m.d,m.den,metric=m.metric);block.matrix(a,m.metric,-1)
                self.blocks[key]=block
            for l,r in combinations(range(6),2):
                q=self.var(f"pair:{i}:{l}:{r}",F(0))
                X.entry(w[l],w[r],q,-1);X.entry(w[r],w[l],q,-1)
                adj=pair_adjoints(l,r)
                for p in self.local_p:self.blocks[f"w{i}:p{p}"].matrix(q,adj[p])
        self.overlap_count=0
        if overlap:
            for a,b,L in overlaps(self.win):
                posA=tuple(self.win[a].index(v) for v in L);posB=tuple(self.win[b].index(v) for v in L)
                for idx,_ in enumerate(observables(len(L))):
                    q=self.var(f"overlap:{a}:{b}:{','.join(map(str,L))}:{idx}",F(0));self.overlap_count+=1
                    left=overlap_adjoints(posA,idx);right=overlap_adjoints(posB,idx)
                    for p in self.local_p:
                        self.blocks[f"w{a}:p{p}"].matrix(q,left[p],-1)
                        self.blocks[f"w{b}:p{p}"].matrix(q,right[p],1)
        for block in self.blocks.values():block.finish(len(self.labels))

    def var(self,label,beta,nonneg=False):
        k=len(self.labels);self.labels.append(label);self.objective.append(beta)
        if nonneg:self.nonnegative.append(k)
        return k


def repair(layout,proposal):
    start=perf_counter()
    theta=np.array([int(round(float(x)*D)) for x in proposal],dtype=object)
    for j in layout.nonnegative:theta[j]=max(0,theta[j])
    before=sum(F(int(x),D)*b for x,b in zip(theta,layout.objective))
    global_block=layout.blocks["X"];r=global_block.exact(theta)
    base=compress(r) if layout.spin==0 else r
    smallest=float(la.eigvalsh(np.asarray(base,float),subset_by_index=(0,0))[0])
    shift=max(1,math.ceil(-smallest/2)+2)
    I=np.eye(layout.n,dtype=object)
    while True:
        cert=compress(r+2*shift*I) if layout.spin==0 else r+2*shift*I
        good=pd_minors(cert)
        if good is not None:break
        shift*=2
    for i in layout.y:theta[i]-=shift
    proofs={"X":[str(m) for m in good]};shifts=[]
    for w,a in enumerate(layout.a):
        candidates=[]
        for p in layout.local_p:
            block=layout.blocks[f"w{w}:p{p}"]
            r=block.exact(theta)
            ev=float(la.eigvalsh(np.asarray(r,float),np.asarray(block.metric,float),subset_by_index=(0,0))[0])
            candidates.append((block,r,ev))
        delta=max(1,max(math.ceil(-ev)+2 for _,_,ev in candidates))
        while True:
            checks=[pd_minors(r+delta*block.metric.astype(object)) for block,r,_ in candidates]
            if all(m is not None for m in checks):break
            delta*=2
        theta[a]-=delta;shifts.append(delta)
        for (block,_,_),minors in zip(candidates,checks):proofs[block.key]=[str(m) for m in minors]
    after=sum(F(int(x),D)*b for x,b in zip(theta,layout.objective))
    assert before-after==F(3*layout.n*shift+sum(shifts),D)
    return dict(lower=str(after),rounded_before_repair=str(before),repair_loss=str(before-after),
                dual=[int(x) for x in theta],global_shift=shift,local_trace_shifts=shifts,
                denominator=D,principal_minors=proofs,repair_seconds=perf_counter()-start)


def solve(case,cuts,spin,overlap):
    t=perf_counter();layout=Layout(case,cuts,spin,overlap)
    x=cp.Variable(len(layout.labels));con=[x[layout.nonnegative]>=0]
    for name,block in layout.blocks.items():
        K=block.expression(x)
        if name=="X" and spin==0:
            B=np.vstack((np.eye(case["n"]-1),-np.ones((1,case["n"]-1))))
            K=B.T@K@B
        con.append(K>>0)
    problem=cp.Problem(cp.Maximize(np.array(list(map(float,layout.objective)))@x),con)
    setup_seconds=perf_counter()-t
    attempts=[];proposal=None;t=perf_counter()
    for solver,opts in (("CLARABEL",dict(tol_gap_abs=1e-8,tol_gap_rel=1e-8,tol_feas=1e-8,max_iter=150)),
                        ("SCS",dict(eps=1e-6,max_iters=15000))):
        start=perf_counter()
        try:
            value=problem.solve(solver=solver,warm_start=False,verbose=False,**opts)
            status=problem.status
            attempts.append(dict(solver=solver,status=status,seconds=perf_counter()-start,
                                 iterations=problem.solver_stats.num_iters,
                                 proposal=float(value) if value is not None and np.isfinite(value) else None))
            if status in (cp.OPTIMAL,cp.OPTIMAL_INACCURATE) and value is not None and np.isfinite(value) and x.value is not None:
                theta=np.asarray(x.value,dtype=float)
                if np.all(np.isfinite(theta)):
                    proposal=(float(value),theta);break
        except Exception as e:
            attempts.append(dict(solver=solver,status="exception",exception=type(e).__name__,seconds=perf_counter()-start))
    record=dict(spin=spin,overlap=overlap,allowed_p=layout.local_p,
                variables=len(layout.labels),blocks={k:b.d for k,b in layout.blocks.items()},
                overlap_equalities=layout.overlap_count,setup_seconds=setup_seconds,
                solve_seconds=perf_counter()-t,attempts=attempts,labels=layout.labels)
    if proposal is None:return dict(**record,status="refused",lower=None)
    value,theta=proposal
    cert=repair(layout,theta)
    return dict(**record,**cert,status="certified",proposal=value,proposal_minus_certified=value-float(F(cert["lower"])))
