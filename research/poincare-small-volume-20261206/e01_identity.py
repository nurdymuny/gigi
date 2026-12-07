"""E0.1: the operator identity behind the 144 - 44 lambda law, checked exactly.

Claim (round sphere t = 1, background M = lambda * 1, sector j, builder conventions):
    H + G G^*  =  (2J + L + 2 lambda S)^2 + 2 - 8 (lambda^2 - lambda) L.S
on frame (spin 1, L) x colour (spin 1, S) x V_j (spin s = j/2, J), with (L_k)_ab = (S_k)_ab = -i eps_kab and
rho(e_k) = -2i J_k. Both sides are quadratic in lambda, so exact equality at lambda = 0, 1, 2 proves it for all lambda.

Part 1 (exact): sympy, the builder's formulas (scripts/ricci_su3_test2_family.hessian_and_gauge) transcribed with
exact radicals, for j = 4, 6 and 12, at lambda = 0, 1, 2. Every entry of the difference must simplify to exactly 0.
Part 2 (floating point, against the hash-checked builder itself): entrywise difference for j = 4 ... 24, which
confirms the transcription in part 1 is the builder.
Writes e01_identity.json."""
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def spin_exact(s):
    m = [s - k for k in range(int(2 * s) + 1)]
    d = len(m)
    Jz = sp.diag(*m)
    Jp = sp.zeros(d, d)
    for k in range(1, d):
        Jp[k - 1, k] = sp.sqrt(s * (s + 1) - m[k] * (m[k] + 1))
    Jm = Jp.T
    return [(Jp + Jm) / 2, (Jp - Jm) / (2 * sp.I), Jz]


EPS = {(0, 1, 2): 1, (1, 2, 0): 1, (2, 0, 1): 1, (1, 0, 2): -1, (2, 1, 0): -1, (0, 2, 1): -1}


def eps(a, b, c):
    return EPS.get((a, b, c), 0)


def kron(*Ms):
    out = Ms[0]
    for X in Ms[1:]:
        out = sp.kronecker_product(out, X)
    return out


def builder_exact(j, lam):
    """hessian_and_gauge at metric (1,1,1), C = 2 eps (frame), f = eps (gauge), M_i = 2 lam e_i, rho = -2i J."""
    s = sp.Rational(j, 2)
    J = spin_exact(s)
    d = j + 1
    rho = [-2 * sp.I * X for X in J]
    r = 3
    n = r * d
    Ir, Id = sp.eye(r), sp.eye(d)
    Mv = [[2 * lam if a == i else 0 for a in range(3)] for i in range(3)]
    adm = lambda v: sp.Matrix(3, 3, lambda b, c: sum(v[a] * eps(a, c, b) for a in range(3)))  # noqa: E731
    deriv = [kron(Ir, rho[i]) for i in range(3)]
    ad = [kron(adm(Mv[i]), Id) for i in range(3)]
    L = [deriv[i] + ad[i] for i in range(3)]
    N = 3 * n
    H = sp.zeros(N, N)
    for (i, k) in [(0, 1), (0, 2), (1, 2)]:
        D = sp.zeros(n, N)
        D[:, k * n:(k + 1) * n] += L[i]
        D[:, i * n:(i + 1) * n] -= L[k]
        for q in range(3):
            if eps(i, k, q):
                D[:, q * n:(q + 1) * n] -= 2 * eps(i, k, q) * sp.eye(n)
        H += D.H * D
    for (i, k) in [(0, 1), (0, 2), (1, 2)]:
        Fik = adm(Mv[i]) * sp.Matrix(Mv[k]) - sum((2 * eps(i, k, q) * sp.Matrix(Mv[q]) for q in range(3)), sp.zeros(3, 1))
        P = sp.Matrix(3, 3, lambda b, c: sum(Fik[a] * eps(b, c, a) for a in range(3)))
        blk = kron(P, Id)
        H[i * n:(i + 1) * n, k * n:(k + 1) * n] += blk
        H[k * n:(k + 1) * n, i * n:(i + 1) * n] += blk.T
    H = (H + H.H) / 2
    G = sp.Matrix.vstack(*L)
    return H + G * G.H


def model_exact(j, lam):
    s = sp.Rational(j, 2)
    J = spin_exact(s)
    d = j + 1
    I3, Id = sp.eye(3), sp.eye(d)
    Lg = [sp.Matrix(3, 3, lambda a, b: -sp.I * eps(k, a, b)) for k in range(3)]
    Jt = [kron(I3, I3, X) for X in J]
    Lt = [kron(X, I3, Id) for X in Lg]
    St = [kron(I3, X, Id) for X in Lg]
    K = [2 * Jt[i] + Lt[i] + 2 * lam * St[i] for i in range(3)]
    LS = sum((Lt[i] * St[i] for i in range(3)), sp.zeros(9 * d, 9 * d))
    return sum((X * X for X in K), sp.zeros(9 * d, 9 * d)) + 2 * sp.eye(9 * d) - 8 * (lam ** 2 - lam) * LS


def exact_part(js=(4, 6, 12), lams=(0, 1, 2)):
    rows = []
    for j in js:
        for lam in lams:
            t0 = time.time()
            Dm = (builder_exact(j, sp.Integer(lam)) - model_exact(j, sp.Integer(lam))).applyfunc(sp.expand)
            nonzero = sum(1 for x in Dm if sp.simplify(x) != 0)
            rows.append(dict(j=j, lam=lam, size=Dm.shape[0], nonzero_entries=nonzero, seconds=round(time.time() - t0, 1)))
            print(rows[-1], flush=True)
    return rows


def float_part():
    SOURCES = {
        "scripts/ricci_su3_test2_family.py": "2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305",
        "scripts/ricci_su2_spin_sector.py": "9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50",
    }
    for rel, want in SOURCES.items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want, rel
    sys.path.insert(0, str(ROOT / "scripts"))
    import ricci_su3_test2_family as src
    SPIN, C, F = src.su2_data()
    rows = []
    for j in (4, 6, 8, 12, 20, 24):
        worst = 0.0
        for lam in (-1.3, 0.0, 0.7, 1.0, 2.2, 36 / 11):
            M = [2 * lam * np.eye(3)[i] for i in range(3)]
            H, G = src.hessian_and_gauge(C, [1.0, 1.0, 1.0], F, M, SPIN.spin_rep(j))
            A = H + G @ G.conj().T
            mod = np.array(model_exact(j, sp.Float(lam, 30)).evalf(20), dtype=complex) if j <= 8 else None
            if mod is None:
                mod = model_float(j, lam)
            worst = max(worst, float(np.abs(A - mod).max()))
        rows.append(dict(j=j, max_abs_entry_difference=worst))
        print(rows[-1], flush=True)
    return rows


def model_float(j, lam):
    s = j / 2
    m = np.arange(s, -s - 1, -1)
    d = len(m)
    Jz = np.diag(m).astype(complex)
    Jp = np.zeros((d, d), complex)
    for k in range(1, d):
        Jp[k - 1, k] = np.sqrt(s * (s + 1) - m[k] * (m[k] + 1))
    J = [(Jp + Jp.conj().T) / 2, (Jp - Jp.conj().T) / (2j), Jz]
    E = np.zeros((3, 3, 3))
    for (a, b, c), v in EPS.items():
        E[a, b, c] = v
    Lg = [-1j * E[k] for k in range(3)]
    I3, Id = np.eye(3), np.eye(d)
    Jt = [np.kron(np.kron(I3, I3), X) for X in J]
    Lt = [np.kron(np.kron(X, I3), Id) for X in Lg]
    St = [np.kron(np.kron(I3, X), Id) for X in Lg]
    K = [2 * Jt[i] + Lt[i] + 2 * lam * St[i] for i in range(3)]
    LS = sum(Lt[i] @ St[i] for i in range(3))
    return sum(X @ X for X in K) + 2 * np.eye(9 * d) - 8 * (lam ** 2 - lam) * LS


if __name__ == "__main__":
    out = {"float_vs_hash_checked_builder": float_part(), "exact": exact_part()}
    out["exact_identity_holds"] = all(r["nonzero_entries"] == 0 for r in out["exact"])
    (HERE / "e01_identity.json").write_text(json.dumps(out, indent=1) + "\n")
    print("exact identity holds:", out["exact_identity_holds"])
