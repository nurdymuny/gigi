"""Ranking-aware Voracity reference: one listwise objective for every move.

This is a new nonlinear search adapter, not the native least-squares endpoint.
Curvature proposes; exact refits decide. Work exhaustion returns the incumbent.
"""
from dataclasses import dataclass
import numpy as np
from scipy.optimize import minimize


class WorkLimit(RuntimeError):pass


@dataclass
class Fit:
    support: tuple
    coefficients: np.ndarray
    loss: float


@dataclass
class SearchResult:
    fit: Fit
    greedy: Fit
    work: dict
    complete: bool
    notes: list


class RankProblem:
    def __init__(self,x,offset,starts,truth,penalty,max_fits=1024):
        self.x=np.asarray(x,float);self.offset=np.asarray(offset,float)
        self.starts=np.asarray(starts,int);self.truth=np.asarray(truth,int);self.penalty=float(penalty)
        if self.x.ndim!=2 or not 1<=self.x.shape[1]<=64 or self.offset.shape!=(len(self.x),):
            raise ValueError('aligned rows and 1..64 measured coordinates required')
        ends=np.r_[self.starts[1:],len(self.x)]
        if not len(self.starts) or self.starts[0]!=0 or np.any(ends<=self.starts) or self.truth.shape!=self.starts.shape or np.any(self.truth<self.starts) or np.any(self.truth>=ends):
            raise ValueError('nonempty queries with one available answer each required')
        if not np.isfinite(self.x).all() or not np.isfinite(self.offset).all() or not np.isfinite(penalty) or penalty<=0:
            raise ValueError('finite measurements and positive regularization required')
        if max_fits<1:raise ValueError('positive fit budget required')
        self.lengths=ends-self.starts;self.max_fits=max_fits;self.cache={};self.work=dict(fits=0,group_trials=0,backward_steps=0,swaps=0)

    def evaluate(self,theta,support=None,hessian=True):
        x=self.x if support is None else self.x[:,support]
        theta=np.asarray(theta,float);scores=self.offset+x@theta
        maxima=np.maximum.reduceat(scores,self.starts)
        exp=np.exp(scores-np.repeat(maxima,self.lengths));sums=np.add.reduceat(exp,self.starts)
        prob=exp/np.repeat(sums,self.lengths);n=len(self.starts)
        loss=float(np.mean(maxima+np.log(sums)-scores[self.truth])+.5*self.penalty*(theta@theta))
        error=prob.copy();error[self.truth]-=1
        gradient=x.T@error/n+self.penalty*theta
        if not hessian:return loss,gradient
        means=np.add.reduceat(prob[:,None]*x,self.starts)
        h=(x.T@(prob[:,None]*x)-means.T@means)/n+self.penalty*np.eye(x.shape[1])
        return loss,gradient,(h+h.T)/2

    def fit(self,support):
        support=tuple(sorted(set(support)))
        if any(j<0 or j>=self.x.shape[1] for j in support):raise ValueError('unknown feature')
        if support in self.cache:return self.cache[support]
        if self.work['fits']>=self.max_fits:raise WorkLimit('refit budget exhausted')
        self.work['fits']+=1
        if not support:answer=Fit((),np.zeros(0),self.evaluate(np.zeros(0),(),False)[0])
        else:
            opt=minimize(lambda t:self.evaluate(t,support,False),np.zeros(len(support)),jac=True,method='L-BFGS-B',
                         options=dict(maxiter=500,gtol=1e-8,ftol=1e-12,maxls=40))
            if not opt.success or not np.isfinite(opt.fun) or not np.isfinite(opt.x).all():
                raise ValueError('listwise support refit failed: '+str(opt.message))
            answer=Fit(support,opt.x,float(opt.fun))
        self.cache[support]=answer;return answer

    def scores(self,fit):return self.offset+self.x[:,fit.support]@fit.coefficients


def accept_move(problem,incumbent,candidate):
    actual=problem.evaluate(candidate.coefficients,candidate.support,False)[0]
    old=problem.evaluate(incumbent.coefficients,incumbent.support,False)[0]
    if np.isfinite(actual) and actual < old - 1e-10:
        return Fit(candidate.support,candidate.coefficients.copy(),actual)
    return incumbent


def retain_greedy(problem,greedy,candidate):
    return accept_move(problem,greedy,candidate)


def forward(problem,budget,start=None):
    best=problem.fit(()) if start is None else start
    while len(best.support)<budget:
        candidate=best
        for j in range(problem.x.shape[1]):
            if j not in best.support:candidate=accept_move(problem,candidate,problem.fit((*best.support,j)))
        if candidate.support==best.support:break
        best=candidate
    return best


def polish(problem,start):
    best=start
    while best.support:
        candidate=best
        for old in best.support:
            rest=[j for j in best.support if j!=old]
            candidate=accept_move(problem,candidate,problem.fit(rest))
            for new in range(problem.x.shape[1]):
                if new not in best.support:candidate=accept_move(problem,candidate,problem.fit(rest+[new]))
        if candidate.support==best.support:break
        best=candidate;problem.work['swaps']+=1
    return best


def group_gain(problem,fit,group):
    theta=np.zeros(problem.x.shape[1]);theta[list(fit.support)]=fit.coefficients
    _,g,h=problem.evaluate(theta)
    new=sorted(set(group)-set(fit.support))
    if not new:return 0.
    conditional=h[np.ix_(new,new)];gradient=g[new]
    if fit.support:
        selected=list(fit.support);cross=h[np.ix_(new,selected)]
        conditional=conditional-cross@np.linalg.solve(h[np.ix_(selected,selected)],cross.T)
        gradient=gradient-cross@np.linalg.solve(h[np.ix_(selected,selected)],g[selected])
    return float(.5*gradient@np.linalg.solve(conditional+1e-10*np.eye(len(new)),gradient))


def backward(problem,budget):
    fit=problem.fit(range(problem.x.shape[1]))
    while len(fit.support)>budget:
        _,_,h=problem.evaluate(fit.coefficients,fit.support)
        if np.linalg.cond(h)>1e12:raise ValueError('backward curvature conditioning exceeds 1e12')
        inverse=np.linalg.solve(h,np.eye(len(h)))
        costs=fit.coefficients**2/np.diag(inverse)
        # Dual curvature proposes two deletions; exact refits decide which one.
        options=[]
        for j in np.argsort(costs,kind='stable')[:2]:
            options.append(problem.fit([v for i,v in enumerate(fit.support) if i!=j]))
        fit=min(options,key=lambda f:(f.loss,len(f.support),f.support));problem.work['backward_steps']+=1
    return fit


def rank_search(problem,budget,method='v2',groups=(),max_groups=8):
    if method not in ['forward','forward_swap','backward','v2','groups_only']:raise ValueError('unknown rank search method')
    if not 1<=budget<=min(4,problem.x.shape[1]):raise ValueError('budget must be 1..4 within dictionary width')
    groups=[tuple(sorted(set(g))) for g in groups]
    if any(not g or len(g)>budget or min(g)<0 or max(g)>=problem.x.shape[1] for g in groups):raise ValueError('invalid group proposal')
    incumbent=problem.fit(());greedy=incumbent;notes=[];complete=True
    try:
        greedy=forward(problem,budget);incumbent=greedy
        if method in ['forward_swap','v2','groups_only']:incumbent=polish(problem,incumbent)
        if method in ['backward','v2']:
            try:candidate=backward(problem,budget)
            except ValueError as error:
                if 'conditioning' not in str(error):raise
                notes.append(str(error))
            else:
                if method=='backward':incumbent=candidate
                else:incumbent=accept_move(problem,incumbent,polish(problem,candidate))
        if method in ['v2','groups_only']:
            for group in sorted(groups,key=lambda g:(-group_gain(problem,greedy,g),g))[:max_groups]:
                problem.work['group_trials']+=1
                candidate=forward(problem,budget,problem.fit(group))
                incumbent=accept_move(problem,incumbent,polish(problem,candidate))
    except WorkLimit as error:
        complete=False;notes.append(str(error))
        for fit in problem.cache.values():
            if len(fit.support)<=budget:incumbent=accept_move(problem,incumbent,fit)
    if method=='v2':incumbent=retain_greedy(problem,greedy,incumbent)
    return SearchResult(incumbent,greedy,problem.work.copy(),complete,notes)
