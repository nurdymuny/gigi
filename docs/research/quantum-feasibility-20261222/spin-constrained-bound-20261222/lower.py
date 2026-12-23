"""Numerical SDP proposals; exact integer feasibility and rational dual values."""
from fractions import Fraction as F
from itertools import combinations
from time import perf_counter
import math

import cvxpy as cp
import numpy as np
import scipy.linalg as la
from scipy.sparse import coo_matrix
from exact import pd_minors

D=1<<24


def constraints(n,cuts):
    out=[]
    for i,j in combinations(range(n),2):
        out.append(([(i,j,1)],F(-3)))
        out.append(([(i,j,-1)],F(-1)))
    for i,j,k in combinations(range(n),3):
        out.append(([(i,j,1),(i,k,1),(j,k,1)],F(-3)))
    for c in cuts:
        out.append((c["coefficients"],F(c["lower_num"],c["lower_den"])))
    return out


def residual(case,ineq,y,eta,lam):
    n=case["n"];r=np.full((n,n),-2*eta,dtype=object)
    for a,b,j in case["edges"]:r[a,b]+=D*j;r[b,a]+=D*j
    for i,v in enumerate(y):r[i,i]-=2*v
    for (coeff,_),v in zip(ineq,lam):
        if v:
            for a,b,c in coeff:r[a,b]-=c*v;r[b,a]-=c*v
    return r


def compress(r):
    return r[:-1,:-1]-r[:-1,-1,None]-r[None,-1,:-1]+r[-1,-1]


def bound_value(y,eta,lam,ineq,tau):
    return F(3*sum(y)+tau*eta,D)+sum(F(v,D)*b for v,(_,b) in zip(lam,ineq))


def repair(case,ineq,yf,etaf,lf,mode,s):
    start=perf_counter();n=case["n"]
    y=[int(round(float(v)*D)) for v in yf]
    eta=int(round(float(etaf)*D))
    lam=[max(0,int(round(float(v)*D))) for v in lf]
    assert mode=="positive" or eta==0
    tau=0 if s is None else 4*s*(s+1)
    r=residual(case,ineq,y,eta,lam)
    base=compress(r) if mode=="singlet" else r
    minimum=float(la.eigvalsh(np.asarray(base,dtype=float),subset_by_index=(0,0))[0])
    delta=max(1,math.ceil(-minimum/2)+2)
    while True:
        shifted=r+2*delta*np.eye(n,dtype=object)
        cert=compress(shifted) if mode=="singlet" else shifted
        minors=pd_minors(cert)
        if minors is not None:break
        delta*=2
        if delta>2**40:
            # Exact strictly diagonally dominant symmetric full residual.
            delta=max(delta,1+max((sum(abs(int(r[i,j])) for j in range(n) if j!=i)-int(r[i,i]))//2 for i in range(n)))
    y=[v-delta for v in y]
    L=bound_value(y,eta,lam,ineq,tau)
    return dict(lower=str(L),dual_y=y,dual_eta=eta,dual_lambda=lam,denominator=D,
                repair_delta=delta,repair_energy_loss=str(F(3*n*delta,D)),
                leading_minors=[str(x) for x in minors],repair_seconds=perf_counter()-start)


class Model:
    def __init__(self,case,cuts,mode):
        t=perf_counter();n=case["n"];self.case=case;self.mode=mode;self.ineq=constraints(n,cuts)
        self.y=cp.Variable(n);self.lam=cp.Variable(len(self.ineq),nonneg=True)
        self.eta=cp.Variable() if mode=="positive" else None
        self.tau=cp.Parameter(nonneg=True) if self.eta is not None else None
        i=[];j=[];data=[]
        for l,(coeff,_) in enumerate(self.ineq):
            for a,b,c in coeff:
                i.extend((a*n+b,b*n+a));j.extend((l,l));data.extend((c/2,c/2))
        mat=coo_matrix((data,(i,j)),shape=(n*n,len(self.ineq))).tocsc()
        C=np.zeros((n,n))
        for a,b,w in case["edges"]:C[a,b]=C[b,a]=w/2
        K=C-cp.diag(self.y)-cp.reshape(mat@self.lam,(n,n),order="C")
        objective=3*cp.sum(self.y)+np.array([float(beta) for _,beta in self.ineq])@self.lam
        if mode=="positive":
            K=K-self.eta*np.ones((n,n));objective=objective+self.tau*self.eta
        if mode=="singlet":
            B=np.vstack((np.eye(n-1),-np.ones((1,n-1))))
            K=B.T@K@B
        self.problem=cp.Problem(cp.Maximize(objective),[K>>0])
        self.setup_seconds=perf_counter()-t

    def solve(self,s):
        t=perf_counter()
        if self.tau is not None:self.tau.value=4*s*(s+1)
        attempts=[];proposed=None
        for solver,opts in (("CLARABEL",dict(tol_gap_abs=1e-8,tol_gap_rel=1e-8,tol_feas=1e-8,max_iter=200)),
                            ("SCS",dict(eps=1e-6,max_iters=20000))):
            a=perf_counter()
            try:
                value=self.problem.solve(solver=solver,warm_start=False,verbose=False,**opts)
                status=self.problem.status
                attempts.append(dict(solver=solver,status=status,seconds=perf_counter()-a,
                                     iterations=self.problem.solver_stats.num_iters,
                                     value=float(value) if value is not None and np.isfinite(value) else None))
                if status not in (cp.OPTIMAL,cp.OPTIMAL_INACCURATE) or value is None or not np.isfinite(value):continue
                y=np.asarray(self.y.value,dtype=float);lam=np.asarray(self.lam.value,dtype=float)
                eta=0. if self.eta is None else float(self.eta.value)
                if np.all(np.isfinite(y)) and np.all(np.isfinite(lam)) and np.isfinite(eta):
                    proposed=(float(value),y,eta,lam);break
            except Exception as e:
                attempts.append(dict(solver=solver,status="exception",exception=type(e).__name__,seconds=perf_counter()-a))
        solve_seconds=perf_counter()-t
        if proposed is None:
            return dict(status="refused",lower=None,attempts=attempts,solve_seconds=solve_seconds,mode=self.mode,s=s)
        value,y,eta,lam=proposed
        cert=repair(self.case,self.ineq,y,eta,lam,self.mode,s)
        return dict(status="certified",proposal=value,proposal_minus_certified=value-float(F(cert["lower"])),
                    attempts=attempts,solve_seconds=solve_seconds,mode=self.mode,s=s,**cert)


def lower_study(case,cuts):
    n=case["n"];k=n//2;models={};result={}
    for label,local in (("plain",[]),("local",cuts)):
        for mode in ("global","singlet","positive"):
            models[label,mode]=Model(case,local,mode)
        global_model=models[label,"global"]
        result["global-"+label]=global_model.solve(None)
        records={}
        for s in range(k-1):
            records[str(s)]=models[label,"singlet" if s==0 else "positive"].solve(s)
        result["spin-"+label]=records
    return dict(records=result,setup_seconds=sum(m.setup_seconds for m in models.values()),
                constraints={"plain":len(models["plain","global"].ineq),"local":len(models["local","global"].ineq)})
