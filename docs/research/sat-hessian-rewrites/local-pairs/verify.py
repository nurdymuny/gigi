"""Replay the panel and independently check its finite claims."""
from collections import Counter
from hashlib import sha256
from itertools import chain, combinations
from pathlib import Path
import json
import z3
import run

data = Path(__file__).with_name("evidence.json").read_bytes()
doc = json.loads(data)
assert doc["z3"] == z3.get_version_string()
checks = Counter()
groups = Counter()


def numeric(F,x):
    return sum(not any(int(x[abs(i)-1]) == int(i>0) for i in c) for c in F)


def prove(*constraints):
    solver = z3.Solver()
    solver.set(timeout=5000,threads=1,random_seed=0)
    solver.add(*constraints)
    assert solver.check()==z3.unsat
    checks["unsat"]+=1


def audit(row,case):
    key,n,F,a,b = case
    assert row["id"]==key and n==row["n"] and [list(c) for c in F]==row["F"]
    assert all(len(set(map(abs,c)))==3 and all(1<=abs(i)<=n for i in c) for c in F)
    X = [z3.Bool("v%d"%j) for j in range(n)]
    clauses = [z3.Or([X[abs(i)-1] if i>0 else z3.Not(X[-i-1]) for i in c]) for c in F]
    if row["status"]=="unsat":
        prove(*clauses)
        groups[n,"unsat"]+=1
        return
    assert row["status"]=="ok"
    A,B = row["A"],row["B"]
    assert a is None or (a,b)==(A,B)
    assert all(len(s)==n and set(s)<=set("01") and numeric(F,s)==0 for s in (A,B))
    D = {i+1 for i in range(n) if A[i]!=B[i]}
    if a is None:
        prove(*clauses,z3.AtLeast(*[z3.Not(v) if bit=='1' else v
                                    for v,bit in zip(X,A)],len(D)+1))
    pairs = row["pairs"]
    support = {frozenset(map(abs,c)) for c in F}
    def near(i,j):
        return any(i in c and j in c for c in support)
    if key in ("K4","prism"):
        assert pairs==[[5*v+2,5*v+1] for v in range(n//5) if 5*v+2 in D]
    else:
        ordered = sorted({(i,j) for c in support for i in c&D for j in c-D})
        matching = []
        for i,j in ordered:
            if not any(i==u or j==v for u,v in matching):
                matching.append([i,j])
        assert matching==pairs
    assert len(set(chain.from_iterable(pairs)))==2*len(pairs)
    assert all(i in D and j not in D for i,j in pairs)
    terms = {"hamming":[[i] for i in sorted(D)]}
    if len(pairs)>=2:
        singles,others = zip(*pairs)
        terms.update(single=[[i] for i in singles],local=pairs,
                     rotated=list(zip(singles,others[1:]+others[:1])))
    assert row["contacts"]==[sum(near(*t) for t in terms.get(k,[])) for k in ("local","rotated")]
    assert terms.keys()==row["tests"].keys()
    assert sorted(row["walk"])==sorted(D)
    s = list(A)
    remaining = D.copy()
    peak = 0
    for i in row["walk"]:
        choices = {}
        for j in remaining:
            trial = s.copy()
            trial[j-1] = str(1-int(s[j-1]))
            choices[j] = numeric(F,trial)
        assert i==min(choices,key=lambda j:(choices[j],j))
        peak = max(peak,choices[i])
        s[i-1]=B[i-1]
        remaining.remove(i)
    assert "".join(s)==B
    results = []
    for label,T in terms.items():
        k,x = row["tests"][label]
        assert x and len(x)==n and set(x)<=set("01") and 0<=k<=peak and numeric(F,x)==k
        assert sum(sum(A[i-1]!=x[i-1] for i in t)%2 for t in T)==len(T)//2
        checks["slice_witness"]+=1
        if k:
            # Check the entire excluded range in a single query using cardinality gates.
            votes = [z3.Xor(X[t[0]-1],X[t[1]-1]) if len(t)==2 else X[t[0]-1] for t in T]
            votes = [z3.Not(v) if sum(int(A[i-1]) for i in t)%2 else v for t,v in zip(T,votes)]
            prove(z3.AtMost(*votes,len(T)//2),z3.AtLeast(*votes,len(T)//2),
                  z3.AtLeast(*clauses,len(F)-k+1))
        results.append(k)
    groups[n,tuple(results)]+=1
    print(key,len(D),len(pairs),*row["contacts"],results,peak)


for row,case in zip(doc["cases"],chain(run.controls(),run.panel()),strict=True):
    audit(row,case)
print(groups,checks,sha256(data).hexdigest())
