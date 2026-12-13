"""CROSSING-SPEC.md (registered, Amendment 1 before code): quarter-turn parity, rival half-turn parity, certified
diagonal shifts and crossing shift, and a floating-point scan of the avoided crossing. Writes crossing-receipt.json."""
import json
import time
from pathlib import Path

import numpy as np
import sympy as sp
from flint import acb_mat, arb, ctx
from scipy.optimize import minimize_scalar

from coupling import block, coupling_entry, interval, normalized_chart, verified_solve
from model import X, assemble
from run_certificate import LO, HI, bounds, enclose_matrix

ctx.prec = 160
HERE = Path(__file__).resolve().parent
KAPPA = (0.167238233215 + 0.167238233238) / 2       # certified pair norm (SYMMETRY-RESULTS.md), midpoint


def half_turn():
    d = 5
    weights = list(range(2, -3, -1))
    jp = sp.zeros(d)
    for j, m in enumerate(weights):
        if j:
            jp[j-1, j] = sp.sqrt((2-m)*(3+m))
    rho1 = -sp.I*(jp+jp.T)
    R = sp.diag(-1, 1, -1)
    u3 = sp.Matrix([[0, 1, 0], [1/sp.sqrt(2), 0, 1/sp.sqrt(2)], [-sp.I/sp.sqrt(2), 0, sp.I/sp.sqrt(2)]])
    u = sp.kronecker_product(u3, u3, sp.eye(d))
    v = -sp.I*sp.kronecker_product(u3, sp.eye(d))
    D = sp.simplify((sp.pi*rho1/2).exp())
    return sp.diag(sp.simplify(u.H*sp.kronecker_product(R, R, D)*u), sp.simplify(v.H*sp.kronecker_product(R, D)*v))


def main():
    t0 = time.time()
    out = dict(registered=True, amendment=1)
    b, g, charges = assemble()
    n = g.rows
    members = {q: [i for i, c in enumerate(charges) if c == q] for q in range(-4, 5)}
    zero = members[0]
    # Q1: quarter-turn as the charge phase i^q
    P = sp.diag(*[sp.I**q for q in charges])
    q1 = [sp.simplify((P*b[0]*P.H - b[0]).applyfunc(sp.expand)).is_zero_matrix,
          sp.simplify((P*b[1]*P.H + b[1]).applyfunc(sp.expand)).is_zero_matrix,
          sp.simplify((P*b[2]*P.H - b[2]).applyfunc(sp.expand)).is_zero_matrix]
    cluster_phases = [str(sp.I**q) for q in (-4, 0, 4)]
    out["Q1"] = dict(B0_fixed=bool(q1[0]), B1_flipped=bool(q1[1]), B2_fixed=bool(q1[2]), cluster_phases=cluster_phases,
                     passed=bool(all(q1) and cluster_phases == ["1", "1", "1"]))
    print("Q1", out["Q1"], f"{time.time()-t0:.0f}s", flush=True)
    # ball arithmetic on the pinned bracket
    x = interval(LO, HI)
    b0, b1, b2 = (enclose_matrix(m, x) for m in b)
    db0 = enclose_matrix(b[0].applyfunc(lambda a: sp.diff(a, X)), x)
    nfield_zero = sum(i < n for i in zero)
    r, pivot, _ = normalized_chart(block(b0, zero, zero), nfield_zero)
    S = half_turn()
    Sz = enclose_matrix(S.extract(zero, zero), x)
    fz = list(range(nfield_zero))                       # field coordinates of the charge-0 block come first
    rf = acb_mat([[r[i, 0]] for i in fz])
    Sff = acb_mat(len(fz), len(fz), [Sz[i, j] for i in fz for j in fz])
    sig = (rf.conjugate().transpose()*Sff*rf)[0, 0]
    sigma = 1 if sig.real > 0 else -1
    out["Q2"] = dict(sigma_enclosure=dict(real=bounds(sig.real), imag=bounds(sig.imag)), sigma=sigma,
                     passed=bool(sig.real.contains(sigma) and not sig.real.contains(0) and sig.imag.contains(0)))
    # run 1 used a 1e-20 tolerance, stricter than the registered gate ("exclude 0 and equal +-1"); the chart vector is
    # a nullvector only at the root, so the enclosure has the bracket width (kept: crossing-run1-checker-tolerance.json)
    print("Q2", out["Q2"]["sigma"], out["Q2"]["passed"], flush=True)
    # Q3: diagonal shifts and crossing shift
    rH = r.conjugate().transpose()
    dr = (rH*block(b2, zero, zero)*r)[0, 0]
    for q in (-2, 2):
        mid = members[q]
        vq = block(b1, mid, zero)*r
        z, _ = verified_solve(block(b0, mid, mid), vq)
        dr -= (vq.conjugate().transpose()*z)[0, 0]
    dts = {}
    for q in (-4, 4):
        t, mid = members[q], members[q//2]
        val, _ = coupling_entry(block(b2, t, t), block(b1, t, mid), block(b0, mid, mid), block(b1, mid, t),
                                acb_mat([[1]]))
        dts[q] = val
    mup = (rH*block(db0, zero, zero)*r)[0, 0]
    shift = (dts[4].real - dr.real)/mup.real
    out["Q3"] = dict(d_r=bounds(dr.real), d_r_imag=bounds(dr.imag), d_t_minus4=bounds(dts[-4].real),
                     d_t_plus4=bounds(dts[4].real), mu_prime=bounds(mup.real),
                     shift_coefficient_dx_per_e2=bounds(shift),
                     passed=bool(dr.imag.contains(0) and all(v.imag.contains(0) for v in dts.values())
                                 and (dts[4].real - dts[-4].real).contains(0) and not mup.real.contains(0)))
    print("Q3", {k: v for k, v in out["Q3"].items() if k in ("d_r", "d_t_plus4", "mu_prime",
                                                               "shift_coefficient_dx_per_e2")}, flush=True)
    # Q4: floating point scan
    xs_c = float((arb(LO)+arb(HI)).mid())/2
    shift_c = float(shift.mid())
    mup_c = float(mup.real.mid())
    fb = [sp.lambdify(X, m, "numpy") for m in b]
    Sn = np.array(S.evalf(30).tolist(), dtype=complex)[:n, :n]

    def levels(xv, e):
        B = np.array(fb[0](xv), dtype=complex) + e*np.array(fb[1](xv), dtype=complex) + e*e*np.array(fb[2](xv), dtype=complex)
        Hd, G = B[:n, :n], B[:n, n:]
        U, s, Vh = np.linalg.svd(G)
        Q = U[:, G.shape[1]:]
        w, c = np.linalg.eigh(Q.conj().T @ Hd @ Q)
        k = np.argsort(np.abs(w))[:3]
        k = k[np.argsort(w[k])]
        ys = Q @ c[:, k]
        par = np.real(np.einsum("ij,ik,kj->j", ys.conj(), Sn, ys))
        return w[k], par
    scans = {}
    for e in (0.02, 0.01, 0.005):
        width = 6*KAPPA*e*e/abs(mup_c)
        center = xs_c + shift_c*e*e

        def gap(xv):
            w, par = levels(xv, e)
            sg = w[np.sign(par) == sigma]
            return float(sg[-1] - sg[0]) if len(sg) == 2 else np.inf
        grid = np.linspace(center - width, center + width, 61)
        orders_ok = True
        for xv in grid:
            w, par = levels(xv, e)
            orders_ok &= bool(np.sign(par[0]) == sigma and np.sign(par[1]) == -sigma and np.sign(par[2]) == sigma)
        res = minimize_scalar(gap, bounds=(center - width, center + width), method="bounded",
                              options=dict(xatol=1e-14))
        w, par = levels(res.x, e)
        mid = 0.5*(w[0]+w[2])
        scans[str(e)] = dict(min_gap_over_e2=res.fun/(e*e), ratio_to_2kappa=res.fun/(e*e)/(2*KAPPA),
                             x_min_minus_xS=res.x - xs_c, predicted_shift=shift_c*e*e,
                             shift_rel_err=abs((res.x - xs_c) - shift_c*e*e)/abs(shift_c*e*e),
                             middle_offset_rel_gap=abs(w[1]-mid)/(w[2]-w[0]), ordering_constant=orders_ok)
        print("Q4", e, scans[str(e)], f"{time.time()-t0:.0f}s", flush=True)
    devs = [abs(scans[k]["ratio_to_2kappa"]-1) for k in ("0.02", "0.01", "0.005")]
    out["Q4"] = dict(scans=scans, rel_dev=devs, dev_ratios=[devs[0]/devs[1], devs[1]/devs[2]])
    q4a = all(s["ordering_constant"] and s["middle_offset_rel_gap"] < 0.1 for s in scans.values())
    q4b = all(r_ >= 3 for r_ in out["Q4"]["dev_ratios"]) and devs[-1] < 1e-3
    q4c = all(s["shift_rel_err"] < 0.1 for s in scans.values())
    out["Q4"].update(a=bool(q4a), b=bool(q4b), c=bool(q4c))
    gates = dict(Q1=out["Q1"]["passed"], Q2=out["Q2"]["passed"], Q3=out["Q3"]["passed"], Q4a=bool(q4a), Q4b=bool(q4b),
                 Q4c=bool(q4c))
    out.update(gates=gates, verdict="pass" if all(gates.values()) else "fail", seconds=time.time()-t0)
    (HERE / "crossing-receipt.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("gates", "verdict")}, indent=1))
    print("dev ratios", out["Q4"]["dev_ratios"], "devs", devs)


if __name__ == "__main__":
    main()
