"""Exact low-vertex partitions, maximal covers and clausewise face dimensions."""
from collections import Counter, deque
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import importlib.util


def cases():
    path = Path(__file__).resolve().parents[1]/"joint-support"/"run.py"
    spec = importlib.util.spec_from_file_location("joint",path)
    src = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(src)
    yield "positive",3,[(1,2,3)]
    for name,n,F,*_ in src.cases():
        if name in ("mixed","joint9") or name.isdigit():
            yield name,n,F


def bits(x):
    while x:
        b = x & -x
        yield b
        x ^= b


def subsets(mask):
    m = mask
    while True:
        yield m
        if not m:
            return
        m = (m-1)&mask


def partitions(low,n):
    labels = {}
    for root in sorted(low):
        if root in labels:
            continue
        labels[root] = root
        queue = deque([root])
        while queue:
            x = queue.popleft()
            for i in range(n):
                y = x^(1<<i)
                if y in low and y not in labels:
                    labels[y] = root
                    queue.append(y)
    return labels


def covers(low,n,clauses,k):
    # A face is (positive fixed bits, free bits). Dropping a fixed bit
    # never increases the number of guaranteed clauses.
    full = (1<<n)-1
    seen, maximal = set(), []
    def visit(a,u):
        if (a,u) in seen:
            return
        seen.add((a,u))
        top = True
        for b in bits(full^u):
            w = u|b
            z = a&~b
            if sum(not ((z^fail)&mask&~w) for mask,fail in clauses)<=k:
                top = False
                visit(z,w)
        if top:
            maximal.append((a,u))
    for a in sorted(low):
        visit(a,0)
    return maximal


def projected(faces,low):
    # Two disjoint union-find structures, one per adjacency rule.
    parents = [list(range(len(faces))) for _ in range(2)]
    def root(p,i):
        while p[i]!=i:
            p[i] = p[p[i]]
            i = p[i]
        return i
    def join(p,i,j):
        p[root(p,i)] = root(p,j)
    for i,(a,u) in enumerate(faces):
        for j in range(i):
            b,v = faces[j]
            conflict = ((a^b)&~(u|v)).bit_count()
            if conflict<=1:
                join(parents[1],i,j)
                if not conflict:
                    join(parents[0],i,j)
    labels = []
    for p in parents:
        groups = {}
        for i,(a,u) in enumerate(faces):
            group = groups.setdefault(root(p,i),set())
            group.update(a|z for z in subsets(u))
        assert set().union(*groups.values())==low
        assert sum(map(len,groups.values()))==len(low)
        labels.append({x:min(g) for g in groups.values() for x in g})
    return labels


def maximum(a,pivot,occ,clauses):
    available = occ & ~pivot
    forbidden = set()
    for mask,fail in clauses:
        t = (a^fail)&mask
        if not t or not (t^(mask&pivot)):
            available &= ~mask
        else:
            forbidden.add(t&~pivot)
    forbidden = sorted(forbidden,key=int.bit_count)
    @lru_cache(None)
    def branch(s):
        for f in forbidden:
            if f&s==f:
                return max((branch(s^b) for b in bits(f)),key=int.bit_count)
        return s
    answer = branch(available)
    # Check that the memoized recursion certifies the maximum, not just feasibility.
    @lru_cache(None)
    def audit(s):
        f = next((t for t in forbidden if s&t==t),0)
        bound = max(audit(s^b) for b in bits(f)) if f else s.bit_count()
        assert branch(s).bit_count()==bound
        return bound
    assert audit(available)==answer.bit_count()
    return answer


def measure(name,n,F):
    masks = [(sum(1<<(abs(i)-1) for i in c),sum(1<<(-i-1) for i in c if i<0)) for c in F]
    occ = 0
    for mask,_ in masks:
        occ |= mask
    fails = [tuple(i for i,(m,f) in enumerate(masks) if not (x^f)&m)
             for x in range(1<<n)]
    levels = []
    faces = []
    for k in range(2 if name=="joint9" else 3):
        low = {x for x,bad in enumerate(fails) if len(bad)<=k}
        direct = partitions(low,n)
        cubes = covers(low,n,masks,k)
        intersect,one = projected(cubes,low)
        assert one==direct
        if not k:
            assert intersect==direct
        count = len(set(direct.values()))
        if name in ("mixed","joint9"):
            assert count==(2 if k==0 else 1)
        if name=="mixed" and k==1:
            assert intersect!=direct
        levels.append(dict(k=k,vertices=len(low),cubes=len(cubes),components=count,
                           intersection=len(set(intersect.values())),same=intersect==direct))
    limit = levels[-1]["k"]
    low = {x for x,bad in enumerate(fails) if len(bad)<=limit}
    for a in sorted(low):
        for pivot in [0]+[b for b in bits((1<<n)-1) if a^b in low and not a&b]:
            free = maximum(a,pivot,occ,masks)
            for z in subsets(free):
                assert fails[a^z]==fails[a] and fails[a^pivot^z]==fails[a^pivot]
            if n<=12:
                # Directly test all candidate subsets of occurring variables.
                def feasible(s):
                    for mask,f in masks:
                        t = (a^f)&mask
                        if not t or not (t^(mask&pivot)):
                            if mask&s:
                                return False
                        elif not t&~(s|pivot):
                            return False
                    return True
                assert max(s.bit_count() for s in subsets(occ&~pivot) if feasible(s))==free.bit_count()
            faces.append((a,pivot,free))
    hist = [dict(sorted(Counter(u.bit_count() for a,b,u in faces if bool(b)==edge).items()))
            for edge in (False,True)]
    return dict(name=name,n=n,levels=levels,hist=hist),faces
