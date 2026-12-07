"""P0.5 certificate: separation of the nine homogeneous modes from the tower on the region that contains the
alpha -> theta instanton path.

Region R_t = {(a,b) in [0,1]^2 : c(a,b) = a^2 + 2b^2 - 2ab^2 <= 1}. The Stage 0 note proves that the path lies in R_t.
Background M = diag(a,b,b) in the theta coframe, builder rows 2M_i/sqrt(g_i). For every box covering R_t we certify
  min_{j in Poincare sectors} lambda_min(H + G G^*)_j  >  max |eig H_0|      (H_0: the nine-mode Hessian, sector 0),
that is rho > 1, and report the certified lower bound of rho^2 = tower / nine.

* Sectors 12 and 20: rigorous ball arithmetic (python-flint), operators assembled exactly as the hash-checked builder
  does it, eigenvalues by an Ostrowski congruence bound at the box centre plus a coefficient-norm bound over the box.
* Sectors j >= 24: A_j(M) >= (1/2) A_j(0) - K - K_F with lambda_min(A_j(0)) >= j^2/max(1,t) (proof in the note).
Writes p05_cert.json beside this script.
"""
import hashlib
import json
import math
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
from flint import acb, acb_mat, arb, ctx, fmpq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ctx.prec = 128

TS = ["0.40", "0.4822", "0.60", "1.0", "1.5", "2.0", "2.1117", "2.5", "3.0"]
NUMERIC = [12, 20]
# Target: 95% of the computed minimum of rho over the region (float scan, 21 x 21 grid; the path minimum is the same
# except at t = 1, where the region's minimum is off the path at (1, 0)). Each box must certify rho >= target.
RHO_COMPUTED = {"0.40": 1.635, "0.4822": 1.785, "0.60": 1.977, "1.0": 2.358, "1.5": 2.039, "2.0": 1.764,
                "2.1117": 1.716, "2.5": 1.574, "3.0": 1.372}
TARGET = {t: 0.95 * r for t, r in RHO_COMPUTED.items()}
POINCARE = [12, 20, 24, 30, 32, 36, 40, 42, 44, 48, 50, 52, 54, 56, 60]   # m_0(j) > 0; all larger j covered analytically
EPS3 = {(0, 1, 2): 1, (1, 2, 0): 1, (2, 0, 1): 1, (1, 0, 2): -1, (2, 1, 0): -1, (0, 2, 1): -1}


def eps(a, b, c):
    return EPS3.get((a, b, c), 0)


def q(x):
    return arb(fmpq(Fraction(x).numerator, Fraction(x).denominator))


def spin_rep(j):
    """rho(e_a) = -2i J_a on V_j, exactly as scripts/ricci_su2_spin_sector.spin_rep, in ball arithmetic."""
    d = j + 1
    s = Fraction(j, 2)
    m = [s - p for p in range(d)]
    Jp = [[acb(0)] * d for _ in range(d)]
    for k in range(1, d):
        Jp[k - 1][k] = acb(q(s * (s + 1) - m[k] * (m[k] + 1)).sqrt())
    I = acb(0, 1)
    Jx = [[(Jp[p][r] + Jp[r][p]) / 2 for r in range(d)] for p in range(d)]
    Jy = [[(Jp[p][r] - Jp[r][p]) / (2 * I) for r in range(d)] for p in range(d)]
    Jz = [[acb(q(m[p])) if p == r else acb(0) for r in range(d)] for p in range(d)]
    return [[[-2 * I * X[p][r] for r in range(d)] for p in range(d)] for X in (Jx, Jy, Jz)]


def assemble(j, t, a, b, with_gauge=True):
    """H (+ G G^*) of the builder in sector j at background diag(a,b,b); a, b rational. Returns acb_mat."""
    r, d = 3, j + 1
    n = r * d
    N = 3 * n
    g = [q(t), arb(1), arb(1)]
    s = [x.sqrt() for x in g]
    rho = spin_rep(j) if j > 0 else [[[acb(0)]]] * 3
    Mv = [[2 * q(a) / s[0], arb(0), arb(0)], [arb(0), 2 * q(b), arb(0)], [arb(0), arb(0), 2 * q(b)]]

    def adm(v):  # adm(v)[b,c] = sum_a v_a eps(a,c,b)
        return [[sum((v[x] * eps(x, cc, bb) for x in range(3)), arb(0)) for cc in range(3)] for bb in range(3)]

    def cijk(i, jj, k):
        br = 2 * eps(i, jj, k)
        return arb(br) * s[k] / (s[i] * s[jj]) if br else arb(0)

    ad = [adm(Mv[i]) for i in range(3)]

    def op(i):  # deriv_i + ad_i on one slot, as an n x n list
        X = [[acb(0)] * n for _ in range(n)]
        for bb in range(r):
            for p in range(d):
                for pp in range(d):
                    if j > 0:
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
                if P[bb][cc] == 0:
                    continue
                for p in range(d):
                    Hl[i * n + bb * d + p][jj * n + cc * d + p] += P[bb][cc]
                    Hl[jj * n + cc * d + p][i * n + bb * d + p] += P[bb][cc]
    H = acb_mat(Hl)
    H = (H + H.conjugate().transpose()) / 2
    if not with_gauge:
        return H
    G = acb_mat([[ops[i][x][y] for y in range(n)] for i in range(3) for x in range(n)])
    return H + G * G.conjugate().transpose()


PTS = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1)]


def coefficients(j, t, with_gauge):
    A = {p: assemble(j, t, *p, with_gauge=with_gauge) for p in PTS}
    C0 = A[(0, 0)]
    Ca = (A[(1, 0)] - A[(-1, 0)]) / 2
    Caa = (A[(1, 0)] + A[(-1, 0)]) / 2 - C0
    Cb = (A[(0, 1)] - A[(0, -1)]) / 2
    Cbb = (A[(0, 1)] + A[(0, -1)]) / 2 - C0
    Cab = A[(1, 1)] - C0 - Ca - Cb - Caa - Cbb
    coef = dict(one=C0, a=Ca, b=Cb, aa=Caa, ab=Cab, bb=Cbb)
    # control: the quadratic model reproduces a seventh point
    A7 = assemble(j, t, 2, -1, with_gauge=with_gauge)
    pred = evaluate(coef, q(2), q(-1))
    dev = max(float(abs(A7[x, y] - pred[x, y]).upper()) for x in range(A7.nrows()) for y in range(A7.ncols()))
    assert dev < 1e-20, ("quadratic model control failed", j, t, dev)
    return coef


def evaluate(coef, a, b):
    a, b = acb(a), acb(b)
    return (coef["one"] + coef["a"] * a + coef["b"] * b + coef["aa"] * (a * a) + coef["ab"] * (a * b)
            + coef["bb"] * (b * b))


def upper(x):
    return float(arb(abs(x)).upper()) if not isinstance(x, arb) else float(abs(x).upper())


def norm_bound(Mx):
    """||M||_2 <= sqrt(||M||_1 ||M||_inf), each from entrywise upper bounds of |m_ij| (rounded up)."""
    n = Mx.nrows()
    rows = [0.0] * n
    cols = [0.0] * n
    for x in range(n):
        for y in range(n):
            u = float(abs(Mx[x, y]).upper())
            rows[x] += u
            cols[y] += u
    return math.sqrt(max(rows) * max(cols)) * (1 + 1e-12)


def frob_upper(Mx):
    s = arb(0)
    for x in range(Mx.nrows()):
        for y in range(Mx.ncols()):
            u = arb(abs(Mx[x, y]).upper())
            s += u * u
    return float(s.sqrt().upper())


def eig_enclosure(A):
    """Hermitian A (acb_mat, narrow). Ostrowski: lambda_k(A) = theta_k lambda_k(D + R), theta in [1/(1+delta),
    1/(1-delta)], with V^* A V = D + R, ||V^* V - I|| <= delta. Returns (lower bound of min eig, upper bound of
    max |eig|)."""
    n = A.nrows()
    Am = np.array([[complex(float(A[x, y].real.mid()), float(A[x, y].imag.mid())) for y in range(n)] for x in range(n)])
    w, V = np.linalg.eigh(0.5 * (Am + Am.conj().T))
    Va = acb_mat([[acb(float(V[x, y].real), float(V[x, y].imag)) for y in range(n)] for x in range(n)])
    Vh = Va.conjugate().transpose()
    R = Vh * A * Va
    O = Vh * Va
    for x in range(n):
        R[x, x] -= float(w[x])
        O[x, x] -= 1
    rn, dl = frob_upper(R), frob_upper(O)
    assert dl < 0.5
    lo_core = float(w[0]) - rn
    lo = lo_core / (1 + dl) if lo_core >= 0 else lo_core / (1 - dl)
    hi = (max(abs(float(w[0])), abs(float(w[-1]))) + rn) / (1 - dl)
    return lo * (1 - 1e-12) if lo > 0 else lo * (1 + 1e-12), hi * (1 + 1e-12)


def box_dev(norms, ac, bc, ha, hb):
    """sup over the box of ||A(a,b) - A(ac,bc)||, from coefficient norms."""
    da, db = ha, hb
    daa = ha * (2 * abs(ac) + ha)
    dbb = hb * (2 * abs(bc) + hb)
    dab = ha * (abs(bc) + hb) + abs(ac) * hb
    return (norms["a"] * da + norms["b"] * db + norms["aa"] * daa + norms["ab"] * dab + norms["bb"] * dbb) * (1 + 1e-12)


def analytic_floor(j, t, a_hi, b_hi, KF):
    """Lower bound for lambda_min(A_j) over a box with a <= a_hi, b <= b_hi (a, b >= 0)."""
    st = math.sqrt(t)
    K = 2 * (2 * a_hi / st + 2 * b_hi) ** 2 + 16 * b_hi ** 2 + 4 * a_hi ** 2 / t + 8 * b_hi ** 2
    return 0.5 * j * j / max(1.0, t) - K * (1 + 1e-12) - KF


def F_norm_sum(t, a0, a1, b0, b1):
    """Sum over pairs of sup |F_ij| on the box, in builder units (gauge vectors 2M_i/sqrt g_i)."""
    a = arb((a0 + a1) / 2, (a1 - a0) / 2)
    b = arb((b0 + b1) / 2, (b1 - b0) / 2)
    st = q(t).sqrt()
    Mv = [[2 * a / st, arb(0), arb(0)], [arb(0), 2 * b, arb(0)], [arb(0), arb(0), 2 * b]]
    s = [st, arb(1), arb(1)]
    tot = 0.0
    for (i, jj) in [(0, 1), (0, 2), (1, 2)]:
        Fv = []
        for bb in range(3):
            v = sum((Mv[i][x] * Mv[jj][cc] * eps(x, cc, bb) for x in range(3) for cc in range(3)), arb(0))
            for k in range(3):
                br = 2 * eps(i, jj, k)
                if br:
                    v -= arb(br) * s[k] / (s[i] * s[jj]) * Mv[k][bb]
            Fv.append(v)
        tot += float(sum((x * x for x in Fv), arb(0)).sqrt().upper())
    return tot


def c_lower(a0, a1, b0, b1):
    a = arb((a0 + a1) / 2, (a1 - a0) / 2)
    b = arb((b0 + b1) / 2, (b1 - b0) / 2)
    return float((a * a + 2 * b * b - 2 * a * b * b).lower())


def certify_t(t, log):
    tf = float(Fraction(t))
    t0 = time.time()
    nine = coefficients(0, t, with_gauge=False)
    nine_norms = {k: norm_bound(v) for k, v in nine.items() if k != "one"}
    tower = {j: coefficients(j, t, with_gauge=True) for j in NUMERIC}
    tower_norms = {j: {k: norm_bound(v) for k, v in tower[j].items() if k != "one"} for j in NUMERIC}
    # control: the free floor j^2/max(1,t) is respected by the builder at M = 0
    free = {j: eig_enclosure(tower[j]["one"])[0] for j in NUMERIC}
    for j in NUMERIC:
        assert free[j] >= j * j / max(1.0, tf) - 1e-9, ("free floor control", j, free[j])
    boxes = [(0.0, 1.0, 0.0, 1.0)]
    done, worst, nboxes, skipped = [], math.inf, 0, 0
    while boxes:
        a0, a1, b0, b1 = boxes.pop()
        if c_lower(a0, a1, b0, b1) > 1:
            skipped += 1
            continue
        ac, bc, ha, hb = (a0 + a1) / 2, (b0 + b1) / 2, (a1 - a0) / 2, (b1 - b0) / 2
        A9 = evaluate(nine, q(Fraction(ac)), q(Fraction(bc)))
        _, n9 = eig_enclosure(A9)
        n9 += box_dev(nine_norms, ac, bc, ha, hb)
        lows = []
        for j in NUMERIC:
            lo, _ = eig_enclosure(evaluate(tower[j], q(Fraction(ac)), q(Fraction(bc))))
            lows.append(lo - box_dev(tower_norms[j], ac, bc, ha, hb))
        KF = F_norm_sum(t, a0, a1, b0, b1)
        an = min(analytic_floor(j, tf, a1, b1, KF) for j in POINCARE if j not in NUMERIC)
        # analytic bound is increasing in j, so the first non-numeric sector bounds every larger j
        tower_lo = min(min(lows), an)
        ok = tower_lo > TARGET[t] ** 2 * n9
        if ok:
            nboxes += 1
            worst = min(worst, tower_lo / n9)
            done.append(dict(box=[a0, a1, b0, b1], tower_lower=tower_lo, nine_upper=n9, numeric=lows, analytic=an))
        else:
            if a1 - a0 < 1 / 1024:
                raise RuntimeError(f"t={t}: box {a0,a1,b0,b1} not certified: tower {tower_lo} nine {n9}")
            am, bm = (a0 + a1) / 2, (b0 + b1) / 2
            boxes += [(a0, am, b0, bm), (am, a1, b0, bm), (a0, am, bm, b1), (am, a1, bm, b1)]
    res = dict(t=t, rho_target=TARGET[t], boxes_certified=nboxes, boxes_outside_region=skipped, rho2_lower=worst,
               rho_lower=math.sqrt(worst), free_floor_control={str(j): free[j] for j in NUMERIC},
               seconds=round(time.time() - t0, 1), boxes=done)
    log(f"t={t}: {nboxes} boxes certified, {skipped} outside region; rho >= {math.sqrt(worst):.4f} "
        f"(rho^2 >= {worst:.4f}); {res['seconds']} s")
    return res


def builder_control():
    """The ball-arithmetic assembly agrees with the hash-checked float builder."""
    SOURCES = {
        "scripts/ricci_su3_test2_family.py": "2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305",
        "scripts/ricci_su2_spin_sector.py": "9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50",
    }
    for rel, want in SOURCES.items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want, rel
    sys.path.insert(0, str(ROOT / "scripts"))
    import ricci_su3_test2_family as src
    SPIN, C, F = src.su2_data()
    worst = 0.0
    for (j, t, a, b) in [(0, "2.5", "0.7", "0.3"), (12, "0.4822", "0.25", "0.75"), (20, "3.0", "1", "0.5")]:
        tf, af, bf = float(Fraction(t)), float(Fraction(a)), float(Fraction(b))
        M = [2 * af * np.eye(3)[0] / math.sqrt(tf), 2 * bf * np.eye(3)[1], 2 * bf * np.eye(3)[2]]
        H, G = src.hessian_and_gauge(C, [tf, 1, 1], F, M, SPIN.spin_rep(j))
        ref = H if j == 0 else 0.5 * ((H + G @ G.conj().T) + (H + G @ G.conj().T).conj().T)
        mine = assemble(j, t, Fraction(a), Fraction(b), with_gauge=(j > 0))
        n = mine.nrows()
        dev = max(abs(complex(float(mine[x, y].real.mid()), float(mine[x, y].imag.mid())) - ref[x, y])
                  for x in range(n) for y in range(n))
        worst = max(worst, dev)
    assert worst < 1e-12, worst
    return worst


def main():
    out = {"script": "p05_cert.py", "precision_bits": ctx.prec, "numeric_sectors": NUMERIC,
           "analytic_sectors": "all Poincare j >= 24", "region": "[0,1]^2 with a^2+2b^2-2ab^2 <= 1"}
    out["builder_control_max_abs_dev"] = builder_control()
    print("builder control:", out["builder_control_max_abs_dev"], flush=True)
    out["results"] = [certify_t(t, lambda s: print(s, flush=True)) for t in TS]
    out["status"] = "PASS"
    (HERE / "p05_cert.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
