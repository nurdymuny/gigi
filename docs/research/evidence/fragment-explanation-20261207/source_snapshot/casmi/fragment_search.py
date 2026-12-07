"""Shared-budget search on the fragment objective; no least-squares surrogate."""
from itertools import combinations
from .fragment_score import Problem

EPS=1e-10


class Exhausted(Exception): pass


class Budget:
    def __init__(self,problem,limit):
        if limit<1: raise ValueError('positive work allowance required')
        self.problem=problem; self.limit=limit; self.cache={}; self.hits=0
    def score(self,a):
        a=tuple(sorted(a))
        if a in self.cache: self.hits+=1; return self.cache[a]
        if len(self.cache)>=self.limit: raise Exhausted()
        v=self.problem.score(a); self.cache[a]=v; return v


def better(a,va,b,vb):
    return va>vb+EPS or (abs(va-vb)<=EPS and (len(a),tuple(a))<(len(b),tuple(b)))


def retain(budget,old,new):
    return new if better(new,budget.score(new),old,budget.score(old)) else old


def greedy(budget):
    current=(); budget.score(current)
    while True:
        best=current; value=budget.score(current)
        occupied={budget.problem.nodes[i].peak for i in current}
        for n in budget.problem.graph.nodes:
            if n.peak in occupied: continue
            trial=tuple(sorted(current+(n.id,)))
            v=budget.score(trial)
            if better(trial,v,best,budget.score(best)):best=trial
        if budget.score(best)<=value+EPS:return current
        current=best


def unary_start(problem):
    by_peak={}
    for n in problem.graph.nodes:
        if problem.unary(n)<=EPS:continue
        old=by_peak.get(n.peak)
        if old is None or problem.unary(n)>problem.unary(old)+EPS:by_peak[n.peak]=n
    return tuple(sorted(n.id for n in by_peak.values()))


def improve(budget,start,kind):
    current=tuple(sorted(start)); budget.score(current)
    nodes=budget.problem.nodes
    while True:
        best=current; before=budget.score(current)
        if kind=='backward':
            proposals=(tuple(i for i in current if i!=drop) for drop in current)
        elif kind=='single':
            proposals=list(tuple(i for i in current if i!=drop) for drop in current)
            for n in budget.problem.graph.nodes:
                proposals.append(tuple(sorted(tuple(i for i in current if nodes[i].peak!=n.peak)+(n.id,))))
        elif kind=='pair':
            # Relations first; every same-graph pair remains eligible afterward.
            links=sorted({tuple(sorted((n.id,p))) for n in nodes.values() for p in n.parents})
            def pairs():
                yield from links
                linked=set(links)
                yield from (pair for pair in combinations(nodes,2) if pair not in linked)
            def trials():
                for a,b in pairs():
                    if nodes[a].peak==nodes[b].peak:continue
                    keep=tuple(i for i in current if nodes[i].peak not in (nodes[a].peak,nodes[b].peak))
                    yield tuple(sorted(keep+(a,b)))
            proposals=trials()
        else:raise ValueError('unknown search stage')
        for trial in proposals:
            v=budget.score(trial)
            if v>before+EPS and better(trial,v,best,budget.score(best)):best=trial
        if budget.score(best)<=before+EPS:return current
        current=best


def solve(graph,method,kappa=.5,lambda_m=.5,limit=100000,expected_hash=None):
    if method not in ('greedy','greedy_swap','voracity'):raise ValueError('unknown method')
    p=Problem(graph,kappa,lambda_m,expected_hash); b=Budget(p,limit)
    reference=(); trace=[]; exhausted=False; greedy_complete=False
    try:
        reference=greedy(b); greedy_complete=True; best=reference
        trace.append(dict(stage='greedy',assignment=reference,score=b.score(reference)))
        if method!='greedy':
            best=retain(b,best,improve(b,reference,'single'))
            trace.append(dict(stage='single',assignment=best,score=b.score(best)))
        if method=='voracity':
            alternate=improve(b,unary_start(p),'backward')
            trace.append(dict(stage='backward',assignment=alternate,score=b.score(alternate)))
            alternate=improve(b,alternate,'single'); best=retain(b,best,alternate)
            best=retain(b,best,improve(b,best,'pair'))
            trace.append(dict(stage='pair',assignment=best,score=b.score(best)))
    except Exhausted:exhausted=True
    # Every evaluated feasible assignment is a valid incumbent, including a
    # strict improvement encountered just before the work ceiling.
    best=()
    for a,v in b.cache.items():
        if better(a,v,best,b.cache[best]):best=a
    return dict(method=method,assignment=best,score=p.score(best),graph_sha256=graph.digest,
                kappa=kappa,lambda_m=lambda_m,work_limit=limit,evaluations=len(b.cache),cache_hits=b.hits,
                budget_exhausted=exhausted,greedy_complete=greedy_complete,
                greedy_score=p.score(reference) if greedy_complete else None,trace=trace,ledger=p.ledger(best))
