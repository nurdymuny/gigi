"""Exact two-chord SU(2) lattice complexes for the D.11 test of The Lowest Note (Hamiltonian (D.22), H = z^2 T + z^-2 W).

After tree fixing, a simply connected complex with two chords has gauge-invariant states = functions of the chord
holonomies (U1, U2) invariant under simultaneous conjugation. Orthonormal basis (j1, j2, k), |j1-j2| <= k <= j1+j2:
    Psi_{j1 j2 k} = sqrt((2j1+1)(2j2+1)/(2k+1)) tr[P_k (D^{j1}(U1) (x) D^{j2}(U2))],
with P_k the projector on total spin k. Here J1^2 = j1(j1+1), J2^2 = j2(j2+1), (L1+L2)^2 = k(k+1) for the left generators.
Multiplication by characters (exact, derived by recoupling; checked pointwise against explicit D-matrices in `check`):
    <j1' j2 K | tr U1 | j1 j2 k>       = sqrt((2j1+1)(2j1'+1)(2k+1)(2K+1)) {1/2 j1 j1'; j2 K k}^2
    <j1 j2' K | tr U2 | j1 j2 k>       = sqrt((2j2+1)(2j2'+1)(2k+1)(2K+1)) {1/2 j2 j2'; j1 K k}^2
    <j1' j2' k | tr U1 U2^-1 | j1 j2 k> = sqrt((2j1+1)(2j2+1)(2j1'+1)(2j2'+1)) {j1 j1' 1/2; j2' j2 k}^2
Truncating j1, j2 <= NJ/2 is a Rayleigh-Ritz compression, so the levels are upper bounds that converge from above.

Complexes (all link weights a = 1; face weight b set so the lowest free frequency is 1):
  disk   : two squares sharing one edge (root at an end of the shared edge). T = 3J1^2 + 3J2^2 + (L1+L2)^2,
           W = b(2 - trU1/2 - trU2/2), b = 2/3. Free frequencies 1 and sqrt(5/3).
  sphere : theta graph on S^2 (two vertices, three edges, three faces). T = J1^2 + J2^2 + (L1+L2)^2,
           W = b(3 - trU1/2 - trU2/2 - trU1U2^-1/2), b = 2/3. Both free frequencies are 1, so the first excited singlet
           level is 3-fold (one vacuum and three excitations, as in the Statement 35 window).
  pair   : two separate cells at the root (validation against the radial bouquet code): T = J1^2 + J2^2, b = 2.
Usage: python3 -I lowest_note_d11_two_chord.py check | converge | run disk|sphere
"""
import sys, math, time
from fractions import Fraction
from functools import lru_cache
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lowest_note_d11_lattice import d11_constants, cell_sector, bouquet_levels

# ---------------------------------------------------------------- exact 6j symbols (arguments are 2j)
@lru_cache(maxsize=None)
def _tri(a, b, c):
    if (a + b + c) % 2 or a > b + c or b > a + c or c > a + b: return None
    f = math.factorial
    return Fraction(f((a + b - c) // 2) * f((a - b + c) // 2) * f((-a + b + c) // 2), f((a + b + c) // 2 + 1))

@lru_cache(maxsize=None)
def sixj_sq(j1, j2, j3, j4, j5, j6):
    """{j1 j2 j3; j4 j5 j6}^2 exactly (Racah formula), arguments doubled."""
    ts = (_tri(j1, j2, j3), _tri(j1, j5, j6), _tri(j4, j2, j6), _tri(j4, j5, j3))
    if None in ts: return Fraction(0)
    a = ((j1 + j2 + j3) // 2, (j1 + j5 + j6) // 2, (j4 + j2 + j6) // 2, (j4 + j5 + j3) // 2)
    b = ((j1 + j2 + j4 + j5) // 2, (j2 + j3 + j5 + j6) // 2, (j3 + j1 + j6 + j4) // 2)
    f = math.factorial; s = Fraction(0)
    for t in range(max(a), min(b) + 1):
        den = 1
        for x in a: den *= f(t - x)
        for y in b: den *= f(y - t)
        s += Fraction((-1) ** t * f(t + 1), den)
    return ts[0] * ts[1] * ts[2] * ts[3] * s * s

# ---------------------------------------------------------------- basis and operators
def basis(NJ):
    st = [(n1, n2, nk) for n1 in range(NJ + 1) for n2 in range(NJ + 1) for nk in range(abs(n1 - n2), n1 + n2 + 1, 2)]
    return st, {s: i for i, s in enumerate(st)}

def operators(NJ):
    """Sparse matrices of tr U1, tr U2, tr U1U2^-1 and the diagonals J1^2, J2^2, k(k+1) on the truncated basis."""
    st, idx = basis(NJ)
    def build(gen):
        r, c, v = [], [], []
        for i, s in enumerate(st):
            for s2, val in gen(*s):
                j = idx.get(s2)
                if j is not None and val: r.append(j); c.append(i); v.append(val)
        n = len(st); return sp.csr_matrix((v, (r, c)), shape=(n, n))
    def g1(n1, n2, nk):
        for d1 in (-1, 1):
            for dk in (-1, 1):
                m1, mk = n1 + d1, nk + dk
                if m1 < 0 or mk < 0: continue
                yield (m1, n2, mk), math.sqrt((n1 + 1) * (m1 + 1) * (nk + 1) * (mk + 1)) * float(sixj_sq(1, n1, m1, n2, mk, nk))
    def g2(n1, n2, nk):
        for d2 in (-1, 1):
            for dk in (-1, 1):
                m2, mk = n2 + d2, nk + dk
                if m2 < 0 or mk < 0: continue
                yield (n1, m2, mk), math.sqrt((n2 + 1) * (m2 + 1) * (nk + 1) * (mk + 1)) * float(sixj_sq(1, n2, m2, n1, mk, nk))
    def g12(n1, n2, nk):
        for d1 in (-1, 1):
            for d2 in (-1, 1):
                m1, m2 = n1 + d1, n2 + d2
                if m1 < 0 or m2 < 0: continue
                yield (m1, m2, nk), math.sqrt((n1 + 1) * (n2 + 1) * (m1 + 1) * (m2 + 1)) * float(sixj_sq(n1, m1, 1, m2, n2, nk))
    a = np.array(st, float)
    cas = lambda n: n * (n + 2) / 4.0
    return dict(st=st, X1=build(g1), X2=build(g2), X12=build(g12), C1=cas(a[:, 0]), C2=cas(a[:, 1]), Ck=cas(a[:, 2]))

COMPLEX = {   # (alpha1, alpha2, beta, faces, b)
    "disk":   (3.0, 3.0, 1.0, ("X1", "X2"), 2.0 / 3.0),
    "sphere": (1.0, 1.0, 1.0, ("X1", "X2", "X12"), 2.0 / 3.0),
    "pair":   (1.0, 1.0, 0.0, ("X1", "X2"), 2.0),
}

def hamiltonian_parts(ops, name):
    al1, al2, be, faces, b = COMPLEX[name]
    T = sp.diags(al1 * ops["C1"] + al2 * ops["C2"] + be * ops["Ck"])
    n = T.shape[0]; W = sp.csr_matrix((n, n))
    for f in faces: W = W + b * (sp.identity(n) - 0.5 * ops[f])
    return T.tocsr(), W.tocsr()

def levels(T, W, z, nlev):
    """Lowest nlev levels by Lanczos (smallest algebraic), with Hellmann-Feynman slopes dE/dz."""
    H = (z * z) * T + W / (z * z)
    v0 = np.random.default_rng(12345).normal(size=H.shape[0])
    w, v = eigsh(H, k=nlev, which="SA", tol=1e-11, ncv=max(3 * nlev, 120), v0=v0)
    o = np.argsort(w); w, v = w[o], v[:, o]
    dH = (2 * z) * T - (2 / z ** 3) * W
    slopes = np.einsum("ik,ik->k", v, dH @ v)
    return w, slopes

def harmonic(name):
    """Free frequencies and vacuum plaquette-angle fluctuation <theta_p^2> per unit z^2 (harmonic approximation)."""
    al1, al2, be, faces, b = COMPLEX[name]
    K = 0.25 * np.array([[al1 + be, be], [be, al2 + be]])
    E = {"X1": np.array([1.0, 0.0]), "X2": np.array([0.0, 1.0]), "X12": np.array([1.0, -1.0])}
    V = sum(0.5 * b * np.outer(E[f], E[f]) for f in faces)
    ev, U = np.linalg.eigh(V); Vh = U @ np.diag(ev ** 0.5) @ U.T; Vmh = U @ np.diag(ev ** -0.5) @ U.T
    M = Vh @ K @ Vh; em, Um = np.linalg.eigh(M)
    freqs = 2 * np.sqrt(em)
    Sigma = 0.5 * Vmh @ (Um @ np.diag(em ** 0.5) @ Um.T) @ Vmh          # per colour component, per unit z^2
    th2 = [3 * E[f] @ Sigma @ E[f] for f in faces]
    return freqs, th2

# ---------------------------------------------------------------- checks
def spin_mats(n):
    j = n / 2.0; m = j - np.arange(n + 1)
    Jz = np.diag(m); Jp = np.zeros((n + 1, n + 1))
    for i in range(1, n + 1): Jp[i - 1, i] = math.sqrt(j * (j + 1) - m[i] * (m[i] + 1))
    return (Jp + Jp.T) / 2, (Jp - Jp.T) / 2j, Jz

def dmat(n, th, nv):
    from scipy.linalg import expm
    Jx, Jy, Jz = spin_mats(n)
    return expm(2j * th * (nv[0] * Jx + nv[1] * Jy + nv[2] * Jz))

def psi(n1, n2, nk, g1, g2):
    D = np.kron(dmat(n1, *g1), dmat(n2, *g2))
    Js = [np.kron(A, np.eye(n2 + 1)) + np.kron(np.eye(n1 + 1), B) for A, B in zip(spin_mats(n1), spin_mats(n2))]
    C = sum(J @ J for J in Js); ev, U = np.linalg.eigh(C)
    k = nk / 2.0; P = U[:, np.abs(ev - k * (k + 1)) < 1e-8]
    return math.sqrt((n1 + 1) * (n2 + 1) / (nk + 1)) * np.trace(P.conj().T @ D @ P)

def check():
    import sympy.physics.wigner as W
    from sympy import S
    rng = np.random.default_rng(1)
    worst = 0.0; nz = 0
    for _ in range(3000):
        a = [int(x) for x in rng.integers(0, 9, 6)]
        mine = float(sixj_sq(*a))
        try: ref = float(W.wigner_6j(*[S(x) / 2 for x in a]) ** 2)
        except ValueError: ref = 0.0
        nz += ref != 0; worst = max(worst, abs(mine - ref))
    print(f"6j^2 vs sympy on 3000 random doubled arguments <= 8 ({nz} nonzero): max |diff| = {worst:.2e}")
    NJ = 5; ops = operators(NJ); st = ops["st"]; idx = {s: i for i, s in enumerate(st)}
    def haar():
        q = rng.normal(size=4); q /= np.linalg.norm(q)
        th = math.acos(max(-1, min(1, q[0]))); nv = q[1:] / (np.linalg.norm(q[1:]) + 1e-300)
        return th, nv
    worst = {"X1": 0.0, "X2": 0.0, "X12": 0.0}
    for _ in range(4):
        g1, g2 = haar(), haar()
        vals = np.array([psi(*s, g1, g2) for s in st])
        U1 = dmat(1, *g1); U2 = dmat(1, *g2)
        chis = {"X1": np.trace(U1), "X2": np.trace(U2), "X12": np.trace(U1 @ np.linalg.inv(U2))}
        for key in worst:
            for s in st:
                if max(s[0], s[1]) > NJ - 1: continue
                lhs = chis[key] * vals[idx[s]]
                col = ops[key][:, idx[s]].toarray().ravel()
                worst[key] = max(worst[key], abs(lhs - col @ vals))
    print("pointwise multiplication check (states with j1, j2 <= 2, 4 random Haar pairs):",
          ", ".join(f"{k}: {v:.1e}" for k, v in worst.items()))
    for key in ("X1", "X2", "X12"):
        M = ops[key]; print(f"  {key} symmetric: {abs(M - M.T).max():.1e}")
    q = []
    for _ in range(20000):
        g1, g2 = haar(), haar(); q.append([psi(1, 1, 0, g1, g2), psi(2, 2, 2, g1, g2), psi(2, 1, 1, g1, g2)])
    q = np.array(q); G = (q.conj().T @ q) / len(q)
    print("  Monte Carlo Gram matrix of three basis states (should be identity +- 0.02):", np.round(G.real, 3).tolist())
    # pair = two separate cells: compare with the radial bouquet code at n = 2 (a = 1, b = 2)
    ops = operators(40); T, Wm = hamiltonian_parts(ops, "pair")
    for z in (0.3, 0.8):
        w, s = levels(T, Wm, z, 12)
        e2, s2, m2 = bouquet_levels(z, 2)
        mine = np.round(w - w[0], 6)[:8]; ref = np.repeat(e2, m2.astype(int))[:8]
        print(f"  pair vs radial bouquet n=2 at z={z}: levels {mine.tolist()}  vs  {np.round(ref, 6).tolist()}")
        print(f"     ground-subtracted slopes {np.round(s - s[0], 5)[:8].tolist()}  vs  {np.round(np.repeat(s2, m2.astype(int)), 5)[:8].tolist()}")

def converge():
    for name in ("disk", "sphere"):
        for z in (0.1, 0.2):
            out = []
            for NJ in (30, 44, 60):
                ops = operators(NJ); T, Wm = hamiltonian_parts(ops, name)
                w, s = levels(T, Wm, z, 6)
                out.append(f"NJ={NJ} (dim {len(ops['st'])}): E0 {w[0]:.10f}, gaps {np.round(w[1:6] - w[0], 8).tolist()}")
            print(f"{name} z={z}:\n   " + "\n   ".join(out))

def nj_for(name, z):
    """Spin cutoff per coupling: converged to <= 1e-8 in the lowest gaps by the `converge` comparisons."""
    if name == "sphere": return 80 if z < 0.2 else (60 if z < 0.45 else 44)
    return 44

def run(name):
    freqs, th2 = harmonic(name)
    print(f"{name}: free frequencies {np.round(freqs, 6).tolist()}; vacuum <theta_p^2> per face = {np.round(th2, 4).tolist()} x z^2", flush=True)
    taus = (2.0, 20.0, 40 * math.log(2))
    zs = [0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0, 1.2, 1.5, 2.0]
    cache = {}
    def parts(NJ):
        if NJ not in cache:
            t0 = time.time(); ops = operators(NJ); cache[NJ] = hamiltonian_parts(ops, name)
            print(f"   [basis NJ={NJ}: dim {len(ops['st'])}, built in {time.time() - t0:.1f}s]", flush=True)
        return cache[NJ]
    if name == "sphere":
        a = levels(*parts(72), 0.1, 8)[0]; b = levels(*parts(80), 0.1, 8)[0]
        print(f"   convergence at z=0.1: NJ=72 gaps {np.round(a[1:6] - a[0], 8).tolist()}", flush=True)
        print(f"                         NJ=80 gaps {np.round(b[1:6] - b[0], 8).tolist()}", flush=True)
    print("   z     gaps (lowest 5, ground-subtracted)            rel. slopes -G'/G (lowest 5)            c_min tau=2 / 20 / 27.73(explicit)", flush=True)
    cs, g1s, g4s = [], [], []
    for z in zs:
        w, s = levels(*parts(nj_for(name, z)), z, 40)
        g = w - w[0]; p = s - s[0]
        con = d11_constants(w, s, np.ones(len(w)), taus)
        cs.append([con[t][0] for t in taus]); g1s.append(g[1]); g4s.append(g[4])
        print(f"   {z:<5g} {np.round(g[1:6], 5).tolist()}  {np.round(-p[1:6] / g[1:6], 4).tolist()}   "
              f"{con[taus[0]][0]:.4f} / {con[taus[1]][0]:.4f} / {con[taus[2]][0]:.4f}   (top kept: gap {g[-1]:.2f}, NJ={nj_for(name, z)})", flush=True)
    zz = np.concatenate([[0.0], zs]); cc = np.vstack([np.zeros(3), np.array(cs)])
    A = np.vstack([np.zeros(3), np.cumsum(0.5 * (cc[1:] + cc[:-1]) * np.diff(zz)[:, None], axis=0)])
    print("   A(g) = int_0^g c_min at the explicit time (trapezoid on this grid):", ", ".join(f"g={g:g}: {a:.4f}" for g, a in zip(zz[1:], A[1:, 2])))
    print("   small-z slope kappa = c_min/z at the explicit time:", ", ".join(f"z={z:g}: {c[2] / z:.4f}" for z, c in zip(zs[:4], cs[:4])))
    G0 = 2.0
    print(f"   lowest gap: minimum on the grid {min(g1s):.5f} (log(2/min) = {math.log(G0 / min(g1s)):.4f}); "
          f"fifth state (first above the lowest cluster of four): minimum gap {min(g4s):.5f}", flush=True)

def refine(name):
    """Fine grid z = 0.20..1.20 (step 0.05) at the explicit time: c_min, the lowest gap and the fifth state; total A(inf)."""
    tex = 40 * math.log(2)
    cache = {}
    def parts(NJ):
        if NJ not in cache: cache[NJ] = hamiltonian_parts(operators(NJ), name)
        return cache[NJ]
    zs = np.round(np.arange(0.20, 1.2001, 0.05), 2)
    rows = []
    for z in zs:
        w, s = levels(*parts(nj_for(name, z)), z, 40)
        g = w - w[0]
        c = d11_constants(w, s, np.ones(len(w)), (tex,))[tex][0]
        rows.append((z, c, g[1], g[4]))
        print(f"   z={z:.2f}: c_min(explicit) {c:.4f}; lowest gap {g[1]:.5f}; fifth state {g[4]:.5f}", flush=True)
    r = np.array(rows)
    A_hi = np.trapz(r[:, 1], r[:, 0])
    print(f"   int_0.2^1.2 c_min = {A_hi:.4f}; lowest gap minimum {r[:, 2].min():.5f} at z={r[r[:, 2].argmin(), 0]:.2f} "
          f"(log(2/min) = {math.log(2 / r[:, 2].min()):.4f}); fifth state minimum {r[:, 3].min():.5f}", flush=True)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "check": check()
    elif cmd == "converge": converge()
    elif cmd == "run": run(sys.argv[2])
    elif cmd == "refine": refine(sys.argv[2])
