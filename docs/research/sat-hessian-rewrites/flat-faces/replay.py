"""Port the archived generator and the endpoint search, not the later path search."""
from pathlib import Path
from statistics import median
import re
import check


def generate(n,seed):
    mask = (1<<64)-1
    state = 0x9E3779B97F4A7C15 ^ (seed*0x2545F4914F6CDD1D & mask)
    def rnd():
        nonlocal state
        state ^= state<<13 & mask
        state ^= state>>7
        state ^= state<<17 & mask
        return state
    for _ in range(20):
        rnd()
    F = []
    occ = [[] for _ in range(2*n)]
    for i in range(21*n//5):
        vs = []
        while len(vs)<3:
            v = rnd()%n
            if v not in vs:
                vs.append(v)
        c = [2*v+rnd()%2 for v in vs]
        F.append(c)
        for l in c:
            occ[l].append(i)

    def endpoint():
        x = [rnd()%2 for _ in range(n)]
        counts = [sum(x[l//2]!=(l&1) for l in c) for c in F]
        bad = [i for i,t in enumerate(counts) if t==0]
        idx = {c:i for i,c in enumerate(bad)}
        table = [(0.9+b)**-2.06 for b in range(64)]
        for step in range(2000001):
            if not bad:
                return sum(b<<i for i,b in enumerate(x)),step
            if step==2000000:
                return None,step
            c = F[bad[rnd()%len(bad)]]
            weights = [table[min(63,sum(counts[q]==1 for q in occ[l^1]))] for l in c]
            r = ((rnd()>>11)/2**53)*sum(weights)
            j = 0
            while j<2 and r>=weights[j]:
                r -= weights[j]
                j += 1
            l = c[j]
            x[l//2] ^= 1
            for q in occ[l]:
                if not counts[q]:
                    i = idx.pop(q)
                    last = bad.pop()
                    if i<len(bad):
                        bad[i] = last
                        idx[last] = i
                counts[q] += 1
            for q in occ[l^1]:
                counts[q] -= 1
                if not counts[q]:
                    idx[q] = len(bad)
                    bad.append(q)
    signed = [[(l//2+1)*(-1 if l&1 else 1) for l in c] for c in F]
    return signed,[endpoint(),endpoint()]


def measure(n,seed):
    F,ends = generate(n,seed)
    report = dict(n=n,seed=seed,flips=[count for _,count in ends],solutions=[])
    if all(x is not None for x,c in ends):
        path = Path(__file__).resolve().parents[4]/"research"/"sat-escape-or-margin-20261224"/"logs"/"runs"
        reference = (path/f"g_r42_{n}_{seed}.txt").read_text()
        distance = (ends[0][0]^ends[1][0]).bit_count()
        assert f"{distance/n:.4f}"==re.search(r'd\(sig,tau\)/n=(\S+)',reference)[1]
        report["distance"] = distance
    occ = set()
    neighbors = [set() for _ in range(n)]
    for c in F:
        group = {abs(l)-1 for l in c}
        occ.update(group)
        for i in group:
            neighbors[i].update(group)
    for x,_ in ends:
        if x is None:
            continue
        assert not check.failed(F,x)
        free = set(range(n))
        for c in F:
            true = [abs(l)-1 for l in c if (x>>(abs(l)-1)&1)==(l>0)]
            if len(true)==1:
                free.discard(true[0])
        choices = sorted(free&occ)
        def face(pivot):
            blocked = set() if pivot is None else set(neighbors[pivot])
            u = 0
            for i in choices:
                if i not in blocked:
                    u |= 1<<i
                    blocked.update(neighbors[i])
            check.check(F,x,0 if pivot is None else 1<<pivot,u)
            return u
        V = face(None)
        edges = [face(i).bit_count() for i in sorted(free)]
        report["solutions"].append(dict(bits=hex(x),moves=len(free),occurring=len(choices),
                                        face=hex(V),dimension=V.bit_count(),
                                        edge_min=min(edges),edge_median=median(edges),edge_max=max(edges)))
    return report
