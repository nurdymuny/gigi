"""Registered test: does a Helike amplitude soften the upper edge into an avoided crossing?

Registration: docs/research/the-upper-edge-softens-prereg-2026-12-02.md (committed before this script).
Controls U0, U1 and U2; predictions P1 to P4; report P5. Writes upper.json; exits 1 on a failed control.
usage: python research/charge-parity-20261202/upper.py
"""
import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize_scalar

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

J, TV, Y = 4, 3.0, 1.5
X_ARCHIVE = -0.3715817251504504
SPIN, C, F = src.su2_data()
RHO = SPIN.spin_rep(J)
D_V = RHO[0].shape[0]
I3, IV = np.eye(3), np.eye(D_V)
J1 = np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0]], float)
LF = np.kron(np.kron(1j * J1, I3), IV)
LG = np.kron(np.kron(I3, 1j * J1), IV)
KV = np.kron(np.kron(I3, I3), 0.5j * RHO[0])
W0 = np.kron(I3[1] + 1j * I3[2], I3[1] + 1j * I3[2])
H1, H2 = W0.real / np.linalg.norm(W0.real), W0.imag / np.linalg.norm(W0.imag)


def twist_formula(x):
    return (x + (J + 2) / math.sqrt(TV)) ** 2 + 2 * math.sqrt(TV) * x - Y * Y


def operator(x, a=0.0, h=H1):
    M = [x * I3[0], Y * I3[1], Y * I3[2]]
    M = [M[i] + a * h[3 * i:3 * i + 3] for i in range(3)]
    hh, g = src.hessian_and_gauge(C, [TV, 1.0, 1.0], F, M, RHO)
    A = hh + g @ g.conj().T
    return 0.5 * (A + A.conj().T)


def rel_comm(A, B):
    return float(np.linalg.norm(A @ B - B @ A) / np.linalg.norm(A))


def fit_charge():
    tests = [operator(x) for x in (-1.0, X_ARCHIVE, 0.0)]
    works = []
    for sf, sg, sv in itertools.product((1, -1), repeat=3):
        if sf < 0:
            continue                                   # overall sign fixed afterwards by the twist
        Q = sf * LF + sg * LG + sv * KV
        worst = max(rel_comm(A, Q) for A in tests)
        works.append(((sf, sg, sv), worst))
    good = [s for s, w in works if w < 1e-13]
    return works, good


def charge_basis(Q):
    q, V = np.linalg.eigh(Q)
    qr = np.round(q).astype(int)
    assert np.abs(q - qr).max() < 1e-12
    return {k: V[:, qr == k] for k in sorted(set(qr.tolist()))}


def lowest_in(A, B):
    w, v = np.linalg.eigh(B.conj().T @ A @ B)
    return w[0], B @ v[:, 0]


def main():
    out = dict(registration="docs/research/the-upper-edge-softens-prereg-2026-12-02.md", sources=SOURCES, j=J)
    works, good = fit_charge()
    out["U0_sign_patterns"] = [dict(signs=s, worst_relative_commutator=w) for s, w in works]
    u0 = len(good) == 1
    if not u0:
        out["status"] = "CONTROL FAILED (U0 sign fit)"
        (HERE / "upper.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(out["status"], works)
        sys.exit(1)
    sf, sg, sv = good[0]
    Q = sf * LF + sg * LG + sv * KV
    basis = charge_basis(Q)
    tw_err = {}
    for sgn in (1, -1):
        b = basis.get(sgn * (J // 2 + 2))
        if b is not None and b.shape[1] == 1:
            tw_err[sgn] = max(abs(lowest_in(operator(x), b)[0] - twist_formula(x)) for x in (-1.0, X_ARCHIVE, 0.0))
    sgn = min(tw_err, key=tw_err.get)
    if sgn < 0:
        Q = -Q
        basis = charge_basis(Q)
    TW, ZERO = basis[J // 2 + 2], basis[0]

    def twist(x, a=0.0, h=H1):
        return lowest_in(operator(x, a, h), TW)

    def rival(x):
        return lowest_in(operator(x), ZERO)

    xu = brentq(lambda x: rival(x)[0] - twist(x)[0], -0.6, -0.2, xtol=1e-15, rtol=4 * np.finfo(float).eps)
    U0 = u0 and tw_err[sgn] < 1e-10 and abs(xu - X_ARCHIVE) < 1e-10
    out["U0"] = dict(signs=[sf, sg, sv], twist_charge=J // 2 + 2, twist_formula_max_error=tw_err[sgn],
                     edge=xu, archive=X_ARCHIVE, difference=xu - X_ARCHIVE, passed=bool(U0))

    qv, qV = np.linalg.eigh(Q)
    Rh = (qV * np.exp(1j * math.pi * qv)) @ qV.conj().T
    u1c = max(rel_comm(operator(x, a, h), Rh) for x in (xu - 0.1, xu, xu + 0.1)
              for a in (0.01, 0.1, 0.5) for h in (H1, H2))
    lam_u, tvec = twist(xu)
    _, rvec = rival(xu)
    parity = [float(np.real(v.conj() @ Rh @ v)) for v in (tvec, rvec)]
    U1 = u1c < 1e-13 and all(abs(p - 1) < 1e-12 for p in parity)
    out["U1"] = dict(max_relative_commutator=u1c, half_turn_twist=parity[0], half_turn_rival=parity[1], passed=bool(U1))

    # exact expansion A = A0 + a A1 + a^2 A2 (A is quadratic in the background)
    def expansion(x, h=H1, e=0.5):
        Ap, Am, A0 = operator(x, e, h), operator(x, -e, h), operator(x)
        return A0, (Ap - Am) / (2 * e), (Ap + Am - 2 * A0) / (2 * e * e)

    A0, A1, A2 = expansion(xu)
    w0, V0 = np.linalg.eigh(A0)
    Dmask = np.abs(w0 - lam_u) < 1e-9
    Dset = V0[:, Dmask]
    out["degenerate_set_dimension"] = int(Dmask.sum())

    def near(x, a, h=H1, k=None):
        ev = np.linalg.eigvalsh(operator(x, a, h))
        k = k or int(Dmask.sum())
        return np.sort(ev[np.argsort(np.abs(ev - lam_u))[:k]])

    u2 = 0.0
    for a in (1e-3, 1e-2, 0.1, 0.5):
        ref = near(xu, a)
        for h, s in ((H2, 1), (H1, -1), (H2, -1)):
            u2 = max(u2, float(np.abs(near(xu, s * a, h) - ref).max()))
    U2 = u2 < 1e-10
    out["U2"] = dict(max_spread=u2, passed=bool(U2))

    nA = float(np.linalg.norm(A0))
    p1 = float(np.linalg.norm(Dset.conj().T @ A1 @ Dset) / nA)
    out["P1"] = dict(first_order_block_relative=p1, passed=p1 < 1e-12)

    # The registration says extra degenerate states are "reported and included". The first run found three
    # (the twist's conjugate partner, charge -4); W is evaluated in the charge basis {+4, -4, 0}. Thresholds unchanged.
    Bd = np.column_stack([basis[J // 2 + 2][:, 0], basis[-(J // 2 + 2)][:, 0], rvec]) if Dmask.sum() == 3 \
        else np.column_stack([tvec, rvec])
    assert np.linalg.norm(Bd - Dset @ (Dset.conj().T @ Bd)) < 1e-8, "charge basis spans the degenerate set"
    out_mask = ~Dmask
    Rinv = (V0[:, out_mask] / (lam_u - w0[out_mask])) @ V0[:, out_mask].conj().T
    W = Bd.conj().T @ (A2 + A1 @ Rinv @ A1) @ Bd
    W = 0.5 * (W + W.conj().T)
    entries = {"twist(+4)-rival": complex(W[0, -1])}
    if Bd.shape[1] == 3:
        entries["conjugate(-4)-rival"] = complex(W[1, -1]); entries["twist-conjugate"] = complex(W[0, 1])
    w_tr = math.sqrt(sum(abs(v) ** 2 for k, v in entries.items() if k.endswith("rival")))
    p2 = abs(entries["twist(+4)-rival"]) / nA
    out["P2"] = dict(basis="charge +4, -4, 0" if Bd.shape[1] == 3 else "twist, rival",
                     W_real=W.real.tolist(), W_imag=W.imag.tolist(),
                     entries_abs={k: abs(v) for k, v in entries.items()},
                     entries_relative={k: abs(v) / nA for k, v in entries.items()},
                     w_twist_rival_abs=abs(entries["twist(+4)-rival"]), coupled_combination_abs=w_tr,
                     relative=p2, verdict="present" if p2 > 1e-8 else "absent", passed=bool(p2 > 1e-8))

    eW = np.sort(np.linalg.eigvalsh(W))
    f = lambda a: (near(xu, a) - lam_u) / a**2  # noqa: E731
    rich = 2 * f(5e-4) - f(1e-3)
    p3 = float(np.abs(rich - eW).max() / np.abs(eW).max())
    out["P3"] = dict(eig_W=eW.tolist(), f_1em3=f(1e-3).tolist(), f_5em4=f(5e-4).tolist(), richardson=rich.tolist(),
                     relative_error=p3, passed=p3 < 1e-5)

    P2d = Bd @ Bd.conj().T

    def pair_gap(x, a):
        ev, vec = np.linalg.eigh(operator(x, a))
        weight = np.real(np.einsum("ij,ij->j", vec.conj(), P2d @ vec))
        top = np.sort(ev[np.argsort(weight)[-2:]])
        return top[1] - top[0]

    def min_gap(a, half=0.02, n=4001):
        xs = np.linspace(xu - half, xu + half, n)
        gs = np.array([pair_gap(x, a) for x in xs])
        i = int(np.argmin(gs)); dx = xs[1] - xs[0]
        res = minimize_scalar(lambda x: pair_gap(x, a), bounds=(xs[i] - 2 * dx, xs[i] + 2 * dx), method="bounded",
                              options=dict(xatol=1e-15, maxiter=500))
        return float(res.fun), float(res.x), bool(0 < i < n - 1)

    g1, x1, ok1 = min_gap(1e-2)
    g2, x2, ok2 = min_gap(5e-3)
    rich4 = 2 * g2 / 5e-3**2 - g1 / 1e-2**2
    pred4 = 2 * abs(entries["twist(+4)-rival"])  # as registered: twice the twist-rival entry
    p4 = abs(rich4 - pred4) / pred4
    out["P4"] = dict(min_gap_a_1em2=g1, at_x=x1, min_gap_a_5em3=g2, at_x_2=x2, interior=[ok1, ok2],
                     gap_over_a2=[g1 / 1e-4, g2 / 2.5e-5], richardson=rich4, predicted_2w=pred4,
                     relative_error=p4, passed=bool(ok1 and ok2 and p4 < 1e-3))

    TWP = np.column_stack([basis[J // 2 + 2], basis[-(J // 2 + 2)]])
    rows = []
    for a in (0.01, 0.05, 0.1, 0.2, 0.5):
        xs = np.linspace(xu - 0.6, xu + 0.6, 1201)
        wt = []
        for x in xs:
            ev, vec = np.linalg.eigh(operator(x, a))
            # P5 is report-only; the twist has an exact conjugate partner, so its weight is read on the pair.
            wt.append(float(np.linalg.norm(TWP.conj().T @ vec[:, 0]) ** 2))
        wt = np.array(wt)
        inside = xs[(wt > 0.1) & (wt < 0.9)]
        g, xg, okg = min_gap(a, half=0.3, n=1201)
        rows.append(dict(a=a, handover_window=None if inside.size == 0 else [float(inside.min()), float(inside.max())],
                         handover_width=None if inside.size == 0 else float(inside.max() - inside.min()),
                         twist_weight_left=float(wt[0]), twist_weight_right=float(wt[-1]),
                         min_gap=g, min_gap_x=xg, min_gap_interior=okg, gap_over_2w_a2=g / (pred4 * a * a)))
    out["P5"] = rows
    controls = U0 and U1 and U2
    out["status"] = "CONTROLS PASS" if controls else "CONTROL FAILED"
    (HERE / "upper.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    for k in ("U0", "U1", "U2", "P1", "P2", "P3", "P4"):
        print(k, "PASS" if out[k]["passed"] else "FAIL",
              {kk: v for kk, v in out[k].items() if kk not in ("passed", "W_real", "W_imag")})
    print("degenerate set dim", out["degenerate_set_dimension"])
    for r in rows:
        print("P5", r)
    print(out["status"])
    sys.exit(0 if controls else 1)


if __name__ == "__main__":
    main()
