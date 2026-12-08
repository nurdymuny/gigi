"""Same listwise model with stable arithmetic and stationarity-checked fitting.

The gradient bound uses lambda-strong convexity in exact arithmetic; this is a
floating-point numerical acceptance check, not interval-certified arithmetic.
"""
import numpy as np
from scipy.optimize import minimize
from .rank_voracity import RankProblem as Original,Fit,WorkLimit,rank_search,accept_move


class RankProblem(Original):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._centered=self.x-np.repeat(self.x[self.starts],self.lengths,axis=0)
        self._offset=self.offset-np.repeat(self.offset[self.starts],self.lengths)
        self.certificates={}
        self.work.update(newton_steps=0,optimizer_warnings=0,stationarity_checks=0)

    def evaluate(self,theta,support=None,hessian=True):
        x=self._centered if support is None else self._centered[:,support]
        theta=np.asarray(theta,float);scores=self._offset+x@theta
        relative=scores-np.repeat(scores[self.truth],self.lengths)
        maxima=np.maximum.reduceat(relative,self.starts)
        exp=np.exp(relative-np.repeat(maxima,self.lengths));sums=np.add.reduceat(exp,self.starts)
        prob=exp/np.repeat(sums,self.lengths);n=len(self.starts)
        loss=float(np.mean(maxima+np.log(sums))+.5*self.penalty*(theta@theta))
        differences=x-np.repeat(x[self.truth],self.lengths,axis=0)
        gradient=differences.T@prob/n+self.penalty*theta
        if not hessian:return loss,gradient
        means=np.add.reduceat(prob[:,None]*x,self.starts)
        centered=x-np.repeat(means,self.lengths,axis=0)
        h=centered.T@(prob[:,None]*centered)/n+self.penalty*np.eye(x.shape[1])
        return loss,gradient,(h+h.T)/2

    def fit(self,support):
        support=tuple(sorted(set(support)))
        if any(j<0 or j>=self.x.shape[1] for j in support):raise ValueError('unknown feature')
        if support in self.cache:return self.cache[support]
        if self.work['fits']>=self.max_fits:raise WorkLimit('refit budget exhausted')
        self.work['fits']+=1
        if not support:fit=Fit((),np.zeros(0),self.evaluate(np.zeros(0),(),False)[0])
        else:
            fit,certificate=solve_support(self,support)
            self.certificates[support]=certificate
            self.work['newton_steps']+=certificate['newton_steps']
            self.work['optimizer_warnings']+=not certificate['optimizer_success']
            self.work['stationarity_checks']+=1
        self.cache[support]=fit;return fit


def solve_support(problem,support,newton_steps=64,gap_tolerance=1e-10):
    support=tuple(support)
    result=minimize(lambda t:problem.evaluate(t,support,False),np.zeros(len(support)),jac=True,method='L-BFGS-B',
                    options=dict(maxiter=500,gtol=1e-8,ftol=1e-12,maxls=40))
    theta=np.array(result.x,copy=True)
    if not np.isfinite(theta).all():theta=np.zeros(len(support))
    value,g=problem.evaluate(theta,support,False)
    if not np.isfinite(value) or not np.isfinite(g).all():theta=np.zeros(len(support));value,g=problem.evaluate(theta,support,False)
    initial_gap=float(g@g/(2*problem.penalty));taken=0
    for iteration in range(newton_steps+1):
        value,g=problem.evaluate(theta,support,False)
        gap=float(g@g/(2*problem.penalty))
        if np.isfinite(gap) and gap<=gap_tolerance:
            certificate=dict(gap_bound=gap,gradient_norm=float(np.linalg.norm(g)),strong_convexity=problem.penalty,
                             tolerance=gap_tolerance,newton_steps=taken,optimizer_success=bool(result.success),
                             optimizer_message=str(result.message),initial_gap_bound=initial_gap)
            return Fit(support,theta,float(value)),certificate
        if iteration==newton_steps:break
        _,_,h=problem.evaluate(theta,support)
        direction=-np.linalg.solve(h,g);slope=float(g@direction)
        if not np.isfinite(direction).all() or slope>=0:break
        alpha=1.;accepted=False
        for _ in range(64):
            proposed=theta+alpha*direction;new_value=problem.evaluate(proposed,support,False)[0]
            if np.isfinite(new_value) and new_value<=value+1e-4*alpha*slope+1e-14*max(1.,abs(value)):
                theta=proposed;accepted=True;taken+=1;break
            alpha*=.5
        if not accepted:break
    raise ValueError(f'listwise stationarity not verified for support {support}: gap bound {gap:.6g}, required {gap_tolerance:g}')
