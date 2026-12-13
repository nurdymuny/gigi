"""REG-5 (docs/research/poincare-instanton-regularity-R5-round-sector0-prereg-2026-12-12.md): sector 0 at t = 1 in
closed form. Writes reg5_round_sector0.json."""
import json
import sys
import time
from pathlib import Path

import mpmath as mp
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from reg4_sector0 import K0, Bf, u  # noqa: E402

mp.mp.dps = 40


def main():
    t0 = time.time()
    out = dict(registered=True)
    L, r = sp.symbols("lam r", real=True)
    # V1
    lam_r = 1 / (1 + sp.exp(2 * r))
    Bv = Bf(lam_r * sp.eye(3)).subs(u, 1)
    out["V1_flow"] = bool(sp.simplify(Bv - sp.diff(lam_r, r) * sp.eye(3)) == sp.zeros(3, 3))
    out["V1_limits"] = [str(sp.limit(lam_r, r, -sp.oo)), str(sp.limit(lam_r, r, sp.oo))]
    # V2
    K, _ = K0(L * sp.eye(3)); K = K.subs(u, 1)
    eps = sp.LeviCivita

    def fvec(k):
        return sp.Matrix([1 if j == k else 0 for j in range(3)] + [0] * 9)

    def bvec(fn):
        return sp.Matrix([0, 0, 0] + [fn(i, c) for i in range(3) for c in range(3)])
    spin0 = bvec(lambda i, c: 1 if i == c else 0) / sp.sqrt(3)
    spin1 = [(fvec(k), bvec(lambda i, c, k=k: eps(i, c, k)) / sp.sqrt(2)) for k in range(3)]
    sym = [(0, 1), (0, 2), (1, 2)]
    spin2 = [bvec(lambda i, c, p=p: 1 if (i, c) in (p, p[::-1]) else 0) / sp.sqrt(2) for p in sym]
    spin2 += [bvec(lambda i, c: {(0, 0): 1, (1, 1): -1}.get((i, c), 0)) / sp.sqrt(2),
              bvec(lambda i, c: {(0, 0): 1, (1, 1): 1, (2, 2): -2}.get((i, c), 0)) / sp.sqrt(6)]
    ok = True
    s0 = sp.simplify((spin0.T * K * spin0)[0])
    ok &= (K * spin0 - spin0 * s0).applyfunc(sp.simplify) == sp.zeros(12, 1)
    A = None
    for F, Bb in spin1:
        Bm = sp.Matrix.hstack(F, Bb)
        Ak = (Bm.T * K * Bm).applyfunc(sp.simplify)
        ok &= (K * Bm - Bm * Ak).applyfunc(sp.simplify) == sp.zeros(12, 2)
        A = Ak if A is None else A
        ok &= (Ak - A).applyfunc(sp.simplify) == sp.zeros(2, 2)
    s2 = None
    for v in spin2:
        sv = sp.simplify((v.T * K * v)[0])
        ok &= (K * v - v * sv).applyfunc(sp.simplify) == sp.zeros(12, 1)
        s2 = sv if s2 is None else s2
        ok &= sp.simplify(sv - s2) == 0
    basis = sp.Matrix.hstack(spin0, *[x for pair in spin1 for x in pair], *spin2)
    out["V2_invariant"] = bool(ok)
    out["V2_rank"] = int(basis.rank())
    out["V2_spin0"] = str(s0); out["V2_spin2"] = str(s2); out["V2_spin1_A"] = str(A.tolist())
    # V3: reduce to a scalar equation in lam (dr = dlam / (2 lam (lam - 1)))
    p, q = sp.Function("p")(L), sp.Function("q")(L)
    den = 2 * L * (L - 1)
    eqp = sp.Eq(p.diff(L), sp.simplify((A[0, 0] * p + A[0, 1] * q) / den))
    eqq = sp.Eq(q.diff(L), sp.simplify((A[1, 0] * p + A[1, 1] * q) / den))
    qsol = sp.solve(eqp, q)[0]
    scal = sp.simplify((qsol.diff(L) - eqq.rhs.subs(q, qsol)) * L * (L - 1) * (-sp.sqrt(2)))
    target = L * (L - 1) ** 2 * p.diff(L, 2) + (L - 1) * p.diff(L) - 2 * L * p
    out["V3_scalar_equation"] = bool(sp.simplify(sp.expand(scal) - sp.expand(target)) == 0 or
                                     sp.simplify(sp.expand(scal) + sp.expand(target)) == 0)
    h = sp.Function("h")(L)
    e = sp.expand(sp.simplify(target.subs(p, (1 - L) ** sp.sqrt(2) * h).doit() / (1 - L) ** sp.sqrt(2)) / (L - 1))
    a_, b_ = 1 + sp.sqrt(2), sp.sqrt(2) - 2
    c_ = -1
    gauss = -(L * (1 - L) * h.diff(L, 2) + (c_ - (a_ + b_ + 1) * L) * h.diff(L) - a_ * b_ * h)
    out["V3_gauss_form"] = bool(sp.simplify(sp.expand(e - gauss)) == 0)
    # V4: indicial exponents at lam = 0
    rho = sp.symbols("rho")
    lead = sp.expand(target.subs(p, L ** rho).doit() / L ** (rho - 1))
    ind = sp.factor(sp.limit(lead, L, 0))
    out["V4_indicial_at_0"] = str(ind)
    out["V4_exponents"] = [str(x) for x in sp.solve(ind, rho)]
    # V5: Gamma value vs numerical integration in r
    gval = mp.gamma(1 + 2 * mp.sqrt(2)) * mp.gamma(2) / (mp.gamma(mp.sqrt(2)) * mp.gamma(3 + mp.sqrt(2)))
    out["V5_pU0_gamma"] = float(gval)
    s2r = np.sqrt(2)

    def rhs(rr, y):
        lam = 1 / (1 + np.exp(2 * rr))
        return [-2 * s2r * lam * y[1], -2 * s2r * lam * y[0] + (2 * lam - 2) * y[1]]
    # Amendment 1 (after run 1): run 1 started at r0 = -12 (values ~2e-15) with atol 1e-16, which the integrator could
    # not resolve (rel. error 3e-3). Start at r0 = -6 (values ~1e-7) with atol 1e-30; the gate threshold is unchanged.
    r0 = -6.0
    lam0 = 1 / (1 + np.exp(2 * r0)); x0 = 1 - lam0
    F0 = float(mp.hyp2f1(1 + mp.sqrt(2), mp.sqrt(2) - 2, 1 + 2 * mp.sqrt(2), x0))
    dF0 = float(mp.diff(lambda xx: mp.hyp2f1(1 + mp.sqrt(2), mp.sqrt(2) - 2, 1 + 2 * mp.sqrt(2), xx), x0))
    p0 = x0 ** s2r * F0
    dp_dlam = -s2r * x0 ** (s2r - 1) * F0 - x0 ** s2r * dF0
    q0 = -(lam0 - 1) * dp_dlam / s2r
    sol = solve_ivp(rhs, (r0, 12.0), [p0, q0], method="DOP853", rtol=1e-14, atol=1e-30)
    out["V5_pU0_integrated"] = float(sol.y[0, -1])
    out["V5_rel_diff"] = abs(float(sol.y[0, -1]) - float(gval)) / float(gval)
    out["V5_q_at_end"] = float(sol.y[1, -1])
    sp0 = sp.simplify(sp.diff(lam_r * (1 - lam_r), r) - s0.subs(L, lam_r) * lam_r * (1 - lam_r))
    out["V5_spin0_is_translation"] = bool(sp0 == 0)
    # counts
    A1 = np.array(A.subs(L, 1).tolist(), float); A0 = np.array(A.subs(L, 0).tolist(), float)
    out["counts"] = dict(spin0=(float(s0.subs(L, 1)), float(s0.subs(L, 0))), spin2=(float(s2.subs(L, 1)), float(s2.subs(L, 0))),
                         spin1_alpha=np.linalg.eigvalsh(A1).tolist(), spin1_theta=np.linalg.eigvalsh(A0).tolist())
    gates = dict(V1=out["V1_flow"] and out["V1_limits"] == ["1", "0"], V2=out["V2_invariant"] and out["V2_rank"] == 12,
                 V3=out["V3_scalar_equation"] and out["V3_gauss_form"], V4=sorted(out["V4_exponents"]) == ["0", "2"],
                 V5=out["V5_rel_diff"] < 1e-8 and out["V5_spin0_is_translation"] and float(gval) != 0.0)
    out.update(gates=gates, REG5="pass" if all(gates.values()) else "fail", seconds=time.time() - t0)
    (HERE / "reg5_round_sector0.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    main()
