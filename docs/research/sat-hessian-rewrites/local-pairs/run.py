"""Registered local-pair test. Literals are signed and one-based."""
from itertools import combinations, product
from pathlib import Path
import json
import platform
import random
import z3


def controls():
    for N in (4, 6):
        edges = list(combinations(range(4), 2)) if N == 4 else [
            (0,1),(1,2),(0,2),(3,4),(4,5),(3,5),(0,3),(1,4),(2,5)]
        triples = []
        for v in range(N):
            a,b,c,d,t = range(5*v+1,5*v+6)
            triples.extend([(a,c,t),(t,b,d)])
        for u,(v,w) in enumerate(edges,5*N+1):
            triples.extend([(5*v+1,5*w+1,u),(u,5*v+2,5*w+2)])
        F = [tuple(i*s for i,s in zip(triple,signs))
             for triple in triples for signs in product((1,-1),repeat=3)
             if signs.count(-1)%2]
        n = 5*N+len(edges)
        yield ("K4" if N==4 else "prism"),n,F,"0"*n,"01010"*N+"0"*len(edges)
    F = [(i+1,-(1+(i+1)%16),-(1+(i+3)%16)) for i in range(16)]
    F += [(i+1,1+(i+4)%16,-(1+(i+9)%16)) for i in range(16)]
    yield "joint9",16,F,"1"*16,"0"*16


def panel():
    for n in (24,32,40):
        for i in range(8):
            seed = 420000+n*10+i
            rng = random.Random(seed)
            F = [tuple(j*rng.choice((-1,1)) for j in sorted(rng.sample(range(1,n+1),3)))
                 for _ in range(21*n//5)]
            yield seed,n,F,None,None


def cost(F,x):
    return sum(all((x[abs(l)-1]=='1') != (l>0) for l in c) for c in F)


def flip(x,i):
    return x[:i-1]+str(1-int(x[i-1]))+x[i:]


def solve(X,*constraints):
    s = z3.Solver()
    s.set(timeout=5000,random_seed=0,threads=1)
    s.add(*constraints)
    status = s.check()
    if status != z3.sat:
        return str(status),None
    model = s.model()
    return "sat","".join(str(int(z3.is_true(model.eval(v,model_completion=True)))) for v in X)


def endpoints(X,fail):
    status,a = solve(X,z3.Not(z3.Or(fail)))
    if not a:
        return status,None,None
    change = [v != (bit=='1') for v,bit in zip(X,a)]
    lo,hi,b = 0,len(X)+1,a
    while lo+1<hi:
        k = (lo+hi)//2
        status,x = solve(X,z3.Not(z3.Or(fail)),z3.PbGe([(v,1) for v in change],k))
        if status=='unknown':
            return status,a,None
        if x:
            lo,b = k,x
        else:
            hi = k
    return ("ok" if lo else "singleton"),a,b


def test(X,fail,a,terms):
    votes = []
    for i,j in terms:
        v = X[i-1] != (a[i-1]=='1')
        if j:
            v = z3.Xor(v,X[j-1] != (a[j-1]=='1'))
        votes.append((v,1))
    mid = z3.PbEq(votes,len(terms)//2)
    for k in range(7):
        status,x = solve(X,mid,z3.PbLe([(v,1) for v in fail],k))
        if status!='unsat':
            return [k,x]  # k excluded levels, witness if exact
    return [7,None]


def measure(case):
    name,n,F,a,b = case
    r = dict(id=name,n=n,F=F)
    X = z3.Bools(" ".join("x%d"%i for i in range(1,n+1)))
    fail = [z3.And([X[abs(l)-1] != (l>0) for l in c]) for c in F]
    status = "ok"
    if a is None:
        status,a,b = endpoints(X,fail)
    r.update(status=status,A=a,B=b)
    if status!='ok':
        return r
    assert cost(F,a)==cost(F,b)==0
    D = {i for i in range(1,n+1) if a[i-1]!=b[i-1]}
    pairs = {tuple(sorted((abs(i),abs(j)))) for c in F for i,j in combinations(c,2)}
    P = []
    used = set()
    if name in ("K4","prism"):
        P = [(i,i-1) for i in range(2,n,5) if i in D]
    else:
        for i in sorted(D):
            for j in range(1,n+1):
                if j not in D and i not in used and j not in used and tuple(sorted((i,j))) in pairs:
                    P.append((i,j))
                    used.update((i,j))
    terms = dict(hamming=[(i,0) for i in sorted(D)])
    if len(P)>=2:
        terms.update(single=[(i,0) for i,j in P],local=P,
                     rotated=[(i,P[(k+1)%len(P)][1]) for k,(i,j) in enumerate(P)])
    r.update(pairs=P,contacts=[sum(tuple(sorted(t)) in pairs for t in terms.get(key,[]))
                               for key in ("local","rotated")])
    r["tests"] = {key:test(X,fail,a,T) for key,T in terms.items()}
    x = a
    walk = []
    while D:
        value,i = min((cost(F,flip(x,j)),j) for j in D)
        walk.append(i)
        x = flip(x,i)
        D.remove(i)
    assert x==b
    r["walk"] = walk
    return r


def main():
    assert z3.get_version_string()=="5.3.1"
    rows = []
    for group in (controls(),panel()):
        for case in group:
            r = measure(case)
            rows.append(r)
            print(r["id"],r["status"],{k:v[0] if v[1] else ">= %d"%v[0]
                                     for k,v in r.get("tests",{}).items()},flush=True)
            expected = {"K4":[0,0,4],"prism":[0,0,3],"joint9":[1]}.get(r["id"])
            if expected:
                assert [v[0] if v[1] else None for k,v in r["tests"].items()
                        if k!="rotated"]==expected
    Path(__file__).with_name("evidence.json").write_text(
        json.dumps(dict(python=platform.python_version(),z3=z3.get_version_string(),
                        cases=rows),separators=(",",":"))+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
