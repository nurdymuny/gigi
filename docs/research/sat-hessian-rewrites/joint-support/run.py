"""Registered exact Boolean experiment. Python 3.12, no numerical libraries."""
from collections import defaultdict, deque
from itertools import combinations, product
import json
from pathlib import Path
import random
import sys

def cases():
    n = 16
    full = (1 << n)-1
    A = [(i+1,-(1+(i+1)%n),-(1+(i+3)%n)) for i in range(n)]
    yield "A", n, A, full, 0
    for r in (0,4,9):
        C = [tuple((1+(i+o)%n)*(-1 if o==r else 1) for o in (0,4,9)) for i in range(n)]
        yield f"C{r}", n, C, full, 0
        yield f"joint{r}", n, A+C, full, 0
        if r==0:
            yield "unused_both",18,A+C,(1<<18)-1,0
            yield "unused_only",18,A+C,(1<<18)-1,full
            yield "duplicate",16,(A+C)*2,full,0
    mixed = [tuple((i+1)*s for i,s in enumerate(signs))
             for signs in product((-1,1),repeat=3) if abs(sum(signs))==1]
    yield "mixed",3,mixed,7,0
    for seed in range(631700,631712):
        rng = random.Random(seed)
        clauses = [tuple((i+1)*rng.choice((-1,1)) for i in sorted(rng.sample(range(12),3)))
                   for _ in range(50)]
        yield str(seed),12,clauses,None,None

def table(n,clauses):
    pairs = defaultdict(list)
    for j,c in enumerate(clauses):
        assert len(set(map(abs,c)))==3
        for a,b in combinations(c,2):
            pairs[tuple(sorted((abs(a),abs(b))))].append((j,1 if a*b>0 else -1))
    weights = [0]*len(clauses)
    clean = [True]*len(clauses)
    for group in pairs.values():
        coherent = len({s for _,s in group})==1
        for j,_ in group:
            weights[j] += int(coherent)
            clean[j] &= len(group)==1
    scores = [[0]*(1<<n) for _ in range(3)]
    # Enumerate the subcube on which each clause is false.
    for j,c in enumerate(clauses):
        fixed = sum(1<<(abs(l)-1) for l in c)
        false = sum(1<<(-l-1) for l in c if l<0)
        free = (1<<n)-1-fixed
        t = free
        while True:
            v = t|false
            scores[0][v] += 1
            scores[1][v] += weights[j]
            scores[2][v] += 3*int(clean[j])
            if t==0:
                break
            t = (t-1)&free
    return scores, weights, clean

def certificate(cost,n,start,goal):
    def reach(level):
        parent = [-1]*len(cost)
        parent[start] = start
        queue = deque([start])
        while queue:
            v = queue.popleft()
            for i in range(n):
                w = v^(1<<i)
                if parent[w]<0 and cost[w]<=level:
                    parent[w] = v
                    queue.append(w)
        return parent
    prior = None
    for h in range(max(cost)+1):
        parents = reach(h)
        if parents[goal]>=0:
            path = [goal]
            while path[-1]!=start:
                path.append(parents[path[-1]])
            cut = bytearray((len(cost)+7)//8)
            if prior is not None:
                for i,p in enumerate(prior):
                    if p>=0:
                        cut[i//8] |= 1<<(i%8)
            return dict(peak=h,path=path[::-1],cut=cut.hex() if h else "")
        prior = parents
    raise RuntimeError("full cube disconnected")

def solve(item):
    name,n,c,start,goal = item
    scores,weights,clean = table(n,c)
    sol = [i for i,x in enumerate(scores[0]) if not x]
    row = dict(name=name,n=n,clauses=c,solutions=len(sol),weights=weights,clean=clean)
    if start is None:
        if len(sol)<2:
            return row
        start,goal = max(combinations(sol,2),key=lambda p:(p[0]^p[1]).bit_count())
    assert start in sol and goal in sol
    row.update(start=start,goal=goal,distance=(start^goal).bit_count())
    floors = [len(c)+1]*(n+1)
    for v,h in enumerate(scores[0]):
        j = (v^start).bit_count()
        floors[j] = min(floors[j],h)
    row["layers"] = floors[:row["distance"]+1]
    row["shell"] = max(row["layers"])
    row["proofs"] = {label:certificate(score,n,start,goal)
                     for label,score in zip(("B","Bw","clean"),scores)}
    return row

def main():
    output = Path(sys.argv[1])
    rows = [solve(item) for item in cases()]
    with output.open("x",encoding="utf8",newline="\n") as f:
        json.dump(rows,f,sort_keys=True,separators=(",",":"))
        f.write("\n")
    for row in rows:
        print(row["name"],row["solutions"],row.get("distance"),row.get("shell"),
              *[p["peak"] for p in row.get("proofs",{}).values()])

if __name__=="__main__":
    main()
