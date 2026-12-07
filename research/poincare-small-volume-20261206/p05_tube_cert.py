"""Separation off the plane: certify rho > 1.3 on a tube around the instanton region.

Tube(t, r) = { P + D : P = diag(a,b,b) with (a,b) in R_t, D = d1 E01 + d2 E10 + d3 (E11 - E22) + d4 (E12 + E21),
               |D|_F^2 = d1^2 + d2^2 + 2 d3^2 + 2 d4^2 <= r^2 },
together with everything related to it by colour rotations and the Berger circle, which leave every spectrum
unchanged. Near the plane, these four directions plus the plane and the symmetry orbits span all nine.

For every box of the plane and every D in the ball, with A_j quadratic in (a, b, d):
  ||A_j(P + D) - A_j(P)|| <= r sqrt(sum_k (||C_dk|| + |a|max ||C_a dk|| + |b|max ||C_b dk||)^2 / w_k^2)
                             + r^2 lambda_max(N),   N_kl = ||C_dk dl|| / (w_k w_l),  w = (1, 1, sqrt2, sqrt2).
The plane bound at the box comes from the centre (Ostrowski congruence, as in p05_cert.py) and the plane coefficient
norms. Sectors 12 and 20 are numeric. Every j >= 24 uses A_j >= (1/2) A_j(0) - K - K_F, with K from row-norm bounds
enlarged by r and K_F from interval arithmetic over the tube. Certified when tower_lower > 1.3^2 nine_upper.
For each t, the largest r in a fixed ladder that certifies is reported. Writes p05_tube_cert.json.
"""
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
from flint import acb, acb_mat, arb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p05_cert as P5  # noqa: E402

RHO2 = 1.69
LADDER = [0.5, 0.4, 0.3, 0.25, 0.2, 0.15, 0.1, 0.075, 0.05, 0.03, 0.02, 0.01]
W = [1.0, 1.0, math.sqrt(2), math.sqrt(2)]
U = [((0, 1),), ((1, 0),), ((1, 1), (2, 2)), ((1, 2), (2, 1))]
USIGN = [(1,), (1,), (1, -1), (1, 1)]


def assemble_M(j, t, Mth, with_gauge=True):
    """As P5.assemble, at a general rational 3x3 theta-coefficient matrix."""
    r, d = 3, j + 1
    n = r * d
    N = 3 * n
    g = [P5.q(t), arb(1), arb(1)]
    s = [x.sqrt() for x in g]
    rho = P5.spin_rep(j) if j > 0 else [[[acb(0)]]] * 3
    Mv = [[2 * P5.q(Mth[i][cc]) / s[i] for cc in range(3)] for i in range(3)]
    eps = P5.eps

    def adm(v):
        return [[sum((v[x] * eps(x, cc, bb) for x in range(3)), arb(0)) for cc in range(3)] for bb in range(3)]

    def cijk(i, jj, k):
        br = 2 * eps(i, jj, k)
        return arb(br) * s[k] / (s[i] * s[jj]) if br else arb(0)

    ad = [adm(Mv[i]) for i in range(3)]

    def op(i):
        X = [[acb(0)] * n for _ in range(n)]
        for bb in range(r):
            for p in range(d):
                if j > 0:
                    for pp in range(d):
                        X[bb * d + p][bb * d + pp] += rho[i][p][pp] / s[i]
                for cc in range(r):
                    X[bb * d + p][cc * d + p] += ad[i][bb][cc]
        return X

    ops = [op(i) for i in range(3)]
    H = acb_mat(N, N)
    for (i, jj) in [(0, 1), (0, 2), (1, 2)]:
        D = [[acb(0)] * N for _ in range(n)]
        for x in range(n):
            for y in range(n):
                D[x][jj * n + y] += ops[i][x][y]
                D[x][i * n + y] -= ops[jj][x][y]
            for k in range(3):
                if eps(i, jj, k):
                    D[x][k * n + x] -= cijk(i, jj, k)
        Dm = acb_mat(D)
        H += Dm.conjugate().transpose() * Dm
    Hl = [[H[x, y] for y in range(N)] for x in range(N)]
    for (i, jj) in [(0, 1), (0, 2), (1, 2)]:
        Fv = [sum((ad[i][bb][cc] * Mv[jj][cc] for cc in range(3)), arb(0)) - sum((cijk(i, jj, k) * Mv[k][bb] for k in range(3)), arb(0))
              for bb in range(3)]
        P = [[sum((Fv[x] * eps(bb, cc, x) for x in range(3)), arb(0)) for cc in range(3)] for bb in range(3)]
        for bb in range(3):
            for cc in range(3):
                for p in range(d):
                    Hl[i * n + bb * d + p][jj * n + cc * d + p] += P[bb][cc]
                    Hl[jj * n + cc * d + p][i * n + bb * d + p] += P[bb][cc]
    H = acb_mat(Hl)
    H = (H + H.conjugate().transpose()) / 2
    if not with_gauge:
        return H
    G = acb_mat([[ops[i][x][y] for y in range(n)] for i in range(3) for x in range(n)])
    return H + G * G.conjugate().transpose()


def point(a=0, b=0, dl=(0, 0, 0, 0)):
    M = [[Fraction(0)] * 3 for _ in range(3)]
    M[0][0] += Fraction(a)
    M[1][1] += Fraction(b)
    M[2][2] += Fraction(b)
    for k in range(4):
        for (ij, sg) in zip(U[k], USIGN[k]):
            M[ij[0]][ij[1]] += sg * Fraction(dl[k])
    return M


def tube_coefficients(j, t, with_gauge):
    A = lambda a=0, b=0, dl=(0, 0, 0, 0): assemble_M(j, t, point(a, b, dl), with_gauge)  # noqa: E731
    e = lambda k, v=1: tuple(v if i == k else 0 for i in range(4))  # noqa: E731
    A0 = A()
    Ap = {k: A(dl=e(k)) for k in range(4)}
    Am = {k: A(dl=e(k, -1)) for k in range(4)}
    Aa, Ab = A(a=1), A(b=1)
    lin = {k: (Ap[k] - Am[k]) / 2 for k in range(4)}
    quad = {}
    for k in range(4):
        quad[(k, k)] = (Ap[k] + Am[k]) / 2 - A0
        for l in range(k + 1, 4):
            dl = tuple(1 if i in (k, l) else 0 for i in range(4))
            quad[(k, l)] = A(dl=dl) - Ap[k] - Ap[l] + A0
    ad = {k: A(a=1, dl=e(k)) - Aa - Ap[k] + A0 for k in range(4)}
    bd = {k: A(b=1, dl=e(k)) - Ab - Ap[k] + A0 for k in range(4)}
    # control: the quadratic model reproduces a mixed point exactly
    a, b, dl = Fraction(1, 3), Fraction(2, 3), (Fraction(1, 5), Fraction(-1, 4), Fraction(1, 7), Fraction(-1, 6))
    plane = P5.coefficients(j, str(t), with_gauge) if j > 0 or not with_gauge else None
    pred = P5.evaluate(plane, P5.q(a), P5.q(b)) - plane["one"] + A0
    for k in range(4):
        x = acb(P5.q(dl[k]))
        pred = pred + lin[k] * x + ad[k] * (acb(P5.q(a)) * x) + bd[k] * (acb(P5.q(b)) * x)
        for l in range(k, 4):
            pred = pred + quad[(k, l)] * (x * acb(P5.q(dl[l])))
    ref = A(a, b, dl)
    dev = max(float(abs(ref[x, y] - pred[x, y]).upper()) for x in range(ref.nrows()) for y in range(ref.ncols()))
    assert dev < 1e-20, ("tube quadratic model control", j, t, dev)
    norms = dict(lin=[P5.norm_bound(lin[k]) for k in range(4)], ad=[P5.norm_bound(ad[k]) for k in range(4)],
                 bd=[P5.norm_bound(bd[k]) for k in range(4)],
                 quad={kl: P5.norm_bound(v) for kl, v in quad.items()})
    Nm = np.zeros((4, 4))
    for (k, l), v in norms["quad"].items():
        Nm[k, l] = Nm[l, k] = v / (W[k] * W[l]) * (1 if k == l else 0.5)
    # off-diagonal monomials d_k d_l (k<l) appear once: x^T N x with N_kl = N_lk = ||C_kl||/2 (scaled) reproduces it
    norms["lam_N"] = float(np.linalg.eigvalsh(np.abs(Nm)).max()) * (1 + 1e-12)
    return plane, norms


def tube_dev(norms, a_max, b_max, r):
    s = sum(((norms["lin"][k] + a_max * norms["ad"][k] + b_max * norms["bd"][k]) / W[k]) ** 2 for k in range(4))
    return (r * math.sqrt(s) + r * r * norms["lam_N"]) * (1 + 1e-12)


def F_tube_sum(t, a0, a1, b0, b1, r):
    a = arb((a0 + a1) / 2, (a1 - a0) / 2)
    b = arb((b0 + b1) / 2, (b1 - b0) / 2)
    d1, d2 = arb(0, r), arb(0, r)
    d3, d4 = arb(0, r / math.sqrt(2) * (1 + 1e-12)), arb(0, r / math.sqrt(2) * (1 + 1e-12))
    M = [[a, d1, arb(0)], [d2, b + d3, d4], [arb(0), d4, b - d3]]
    st = P5.q(t).sqrt()
    s = [st, arb(1), arb(1)]
    Mv = [[2 * M[i][c] / s[i] for c in range(3)] for i in range(3)]
    tot = 0.0
    for (i, jj) in [(0, 1), (0, 2), (1, 2)]:
        Fv = []
        for bb in range(3):
            v = sum((Mv[i][x] * Mv[jj][cc] * P5.eps(x, cc, bb) for x in range(3) for cc in range(3)), arb(0))
            for k in range(3):
                br = 2 * P5.eps(i, jj, k)
                if br:
                    v -= arb(br) * s[k] / (s[i] * s[jj]) * Mv[k][bb]
            Fv.append(v)
        tot += float(sum((arb(abs(x).upper()) ** 2 for x in Fv), arb(0)).sqrt().upper())
    return tot


def analytic_tube(j, t, a_hi, b_hi, r, KF):
    st = math.sqrt(t)
    n0 = 2 * math.sqrt(a_hi ** 2 + r ** 2) / st
    n1 = n2 = 2 * (b_hi + r)
    K = (n0 + n1) ** 2 + (n0 + n2) ** 2 + (n1 + n2) ** 2 + n0 ** 2 + n1 ** 2 + n2 ** 2
    return 0.5 * j * j / max(1.0, t) - K * (1 + 1e-12) - KF


def certify(t, r, cache, log):
    tf = float(Fraction(t))
    nine_plane, nine_t = cache["nine"]
    tower = cache["tower"]
    nine_pn = {k: P5.norm_bound(v) for k, v in nine_plane.items() if k != "one"}
    tower_pn = {j: {k: P5.norm_bound(v) for k, v in tower[j][0].items() if k != "one"} for j in P5.NUMERIC}
    # the alpha corner is the tightest spot on the plane; test a small box there first so an infeasible r fails fast
    boxes = [(0.0, 1.0, 0.0, 1.0), (1 - 1 / 64, 1.0, 1 - 1 / 64, 1.0)]
    n_ok, worst = 0, math.inf
    while boxes:
        a0, a1, b0, b1 = boxes.pop()
        if P5.c_lower(a0, a1, b0, b1) > 1:
            continue
        ac, bc, ha, hb = (a0 + a1) / 2, (b0 + b1) / 2, (a1 - a0) / 2, (b1 - b0) / 2
        amax, bmax = max(abs(a0), abs(a1)), max(abs(b0), abs(b1))
        _, n9 = P5.eig_enclosure(P5.evaluate(nine_plane, P5.q(Fraction(ac)), P5.q(Fraction(bc))))
        n9 += P5.box_dev(nine_pn, ac, bc, ha, hb) + tube_dev(nine_t, amax, bmax, r)
        lows = []
        for j in P5.NUMERIC:
            lo, _ = P5.eig_enclosure(P5.evaluate(tower[j][0], P5.q(Fraction(ac)), P5.q(Fraction(bc))))
            lows.append(lo - P5.box_dev(tower_pn[j], ac, bc, ha, hb) - tube_dev(tower[j][1], amax, bmax, r))
        KF = F_tube_sum(t, a0, a1, b0, b1, r)
        an = analytic_tube(24, tf, a1, b1, r, KF)
        lo = min(min(lows), an)
        if lo > RHO2 * n9:
            n_ok += 1
            worst = min(worst, lo / n9)
            continue
        # the tube part alone sets a floor that refinement in the plane cannot remove
        if a1 - a0 < 1 / 64:
            return dict(ok=False, failed_box=[a0, a1, b0, b1], tower_lower=lo, nine_upper=n9)
        am, bm = (a0 + a1) / 2, (b0 + b1) / 2
        boxes += [(a0, am, b0, bm), (am, a1, b0, bm), (a0, am, bm, b1), (am, a1, bm, b1)]
    return dict(ok=True, boxes=n_ok, rho_lower=math.sqrt(worst))


def main():
    out = {"script": "p05_tube_cert.py", "rho_cut": 1.3, "ladder": LADDER,
           "tube": "P + d1 E01 + d2 E10 + d3 (E11-E22) + d4 (E12+E21), |D|_F <= r, P in R_t; and its symmetry images"}
    res = []
    for t in P5.TS:
        t0 = time.time()
        nine = tube_coefficients(0, t, with_gauge=False)
        tower = {j: tube_coefficients(j, t, with_gauge=True) for j in P5.NUMERIC}
        cache = dict(nine=nine, tower=tower)
        best = None
        for r in LADDER:
            rr = certify(t, r, cache, print)
            print(f"t={t} r={r}: {'certified' if rr['ok'] else 'not certified'} {rr.get('rho_lower', '')}", flush=True)
            if rr["ok"]:
                best = dict(t=t, r=r, **rr)
                break
        if best is None:
            best = dict(t=t, r=0.0, ok=False)
        best["seconds"] = round(time.time() - t0, 1)
        best["norms"] = dict(nine=dict(lin=nine[1]["lin"], lam_N=nine[1]["lam_N"]),
                             tower={str(j): dict(lin=tower[j][1]["lin"], lam_N=tower[j][1]["lam_N"]) for j in P5.NUMERIC})
        res.append(best)
        print(json.dumps({k: best[k] for k in ("t", "r", "seconds")}), flush=True)
    out["results"] = res
    (HERE / "p05_tube_cert.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
