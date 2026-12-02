"""Registered test: the cubic coupling of Helike to two charge-1 directions.

Registration: docs/research/the-arrow-has-charge-one-2026-12-02.md, section "Registered before computing",
committed before this script was written. Controls C0, C1 and C2; question Q1 in parts (a), (b) and (c); and
consequence Q2. The registration did not fix epsilon for Q2; four values are reported and 1e-6 is used for the gate.
Writes cubic.json; exits 1 if a control fails (Q1 and Q2 are reported either way).
usage: python research/charge-parity-20261202/cubic.py
"""
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCES = {
    "scripts/ricci_su3_test2_family.py": "2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305",
    "scripts/ricci_su2_spin_sector.py": "9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50",
}
for rel, want in SOURCES.items():
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want, rel
sys.path.insert(0, str(ROOT / "scripts"))
import ricci_su3_test2_family as src  # noqa: E402

T_BERGER, Y = 3.0, 1.5
G_METRIC = [T_BERGER, 1.0, 1.0]
SPIN, C, F = src.su2_data()
I3 = np.eye(3)
J1 = np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0]], float)
JGEN = np.kron(J1, I3) + np.kron(I3, J1)       # co-rotation; vector index = 3 * coframe + gauge
RHALF = np.kron(np.diag([1., -1., -1.]), np.diag([1., -1., -1.]))
S = np.sqrt(np.asarray(G_METRIC))
CS = C * S[None, None, :] / (S[:, None, None] * S[None, :, None])   # as in energy()


def cubic_poly(x):
    return 30 * x**3 + 55 * math.sqrt(3) * x * x / 2 - 775 * x / 2 + 657 * math.sqrt(3) / 8


def background(x):
    return [x * I3[0], Y * I3[1], Y * I3[2]]


def split(v):
    return [v[3 * i:3 * i + 3] for i in range(3)]


def br(a, b):
    return src.adm(a, F) @ b


def energy_at(M, v):
    d = split(v)
    return src.energy(C, G_METRIC, F, [M[i] + d[i] for i in range(3)])


def E3(M, v):
    """Exact cubic part: sum_{i<j} <L_ij(d), [d_i, d_j]>."""
    d = split(v)
    out = 0.0
    for i, j in itertools.combinations(range(3), 2):
        L = br(M[i], d[j]) + br(d[i], M[j]) - sum(CS[i, j, k] * d[k] for k in range(3))
        out += float(L @ br(d[i], d[j]))
    return out


def trilinear(M):
    """Symmetric tensor with E3(v) = T(v, v, v), by exact polarization of a cubic form."""
    e = np.eye(9)
    T = np.zeros((9, 9, 9))
    for p, q, r in itertools.product(range(9), repeat=3):
        a, b, c = e[p], e[q], e[r]
        T[p, q, r] = (E3(M, a + b + c) - E3(M, a + b) - E3(M, a + c) - E3(M, b + c)
                      + E3(M, a) + E3(M, b) + E3(M, c)) / 6
    return T


def hessian(M):
    h, g = src.hessian_and_gauge(C, G_METRIC, F, M, SPIN.spin_rep(0))
    assert not np.any(np.abs(h.imag) > 0) and not np.any(np.abs(g.imag) > 0)
    return h.real, g.real


def poly_coeffs(M, v):
    """Exact coefficients of the quartic s -> E(M + s v) from 9 symmetric points (least squares, degree 4)."""
    s = np.linspace(-1, 1, 9)
    vals = np.array([energy_at(M, si * v) for si in s])
    return np.polynomial.polynomial.polyfit(s, vals, 4)


def charge_spaces():
    w, V = np.linalg.eigh(-JGEN @ JGEN)
    spaces = {q: V[:, np.abs(w - q * q) < 1e-9] for q in (0, 1, 2)}
    assert [spaces[q].shape[1] for q in (0, 1, 2)] == [3, 4, 2]
    return spaces


def contract(T, A, B, Cm):
    return np.einsum("pqr,pi,qj,rk->ijk", T, A, B, Cm)


def kappa(T, Hb, Vb, norm):
    """max over unit h in span(Hb), unit v in span(Vb) of |T(h, v, v)|, relative to norm."""
    best = 0.0
    for a in np.linspace(0, math.pi, 721):
        h = Hb @ np.array([math.cos(a), math.sin(a)])
        K = Vb.T @ np.einsum("pqr,p->qr", T, h) @ Vb
        best = max(best, float(np.abs(np.linalg.eigvalsh(0.5 * (K + K.T))).max()))
    return best / norm


def rival_doublet(x):
    h, g = hessian(background(x))
    A = h + g @ g.T
    w, V = np.linalg.eigh(A)
    Q = charge_spaces()
    if x in (-3.0, -5.0):
        for s0 in (0, 2):
            B = V[:, s0:s0 + 2]
            if np.linalg.norm(Q[1].T @ B) > 1 - 1e-9 and abs(w[s0] - w[s0 + 1]) < 1e-9 * abs(w).max():
                return B, float(w[s0])
        raise AssertionError("no charge-1 doublet among the lowest four")
    B = V[:, :4]
    rw, rv = np.linalg.eigh(B.T @ RHALF @ B)
    return B @ rv[:, rw < 0], float(w[0])


def main():
    rng = np.random.default_rng(20261202)
    crossing = brentq(cubic_poly, -5, -4, xtol=1e-15)
    Q = charge_spaces()
    Hk = np.linalg.qr(np.stack([np.kron(I3[1] + 1j * I3[2], I3[1] + 1j * I3[2]).real,
                                np.kron(I3[1] + 1j * I3[2], I3[1] + 1j * I3[2]).imag], 1))[0]
    assert np.linalg.norm(Hk - Q[2] @ (Q[2].T @ Hk)) < 1e-12, "charge-2 space is the Helike plane"
    out = dict(registration="docs/research/the-arrow-has-charge-one-2026-12-02.md", sources=SOURCES,
               t=T_BERGER, y=Y, points={})
    controls_ok = True
    for name, x in (("before", -3.0), ("after", -5.0), ("tie", crossing)):
        M = background(x)
        H, G = hessian(M)
        rec = dict(x=x)
        grad = np.array([(energy_at(M, 1e-6 * e) - energy_at(M, -1e-6 * e)) / 2e-6 for e in np.eye(9)])
        rec["gradient_norm"] = float(np.linalg.norm(grad))
        # C0: exact cubic and the Hessian constant
        e3_err, ks = 0.0, []
        for _ in range(20):
            v = rng.standard_normal(9)
            co = poly_coeffs(M, v)
            e3_err = max(e3_err, abs(co[3] - E3(M, v)) / max(abs(co[3]), 1e-300))
            ks.append(float(v @ H @ v) / co[2])
        k = float(np.median(ks))
        rec["C0"] = dict(e3_max_relative_error=e3_err, hessian_constant_k=k,
                         k_spread=float((max(ks) - min(ks)) / abs(k)))
        c0 = e3_err < 1e-8 and rec["C0"]["k_spread"] < 1e-8
        T = trilinear(M)
        nT = float(np.linalg.norm(T))
        # C1: selection rule
        Hs, Vs, Bs = Q[2], Q[1], Q[0]
        forbidden = {"HHH": (Hs, Hs, Hs), "HHV": (Hs, Hs, Vs), "HVB": (Hs, Vs, Bs),
                     "HBB": (Hs, Bs, Bs), "VVV": (Vs, Vs, Vs), "VBB": (Vs, Bs, Bs)}
        c1_vals = {k_: float(np.linalg.norm(contract(T, *b)) / nT) for k_, b in forbidden.items()}
        allowed = {"HVV": (Hs, Vs, Vs), "HHB": (Hs, Hs, Bs), "VVB": (Vs, Vs, Bs), "BBB": (Bs, Bs, Bs)}
        rec["C1"] = dict(forbidden_relative=c1_vals,
                         allowed_relative={k_: float(np.linalg.norm(contract(T, *b)) / nT) for k_, b in allowed.items()})
        c1 = max(c1_vals.values()) < 1e-12
        # C2: central difference of the published Hessian along Helike equals 3 k T(h, ., .)
        c2_err = 0.0
        for h in Hk.T:
            eps = 1e-4
            Hp, _ = hessian([M[i] + eps * split(h)[i] for i in range(3)])
            Hm, _ = hessian([M[i] - eps * split(h)[i] for i in range(3)])
            dH = (Hp - Hm) / (2 * eps)
            pred = 3 * k * np.einsum("pqr,p->qr", T, h)
            c2_err = max(c2_err, float(np.linalg.norm(dH - pred) / np.linalg.norm(pred)))
        rec["C2"] = dict(max_relative_error=c2_err)
        c2 = c2_err < 1e-6
        controls_ok &= c0 and c1 and c2
        rec["controls"] = dict(C0=c0, C1=c1, C2=c2)
        # Q1
        Vr, lam = rival_doublet(x)
        assert np.linalg.norm(Vr - Q[1] @ (Q[1].T @ Vr)) < 1e-9, "rival doublet has charge 1"
        ns = np.linalg.svd(G.T @ Vs)[2][np.linalg.matrix_rank(G.T @ Vs, 1e-10):]
        Vc = Vs @ ns.T
        verdict = lambda kap: "present" if kap > 1e-8 else ("absent" if kap < 1e-12 else "unresolved")  # noqa: E731
        q1 = {}
        for part, basis in (("a_all_charge_one", Vs), ("b_rival_doublet", Vr), ("c_gauge_orthogonal", Vc)):
            kap = kappa(T, Hk, basis, nT)
            q1[part] = dict(dim=int(basis.shape[1]), kappa=kap, verdict=verdict(kap))
        rec["Q1"] = q1
        rec["rival_eigenvalue"] = lam
        # Q2: split of the rival doublet of H along Helike
        h = Hk[:, 0]
        K = Vr.T @ np.einsum("pqr,p->qr", T, h) @ Vr
        c_pred = float(3 * k * np.abs(np.linalg.eigvalsh(0.5 * (K + K.T))).max())
        base = Vr.T @ H @ Vr
        q2 = dict(predicted_slope=c_pred, doublet_of_H=np.linalg.eigvalsh(base).tolist(), runs=[])
        for eps in (1e-4, 1e-5, 1e-6, 1e-7):
            Hp, _ = hessian([M[i] + eps * split(h)[i] for i in range(3)])
            shifts = np.linalg.eigvalsh(Vr.T @ Hp @ Vr) - np.linalg.eigvalsh(base).mean()
            slope = float((shifts[1] - shifts[0]) / (2 * eps))
            q2["runs"].append(dict(eps=eps, shifts=shifts.tolist(), measured_slope=slope,
                                   slope_relative_error=abs(slope - c_pred) / c_pred if c_pred else None,
                                   sum_over_split=float(abs(shifts.sum()) / abs(shifts[1] - shifts[0]))
                                   if shifts[1] != shifts[0] else None))
        gate = next(r for r in q2["runs"] if r["eps"] == 1e-6)
        q2["gate_eps_1e-6"] = bool(c_pred > 0 and gate["slope_relative_error"] < 1e-6 and gate["sum_over_split"] < 1e-6)
        rec["Q2"] = q2
        out["points"][name] = rec
        print(f"{name} x={x:.10f} |grad E|={rec['gradient_norm']:.4g} controls {rec['controls']} "
              f"C1 max {max(c1_vals.values()):.1e}  k={k:.6g}")
        print("   Q1", {p: (v['dim'], f"{v['kappa']:.4e}", v['verdict']) for p, v in q1.items()})
        print("   Q2 predicted slope", f"{c_pred:.10g}", "measured",
              [(r['eps'], f"{r['measured_slope']:.10g}", f"{r['slope_relative_error']:.1e}", f"{r['sum_over_split']:.1e}")
               for r in q2["runs"]], "gate", q2["gate_eps_1e-6"])
    out["status"] = "CONTROLS PASS" if controls_ok else "CONTROL FAILED"
    (HERE / "cubic.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(out["status"])
    sys.exit(0 if controls_ok else 1)


if __name__ == "__main__":
    main()
