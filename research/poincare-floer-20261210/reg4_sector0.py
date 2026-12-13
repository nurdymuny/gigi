"""REG-4 (docs/research/poincare-instanton-regularity-R4-sector0-prereg-2026-12-12.md, registered before this code):
sector 0 of the instanton's deformation operator, kernel 1 and cokernel 0 for every t > 0, by exact identities.
Writes reg4_sector0.json."""
import json
import sys
import time
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f2_spectral_flow as F2  # noqa: E402
import reg1_regularity as R  # noqa: E402

u = sp.symbols("u", positive=True)             # u = sqrt(t)
EPS = F2.EPS
CYC = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
S = [u, sp.Integer(1), sp.Integer(1)]          # frame scalings s_i
C = [u, 1 / u, 1 / u]                          # B_k = 2 C_k (M_i x M_j - M_k)


def cross(w):
    return sp.Matrix([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])


def K0(M, const=True):
    """Sector-0 operator, 12 x 12, blocks (f, b1, b2, b3); M a 3x3 sympy Matrix (rows = frame index)."""
    D = [cross([2 * M[i, c] / S[i] for c in range(3)]) for i in range(3)]
    K = sp.zeros(12, 12)

    def add(r, c, blk):
        K[3 * r:3 * r + 3, 3 * c:3 * c + 3] = K[3 * r:3 * r + 3, 3 * c:3 * c + 3] + blk
    for i in range(3):
        add(0, 1 + i, -D[i])
        add(1 + i, 0, D[i])
    for k in range(3):
        for i in range(3):
            for jj in range(3):
                if EPS[i, jj, k]:
                    add(1 + k, 1 + jj, int(EPS[i, jj, k]) * D[i])
    if const:
        for k, i, jj in CYC:
            add(1 + k, 1 + k, -2 * S[k] / (S[i] * S[jj]) * sp.eye(3))
    return K, D


def Bf(M):
    rows = [None] * 3
    for k, i, j in CYC:
        rows[k] = 2 * C[k] * (M.row(i).cross(M.row(j)) - M.row(k))
    return sp.Matrix.vstack(*rows)


def blocks(Mx):
    return lambda r, c: Mx[3 * r:3 * r + 3, 3 * c:3 * c + 3]


def main():
    t0 = time.time()
    out = dict(registered=True)
    x = sp.symbols("m0:9")
    M = sp.Matrix(3, 3, x)
    K, D = K0(M)
    Mdot = Bf(M)
    Kp, _ = K0(Mdot, const=False)              # K' = V(Mdot): K is affine in M
    Q = (Kp + K * K).applyfunc(sp.expand)
    Bq = blocks(Q)
    cross_term = sp.Matrix.hstack(Bq(0, 1), Bq(0, 2), Bq(0, 3)).applyfunc(sp.simplify)
    ff = (Bq(0, 0) - sum((Di.T * Di for Di in D), sp.zeros(3, 3))).applyfunc(sp.simplify)
    out["G1_cross_term_zero"] = bool(cross_term == sp.zeros(3, 9))
    out["G1_ff_equals_sum_DtD"] = bool(ff == sp.zeros(3, 3))
    if not out["G1_cross_term_zero"]:
        out["G1_cross_term_sample"] = str(cross_term[0, :3])
    # G2: K_bb b with b_i = 2 dM_i / s_i equals 2 (DB(M)[dM])_i / s_i
    dx = sp.symbols("d0:9")
    dM = sp.Matrix(3, 3, dx)
    b = sp.Matrix([2 * dM[i, c] / S[i] for i in range(3) for c in range(3)])
    Kbb = K[3:, 3:]
    eps = sp.symbols("eps")
    DB = (Bf(M + eps * dM).diff(eps)).subs(eps, 0)
    target = sp.Matrix([2 * DB[i, c] / S[i] for i in range(3) for c in range(3)])
    out["G2_Kbb_is_linearized_flow"] = bool((Kbb * b - target).applyfunc(sp.simplify) == sp.zeros(9, 1))
    # G3: DB(alpha)
    J = sp.Matrix(9, 9, lambda r, c: sp.diff(Bf(M).reshape(9, 1)[r], x[c])).subs({x[n]: (1 if n in (0, 4, 8) else 0)
                                                                                    for n in range(9)})
    lam = sp.symbols("lam")
    cp = sp.factor(J.charpoly(lam).as_expr())
    out["G3_charpoly"] = str(cp)
    ev = sp.roots(sp.Poly(J.charpoly(lam).as_expr(), lam))
    out["G3_eigenvalues"] = {str(sp.simplify(k)): int(v) for k, v in ev.items()}
    pos = [k for k in ev if sp.ask(sp.Q.positive(sp.re(k)))]
    nonpos_proved = all(sp.ask(sp.Q.negative(sp.re(k))) or k == 0 for k in ev if k not in pos)
    out["G3_positive"] = [str(sp.simplify(k)) for k in pos]
    out["G3_positive_count"] = int(sum(ev[k] for k in pos))
    out["G3_zero_multiplicity"] = int(ev.get(sp.Integer(0), 0))
    out["G3_rank"] = int(J.rank(simplify=True))
    out["G3_all_others_negative"] = bool(nonpos_proved)
    # G4: translation mode along the planar instanton M = diag(a, b, b)
    a, bb = sp.symbols("a b", real=True)
    Mp = sp.diag(a, bb, bb)
    Kp0, _ = K0(Mp)
    Bp = Bf(Mp)
    y = sp.Matrix([0, 0, 0] + [2 * Bp[i, c] / S[i] for i in range(3) for c in range(3)])
    DBp = (Bf(Mp + eps * Bp).diff(eps)).subs(eps, 0)
    ydot = sp.Matrix([0, 0, 0] + [2 * DBp[i, c] / S[i] for i in range(3) for c in range(3)])
    out["G4_translation_solves"] = bool((ydot - Kp0 * y).applyfunc(sp.simplify) == sp.zeros(12, 1))
    # G5: spectra at alpha and theta
    res = {}
    for name, Mx in (("alpha", sp.eye(3)), ("theta", sp.zeros(3, 3))):
        Kx, _ = K0(Mx)
        e = sp.roots(sp.Poly(Kx.charpoly(lam).as_expr(), lam))
        res[name] = {str(sp.simplify(k)): int(v) for k, v in e.items()}
        res[name + "_pos"] = int(sum(v for k, v in e.items() if sp.ask(sp.Q.positive(k))))
        res[name + "_neg"] = int(sum(v for k, v in e.items() if sp.ask(sp.Q.negative(k))))
        res[name + "_zero"] = int(sum(v for k, v in e.items() if k == 0))
        res[name + "_undecided"] = 12 - res[name + "_pos"] - res[name + "_neg"] - res[name + "_zero"]
    out["G5"] = res
    # C: floating point agreement
    worst = 0.0
    for t in (0.4, 1.0, 3.0):
        for Mx in (np.eye(3), np.zeros((3, 3)), np.diag([0.3, 0.7, 0.7])):
            Ks = np.array(K0(sp.Matrix(Mx.tolist()))[0].subs(u, sp.sqrt(sp.nsimplify(t))).evalf(30), dtype=float)
            worst = max(worst, float(np.abs(Ks - R.Kop(0, Mx, t)).max()))
    out["C_float_vs_exact"] = worst
    g5 = res["alpha_pos"] == 4 and res["alpha_zero"] == 0 and res["alpha_undecided"] == 0 and \
        res["theta_neg"] == 9 and res["theta_zero"] == 3 and res["theta_undecided"] == 0
    gates = dict(G1=out["G1_cross_term_zero"] and out["G1_ff_equals_sum_DtD"], G2=out["G2_Kbb_is_linearized_flow"],
                 G3=out["G3_positive_count"] == 1 and out["G3_zero_multiplicity"] == 3 and out["G3_rank"] == 6
                 and out["G3_all_others_negative"], G4=out["G4_translation_solves"], G5=bool(g5),
                 C=worst <= 1e-12)
    out.update(gates=gates, REG4="pass" if all(gates.values()) else "fail", seconds=time.time() - t0)
    (HERE / "reg4_sector0.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
