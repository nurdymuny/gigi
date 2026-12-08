"""Immutable assignment problem and common, peak-relative ancestry score."""
from dataclasses import dataclass, asdict
import hashlib
import json
import math


@dataclass(frozen=True)
class Node:
    id: str
    peak: int
    rho: float
    root: bool
    parents: tuple = ()


@dataclass(frozen=True)
class Graph:
    weights: tuple
    nodes: tuple
    provenance: str = ''

    def __post_init__(self):
        if any(not math.isfinite(w) or w < 0 for w in self.weights):
            raise ValueError('invalid peak weights')
        if self.weights and abs(sum(self.weights)-1) > 1e-8:
            raise ValueError('weights must sum to one')
        ids = [n.id for n in self.nodes]
        if ids != sorted(set(ids)):
            raise ValueError('nodes require unique sorted canonical IDs')
        lookup = {n.id:n for n in self.nodes}
        for n in self.nodes:
            if not 0 <= n.peak < len(self.weights) or not math.isfinite(n.rho) or abs(n.rho)>1+1e-8:
                raise ValueError('invalid explanation')
            for p in n.parents:
                if p not in lookup or lookup[p].peak == n.peak:
                    raise ValueError('invalid observed parent')
        pending=set(ids); done=set()
        while pending:
            ready={i for i in pending if set(lookup[i].parents)<=done}
            if not ready: raise ValueError('cyclic parent graph')
            pending-=ready; done|=ready

    @property
    def digest(self):
        return hashlib.sha256(json.dumps(asdict(self),sort_keys=True,separators=(',',':')).encode()).hexdigest()


class Problem:
    def __init__(self, graph, kappa=.5, lambda_m=.5, expected_hash=None):
        if expected_hash is not None and graph.digest != expected_hash:
            raise ValueError('shared graph hash mismatch')
        if not 0<=kappa<=1 or not 0<=lambda_m<=1:
            raise ValueError('invalid score parameters')
        self.graph=graph; self.kappa=kappa; self.lambda_m=lambda_m
        self.nodes={n.id:n for n in graph.nodes}

    def unary(self,n):
        return self.graph.weights[n.peak]*(1-self.lambda_m*n.rho*n.rho)

    def score(self,assignment):
        selected=set(assignment)
        if len(selected)!=len(assignment) or not selected<=self.nodes.keys():
            raise ValueError('invalid selected IDs')
        peaks=[self.nodes[i].peak for i in selected]
        if len(peaks)!=len(set(peaks)):
            raise ValueError('per-peak exclusivity violated')
        value=0.
        for i in sorted(selected):
            n=self.nodes[i]
            supported=n.root or bool(selected.intersection(n.parents))
            value += self.unary(n) - (0 if supported else self.kappa*self.graph.weights[n.peak])
        return value

    def ledger(self,assignment):
        value=self.score(assignment); selected=set(assignment)
        covered={n.peak for n in self.graph.nodes}
        chosen={self.nodes[i].peak for i in selected}
        supported={self.nodes[i].peak for i in selected if self.nodes[i].root or selected.intersection(self.nodes[i].parents)}
        return dict(score=value,selected_weight=sum(self.graph.weights[i] for i in chosen),
                    supported_weight=sum(self.graph.weights[i] for i in supported),
                    unmatched_weight=sum(w for i,w in enumerate(self.graph.weights) if i not in covered),
                    coverage_forgone=sum(self.graph.weights[i] for i in covered-chosen))
