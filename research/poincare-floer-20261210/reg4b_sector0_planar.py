"""REG-4b (docs/research/poincare-instanton-regularity-R4b-sector0-planar-prereg-2026-12-12.md, registered after
REG-4 failed): sector 0 on the plane M = diag(a, b, b), every t > 0. Writes reg4b_sector0_planar.json."""
import json
import sys
import time
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reg1_regularity as R  # noqa: E402
from reg4_sector0 import K0, Bf, blocks, u  # noqa: E402


def sign_on_halfline(e):
    """Sign of a continuous closed-form e(u) on u > 0: constant if e has no positive root; read at u = 1."""
    e = sp.simplify(e)
    if e == 0:
        return 0
    re_e = sp.re(e) if e.has(sp.I) else e
    roots = [r for r in sp.solve(sp.Eq(re_e, 0), u) if r.is_real and r > 0]
    if roots:
        return None
    v = float(sp.N(re_e.subs(u, 1), 30))
    return 1 if v > 0 else -1


def main():
    t0 = time.time()
    out = dict(registered=True, registered_after_REG4_failed=True)
    a, b = sp.symbols("a b", real=True)
    Mp = sp.diag(a, b, b)
    K, D = K0(Mp)
    Kp, _ = K0(Bf(Mp), const=False)
    Q = (Kp + K * K).applyfunc(sp.expand)
    Bq = blocks(Q)
    out["G1p_cross_term_zero_on_plane"] = bool(sp.Matrix.hstack(Bq(0, 1), Bq(0, 2), Bq(0, 3)).applyfunc(sp.simplify)
                                               == sp.zeros(3, 9))
    out["G1p_ff_equals_sum_DtD"] = bool((Bq(0, 0) - sum((Di.T * Di for Di in D), sp.zeros(3, 3)))
                                        .applyfunc(sp.simplify) == sp.zeros(3, 3))
    # G2 (general M) and G4 (plane): rerun REG-4's identities
    x = sp.symbols("m0:9"); M = sp.Matrix(3, 3, x)
    dx = sp.symbols("d0:9"); dM = sp.Matrix(3, 3, dx)
    Kg, _ = K0(M)
    from reg4_sector0 import S
    eps = sp.symbols("eps")
    bvec = sp.Matrix([2 * dM[i, c] / S[i] for i in range(3) for c in range(3)])
    DB = (Bf(M + eps * dM).diff(eps)).subs(eps, 0)
    target = sp.Matrix([2 * DB[i, c] / S[i] for i in range(3) for c in range(3)])
    out["G2"] = bool((Kg[3:, 3:] * bvec - target).applyfunc(sp.simplify) == sp.zeros(9, 1))
    Bp = Bf(Mp)
    y = sp.Matrix([0, 0, 0] + [2 * Bp[i, c] / S[i] for i in range(3) for c in range(3)])
    DBp = (Bf(Mp + eps * Bp).diff(eps)).subs(eps, 0)
    ydot = sp.Matrix([0, 0, 0] + [2 * DBp[i, c] / S[i] for i in range(3) for c in range(3)])
    out["G4"] = bool((ydot - K * y).applyfunc(sp.simplify) == sp.zeros(12, 1))
    # G3s
    lam = sp.symbols("lam")
    J = sp.Matrix(9, 9, lambda r, c: sp.diff(Bf(M).reshape(9, 1)[r], x[c])).subs(
        {x[n]: (1 if n in (0, 4, 8) else 0) for n in range(9)})
    ev = sp.roots(sp.Poly(J.charpoly(lam).as_expr(), lam))
    signs = {str(sp.simplify(k)): (int(m), sign_on_halfline(k)) for k, m in ev.items()}
    out["G3s_eigen_signs"] = signs
    out["G3s_positive_count"] = sum(m for m, s in signs.values() if s == 1)
    out["G3s_zero_count"] = sum(m for m, s in signs.values() if s == 0)
    out["G3s_undecided"] = sum(m for m, s in signs.values() if s is None)
    out["G3s_rank"] = int(J.rank(simplify=True))
    # G5s
    res = {}
    for name, Mx in (("alpha", sp.eye(3)), ("theta", sp.zeros(3, 3))):
        Kx, _ = K0(Mx)
        e = sp.roots(sp.Poly(Kx.charpoly(lam).as_expr(), lam))
        sg = {str(sp.simplify(k)): (int(m), sign_on_halfline(k)) for k, m in e.items()}
        res[name] = sg
        for lab, val in (("pos", 1), ("neg", -1), ("zero", 0), ("undecided", None)):
            res[f"{name}_{lab}"] = sum(m for m, s in sg.values() if s == val)
    out["G5s"] = res
    worst = 0.0
    for t in (0.4, 1.0, 3.0):
        for Mx in (np.eye(3), np.zeros((3, 3)), np.diag([0.3, 0.7, 0.7])):
            Ks = np.array(K0(sp.Matrix(Mx.tolist()))[0].subs(u, sp.sqrt(sp.nsimplify(t))).evalf(30), dtype=float)
            worst = max(worst, float(np.abs(Ks - R.Kop(0, Mx, t)).max()))
    out["C_float_vs_exact"] = worst
    gates = dict(G1p=out["G1p_cross_term_zero_on_plane"] and out["G1p_ff_equals_sum_DtD"], G2=out["G2"],
                 G3s=out["G3s_positive_count"] == 1 and out["G3s_zero_count"] == 3 and out["G3s_undecided"] == 0
                 and out["G3s_rank"] == 6, G4=out["G4"],
                 G5s=res["alpha_pos"] == 4 and res["alpha_zero"] == 0 and res["alpha_undecided"] == 0
                 and res["theta_neg"] == 9 and res["theta_zero"] == 3 and res["theta_undecided"] == 0,
                 C=worst <= 1e-12)
    out.update(gates=gates, REG4b="pass" if all(gates.values()) else "fail", seconds=time.time() - t0)
    (HERE / "reg4b_sector0_planar.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
