"""Independent check of the doubling note's rigidity claims on its own seven recorded graphs (s = 2..8).

No new instances and no route search: the graph is rebuilt from the paper's definition, and the archived
maximum packing (how-wide/data/supplement/chains.json) is read and tested.

1. The archived paths are vertex-disjoint paths of the rebuilt graph from the entrance face to the exit face,
   and the archived cut separates; both have size 2^(s-1), so the packing is maximum.
2. First hits, the complement rule and the length histogram, recomputed here.
3. Uniqueness of the middle: build the residual graph of the archived packing (vertex-split, unit vertex
   capacities) and check that no residual cycle passes through an arc inside the middle region
   M = F_1 u ... u F_{s-1}. Then every maximum packing has the same arcs there, so the bijection from the
   first overlap to the last is the same for every maximum packing.
4. The middle linkage covers every vertex of M (nothing is left over).
"""
import json, sys, hashlib

PATH = sys.argv[1]
raw = open(PATH, 'rb').read()
print("chains.json sha256", hashlib.sha256(raw).hexdigest())
data = json.loads(raw)['chains']


def build(s):
    front, back = 1 << (2 * s), 1 << (2 * s + 1)
    X = list(range(s)); Y = list(range(s, 2 * s))
    faces = {}
    def cube(base, dirs):
        out = []
        for t in range(1 << len(dirs)):
            v = base
            for k, d in enumerate(dirs):
                if t >> k & 1: v |= 1 << d
            out.append(v)
        return out, dirs
    faces['in'] = cube(0, X)                                   # X free, Y = 0, markers 00
    for k in range(s + 1):                                     # X_1..X_k = 1, Y_{k+1..s} = 0, markers 10
        faces[k] = cube(front | ((1 << k) - 1), X[k:] + Y[:k])
    faces['out'] = cube(front | back | ((1 << s) - 1), Y)       # X = 1, Y free, markers 11
    adj = {}
    def edge(a, b):
        adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    for key, (corners, dirs) in faces.items():
        for v in corners:
            adj.setdefault(v, set())
            for d in dirs: edge(v, v ^ (1 << d))
    for v in faces['in'][0]: edge(v, v | front)                # entrance matching
    for v in faces[s][0]: edge(v, v | back)                    # exit matching
    return faces, adj


def reach_avoiding(adj, A, B, cut):
    seen = set(a for a in A if a not in cut); todo = list(seen)
    while todo:
        x = todo.pop()
        for y in adj[x]:
            if y not in seen and y not in cut: seen.add(y); todo.append(y)
    return not (seen & set(B))


def scc(nodes, out):
    """Iterative Tarjan. Returns node -> component id."""
    index, low, comp, onstack, stack = {}, {}, {}, set(), []
    counter = [0]; cid = [0]
    for root in nodes:
        if root in index: continue
        work = [(root, iter(out.get(root, ())))]
        index[root] = low[root] = counter[0]; counter[0] += 1; stack.append(root); onstack.add(root)
        while work:
            v, it = work[-1]
            advanced = False
            for w in it:
                if w not in index:
                    index[w] = low[w] = counter[0]; counter[0] += 1; stack.append(w); onstack.add(w)
                    work.append((w, iter(out.get(w, ())))); advanced = True; break
                elif w in onstack:
                    low[v] = min(low[v], index[w])
            if advanced: continue
            work.pop()
            if work: low[work[-1][0]] = min(low[work[-1][0]], low[v])
            if low[v] == index[v]:
                while True:
                    w = stack.pop(); onstack.discard(w); comp[w] = cid[0]
                    if w == v: break
                cid[0] += 1
    return comp


print("s nodes edges | paths cut valid | complement hist | middle |M| covered | middle arcs on residual cycles | outer arcs on residual cycles")
for s in range(2, 9):
    faces, adj = build(s)
    n_edges = sum(len(v) for v in adj.values()) // 2
    A, B = faces['in'][0], faces['out'][0]
    rec = data[str(s)]['full']; paths, cut = rec['paths'], set(rec['cut'])
    h = 1 << (s - 1)
    used = set()
    for p in paths:
        assert p[0] in A and p[-1] in B, "endpoint"
        assert all(q in adj[r] for r, q in zip(p, p[1:])), "edge"
        assert len(set(p)) == len(p) and not (used & set(p)), "disjoint"
        used |= set(p)
    assert len(paths) == len(cut) == h and reach_avoiding(adj, A, B, cut), "certificate"
    front = 1 << (2 * s)
    Hset = {}
    for i in range(1, s + 1):
        Hset[i] = set(faces[i - 1][0]) & set(faces[i][0]); assert len(Hset[i]) == h
    hist = [0] * s; comp_ok = 0
    for p in paths:
        hits = {i: [j for j, v in enumerate(p) if v in Hset[i]] for i in Hset}
        assert all(len(hits[i]) == 1 for i in hits), "one hit per overlap"
        j1, js = hits[1][0], hits[s][0]
        x = (p[j1] >> 1) & (h - 1); y = (p[js] >> s) & (h - 1)
        comp_ok += (x ^ y) == h - 1
        hist[(js - j1) // 2] += 1
    # residual graph of the archived packing, vertex-split; nodes ('i',v), ('o',v), 'S', 'T'
    flow_v = set(used); flow_e = set()
    for p in paths:
        for r, q in zip(p, p[1:]): flow_e.add((r, q))
    out = {}
    def arc(a, b): out.setdefault(a, []).append(b)
    for v in adj:
        if v in flow_v: arc(('o', v), ('i', v))
        else: arc(('i', v), ('o', v))
        for w in adj[v]:
            # unit capacity on edge arcs (vertex capacities already cap them at one unit, so the maximum
            # flows are the same); a used arc has only its backward residual, an unused one only forward
            if (v, w) in flow_e: arc(('i', w), ('o', v))
            else: arc(('o', v), ('i', w))
    starts = {p[0] for p in paths}; ends = {p[-1] for p in paths}
    for a in A:
        if a in starts: arc(('i', a), 'S')
        else: arc('S', ('i', a))
    for b in B:
        if b in ends: arc('T', ('o', b))
        else: arc(('o', b), 'T')
    nodes = list(out.keys()) + ['S', 'T']
    comp = scc(nodes, out)
    M = set()
    for k in range(1, s): M |= set(faces[k][0])
    bad = 0; checked = 0; obad = 0; ochecked = 0
    for a, outs in out.items():
        for b in outs:
            inside = a not in ('S', 'T') and b not in ('S', 'T') and a[1] in M and b[1] in M
            if inside:
                checked += 1; bad += comp.get(a) == comp.get(b)
            else:
                ochecked += 1; obad += comp.get(a) == comp.get(b)
    covered = len(M & used)
    print(f"{s} {len(adj)} {n_edges} | {len(paths)} {len(cut)} ok | {comp_ok}/{h} {hist} | {len(M)} {covered} | {bad} of {checked} | {obad} of {ochecked}")

print("\nthin control (all entrance matching edges removed except the one at the all-zero entrance corner): archived 1-path and 1-cut")
for s in range(2, 9):
    faces, adj = build(s)
    front = 1 << (2 * s)
    for v in faces['in'][0]:
        if v != 0: adj[v].discard(v | front); adj[v | front].discard(v)
    A, B = faces['in'][0], faces['out'][0]
    rec = data[str(s)]['thin']; paths, cut = rec['paths'], set(rec['cut'])
    used = set()
    for p in paths:
        assert p[0] in A and p[-1] in B and all(q in adj[r] for r, q in zip(p, p[1:])) and not (used & set(p))
        used |= set(p)
    ok = len(paths) == len(cut) == 1 and reach_avoiding(adj, A, B, cut)
    print(f"  s={s}: paths={len(paths)} cut={sorted(cut)} certificate {'ok' if ok else 'FAILED'}")
