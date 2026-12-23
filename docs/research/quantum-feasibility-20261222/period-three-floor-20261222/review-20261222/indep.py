"""Independent review checks for 'When the Critical Floor Does Not Change Hands'.

Written from scratch for the review; shares no code with exact.py/verify.py.
Methods differ on purpose:
  * kernels from the GLOBAL shifted matrix K(t)=sum a(I-swap_NN)-t sum(I-swap_NNN),
    not from local constraint rows;
  * spin-sector polynomials from S^z-sector determinants on the complement of
    the polarized vector, divided sector by sector (no highest-weight basis);
  * inertia at rational t from exact characteristic polynomials.
"""
from fractions import Fraction as Fr
from itertools import combinations
from math import gcd
from functools import reduce
import sys, time
import numpy as np
import sympy as sp

P1, P2 = 999999937, 1000000007          # different primes from the study's


def states(n, k):
    return [sum(1 << j for j in c) for c in combinations(range(n), k)]


def op_matrix(n, k, terms):
    """terms: list of (i, j, w) meaning w*(I - swap_ij). Returns dict-of-dicts (exact)."""
    st = states(n, k); ix = {b: r for r, b in enumerate(st)}; M = {}
    for c, b in enumerate(st):
        for i, j, w in terms:
            if ((b >> i) ^ (b >> j)) & 1:
                bp = b ^ ((1 << i) | (1 << j))
                M[(c, c)] = M.get((c, c), 0) + w
                M[(ix[bp], c)] = M.get((ix[bp], c), 0) - w
    return st, M


def dense(M, d, mod=None, scale=1):
    A = np.zeros((d, d), dtype=np.int64)
    for (r, c), v in M.items():
        v = Fr(v) * scale
        assert v.denominator == 1 or mod is not None
        if mod is None:
            A[r, c] = int(v)
        else:
            A[r, c] = (v.numerator % mod) * pow(v.denominator % mod, -1, mod) % mod
    return A


def rank_mod(A, p):
    A = A.copy() % p; nr, nc = A.shape; r = 0
    for c in range(nc):
        if r == nr: break
        nz = np.nonzero(A[r:, c])[0]
        if nz.size == 0: continue
        pv = r + nz[0]
        if pv != r: A[[r, pv]] = A[[pv, r]]
        A[r] = (A[r] * pow(int(A[r, c]), p - 2, p)) % p
        col = A[r + 1:, c].copy(); nzr = np.nonzero(col)[0]
        if nzr.size:
            rows = r + 1 + nzr
            A[rows] = (A[rows] - np.outer(col[nzr], A[r]) % p) % p
        r += 1
    return r


def lcm(vals):
    return reduce(lambda a, b: a * b // gcd(a, b), vals, 1)


def ring_terms(a, t):
    n = len(a)
    return [(i, (i + 1) % n, Fr(a[i])) for i in range(n)] + [(i, (i + 2) % n, -Fr(t)) for i in range(n)]


def open_terms(x, t=1):
    """Open chain of N=len(x)+1 sites, triangles i=0..N-3 at the critical split."""
    N = len(x) + 1; T = []
    for i in range(N - 2):
        u = Fr(x[i] + x[i + 1], x[i]); v = Fr(x[i] + x[i + 1], x[i + 1])
        T += [(i, i + 1, u), (i + 1, i + 2, v), (i, i + 2, -Fr(t))]
    return T


def kernel_dim(n, k, terms, known_null=None):
    """dim ker over Q via rank mod two primes + exact known null vectors (upper bound on rank)."""
    st, M = op_matrix(n, k, terms); d = len(st)
    den = lcm([Fr(w).denominator for _, _, w in terms])
    ranks = [rank_mod(dense(M, d, mod=p, scale=den), p) for p in (P1, P2)]
    rk = max(ranks)                      # rank_Q >= rank_p
    lower_null = d - rk                  # so dim ker_Q <= d - rank_p
    certified = None
    if known_null is not None:
        vs = known_null(st)              # exact null vectors (checked below)
        for v in vs:
            out = {}
            for (r, c), w in M.items():
                out[r] = out.get(r, 0) + Fr(w) * v[c]
            assert all(val == 0 for val in out.values()), "claimed null vector fails"
        rkv = sp.Matrix(vs).rank() if vs else 0
        certified = rkv
        assert rkv <= lower_null
    return d, ranks, lower_null, certified


def const_vec(st):
    return [[Fr(1)] * len(st)]


def zsum_vecs(x):
    z = [Fr(0)]
    for xi in x: z.append(z[-1] + xi)
    def f(st):
        return [[Fr(1)] * len(st), [sum((z[j] for j in range(len(z)) if b >> j & 1), Fr(0)) for b in st]]
    return f


def log(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------- A. local identity
def check_local_identity():
    x0, x1 = sp.symbols('x0 x1', positive=True)
    I8 = sp.eye(8)
    def swap(i, j):
        S = sp.zeros(8)
        for b in range(8):
            bi, bj = (b >> i) & 1, (b >> j) & 1
            bp = b ^ ((bi ^ bj) * ((1 << i) | (1 << j)))
            S[bp, b] = 1
        return S
    P = lambda i, j: (I8 - swap(i, j)) / 2
    u = 1 + x1 / x0; v = 1 + x0 / x1
    Q = sp.simplify(u * P(0, 1) + v * P(1, 2) - P(0, 2))
    lam = (x0**2 + x0 * x1 + x1**2) / (x0 * x1)
    ok_proj = sp.simplify(Q * Q - lam * Q) == sp.zeros(8)
    ok_tr = sp.simplify(Q.trace() - 2 * lam) == 0
    ok_hm = sp.simplify(u * v / (u + v) - 1) == 0
    # rank 2 generically: check at a sample point
    rk = Q.subs({x0: 1, x1: 2}).rank()
    # kernel vectors in the one-down block: constant and z=(0,x0,x0+x1)
    one_down = [1, 2, 4]          # bit masks: down at site 0,1,2
    def vec(vals):
        w = sp.zeros(8, 1)
        for b, val in zip(one_down, vals): w[b] = val
        return w
    ok_ker = all(sp.simplify(Q * vec(f)) == sp.zeros(8, 1) for f in ([1, 1, 1], [0, x0, x0 + x1]))
    log("A. local: Q^2=lam*Q", ok_proj, "| tr Q=2lam", ok_tr, "| uv/(u+v)=1", ok_hm,
        "| rank at (1,2):", rk, "| affine kernel", ok_ker, "| lam =", sp.factor(lam))
    assert ok_proj and ok_tr and ok_hm and rk == 2 and ok_ker


# ---------------------------------------------------------------- B. ring kernels at t=1
def a_from_x(x, t=1):
    n = len(x)
    return [Fr(t) * Fr(x[i - 1] + 2 * x[i] + x[(i + 1) % n], x[i]) for i in range(n)]


def ring_kernels(label, x_cell, ns, t=1, ks=None):
    for n in ns:
        x = list(x_cell) * (n // len(x_cell)); a = a_from_x(x, t)
        terms = ring_terms(a, t)
        # check the ring decomposition K(t_c) = 2 sum Q_i exactly as matrices (small n only)
        if n <= 9:
            tri = []
            for i in range(n):
                u = Fr(t) * Fr(x[i] + x[(i + 1) % n], x[i]); v = Fr(t) * Fr(x[i] + x[(i + 1) % n], x[(i + 1) % n])
                tri += [(i, (i + 1) % n, u), ((i + 1) % n, (i + 2) % n, v), (i, (i + 2) % n, -Fr(t))]
            for k in range(n + 1):
                _, M1 = op_matrix(n, k, terms); _, M2 = op_matrix(n, k, tri)
                keys = set(M1) | set(M2)
                assert all(Fr(M1.get(q, 0)) == Fr(M2.get(q, 0)) for q in keys)
        kk = ks if ks is not None else ([n // 2] if n >= 12 else range(n + 1))
        res = []
        for k in kk:
            t0 = time.time()
            d, ranks, maxnull, cert = kernel_dim(n, k, terms, known_null=const_vec)
            res.append((k, d, ranks, maxnull))
        log(f"B. ring {label} n={n} a-cell={[str(v) for v in a[:len(x_cell)]]} t={t}:",
            " ".join(f"k={k}:dim{d},rk{r[0]}/{r[1]},nullity<={m}" for k, d, r, m in res))


# ---------------------------------------------------------------- C. open chains at t=1
def open_kernels(label, x_cell, Ns):
    for N in Ns:
        x = (list(x_cell) * N)[:N - 1]
        terms = open_terms(x)
        row = []
        for k in range(N + 1):
            d, ranks, maxnull, cert = kernel_dim(N, k, terms,
                                                 known_null=(zsum_vecs(x) if 0 < k < N else const_vec))
            row.append(f"{maxnull}" + ("" if cert == maxnull else f"(cert{cert})"))
        log(f"C. open {label} N={N}: nullity by k=0..N:", " ".join(row))


# ---------------------------------------------------------------- D. six-site pencil
def pencil_six():
    n = 6; a = [7, 4, 3] * 2; t = sp.Symbol('t')
    NN = [(i, (i + 1) % n, a[i]) for i in range(n)]; NNN = [(i, (i + 2) % n, 1) for i in range(n)]
    q = {}
    for s in range(0, 3):
        k = n // 2 - s
        st, MA = op_matrix(n, k, NN); _, MN = op_matrix(n, k, NNN); d = len(st)
        A = sp.zeros(d); Nm = sp.zeros(d)
        for (r, c), w in MA.items(): A[r, c] += w
        for (r, c), w in MN.items(): Nm[r, c] += w
        assert A == A.T and Nm == Nm.T
        assert A * sp.ones(d, 1) == sp.zeros(d, 1) and Nm * sp.ones(d, 1) == sp.zeros(d, 1)
        B = sp.zeros(d, d - 1)               # complement of the polarized vector: e_j - e_0
        for j in range(1, d): B[j, j - 1] = 1; B[0, j - 1] = -1
        pts = []
        for tv in range(0, d + 2):
            pts.append((tv, (B.T * (A - tv * Nm) * B).det(method='bareiss')))
        q[s] = sp.Poly(sp.interpolate(pts, t), t)
        log(f"D. S^z={s}: complement dim {d-1}, det degree {q[s].degree()}")
    p = {2: q[2]}
    for s in (1, 0):
        quo, rem = sp.div(q[s], q[s + 1])
        assert rem.is_zero; p[s] = sp.Poly(quo, t)
    study = {0: (3*t - 14)*(3*t - 7)*(21*t**2 - 104*t + 84),
             1: (t - 7)*(9*t**3 - 154*t**2 + 755*t - 798)*(189*t**4 - 2424*t**3 + 8323*t**2 - 10676*t + 4620),
             2: (3*t**2 - 28*t + 61)*(21*t**2 - 61*t + 42)}
    for s in (0, 1, 2):
        mine = p[s].monic(); theirs = sp.Poly(sp.expand(study[s]), t).monic()
        log(f"D. spin {s}: factor_list {sp.factor_list(p[s].as_expr())[1]} | matches study: {mine == theirs}")
        assert mine == theirs
    t6 = (52 - 2 * sp.sqrt(235)) / 21
    quad = sp.Poly(21*t**2 - 104*t + 84, t)
    assert sp.div(p[0], quad)[1].is_zero
    assert sp.simplify(quad.as_expr().subs(t, t6)) == 0
    roots0 = sorted(sp.real_roots(p[0]), key=lambda r: float(r))
    log("D. spin-0 smallest root equals t6:", sp.simplify(roots0[0] - t6) == 0, "| t6 ~", sp.N(t6, 20))
    for s in (0, 1, 2):
        r = sorted(sp.real_roots(p[s]), key=lambda r: float(r))
        log(f"D. spin {s}: all {p[s].degree()} roots real & >0: {len(r)==p[s].degree() and all(float(z)>0 for z in r)};"
            f" smallest ~ {sp.N(r[0], 15)}; roots in [0,1]: {p[s].count_roots(0, 1)}; in [0,27/25]: {p[s].count_roots(0, sp.Rational(27, 25))}")
    assert p[0].count_roots(0, 1) == 0 and p[1].count_roots(0, 1) == 0 and p[2].count_roots(0, 1) == 0
    assert p[0].count_roots(0, sp.Rational(27, 25)) == 1
    assert p[1].count_roots(0, sp.Rational(27, 25)) == 0 and p[2].count_roots(0, sp.Rational(27, 25)) == 0
    assert sp.gcd(p[0], p[0].diff(t)).degree() == 0          # simple roots
    return p, t6


def inertia_six(tvals):
    """Exact count of negative eigenvalues of K(t) by S^z sector (charpoly root counts)."""
    n = 6; a = [7, 4, 3] * 2; lam = sp.Symbol('lam')
    for tv in tvals:
        neg = {}
        for s in range(0, 4):
            k = n // 2 - s
            st, M = op_matrix(n, k, ring_terms(a, tv)); d = len(st)
            K = sp.zeros(d)
            for (r, c), w in M.items(): K[r, c] += sp.Rational(Fr(w).numerator, Fr(w).denominator)
            chi = sp.Poly(K.charpoly(lam).as_expr(), lam)
            m0 = 0
            while chi.eval(0) == 0:
                chi = sp.Poly(sp.quo(chi.as_expr(), lam), lam); m0 += 1
            bound = int(sum(abs(Fr(w)) for _, _, w in ring_terms(a, tv)) * 2) + 1
            neg[s] = (chi.count_roots(-bound, 0), m0)
        spin_neg = {s: neg[s][0] - (neg[s + 1][0] if s < 3 else 0) for s in range(0, 4)}
        log(f"E. t={tv}: negatives by S^z {[(s, neg[s][0]) for s in range(4)]}, zero modes by S^z {[(s, neg[s][1]) for s in range(4)]}"
            f" -> negative multiplets by spin {spin_neg}")


# ---------------------------------------------------------------- F. one-magnon Bloch analysis
def one_magnon():
    t, c, sn = sp.symbols('t c sn', real=True)
    a = [7, 4, 3]
    zf, zb = c + sp.I * sn, c - sp.I * sn          # e^{iq}, e^{-iq}
    L = sp.zeros(3)
    # bond (s, cell r) -> (s', cell r+dr) with weight w adds to the Bloch matrix
    bonds = [(0, 1, 0, a[0]), (1, 2, 0, a[1]), (2, 0, 1, a[2]),
             (0, 2, 0, -t), (1, 0, 1, -t), (2, 1, 1, -t)]
    for s, s2, dr, w in bonds:
        ph, phb = (zf, zb) if dr == 1 else (1, 1)
        L[s, s] += w; L[s2, s2] += w
        L[s, s2] -= w * ph; L[s2, s] -= w * phb
    assert sp.simplify(L - L.H.subs({sp.conjugate(t): t, sp.conjugate(c): c, sp.conjugate(sn): sn})) == sp.zeros(3)
    det = sp.Poly(sp.expand(L.det()), sn)
    red = sp.expand(sum(coef * sn**e for (e,), coef in det.terms()).subs(sn**2, 1 - c**2))
    red = sp.expand(sp.Poly(red, sn).rem(sp.Poly(sn**2 + c**2 - 1, sn)).as_expr())
    assert sp.expand(sp.im(red)) == 0 and sn not in red.free_symbols
    detc = sp.factor(red)
    log("F. one-magnon Bloch det(t, c=cos q) =", detc)
    out = []
    def thr(cv):
        poly = sp.Poly(sp.expand(red.subs(c, cv)), t)
        rts = [complex(r) for r in poly.nroots(n=40, maxsteps=200)]
        return min(r.real for r in rts if abs(r.imag) < 1e-20 and r.real > 0)
    for m in list(range(2, 13)) + [20, 50, 100]:
        js = range(1, m // 2 + 1) if m <= 12 else [1, 2]
        best = min((thr(sp.cos(2 * sp.pi * j / m)), j) for j in js)
        tmin, jbest = best
        bound = float(50 / (44 + 6 * sp.cos(2 * sp.pi / m)))
        out.append((m, jbest, round(tmin, 10), round(bound, 10), round((tmin - 1) * m * m, 6), round((bound - 1) * m * m, 6)))
    log("F. (m, best j, exact one-magnon threshold min_j, study bound, m^2(thr-1), m^2(bound-1)):")
    for row in out: log("   ", row)
    return red


if __name__ == '__main__':
    T0 = time.time()
    check_local_identity()
    ring_kernels("x=(1,2,3)", (1, 2, 3), [6, 9])
    ring_kernels("x=(1,2,3)", (1, 2, 3), [12])
    ring_kernels("uniform x=1 [control]", (1,), [6, 8])
    ring_kernels("alternating x=(2,1) [control]", (2, 1), [6, 8], t=Fr(1, 3))
    open_kernels("x=(1,2,3,...)", (1, 2, 3), range(4, 11))
    open_kernels("uniform [control]", (1,), range(4, 9))
    open_kernels("alternating (2,1) [control]", (2, 1), range(4, 9))
    p, t6 = pencil_six()
    inertia_six([sp.Rational(1), sp.Rational(1016, 1000), sp.Rational(1017, 1000), sp.Rational(27, 25),
                 sp.Rational(109, 100), sp.Rational(113, 100)])
    one_magnon()
    log(f"total {time.time()-T0:.1f}s")
