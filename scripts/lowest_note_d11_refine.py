"""Refinement test of the D.11 shell budget: one square subdivided n x n (2+1 dimensions, Kogut-Susskind weights).

Builds the gauge-fixed chord model automatically from a graph, its faces and ANY spanning tree:
  loop of chord c = (u -> v): tree path root -> u, the chord, tree path v -> root;
  a tree link met on the outgoing part forward/backward gives +L_c / -L_c, on the return part +R_c / -R_c;
  each face's holonomy at the tree representative is the word of chords along its boundary.
Uniform weights (every link a = 1, every face b = 2) are the Kogut-Susskind Hamiltonian in units of 1/(spacing); at fixed
physical size L = 1 and 2+1-dimensional coupling g^2, z^2 is proportional to g^2/n, so the physical lowest singlet gap is
  G_phys = n G0_lat(n) + g^2 Delta_lat(n) + ...        (Delta_lat = second-order coefficient in lattice units per z^2),
and the drop contributed by refinement shell n -> n' is the change of Delta_lat. Second order uses the validated engine
in lowest_note_d11_pert.py (exact as z -> 0).
Usage: python3 -I lowest_note_d11_refine.py check | grid N | fit LOG
"""
import sys, math, itertools
import numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import lowest_note_d11_pert as P

def grid(n):
    V = [(i, j) for i in range(n + 1) for j in range(n + 1)]
    links = [((i, j), (i + 1, j)) for j in range(n + 1) for i in range(n)] + [((i, j), (i, j + 1)) for i in range(n + 1) for j in range(n)]
    faces = [[(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)] for i in range(n) for j in range(n)]
    return V, links, faces

def comb_tree(n):
    return {((i, j), (i + 1, j)) for j in range(n + 1) for i in range(n)} | {((0, j), (0, j + 1)) for j in range(n)}

def bfs_tree(V, links, root):
    adj = {v: [] for v in V}
    for (a, b) in links: adj[a].append((b, (a, b))); adj[b].append((a, (a, b)))
    seen = {root}; tree = set(); frontier = [root]
    while frontier:
        nxt = []
        for v in frontier:
            for (w, l) in adj[v]:
                if w not in seen: seen.add(w); tree.add(l); nxt.append(w)
        frontier = nxt
    return tree

def chord_model(V, links, faces, tree, root, a=1.0, b=2.0):
    adj = {v: [] for v in V}
    for l in tree:
        x, y = l; adj[x].append((y, l, +1)); adj[y].append((x, l, -1))
    path = {root: []}; stack = [root]                       # path[v] = [(link, +1 forward / -1 backward)] from root to v
    while stack:
        v = stack.pop()
        for (w, l, d) in adj[v]:
            if w not in path: path[w] = path[v] + [(l, d)]; stack.append(w)
    chords = [l for l in links if l not in tree]; cid = {l: k for k, l in enumerate(chords)}
    gen = {l: [] for l in links}
    for k, (u, v) in enumerate(chords):
        gen[(u, v)].append((k, "R", 1))                      # the chord itself: right translation of its own loop
        for (l, d) in path[u]: gen[l].append((k, "L", d))    # outgoing: forward +L, backward -L
        for (l, d) in path[v]: gen[l].append((k, "R", -d))   # return path is reversed: forward on path[v] = backward on loop
    edges = [(a, gen[l]) for l in links if gen[l]]
    fw = []
    for f in faces:
        word = []
        for s in range(len(f)):
            x, y = f[s], f[(s + 1) % len(f)]
            if (x, y) in cid: word.append((cid[(x, y)], 1))
            elif (y, x) in cid: word.append((cid[(y, x)], -1))
        fw.append((b, word))
    return dict(m=len(chords), edges=edges, faces=fw)

def lowest(name, M, Nmax):
    P.MODELS[name] = M
    B = P.build(name, Nmax); om = np.round(B["om"], 10)
    g0, _ = P.second_order(B, 0.0)
    freqs = sorted(set(om.tolist())); w1 = freqs[0]
    ev, _ = P.second_order(B, round(2 * w1, 9))
    return freqs, 2 * w1, ev - g0[0], len(B["basis"])

def check():
    for n in (1, 2):
        V, links, faces = grid(n)
        trees = {"comb": (comb_tree(n), (0, 0)), "bfs from a corner": (bfs_tree(V, links, (0, 0)), (0, 0)),
                 "bfs from the far corner": (bfs_tree(V, links, (n, n)), (n, n))}
        if n == 2: trees["bfs from the centre"] = (bfs_tree(V, links, (1, 1)), (1, 1))
        for label, (tr, root) in trees.items():
            M = chord_model(V, links, faces, tr, root)
            fr, G0, d, D = lowest(f"grid{n}-{label}", M, 6 if n == 1 else 6)
            print(f"n={n}, tree {label:24s}: chords {M['m']}, free frequencies {np.round(fr, 6).tolist()[:4]}..., "
                  f"lowest singlet gap {G0:.6f}, second-order shift {np.round(d, 6).tolist()}", flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "check": check()
    elif sys.argv[1] == "grid":
        n = int(sys.argv[2]); V, links, faces = grid(n)
        M = chord_model(V, links, faces, comb_tree(n), (0, 0))
        fr, G0, d, D = lowest(f"grid{n}", M, int(sys.argv[3]) if len(sys.argv) > 3 else 6)
        print(f"n={n}: free {np.round(fr, 6).tolist()}, G0 = {G0:.6f}, Delta = {np.round(d, 6).tolist()} (Fock dim {D})")

def fit(logfile):
    """Rate of the refinement increments from the log of `lowest_note_d11_pert2.py grid N` runs."""
    import re
    rows = []
    for line in open(logfile):
        m = re.match(r"n=(\d+): modes \d+, lowest free frequency ([\d.]+), lowest singlet gap ([\d.]+), second-order shift ([+-][\d.]+)", line)
        if m: rows.append((int(m.group(1)), float(m.group(3)), float(m.group(4))))
    n = np.array([r[0] for r in rows]); G0 = np.array([r[1] for r in rows]); D = np.array([r[2] for r in rows])
    print(" n   n*G0     Delta(n)    increment")
    for i in range(len(n)):
        print(f"{n[i]:2d}  {n[i] * G0[i]:7.4f}  {D[i]:+.6f}   " + (f"{D[i] - D[i - 1]:+.6f}" if i else ""))
    sel = n >= 4
    for p in (1.0, 1.5, 2.0):
        A = np.vstack([np.ones(sel.sum()), n[sel] ** -p, n[sel] ** -(p + 1)]).T
        c, *_ = np.linalg.lstsq(A, D[sel], rcond=None)
        print(f"fit D_inf + a n^-{p:g} + b n^-{p + 1:g} (n >= 4): D_inf = {c[0]:+.5f}, a = {c[1]:+.4f}, b = {c[2]:+.4f}, "
              f"rms {math.sqrt(np.mean((A @ c - D[sel]) ** 2)):.1e}")
    inc = np.diff(D); nm = n[1:]; ok = nm >= 4
    print(f"log-log slope of the increments (n >= 4, at midpoints): {np.polyfit(np.log(nm[ok] - 0.5), np.log(inc[ok]), 1)[0]:.3f}")
    for a, b in ((1, 2), (2, 4), (4, 8), (3, 6), (5, 10)):
        if a in n and b in n: print(f"shell {a} -> {b}: change of Delta {D[list(n).index(b)] - D[list(n).index(a)]:+.6f}")

if __name__ == "__main__" and sys.argv[1] == "fit": fit(sys.argv[2])
