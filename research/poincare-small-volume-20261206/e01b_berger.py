"""E0.1 off the round sphere.

Part A. The Berger operator identity on the plane M = diag(a,b,b), checked exactly (sympy, symbols a, b and u = sqrt t):
    H + G G^* = sum_i (2 J_i/s_i + gamma_i L_i + 2 mu_i S_i)^2 + 2t + (4 - 4t) L_0^2 - 2 sum_k phi_k L_k S_k,
    s = (u, 1, 1), gamma = ((2 - u^2)/u, u, u), mu = (a/u, b, b), phi = (4(b^2 - a), 4b(a-1)/u, 4b(a-1)/u),
for j = 4, 6 (fully symbolic) and j = 12 (exact rational sample points: both sides are polynomials in a, b and
Laurent polynomials in u of bounded degree, so the identity at the sampled grid, which is larger than the degrees
allow, proves it). Plus floating-point agreement with the hash-checked builder for j up to 24.

Part B. The first-order split of the soft multiplet at t = 1 on M = lambda * 1, computed exactly by traces against the
exact projector P_K onto total spin K = s - 2 (a polynomial in K^2):
    alpha = Tr(P_K dA) / (2K+1),   beta = Tr(P_K (3 K_0^2 - K(K+1)) dA) / sum_k (3k^2 - K(K+1))^2,
with dA = d/dt of the operator in part A at t = 1. Traces are similarity-invariant, so a non-unitary rational basis
of V_s is used. Checked against alpha = -E_j/3 and beta = -[4j^2 - 8(2j+1) lambda + 24 lambda^2] / [3(j-1)(j-2)].
Writes e01b_berger.json."""
import hashlib
import itertools
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import e01_identity as E1  # noqa: E402  (exact spin matrices and builder transcription conventions)

a, b, u = sp.symbols("a b u", positive=True)
EPS = E1.EPS


def eps(x, y, z):
    return EPS.get((x, y, z), 0)


def builder_exact(j, A_, B_, U_):
    """hessian_and_gauge transcribed exactly: metric (u^2,1,1), C = 2 eps, f = eps, M = (2a/u e0, 2b e1, 2b e2)."""
    A_, B_, U_ = sp.sympify(A_), sp.sympify(B_), sp.sympify(U_)  # exact inputs: no Python float division

    s = sp.Rational(j, 2)
    J = E1.spin_exact(s)
    d = j + 1
    rho = [-2 * sp.I * X for X in J]
    r = 3
    n = r * d
    sq = [U_, 1, 1]
    c = lambda i, k, q: 2 * eps(i, k, q) * sq[q] / (sq[i] * sq[k])  # noqa: E731
    Mv = [[2 * A_ / U_, 0, 0], [0, 2 * B_, 0], [0, 0, 2 * B_]]
    adm = lambda v: sp.Matrix(3, 3, lambda x, y: sum(v[z] * eps(z, y, x) for z in range(3)))  # noqa: E731
    Ir, Id = sp.eye(r), sp.eye(d)
    L = [E1.kron(Ir, rho[i] / sq[i]) + E1.kron(adm(Mv[i]), Id) for i in range(3)]
    N = 3 * n
    H = sp.zeros(N, N)
    for (i, k) in [(0, 1), (0, 2), (1, 2)]:
        D = sp.zeros(n, N)
        D[:, k * n:(k + 1) * n] += L[i]
        D[:, i * n:(i + 1) * n] -= L[k]
        for q in range(3):
            if eps(i, k, q):
                D[:, q * n:(q + 1) * n] -= c(i, k, q) * sp.eye(n)
        H += D.H * D
    for (i, k) in [(0, 1), (0, 2), (1, 2)]:
        Fik = adm(Mv[i]) * sp.Matrix(Mv[k]) - sum((c(i, k, q) * sp.Matrix(Mv[q]) for q in range(3)), sp.zeros(3, 1))
        P = sp.Matrix(3, 3, lambda x, y: sum(Fik[z] * eps(x, y, z) for z in range(3)))
        blk = E1.kron(P, Id)
        H[i * n:(i + 1) * n, k * n:(k + 1) * n] += blk
        H[k * n:(k + 1) * n, i * n:(i + 1) * n] += blk.T
    H = (H + H.H) / 2
    G = sp.Matrix.vstack(*L)
    return H + G * G.H


def spin_ops(j, J=None):
    s = sp.Rational(j, 2)
    J = J or E1.spin_exact(s)
    d = j + 1
    I3, Id = sp.eye(3), sp.eye(d)
    Lg = [sp.Matrix(3, 3, lambda x, y: -sp.I * eps(k, x, y)) for k in range(3)]
    return ([E1.kron(I3, I3, X) for X in J], [E1.kron(X, I3, Id) for X in Lg], [E1.kron(I3, X, Id) for X in Lg])


def model(ops, A_, B_, U_):

    A_, B_, U_ = sp.sympify(A_), sp.sympify(B_), sp.sympify(U_)  # exact inputs: no Python float division
    Jt, Lt, St = ops
    s = [U_, 1, 1]
    gam = [(2 - U_ ** 2) / U_, U_, U_]
    mu = [A_ / U_, B_, B_]
    phi = [4 * (B_ ** 2 - A_), 4 * B_ * (A_ - 1) / U_, 4 * B_ * (A_ - 1) / U_]
    P = [2 * Jt[i] / s[i] + gam[i] * Lt[i] + 2 * mu[i] * St[i] for i in range(3)]
    N = Jt[0].shape[0]
    out = sp.zeros(N, N)
    for X in P:
        out += X * X
    out += 2 * U_ ** 2 * sp.eye(N) + (4 - 4 * U_ ** 2) * Lt[0] * Lt[0]
    for k in range(3):
        out -= 2 * phi[k] * Lt[k] * St[k]
    return out


def part_a():
    rows = []
    for j in (4, 6):
        t0 = time.time()
        Dm = (builder_exact(j, a, b, u) - model(spin_ops(j), a, b, u)).applyfunc(lambda x: sp.simplify(sp.expand(x)))
        rows.append(dict(j=j, mode="symbolic a,b,u", nonzero=sum(1 for x in Dm if x != 0), seconds=round(time.time() - t0, 1)))
        print(rows[-1], flush=True)
    j = 12
    ops = spin_ops(j)
    pts = list(itertools.product([sp.Rational(-1, 2), 0, sp.Rational(1, 3), 2], [sp.Rational(-1, 2), 0, sp.Rational(1, 3), 2],
                                 [sp.Rational(1, 2), 1, sp.Rational(3, 2), 2, 3]))
    t0 = time.time()
    bad = 0
    for (A_, B_, U_) in pts:
        Dm = (builder_exact(j, A_, B_, U_) - model(ops, A_, B_, U_)).applyfunc(sp.expand)
        bad += sum(1 for x in Dm if sp.simplify(x) != 0)
    rows.append(dict(j=12, mode=f"exact at {len(pts)} rational (a,b,u) points", nonzero=bad, seconds=round(time.time() - t0, 1)))
    print(rows[-1], flush=True)
    return rows


def part_a_float():
    SOURCES = {
        "scripts/ricci_su3_test2_family.py": "2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305",
        "scripts/ricci_su2_spin_sector.py": "9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50",
    }
    for rel, want in SOURCES.items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == want, rel
    sys.path.insert(0, str(ROOT / "scripts"))
    import ricci_su3_test2_family as src
    SPIN, C, F = src.su2_data()
    rng = np.random.default_rng(11)
    worst = {}
    for j in (4, 6, 8, 12, 20, 24):
        ops = [[np.array(X.evalf(), dtype=complex) for X in grp] for grp in spin_ops(j)] if j <= 8 else None
        w = 0.0
        for _ in range(4):
            t = float(rng.uniform(0.35, 3.2))
            A_, B_ = rng.uniform(-2, 3, 2)
            M = [2 * A_ * np.eye(3)[0] / math.sqrt(t), 2 * B_ * np.eye(3)[1], 2 * B_ * np.eye(3)[2]]
            H, G = src.hessian_and_gauge(C, [t, 1, 1], F, M, SPIN.spin_rep(j))
            Aop = H + G @ G.conj().T
            w = max(w, float(np.abs(Aop - model_float(j, t, A_, B_)).max()))
        worst[j] = w
    print("float vs builder:", worst, flush=True)
    return worst


def model_float(j, t, A_, B_):
    Jt, Lt, St = E1_float_ops(j)
    s = [math.sqrt(t), 1, 1]
    gam = [(2 - t) / math.sqrt(t), math.sqrt(t), math.sqrt(t)]
    mu = [A_ / math.sqrt(t), B_, B_]
    phi = [4 * (B_ ** 2 - A_), 4 * B_ * (A_ - 1) / math.sqrt(t), 4 * B_ * (A_ - 1) / math.sqrt(t)]
    P = [2 * Jt[i] / s[i] + gam[i] * Lt[i] + 2 * mu[i] * St[i] for i in range(3)]
    N = Jt[0].shape[0]
    return sum(X @ X for X in P) + 2 * t * np.eye(N) + (4 - 4 * t) * Lt[0] @ Lt[0] - 2 * sum(phi[k] * Lt[k] @ St[k] for k in range(3))


def E1_float_ops(j):
    s = j / 2
    m = np.arange(s, -s - 1, -1)
    d = len(m)
    Jz = np.diag(m).astype(complex)
    Jp = np.zeros((d, d), complex)
    for k in range(1, d):
        Jp[k - 1, k] = np.sqrt(s * (s + 1) - m[k] * (m[k] + 1))
    J = [(Jp + Jp.conj().T) / 2, (Jp - Jp.conj().T) / (2j), Jz]
    Ee = np.zeros((3, 3, 3))
    for (x, y, z), v in EPS.items():
        Ee[x, y, z] = v
    Lg = [-1j * Ee[k] for k in range(3)]
    I3, Id = np.eye(3), np.eye(d)
    return ([np.kron(np.kron(I3, I3), X) for X in J], [np.kron(np.kron(X, I3), Id) for X in Lg],
            [np.kron(np.kron(I3, X), Id) for X in Lg])


def rational_spin(s):
    """A non-unitary rational basis of V_s: J+ e_m = (s-m)(s+m+1) e_{m+1}, J- e_m = e_{m-1}, Jz diagonal."""
    m = [s - k for k in range(int(2 * s) + 1)]
    d = len(m)
    Jp = sp.zeros(d, d)
    Jm = sp.zeros(d, d)
    for k in range(1, d):
        Jp[k - 1, k] = (s - m[k]) * (s + m[k] + 1)
        Jm[k, k - 1] = 1
    return [(Jp + Jm) / 2, (Jp - Jm) / (2 * sp.I), sp.diag(*m)]


def part_b():
    rows = []
    lam, tt = sp.symbols("lam tt", real=True)
    for j in (6, 8, 12):
        s = sp.Rational(j, 2)
        K = s - 2
        ops = spin_ops(j, rational_spin(s))
        Jt, Lt, St = ops
        Kt = [Jt[i] + Lt[i] + St[i] for i in range(3)]
        K2 = Kt[0] * Kt[0] + Kt[1] * Kt[1] + Kt[2] * Kt[2]
        N = K2.shape[0]
        P = sp.eye(N)
        for Kp in (s - 1, s, s + 1, s + 2):
            P = P * (K2 - Kp * (Kp + 1) * sp.eye(N)) / (K * (K + 1) - Kp * (Kp + 1))
        Cop = 3 * Kt[0] * Kt[0] - K * (K + 1) * sp.eye(N)
        ks = [K - q for q in range(int(2 * K) + 1)]
        norm = sum((3 * k ** 2 - K * (K + 1)) ** 2 for k in ks)
        for L_ in (0, 1, 2):
            h = sp.symbols("h")
            # derivative in t at t = 1 via u = sqrt t: d/dt = (1/(2u)) d/du at u = 1
            Mu = model(ops, sp.Integer(L_), sp.Integer(L_), 1 + h)
            dA = (Mu.applyfunc(lambda x: sp.diff(x, h)).subs(h, 0)) / 2
            al = sp.nsimplify(sp.simplify((P * dA).trace() / (2 * K + 1)))
            be = sp.nsimplify(sp.simplify((P * Cop * dA).trace() / norm))
            Ej = j * j - 4 * (j - 1) * L_
            al_pred = -sp.Rational(Ej, 3)
            be_pred = -sp.Rational(4 * j * j - 8 * (2 * j + 1) * L_ + 24 * L_ * L_, 3 * (j - 1) * (j - 2))
            rows.append(dict(j=j, lam=L_, alpha=str(al), alpha_pred=str(al_pred), beta=str(be), beta_pred=str(be_pred),
                             ok=bool(sp.simplify(al - al_pred) == 0 and sp.simplify(be - be_pred) == 0)))
            print(rows[-1], flush=True)
    return rows


if __name__ == "__main__":
    out = {"A_float_vs_builder": part_a_float(), "A_exact": part_a(), "B_first_order": part_b()}
    out["identity_holds"] = all(r["nonzero"] == 0 for r in out["A_exact"])
    out["first_order_formulas_hold"] = all(r["ok"] for r in out["B_first_order"])
    (HERE / "e01b_berger.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print("identity:", out["identity_holds"], " first-order formulas:", out["first_order_formulas_hold"])
