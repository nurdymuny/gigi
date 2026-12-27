"""Weak-coupling slope of the D.11 constant for SU(2) chord models, exactly as z -> 0 (second-order perturbation theory).

Model (after tree fixing): chord holonomies U_x = exp(i x_x . sigma), x = 1..m, invariant under simultaneous conjugation.
  H(z) = z^2 T + z^-2 W,  T = sum_e a_e (G_e)^2,  G_e = sum of +-L_x, +-R_x (left/right generators on chords),
  W = sum_f b_f (1 - tr U_f / 2), U_f a word in the chords.
Left/right translation of U_x by exp(i eps sigma_mu / 2) moves x by eps X^mu with (exact for SU(2))
  X_{L,R}^{mu}(x) = 1/2 [ r cot r e_mu + (1 - r cot r)(xhat.e_mu) xhat +- x cross e_mu ]
               = 1/2 [ e_mu +- x cross e_mu + (1/3)((x.e_mu) x - r^2 e_mu) ] + O(x^4)          (checked numerically below).
These fields preserve Haar measure, so with psi = rho^(1/2) Psi the electric term becomes, in flat L^2,
  T = sum_e a_e sum_mu (1/4) {X_e^{mu,i}, p_i}{X_e^{mu,j}, p_j}     (Weyl-symmetrized, no separate measure potential).
With x = z q: z^2 T + z^-2 W = H0 + z H1 + z^2 H2 + O(z^3), H1 cubic (pair creation), H2 quartic and curvature.
Second order on the singlet part of each free level: Veff = P H2 P - P H1 Q (H0 - E)^-1 Q H1 P.
Gap shifts Delta_k (G_k = G0_k + Delta_k z^2) give the D.11 slope at the explicit time, kappa = -2 <Delta>_cluster / G0.
The quaternion product in W uses (s1 + i v1.sigma)(s0 + i v0.sigma) = (s1 s0 - v1.v0) + i(s1 v0 + s0 v1 - v1 x v0).sigma; the sign of
the cross product matters only for words with three or more chords (checked against matrices in `check`).
Usage: python3 -I lowest_note_d11_pert.py check | explicit | all | MODEL [Nmax]
"""
import sys, math, itertools
import numpy as np
import scipy.sparse as sp
import sympy

# ---------------------------------------------------------------- models
# edge: (weight, [(chord, 'L'|'R', sign), ...]);  face: (weight, [(chord, +1|-1), ...]) for the word U_f
MODELS = {
    "plaquette": dict(m=1, edges=[(1.0, [(0, "L", 1)])], faces=[(2.0, [(0, 1)])]),
    "disk": dict(m=2, edges=[(3.0, [(0, "L", 1)]), (3.0, [(1, "L", 1)]), (1.0, [(0, "L", 1), (1, "L", 1)])],
                 faces=[(2 / 3, [(0, 1)]), (2 / 3, [(1, 1)])]),
    "sphere": dict(m=2, edges=[(1.0, [(0, "L", 1)]), (1.0, [(1, "L", 1)]), (1.0, [(0, "L", 1), (1, "L", 1)])],
                   faces=[(2 / 3, [(0, 1)]), (2 / 3, [(1, 1)]), (2 / 3, [(0, 1), (1, -1)])]),
    # tetrahedron surface, star tree at vertex 0: chords a = 1->2, b = 2->3, c = 3->1; tree links 01, 02, 03
    "tetrahedron": dict(m=3, edges=[(1.0, [(0, "L", 1)]), (1.0, [(1, "L", 1)]), (1.0, [(2, "L", 1)]),
                                    (1.0, [(0, "L", 1), (2, "R", -1)]), (1.0, [(1, "L", 1), (0, "R", -1)]),
                                    (1.0, [(2, "L", 1), (1, "R", -1)])],
                        faces=[(0.5, [(0, 1)]), (0.5, [(1, 1)]), (0.5, [(2, 1)]), (0.5, [(0, 1), (1, 1), (2, 1)])]),
    # the same tetrahedron surface with the path tree 0-1-2-3: chords p = 0->2, q = 0->3, r = 1->3 (gauge-fixing check)
    "tetrahedron_path": dict(m=3, edges=[(1.0, [(0, "L", 1)]), (1.0, [(1, "L", 1)]), (1.0, [(2, "L", 1)]),
                                         (1.0, [(0, "R", -1), (1, "R", -1), (2, "L", 1), (2, "R", -1)]),
                                         (1.0, [(0, "R", -1), (1, "R", -1), (2, "R", -1)]),
                                         (1.0, [(1, "R", -1), (2, "R", -1)])],
                             faces=[(0.5, [(0, -1)]), (0.5, [(2, -1)]), (0.5, [(2, 1), (1, -1)]), (0.5, [(0, 1), (1, -1)])]),
}
EXACT = {   # small-z gap shifts from the exact runs (extrapolated in z^2 from z = 0.1, 0.15); plaquette by hand: -5/16
    "plaquette": "-0.3125 (exact: -(1/12) <q^4> difference, 60/16 / 12)",
    "disk": "lowest -0.6138, second -1.177",
    "sphere": "singlet -0.7084, doublet -0.4376",
    "tetrahedron": "no exact run; must agree with tetrahedron_path (another spanning tree) in every physical shift",
    "tetrahedron_path": "no exact run; must agree with tetrahedron (star tree) in every physical shift",
}

# ---------------------------------------------------------------- vector fields
def field_exact(x, mu, side):
    r = np.linalg.norm(x); e = np.eye(3)[mu]
    if r < 1e-14: return 0.5 * e
    n = x / r; rc = r / math.tan(r)
    return 0.5 * (rc * e + (1 - rc) * (n @ e) * n + (1 if side == "L" else -1) * np.cross(x, e))

def check_fields():
    from scipy.linalg import expm, logm
    sig = [np.array([[0, 1], [1, 0]], complex), np.array([[0, -1j], [1j, 0]]), np.array([[1, 0], [0, -1]], complex)]
    def U(x): return expm(1j * sum(x[k] * sig[k] for k in range(3)))
    def vec(Um):
        L = logm(Um) / 1j; return np.real(np.array([np.trace(L @ s) / 2 for s in sig]))
    rng = np.random.default_rng(3); worst = 0.0; worst2 = 0.0
    for _ in range(20):
        x = rng.normal(size=3); x *= 1.2 / np.linalg.norm(x) * rng.uniform(0.1, 1)
        for mu in range(3):
            for side in ("L", "R"):
                eps = 1e-6; g = expm(1j * eps * sig[mu] / 2)
                Up = g @ U(x) if side == "L" else U(x) @ g
                Um = np.linalg.inv(g) @ U(x) if side == "L" else U(x) @ np.linalg.inv(g)
                fd = (vec(Up) - vec(Um)) / (2 * eps)
                worst = max(worst, np.abs(fd - field_exact(x, mu, side)).max())
                r2 = x @ x; e = np.eye(3)[mu]
                ser = 0.5 * (e + (1 if side == "L" else -1) * np.cross(x, e) + ((x @ e) * x - r2 * e) / 3)
                worst2 = max(worst2, np.abs(ser - field_exact(x, mu, side)).max() / max(r2 * r2, 1e-30))
    print(f"vector fields: exact formula vs finite differences max err {worst:.1e}; series remainder / r^4 <= {worst2:.3f}")

# ---------------------------------------------------------------- Fock space
def fock(nm, Nmax):
    basis = [n for N in range(Nmax + 1) for n in comps(N, nm)]
    return basis, {n: i for i, n in enumerate(basis)}

def comps(N, k):
    if k == 1: yield (N,); return
    for a in range(N, -1, -1):
        for rest in comps(N - a, k - 1): yield (a,) + rest

def ladders(basis, idx, nm):
    D = len(basis); out = []
    for k in range(nm):
        r, c, v = [], [], []
        for j, n in enumerate(basis):
            if n[k] > 0:
                m = list(n); m[k] -= 1; i = idx.get(tuple(m))
                if i is not None: r.append(i); c.append(j); v.append(math.sqrt(n[k]))
        out.append(sp.csr_matrix((v, (r, c)), shape=(D, D)))
    return out

# ---------------------------------------------------------------- build the expansion
def build(name, Nmax):
    M = MODELS[name]; m = M["m"]; nq = 3 * m
    # T0 = p^T K p, W0 = q^T V q
    K = np.zeros((nq, nq))
    for a, terms in M["edges"]:
        for mu in range(3):
            v = np.zeros(nq)
            for (x, side, s) in terms: v[3 * x + mu] += 0.5 * s * 2          # {X0, p} = 2 X0 p with X0 = 1/2
            K += (a / 4) * np.outer(v, v)
    qs = sympy.symbols(f"q0:{nq}"); z = sympy.Symbol("z")
    Wpoly = 0
    for b, word in M["faces"]:
        Q = (sympy.Integer(1), sympy.Matrix([0, 0, 0]))
        for (x, sgn) in word:
            qv = sympy.Matrix(qs[3 * x:3 * x + 3]); r2 = (qv.T * qv)[0]
            s0 = 1 - z ** 2 * r2 / 2 + z ** 4 * r2 ** 2 / 24
            vv = (z - z ** 3 * r2 / 6) * qv * sgn
            s1, v1 = Q
            # U = cos r + i sin r n.sigma: (s1 + i v1.sigma)(s0 + i v0.sigma) = (s1 s0 - v1.v0) + i (s1 v0 + s0 v1 - v1 x v0).sigma
            trunc = lambda e: sympy.Add(*[t for t in sympy.Add.make_args(sympy.expand(e)) if sympy.degree(t, z) <= 4])
            Q = (trunc(s1 * s0 - (v1.T * vv)[0]), (s1 * vv + s0 * v1 - v1.cross(vv)).applyfunc(trunc))   # orders above z^4 dropped
        Wpoly += b * (1 - Q[0])
    Wpoly = sympy.expand(Wpoly / z ** 2)
    Wc = [sympy.expand(Wpoly.coeff(z, k)) for k in range(3)]                   # W0, W1, W2 (higher orders dropped)
    V = np.zeros((nq, nq))
    for (i, j) in itertools.product(range(nq), range(nq)):
        V[i, j] = float(sympy.Rational(1, 1 if i == j else 2) * sympy.Poly(Wc[0], *qs).coeff_monomial(qs[i] * qs[j]))
    # normal modes: q = K^(1/2) O Y, p = K^(-1/2) O Pi ; H0 = sum (Pi^2 + lam Y^2), omega = 2 sqrt(lam)
    ek, Uk = np.linalg.eigh(K); Kh = Uk @ np.diag(ek ** 0.5) @ Uk.T; Kmh = Uk @ np.diag(ek ** -0.5) @ Uk.T
    lam, O = np.linalg.eigh(Kh @ V @ Kh); om = 2 * np.sqrt(lam)
    basis, idx = fock(nq, Nmax); A = ladders(basis, idx, nq); Ad = [a.T.tocsr() for a in A]
    Y = [(A[k] + Ad[k]) / math.sqrt(om[k]) for k in range(nq)]
    Pi = [0.5j * math.sqrt(om[k]) * (Ad[k] - A[k]) for k in range(nq)]
    Sq, Sp = Kh @ O, Kmh @ O
    qm = [sum(Sq[i, k] * Y[k] for k in range(nq)) for i in range(nq)]
    pm = [sum(Sp[i, k] * Pi[k] for k in range(nq)) for i in range(nq)]
    E0 = np.array([sum(om[k] * n[k] for k in range(nq)) for n in basis])
    def poly_to_mat(poly):
        D = len(basis); out = sp.csr_matrix((D, D), dtype=complex)
        if poly == 0: return out
        P = sympy.Poly(poly, *qs)
        for mon, coef in P.terms():
            mat = sp.identity(D, dtype=complex, format="csr")
            for i, e in enumerate(mon):
                for _ in range(e): mat = mat @ qm[i]
            out = out + float(coef) * mat
        return out
    W1, W2 = poly_to_mat(Wc[1]), poly_to_mat(Wc[2])
    # electric term
    D = len(basis); T1 = sp.csr_matrix((D, D), dtype=complex); T2 = sp.csr_matrix((D, D), dtype=complex)
    eps = np.zeros((3, 3, 3))
    for (i, j, k) in itertools.permutations(range(3)): eps[i, j, k] = np.linalg.det(np.eye(3)[[i, j, k]])
    for a, terms in M["edges"]:
        for mu in range(3):
            A0 = sp.csr_matrix((D, D), dtype=complex); A1 = A0.copy(); A2 = A0.copy()
            for (x, side, s) in terms:
                sg = 1 if side == "L" else -1
                q3, p3 = qm[3 * x:3 * x + 3], pm[3 * x:3 * x + 3]
                A0 = A0 + s * p3[mu]                                             # {1/2, p_mu} = p_mu
                for i in range(3):
                    # X1^{mu,i} = (sg/2) (x cross e_mu)_i = (sg/2) eps_{i j mu} x_j
                    X1 = sum(0.5 * sg * eps[i, j, mu] * q3[j] for j in range(3) if eps[i, j, mu] != 0)
                    if not isinstance(X1, int): A1 = A1 + s * (X1 @ p3[i] + p3[i] @ X1)
                    # X2^{mu,i} = (1/6)(x_mu x_i - r^2 delta_{mu i})
                    X2 = (1 / 6) * (q3[mu] @ q3[i])
                    if i == mu: X2 = X2 - (1 / 6) * (q3[0] @ q3[0] + q3[1] @ q3[1] + q3[2] @ q3[2])
                    A2 = A2 + s * (X2 @ p3[i] + p3[i] @ X2)
            T1 = T1 + (a / 4) * (A0 @ A1 + A1 @ A0)
            T2 = T2 + (a / 4) * (A1 @ A1 + A0 @ A2 + A2 @ A0)
    Lam = [sum(qm[3 * x + (mu + 1) % 3] @ pm[3 * x + (mu + 2) % 3] - qm[3 * x + (mu + 2) % 3] @ pm[3 * x + (mu + 1) % 3]
               for x in range(m)) for mu in range(3)]
    Lam2 = Lam[0] @ Lam[0] + Lam[1] @ Lam[1] + Lam[2] @ Lam[2]
    return dict(om=om, basis=basis, E0=E0, H1=(T1 + W1).tocsr(), H2=(T2 + W2).tocsr(), H1T=T1, H1W=W1, Lam2=Lam2.tocsr(),
                quanta=np.array([sum(n) for n in basis]))

def second_order(B, Elev, tol=1e-9, split=False):
    """Singlet second-order shifts on the free level of energy Elev: eigenvalues of Veff, optionally split by vertex type."""
    E0 = B["E0"]; lev = np.where(np.abs(E0 - Elev) < tol)[0]; out = np.where(np.abs(E0 - Elev) >= tol)[0]
    L2 = B["Lam2"][lev][:, lev].toarray()
    w, v = np.linalg.eigh((L2 + L2.conj().T) / 2); S = v[:, np.abs(w) < 1e-7]             # singlet subspace
    if S.shape[1] == 0: return np.array([]), {}
    def veff(H1, H2):
        h1 = H1[out][:, lev].toarray() @ S
        den = (E0[out] - Elev)[:, None]
        V = S.conj().T @ (H2[lev][:, lev].toarray() @ S) - (h1.conj().T @ (h1 / den))
        return (V + V.conj().T) / 2
    first = S.conj().T @ (B["H1"][lev][:, lev].toarray() @ S)
    assert np.abs(first).max() < 1e-9, "first-order cubic term does not vanish on this level"
    Vt = veff(B["H1"], B["H2"]); ev, evec = np.linalg.eigh(Vt)
    info = {}
    if split:
        D = B["H2"].shape[0]; Z = sp.csr_matrix((D, D), dtype=complex)
        quart = np.real(np.diag(evec.conj().T @ veff(Z, B["H2"]) @ evec))
        cub = np.real(np.diag(evec.conj().T @ veff(B["H1"], Z) @ evec))
        info = dict(quartic=quart, cubic=cub)
    return np.real(ev), info

def analyse(name, Nmax=7, split=True):
    B = build(name, Nmax); om = np.round(B["om"], 10)
    g0, i0 = second_order(B, 0.0, split=split)
    levels = sorted(set(np.round([sum(c) for c in itertools.combinations_with_replacement(om, 2)], 9)))
    print(f"{name}: free frequencies {sorted(set(om.tolist()))}; Fock Nmax={Nmax} (dim {len(B['basis'])}); ground shift {g0[0]:+.6f}"
          + (f" (quartic {i0['quartic'][0]:+.6f}, cubic {i0['cubic'][0]:+.6f})" if split else ""))
    res = []
    for El in levels + sorted(set(np.round([sum(c) for c in itertools.combinations_with_replacement(om, 3)], 9))):
        ev, info = second_order(B, El, split=split)
        if len(ev) == 0: continue
        d = ev - g0[0]
        msg = f"   free gap {El:.6f}: {len(ev)} singlet(s), gap shifts Delta = {np.round(d, 6).tolist()}"
        if split:
            msg += f"; quartic part {np.round(info['quartic'] - i0['quartic'][0], 6).tolist()}, cubic part {np.round(info['cubic'] - i0['cubic'][0], 6).tolist()}"
        print(msg, flush=True); res.append((El, d))
    El, d = res[0]
    print(f"   D.11 slope at the explicit time (lowest cluster, equal weights as z -> 0): kappa = {-2 * d.mean() / El:.6f}")
    if name in EXACT: print(f"   exact runs: {EXACT[name]}")
    return res

def explicit():
    """The D.11 constant at the explicit time on the second-order spectra (valid as z -> 0); kappa_eff = c_min / z."""
    sys.path.insert(0, __file__.rsplit("/", 1)[0])
    from lowest_note_d11_lattice import d11_constants
    tex = 40 * math.log(2)
    specs = {"plaquette": [(2.0, [-0.3125])],
             "disk": [(2.0, [-0.613987]), (2.290994, [-1.177772]), (2.581989, [-0.926487])],
             "sphere": [(2.0, [-17 / 24, -7 / 16, -7 / 16])],
             "tetrahedron": [(2.0, [-55 / 48] + [-37 / 48] * 3 + [-19 / 48] * 2), (3.0, [-23 / 32])]}
    print(f"D.11 constant at the explicit time tau = {tex:.4f} from the second-order spectra (valid as z -> 0); kappa_eff = c_min/z")
    for name, levels in specs.items():
        row = []
        for zz in (0.02, 0.05, 0.1, 0.2, 0.3):
            G = [0.0]; S = [0.0]
            for g0, ds in levels:
                for d in ds: G.append(g0 + d * zz * zz); S.append(2 * d * zz)
            c = d11_constants(np.array(G), np.array(S), np.ones(len(G)), (tex,))[tex][0]
            row.append(f"z={zz}: {c / zz:.4f}")
        lowest = min(levels[0][1])
        print(f"   {name:12s} " + ", ".join(row) + f"   (cluster mean {-np.mean(levels[0][1]):.4f}, lowest state {-lowest:.4f})")

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "check":
        check_fields()
        from scipy.linalg import expm
        sig = [np.array([[0, 1], [1, 0]], complex), np.array([[0, -1j], [1j, 0]]), np.array([[1, 0], [0, -1]], complex)]
        rng = np.random.default_rng(7); worst = 0.0
        for _ in range(20):
            xs = [rng.normal(size=3) * 0.7 for _ in range(3)]; Um = np.eye(2); Q = (1.0, np.zeros(3))
            for x in xs:
                Um = Um @ expm(1j * sum(x[k] * sig[k] for k in range(3)))
                r = np.linalg.norm(x); s0, v0 = np.cos(r), np.sin(r) * x / r; s1, v1 = Q
                Q = (s1 * s0 - v1 @ v0, s1 * v0 + s0 * v1 - np.cross(v1, v0))
            worst = max(worst, abs(np.real(np.trace(Um)) / 2 - Q[0]))
        print(f"quaternion convention vs matrices, three-chord words: max |tr(UaUbUc)/2 - Re| = {worst:.1e}")
        for name in ("plaquette", "disk", "sphere"):
            analyse(name, Nmax=6, split=False)
            analyse(name, Nmax=8, split=True)
        print("gauge-fixing check: the tetrahedron surface with two different spanning trees")
        a = analyse("tetrahedron", Nmax=7); b = analyse("tetrahedron_path", Nmax=7)
        print("   max difference of physical shifts between the two trees:",
              f"{max(np.abs(x[1] - y[1]).max() for x, y in zip(a, b)):.1e}")
    elif cmd == "explicit": explicit()
    elif cmd == "all":
        for name in ("plaquette", "disk", "sphere", "tetrahedron", "tetrahedron_path"): analyse(name, Nmax=7)
    else:
        analyse(cmd, Nmax=int(sys.argv[2]) if len(sys.argv) > 2 else 7)
