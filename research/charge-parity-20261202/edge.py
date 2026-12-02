"""Registered test: does a Helike amplitude move her own lower edge?

Registration: docs/research/does-she-reach-her-edge-sooner-prereg-2026-12-02.md (committed before this script).
Controls E0, E1 and E2; predictions P1, P2 and P3; report P4. Writes edge.json; exits 1 on a failed control.
usage: python research/charge-parity-20261202/edge.py
"""
import hashlib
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

Y = 1.5
SPIN, C, F = src.su2_data()
I3 = np.eye(3)
R = np.kron(np.diag([1., -1., -1.]), np.diag([1., -1., -1.]))
RW, RV = np.linalg.eigh(R)
EVEN, ODD = RV[:, RW > 0], RV[:, RW < 0]
W = np.kron(I3[1] + 1j * I3[2], I3[1] + 1j * I3[2])
H1, H2 = W.real / np.linalg.norm(W.real), W.imag / np.linalg.norm(W.imag)
ROOT3 = math.sqrt(3)


def helike(x):
    return x * x + 10 * ROOT3 * x / 3 - 11 / 12


def rival(x):
    a, b, d = 35 / 6, 5 * ROOT3 - 3 * x, x * x + 57 / 4
    return (a + d - math.hypot(a - d, 2 * b)) / 2


def paper_cubic(x):
    return 30 * x**3 + 55 * ROOT3 * x * x / 2 - 775 * x / 2 + 657 * ROOT3 / 8


def operator(x, a=0.0, h=H1):
    M = [x * I3[0], Y * I3[1], Y * I3[2]]
    M = [M[i] + a * h[3 * i:3 * i + 3] for i in range(3)]
    hh, g = src.hessian_and_gauge(C, [3.0, 1.0, 1.0], F, M, SPIN.spin_rep(0))
    A = hh + g @ g.conj().T
    assert np.abs(A.imag).max() == 0
    return A.real


def levels(x, a=0.0, h=H1):
    A = operator(x, a, h)
    return (np.linalg.eigvalsh(EVEN.T @ A @ EVEN)[0], np.linalg.eigvalsh(ODD.T @ A @ ODD)[0],
            float(np.linalg.norm(A @ R - R @ A) / np.linalg.norm(A)))


def delta(x, a=0.0, h=H1):
    lp, lm, _ = levels(x, a, h)
    return lm - lp


def edge(a=0.0, h=H1):
    lo, hi = delta(-5, a, h), delta(-4, a, h)
    if not (lo < 0 < hi):
        return None
    return brentq(lambda x: delta(x, a, h), -5, -4, xtol=1e-14, rtol=4 * np.finfo(float).eps, maxiter=500)


def main():
    out = dict(registration="docs/research/does-she-reach-her-edge-sooner-prereg-2026-12-02.md", sources=SOURCES)
    x0_paper = brentq(paper_cubic, -5, -4, xtol=1e-15)
    x0 = edge()
    grid = np.linspace(-5, -4, 201)
    signs = np.sign([delta(x) for x in grid])
    E0 = abs(x0 - x0_paper) < 1e-10 and int(np.sum(signs[1:] != signs[:-1])) == 1
    closed = max(max(abs(levels(x)[0] - helike(x)), abs(levels(x)[1] - rival(x))) for x in grid[::20])
    out["E0"] = dict(edge_a0=x0, paper_root=x0_paper, difference=x0 - x0_paper, closed_form_max_error=closed, passed=E0)

    amps = [1e-4, 5e-4, 1e-3, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5]
    comm_max, e2_max, edges = 0.0, 0.0, {}
    for a in amps:
        variants = [edge(s * a, h) for h in (H1, H2) for s in (1, -1)]
        if all(v is not None for v in variants):
            e2_max = max(e2_max, max(variants) - min(variants))
        edges[a] = variants[0]
        for x in (-5, -4.6, -4, x0):
            comm_max = max(comm_max, levels(x, a)[2], levels(x, -a, H2)[2])
    E1, E2 = comm_max < 1e-13, e2_max < 1e-10
    out["E1"] = dict(max_relative_commutator=comm_max, passed=E1)
    out["E2"] = dict(max_spread_over_h1_h2_and_sign=e2_max, passed=E2)

    # P1, P2: first-order change of A along h at the a = 0 edge (A is quadratic in M: central difference is exact)
    eps = 1e-3
    dA = (operator(x0, eps) - operator(x0, -eps)) / (2 * eps)
    A0 = operator(x0)
    w, V = np.linalg.eigh(A0)
    B = V[:, :4]
    bw, bv = np.linalg.eigh(B.T @ R @ B)
    Hel, Riv = B @ bv[:, bw > 0], B @ bv[:, bw < 0]
    scale = float(np.linalg.norm(dA))
    p1 = float(np.linalg.norm(Hel.T @ dA @ Hel) / scale)
    Kr = Riv.T @ dA @ Riv
    kr = np.linalg.eigvalsh(0.5 * (Kr + Kr.T))
    c_A = float(kr.max())
    p2_trace = float(abs(np.trace(Kr)) / scale)
    out["P1"] = dict(helike_first_order_relative=p1, passed=p1 < 1e-12)
    out["P2"] = dict(rival_first_order_eigenvalues=kr.tolist(), c_A=c_A, trace_relative=p2_trace,
                     passed=bool(c_A > 0 and p2_trace < 1e-12))

    # P3: kappa from the closed forms; Richardson from the measured edge
    h = 1e-6
    dDelta = ((rival(x0 + h) - helike(x0 + h)) - (rival(x0 - h) - helike(x0 - h))) / (2 * h)
    kappa = c_A / dDelta
    g = lambda a: (edges[a] - x0) / a  # noqa: E731
    rich = 2 * g(5e-4) - g(1e-3)
    p3_err = abs(rich - kappa) / abs(kappa)
    out["P3"] = dict(dDelta_dx=dDelta, kappa_predicted=kappa, g_at_1em3=g(1e-3), g_at_5em4=g(5e-4), g_at_1em4=g(1e-4),
                     richardson=rich, relative_error=p3_err, kappa_positive=kappa > 0,
                     passed=bool(kappa > 0 and p3_err < 1e-5))

    # P4: finite amplitude, reported
    big = [a for a in amps if a >= 0.01]
    rows = []
    for a in big:
        e = edges[a]
        rows.append(dict(a=a, edge=e, shift=None if e is None else e - x0,
                         linear_prediction=kappa * a, ratio_to_linear=None if e is None else (e - x0) / (kappa * a)))
    fit_a = np.array([r["a"] for r in rows if r["edge"] is not None and r["a"] <= 0.1])
    fit_s = np.array([r["shift"] for r in rows if r["edge"] is not None and r["a"] <= 0.1])
    quad = np.polyfit(fit_a, fit_s, 2).tolist() if len(fit_a) >= 3 else None
    out["P4"] = dict(rows=rows, quadratic_fit_a_le_0p1=quad)
    controls = E0 and E1 and E2
    out["status"] = "CONTROLS PASS" if controls else "CONTROL FAILED"
    (HERE / "edge.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for k in ("E0", "E1", "E2", "P1", "P2", "P3"):
        print(k, "PASS" if out[k]["passed"] else "FAIL",
              {kk: v for kk, v in out[k].items() if kk != "passed" and not isinstance(v, list)})
    for r in rows:
        print("P4", r)
    print("quadratic fit (c2, c1, c0) for a <= 0.1:", quad)
    print(out["status"])
    sys.exit(0 if controls else 1)


if __name__ == "__main__":
    main()
