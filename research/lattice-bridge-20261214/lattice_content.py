"""Lattice gauntlet A: the representation content of the 600-cell's configuration space. Builds no Hessian.

The lattice of Square 3 (docs/research/the-gauge-observer-on-the-lattice-prereg-2026-12-02.md): vertices 2I in SU(2),
undirected links {g, gh} with h in the 12-element shell N (real part phi/2), su(2)-valued link fields and gauge
parameters. Gamma = 2I x 2I acts by g -> a g b^-1, with colour rotated by Ad(b) (left action colour-blind, right action
rotating colour). This computes the character of Gamma on link fields and on gauge parameters, and from it the exact
multiplicity of every irreducible pair rho_L (x) rho_R in each.

Orientation: a link field is stored on the orientation g -> gh. When gamma maps a link onto itself with the orientation
reversed, the stored variable picks up X_{gh->g} = -Ad(U^-1) X_{g->gh}; the content is a representation invariant, so it
is computed at s = 0 (U = 1), where the reversed contribution is -tr Ad(b).
usage: python research/lattice-bridge-20261214/lattice_content.py OUT.json
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_round as SR   # noqa: E402

PHI = SR.PHI


def qinv(q):
    return (q[0], -q[1], -q[2], -q[3])


def key(q):
    return tuple(round(v, 9) + 0.0 for v in q)


def main(out):
    els = SR.binary_icosahedral()
    idx = {key(q): i for i, q in enumerate(els)}
    n = len(els)
    mul = np.array([[idx[key(SR.qmul(a, b))] for b in els] for a in els])
    inv = np.array([idx[key(qinv(a))] for a in els])
    shell = [i for i, q in enumerate(els) if abs(q[0] - PHI / 2) < 1e-9]
    assert len(shell) == 12
    edges = {}
    for g in range(n):
        for h in shell:
            gh = mul[g, h]
            e = (min(g, gh), max(g, gh))
            edges.setdefault(e, (g, gh))           # stored orientation: first seen, g -> gh
    edge_list = list(edges.values())
    assert len(edge_list) == 720
    cls = np.array([SR.class_of(q) for q in els])
    tables = SR.two_i_tables(els, 12)
    irr = {k: np.array(v) for k, v in tables["irreps"].items()}
    names = list(irr)
    chi3 = irr["3"]                               # adjoint of SU(2) restricted to 2I: colour rotation Ad(b)
    sizes = np.array(tables["sizes"])
    # characters on class pairs (a in class ca, b in class cb): average over representatives is exact (class functions)
    rep = {c: int(np.where(cls == c)[0][0]) for c in range(9)}
    chi_link = np.zeros((9, 9)); chi_gauge = np.zeros((9, 9))
    edge_set = {(min(u, v), max(u, v)): (u, v) for (u, v) in edge_list}
    for ca in range(9):
        for cb in range(9):
            a, b = rep[ca], rep[cb]
            binv = inv[b]
            act = lambda g: mul[mul[a, g], binv]           # noqa: E731
            fixed_v = sum(1 for g in range(n) if act(g) == g)
            tr_link = 0.0
            for (u, v) in edge_list:
                au, av = act(u), act(v)
                if au == u and av == v:
                    tr_link += chi3[cb]
                elif au == v and av == u:
                    tr_link -= chi3[cb]
            chi_link[ca, cb] = tr_link
            chi_gauge[ca, cb] = fixed_v * chi3[cb]
    order = 120 * 120
    weight = np.outer(sizes, sizes)
    def mults(chi):
        res = {}
        for p in names:
            for q in names:
                m = float(np.sum(weight * chi * np.outer(irr[p], irr[q])) / order)
                assert abs(m - round(m)) < 1e-8, (p, q, m)
                if round(m):
                    res[f"{p}x{q}"] = int(round(m))
        return res
    link, gauge = mults(chi_link), mults(chi_gauge)
    dim = lambda k: int(round(irr[k.split("x")[0]][0] * irr[k.split("x")[1]][0]))   # noqa: E731
    assert sum(m * dim(k) for k, m in link.items()) == 2160
    assert sum(m * dim(k) for k, m in gauge.items()) == 360
    blind = {k: m for k, m in link.items() if k not in gauge}
    meets = {k: (m, gauge[k]) for k, m in link.items() if k in gauge}
    res = dict(link=link, gauge=gauge, gauge_blind=blind, meets_gauge=meets,
               gauge_blind_dimension=sum(m * dim(k) for k, m in blind.items()))
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(dict(gauge_blind_dimension=res["gauge_blind_dimension"], n_pairs_link=len(link),
                          n_pairs_gauge=len(gauge)), indent=1))
    want = ["1x1", "1x3", "1x5", "5x1", "2x2", "3x3", "2x4s", "4sx2", "2x6", "6x2", "4sx4s", "3x5", "5x3"]
    print("pair    link copies   gauge copies   status")
    for k in want:
        print(f"{k:7s} {link.get(k, 0):5d}        {gauge.get(k, 0):5d}         "
              f"{'gauge-blind' if k in blind else ('meets gauge' if k in meets else 'absent from links')}")


if __name__ == "__main__":
    main(sys.argv[1])
