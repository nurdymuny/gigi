"""All-blocks sweep, step B: weight bases by Frobenius reciprocity (no group average), with per-entry error bounds.
For a block pi = alpha (x) beta of Gamma = 2I x 2I and a J-real unit vector w of pi:
  on each link (site) orbit with representative e0 and stabilizer H (blocks B_h on the fibre), every H-intertwiner T
  (T pi(h) = B_h T) gives the field X_T(g e0) = B_g T pi(g)^-1 w, one g per link; these span the w-weight subspace of
  the block (Frobenius reciprocity), one vector per copy. Real and imaginary parts give a real basis.
The spin matrices are the symmetric powers of A (an explicit polynomial), with an a priori rounding bound.
"""
import math
import sys
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageB_measure as SB                 # noqa: E402
import lattice as SQ3                       # noqa: E402
import sweep_irreps as IR                   # noqa: E402

UR = 2.0 ** -53


def gam(k):
    return k * UR / (1 - k * UR)


def sympow(A, n):
    """D(A) on degree-n polynomials, orthonormal basis e_k = sqrt(C(n,k)) u^(n-k) v^k (for the SU(2)-invariant inner
    product), so D is unitary; (D(A) f)(x) = f(A^T x), D(AB) = D(A) D(B); n = 1 gives A. Returns (D, an a priori bound
    on the entrywise rounding error)."""
    a00, a01, a10, a11 = A[0, 0], A[0, 1], A[1, 0], A[1, 1]
    D = np.zeros((n + 1, n + 1), complex); S = np.zeros((n + 1, n + 1))
    for k in range(n + 1):
        for p in range(n - k + 1):
            for q in range(k + 1):
                t = comb(n - k, p) * comb(k, q) * a00 ** (n - k - p) * a10 ** p * a01 ** (k - q) * a11 ** q
                kp = p + q
                f = math.sqrt(comb(n, k) / comb(n, kp))
                D[kp, k] += t * f
                S[kp, k] += abs(t) * f
    return D, gam(2 * n + 8) * S + 1e-300


def irreps_bounded(els):
    A = np.array([SQ3.q2m(q) for q in els])
    Ag = np.array([SQ3.q2m(IR.galois(q)) for q in els])
    out, err = {}, {}
    for name, (src, n) in {"1": (A, 0), "2": (A, 1), "3": (A, 2), "4s": (A, 3), "5": (A, 4), "6": (A, 5),
                           "2'": (Ag, 1), "3'": (Ag, 2)}.items():
        Ds = [sympow(a, n) for a in src]
        out[name] = np.array([d for d, _ in Ds]); err[name] = max(float(e.max()) for _, e in Ds)
    out["4"] = np.array([np.kron(x, y) for x, y in zip(out["2"], out["2'"])])
    err["4"] = 2 * err["2"] + gam(4)
    # the matrices A carry the quaternions' float rounding (about 1e-16 per entry); |dD| <= n |dA| (sqrt 2)^n binomial
    # factors: absorbed by a generous factor
    for k in err:
        err[k] = 4 * err[k] + 64 * UR
    return out, err, A


def real_structure(D):
    """E with E conj(D(g)) = D(g) E for every g (solved, not assumed), normalised so that E conj(E) = +-1."""
    d = D.shape[1]
    rows = []
    for g in range(0, 120, 7):
        # vec(E conj(D) - D E) = (conj(D)^T (x) I - I (x) D) vec(E), column-major vec
        rows.append(np.kron(D[g].conj().T, np.eye(d)) - np.kron(np.eye(d), D[g]))
    Mx = np.vstack(rows)
    _, s, Vh = np.linalg.svd(Mx)
    E = Vh[-1].conj().reshape(d, d, order="F")
    E = E / math.sqrt(abs(np.linalg.det(E)) ** (2 / d)) if d else E
    EE = E @ E.conj()
    sign = 1 if np.real(np.trace(EE)) > 0 else -1
    E = E / math.sqrt(abs(np.trace(EE).real / d))
    return E, sign, float(s[-2]) if len(s) > 1 else 0.0


def j_real_vector(Ea, Eb, da, db, seed=5):
    rng = np.random.default_rng(seed)
    u = rng.standard_normal(da * db) + 1j * rng.standard_normal(da * db)
    E = np.kron(Ea, Eb)
    w = u + E @ u.conj()
    return w / np.linalg.norm(w)


# ------------------------------------------------------------------ orbit transports (block-independent)
def link_transports(C, bg):
    """Per link orbit: representative e0, stabilizer [(a, b, B)], and for every link e of the orbit one (a, b, B)
    carrying e0 to e (B = BL @ BR, as stageD_square1b.gamma_blocks_to)."""
    adU, I3 = bg["adU"], np.eye(3)
    eL, sL, eR, sR = C.emap["L"], C.esgn["L"], C.emap["R"], C.esgn["R"]
    seen = np.zeros(C.nE, bool); orbits = []
    for e0 in range(C.nE):
        if seen[e0]:
            continue
        stab, trans = [], {}
        for b in range(120):
            e1 = eR[b, e0]
            BR = ((-adU[e1]) if sR[b, e0] < 0 else I3) @ C.adA[b]
            for a in range(120):
                e2 = eL[a, e1]
                BL = (-adU[e2]) if sL[a, e1] < 0 else I3
                if e2 == e0:
                    stab.append((a, b, BL @ BR))
                if e2 not in trans:
                    trans[e2] = (a, b, BL @ BR)
        for e in trans:
            seen[e] = True
        orbits.append(dict(e0=e0, stab=stab, trans=trans))
    return orbits


def site_transports(C):
    """Sites: left acts as the identity on the fibre, right as Ad(A_b)."""
    vL, vR = C.vmap["L"], C.vmap["R"]
    seen = np.zeros(C.n, bool); orbits = []
    for v0 in range(C.n):
        if seen[v0]:
            continue
        stab, trans = [], {}
        for b in range(120):
            v1 = vR[b][v0]
            for a in range(120):
                v2 = vL[a][v1]
                B = C.adA[b]
                if v2 == v0:
                    stab.append((a, b, B))
                if v2 not in trans:
                    trans[v2] = (a, b, B)
        for v in trans:
            seen[v] = True
        orbits.append(dict(e0=v0, stab=stab, trans=trans))
    return orbits


def frob_basis(orbits, N, Da, Db, w, eps_B, eD, tol=1e-9):
    """Real orthonormal basis (3N x m) of the w-weight subspace of alpha (x) beta, and a per-entry error bound."""
    da, db = Da.shape[1], Db.shape[1]; d = da * db
    cols, dmax, mult = [], 0.0, []
    for orb in orbits:
        rows = []
        for a, b, B in orb["stab"]:
            P = np.kron(Da[a], Db[b])
            rows.append(np.kron(P.T, np.eye(3)) - np.kron(np.eye(d), B))      # vec(T P - B T), column-major
        Mx = np.vstack(rows)
        _, s, Vh = np.linalg.svd(Mx)
        k = int((s < tol * max(1.0, s[0])).sum()) + max(0, 3 * d - len(s))
        # the character count must agree
        chi = sum(np.conj(np.trace(np.kron(Da[a], Db[b]))) * np.trace(B) for a, b, B in orb["stab"]) / len(orb["stab"])
        kc = int(round(chi.real))
        assert abs(chi - kc) < 1e-6 and k == kc, (k, chi)
        mult.append(k)
        if k == 0:
            continue
        Ts = [Vh[-1 - i].conj().reshape(3, d, order="F") for i in range(k)]
        res = max(float(np.abs(T @ np.kron(Da[a], Db[b]) - B @ T).max()) for T in Ts for a, b, B in orb["stab"])
        Xc = np.zeros((3 * N, k), complex)
        for e, (a, b, B) in orb["trans"].items():
            Pinv = np.kron(Da[a], Db[b]).conj().T                       # pi(g)^-1 = pi(g)^dagger (unitary)
            v = Pinv @ w
            for i, T in enumerate(Ts):
                Xc[3 * e:3 * e + 3, i] = B @ (T @ v)
        cols.append(np.hstack([Xc.real, Xc.imag]))
        # per entry: T against the exact H-average (res + block and irrep errors), transported by one block
        dT = res + math.sqrt(3) * eps_B + 2 * d * eD
        dmax = max(dmax, math.sqrt(3) * (dT + eps_B + 2 * d * eD) * math.sqrt(d) + gam(6 * d))
    X = np.hstack(cols) if cols else np.zeros((3 * N, 0))
    m = sum(mult)
    if m == 0:
        return X, 0.0, dict(mult=mult, m=0)
    U, sv, Wt = np.linalg.svd(X, full_matrices=False)
    assert sv[m - 1] > 1e-8 * sv[0] and (len(sv) == m or sv[m] < 1e-8 * sv[0]), (m, sv[m - 1:m + 1])
    T = Wt[:m].T / sv[:m]
    V = X @ T                                                           # an exact combination of the fields
    dV = float(np.abs(T).sum(0).max()) * dmax + gam(X.shape[1] + 2) * float((np.abs(X) @ np.abs(T)).max())
    return V, dV, dict(mult=mult, m=m, smin=float(sv[m - 1]), snext=float(sv[m]) if len(sv) > m else 0.0)


if __name__ == "__main__":
    # floating validation on level 1: 3x3 must reproduce square 1's lines; other blocks against stage B
    import time
    import scipy.linalg as sla
    t0 = time.time()
    C = SB.Complex(1)
    els = [tuple(q) for q in C.P[:120]]
    Dirr, eD, A = irreps_bounded(els)
    uni = max(float(np.abs(np.einsum("kji,kjl->kil", Dirr[n].conj(), Dirr[n]) - np.eye(Dirr[n].shape[1])).max()) for n in Dirr)
    print(f"irreps: largest a priori entry error {max(eD.values()):.1e}; unitarity defect {uni:.1e}", flush=True)
    bg = C.background(0.5)
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1
    LT = link_transports(C, bg); ST = site_transports(C)
    print(f"{len(LT)} link orbits, {len(ST)} site orbits; setup {time.time() - t0:.0f}s", flush=True)
    for al, be in (("3", "3"), ("2", "2"), ("1", "1"), ("2", "4s"), ("1", "5"), ("3", "5"), ("6", "6")):
        Ea, sa, _ = real_structure(Dirr[al]); Eb, sb, _ = real_structure(Dirr[be])
        w = j_real_vector(Ea, Eb, Dirr[al].shape[1], Dirr[be].shape[1])
        V, dV, vi = frob_basis(LT, C.nE, Dirr[al], Dirr[be], w, 0.0, 0.0)
        W, dW, wi = frob_basis(ST, C.n, Dirr[al], Dirr[be], w, 0.0, 0.0)
        m, g = vi["m"], wi["m"]
        A_ = V.T @ (H @ V); B_ = V.T @ (M1[:, None] * V)
        if g:
            Cr = W.T @ (G.T @ (M1[:, None] * V))
            Z = np.linalg.svd(Cr, full_matrices=True)[2][g:].T
        else:
            Z = np.eye(m)
        lam = sla.eigh(Z.T @ (0.5 * (A_ + A_.T)) @ Z, Z.T @ (0.5 * (B_ + B_.T)) @ Z, eigvals_only=True)
        print(f"{al}x{be}: J signs {sa:+d}/{sb:+d}; link copies {m} (per orbit {vi['mult']}), gauge copies {g}; "
              f"lowest slice lines {np.round(lam[:4], 6).tolist()}; {time.time() - t0:.0f}s", flush=True)
