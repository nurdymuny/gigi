"""Checks for the midpoint-lift consistency proof (docs/research/lattice-routeB-L1-midpoint-consistency-2026-12-17.md).
They check statements of the proof; they do not replace it.

1. Lemma 1 (the edge identity), on sampled edges of all five meshes: the twisted interpolant of the midpoint-lifted
   field along an edge, computed by the Duhamel quadrature of routeB_L1 (which knows nothing of the lemma), against the
   closed form Pi_e = I + c_e J_e^2, c_e = int rho_e(t) (1 - cos((t - 1/2) vartheta_e)) dt; and the pinned lift's
   Pi_e^pin = R(vartheta_e / 2) Pi_e. Also c_e / vartheta_e^2 against the proved bound 1/8 and the limit 1/24.
2. The pinned rule's exactness, in exact integer arithmetic: for every monomial lambda^alpha of degree <= 9, the relative
   error of the binary64 rule against alpha! 3! / (|alpha| + 3)!; the degree of exactness and the binary64 floor.
3. Shape constants of the tested meshes: sigma = max h_K / rho_K, the largest Ad angle over h_K, the smallest distance
   from the origin to a cell's 3-plane.
usage: python3.11 routeB_L1_midpoint_checks.py OUT.json
"""
import itertools
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from scipy.special import roots_legendre

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1 as L                       # noqa: E402
import routeB_L1_crime as R                 # noqa: E402
import routeB_m2 as M2                      # noqa: E402
import routeB_m2c as MC                     # noqa: E402

PAIRS = M2.PAIRS
GT, GW = roots_legendre(60)
GT, GW = (GT + 1) / 2, GW / 2


def c_edge(phi, vt):
    """c_e = int_0^1 (1 - cos((t(tau) - 1/2) vt)) dtau, t(tau) the arc parameter of the chord point tau."""
    tau = GT
    t = np.arctan2(tau * np.sin(phi), 1 - tau + tau * np.cos(phi)) / phi
    return float(GW @ (1 - np.cos((t - 0.5) * vt)))


def lemma1(name, rng, n=500):
    L.S = 0.5
    C, T = R.mesh_for(name)
    bgU = C.background(0.5); adV = C.background(0.25)["adU"]
    cell_of = {}
    for ti, tet in enumerate(T):
        for i, j in PAIRS:
            cell_of.setdefault((int(tet[i]), int(tet[j])), (ti, PAIRS.index((i, j))))
    E_ = np.array(C.edges)
    worst_id = worst_pin = 0.0
    ratios = []
    for e in rng.choice(len(E_), size=min(n, len(E_)), replace=False):
        a, b = int(E_[e, 0]), int(E_[e, 1])
        ti, p = cell_of[(a, b)]
        tet = [int(v) for v in T[ti]]
        x, y = C.P[a] / np.linalg.norm(C.P[a]), C.P[b] / np.linalg.norm(C.P[b])
        Ppin = np.zeros((3, 3))
        for k in range(3):
            Y6 = np.zeros((6, 3)); Y6[p, k] = 1.0
            Ppin[:, k] = L.duhamel(R.tet_field(C, tet, Y6), x[None], y[None])[0]
        Pi = Ppin @ adV[e].T                                                   # the midpoint lift: Y = Ad(V)^T X
        om = M2.su2_log_coords(bgU["U"][e:e + 1])[0]                           # Ad(U_e) = exp([om]_x)
        vt = float(np.linalg.norm(om)); J = M2.cross_mat(om / vt)
        assert np.abs(expm(M2.cross_mat(om)) - bgU["adU"][e]).max() < 1e-12
        phi = float(np.arccos(np.clip(x @ y, -1, 1)))
        ce = c_edge(phi, vt)
        worst_id = max(worst_id, float(np.abs(Pi - (np.eye(3) + ce * J @ J)).max()))
        worst_pin = max(worst_pin, float(np.abs(Ppin - expm(0.5 * vt * J) @ Pi).max()))
        ratios.append((ce / vt ** 2, vt))
    r = np.array(ratios)
    return dict(edges=len(r), identity_max_abs=worst_id, pinned_relation_max_abs=worst_pin,
                c_over_vt2_max=float(r[:, 0].max()), c_over_vt2_min=float(r[:, 0].min()), vt_max=float(r[:, 1].max()))


def exactness():
    """Relative errors of the binary64 pinned rule on all monomials of degree <= 9, exactly."""
    Lam, W = MC.RULE
    K = 1100                                                                     # every binary64 value is n / 2^K exactly
    def to_int(v):
        fr = Fraction(float(v)); assert (fr * 2 ** K).denominator == 1
        return int(fr * 2 ** K)
    Ln = [[to_int(v) for v in row] for row in Lam]
    Wn = [to_int(v) for v in W]
    assert all(w > 0 for w in Wn), "a nonpositive weight"
    sumw = Fraction(sum(Wn), 2 ** K)
    pts = sorted(tuple(r) for r in Ln)
    sym = all(sorted(tuple(r[i] for i in perm) for r in Ln) == pts for perm in itertools.permutations(range(4)))
    pw = [[[1] + [0] * 9 for _ in range(4)] for _ in Ln]
    for i, row in enumerate(Ln):
        for v in range(4):
            acc = 1
            for k in range(1, 10):
                acc *= row[v]; pw[i][v][k] = acc
    out = {}
    for deg in range(0, 10):
        worst = Fraction(0)
        for al in itertools.product(range(deg + 1), repeat=4):
            if sum(al) != deg or (sym and list(al) != sorted(al, reverse=True)):
                continue
            num = sum(Wn[i] * pw[i][0][al[0]] * pw[i][1][al[1]] * pw[i][2][al[2]] * pw[i][3][al[3]] for i in range(len(Ln)))
            q = Fraction(num, 2 ** (K * (deg + 1)))
            exact = Fraction(math.prod(math.factorial(a) for a in al) * 6, math.factorial(deg + 3))
            worst = max(worst, abs(q / exact - 1))
        out[deg] = float(worst)
    return dict(sum_of_weights_minus_1=float(sumw - 1), weights_positive=True, exactly_symmetric=sym,
                worst_relative_error_by_degree=out)


def shapes(name):
    C, T = R.mesh_for(name)
    X = C.P[T]
    sig, dmin, vth = 0.0, 1.0, 0.0
    E_ = np.array(C.edges)
    om = M2.su2_log_coords(C.background(0.5)["U"])
    ang = np.linalg.norm(om, axis=1)
    for c0 in range(0, len(T), 20000):
        Xc = X[c0:c0 + 20000]
        E = Xc[:, 1:] - Xc[:, :1]
        G = np.einsum("tka,tla->tkl", E, E)
        vol = np.sqrt(np.linalg.det(G)) / 6
        S = 0.0
        for o in range(4):
            idx = [i for i in range(4) if i != o]
            F = Xc[:, idx[1:]] - Xc[:, idx[:1]]
            S = S + 0.5 * np.sqrt(np.linalg.det(np.einsum("tka,tla->tkl", F, F)))
        rho = 3 * vol / S
        h = np.max([np.linalg.norm(Xc[:, i] - Xc[:, j], axis=1) for i, j in PAIRS], axis=0)
        sig = max(sig, float((h / rho).max()))
        D4 = np.linalg.det(Xc)
        dmin = min(dmin, float((np.abs(D4) / (6 * vol)).min()))
        eidx = np.array([[C.eid[(int(t[i]), int(t[j]))] for i, j in PAIRS] for t in T[c0:c0 + 20000]])
        vth = max(vth, float((ang[eidx].max(1) / h).max()))
    return dict(sigma_max=sig, d_min=dmin, max_Ad_angle_over_hK=vth, Ad_angle_max=float(ang.max()))


if __name__ == "__main__":
    t0 = time.time()
    rng = np.random.default_rng(20261222)
    res = dict(lemma1={}, shapes={})
    for name in R.MESHES:
        res["lemma1"][name] = lemma1(name, rng)
        res["shapes"][name] = shapes(name)
        print(f"[{time.time() - t0:6.1f}s] {name}: {res['lemma1'][name]}; {res['shapes'][name]}", flush=True)
        json.dump(res, open(sys.argv[1], "w"), indent=1)
    res["rule"] = exactness()
    print(f"[{time.time() - t0:6.1f}s] rule: {res['rule']}", flush=True)
    json.dump(res, open(sys.argv[1], "w"), indent=1)
