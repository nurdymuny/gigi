"""Outward-rounding audit copy of w4_split.py (after the external review of 19 December 2026). It differs only in
three float conversions, each now rounded up: the series tail radius, and the two quotients for mu^R and C2.
The ball denominators are exact point balls, so the quotient is the only rounding there.

W4, split: truncation and rounding in the level-0 mass.
Registration: docs/research/lattice-routeB-W4-split-registration-2026-12-19.md (1fe9a904), registered before this run.

For the s = 0 one-form mass of variant (c), per cell, three scalar 6x6 blocks in python-flint balls:
- L, the exact local mass: the integrand P/(1 - q) of the quadrature note, Section 4, integrated as
  sum_{j<=N} int P q^j against the Dirichlet moments plus the certified tail (sum |P_alpha| / 6) rho^(N+1) / (1 - rho);
- M_ideal, the ideal 1536-point rule (the prototype's enclosures) applied to routeB_m2c's own integrand formula;
- M_pin, the pinned binary64 nodes and weights of routeB_m2c.symmetric_rule(4), read exactly, applied the same way.
mu^T = max |lambda - 1| over the pencil (M_ideal, L): lower bound by an enclosed Rayleigh quotient, upper bound by
certified positive definiteness (ball Cholesky) of mu L -+ (M - L). mu^R = ||L^-1/2 (M_pin - M_ideal) L^-1/2||_2,
bounded by ||M_pin - M_ideal||_F over a certified lower bound on the smallest eigenvalue of L.

Level 0: the scalar blocks depend on a cell only through its edge Gram matrix Gamma (the quadrature note, Section 3:
z = Gamma xi - diag(Gamma)/2, r^2 and D are functions of Gamma for unit vertices). The run checks exactly, in Q(sqrt 5),
that all 600 cells of the 600-cell have the same Gamma, and then computes the blocks once.
Level 1: one representative per orbit of the exact 2I x 2I action, after re-verifying that the action permutes the
fingerprinted list, plus 100 further cells drawn with a fixed seed.

usage (repository root): python3.11 research/routeB-quadrature-20261219/w4-split/w4_split.py OUT.json
"""
import hashlib
import json
import math
import random
import sys
import time
from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial
from pathlib import Path

import numpy as np
import scipy.linalg as sla
from flint import arb, ctx, fmpq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RB = ROOT / "research" / "lattice-bridge-20261214"
sys.path.insert(0, str(RB))
sys.path.insert(0, str(HERE.parent))
import incidence_exact as IE                    # noqa: E402
import routeB_m2 as M2                          # noqa: E402
import routeB_m2c as MC                         # noqa: E402
import stageD_level2 as L2                      # noqa: E402
import quadrature as QP                         # noqa: E402

REGISTRATION = "1fe9a904"
PRECS = (128, 160, 192, 224, 256)
SEED = 20261219
CAP_SECONDS = 6 * 3600
PAIRS, TRIPLES = M2.PAIRS, M2.TRIPLES
DL = [[int(round(v)) for v in row] for row in MC.DL]
assert np.array_equal(np.array(DL, float), MC.DL)
W4_LO, W4_HI = 4.475e-6, 4.493e-6
T0_START = time.time()


def log(m):
    print(f"[{time.time() - T0_START:8.1f}s] {m}", flush=True)


# ------------------------------------------------------------------ polynomials in lambda_0..lambda_3, ball coefficients
UNIT = [tuple(1 if k == v else 0 for k in range(4)) for v in range(4)]


def padd(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = out[k] + v if k in out else v
    return out


def pscale(a, c):
    return {k: v * c for k, v in a.items()}


def pmul(a, b):
    out = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            k = (ka[0] + kb[0], ka[1] + kb[1], ka[2] + kb[2], ka[3] + kb[3])
            out[k] = out[k] + va * vb if k in out else va * vb
    return out


def lin(cs):
    return {UNIT[v]: c for v, c in enumerate(cs) if not (isinstance(c, int) and c == 0)}


def dot3(u, v):
    return padd(padd(pmul(u[0], v[0]), pmul(u[1], v[1])), pmul(u[2], v[2]))


def cross3(u, v):
    return [padd(pmul(u[1], v[2]), pscale(pmul(u[2], v[1]), -1)), padd(pmul(u[2], v[0]), pscale(pmul(u[0], v[2]), -1)),
            padd(pmul(u[0], v[1]), pscale(pmul(u[1], v[0]), -1))]


def matvec_p(A, u):
    return [padd(padd(pscale(u[0], A[k][0]), pscale(u[1], A[k][1])), pscale(u[2], A[k][2])) for k in range(3)]


FACT = [factorial(k) for k in range(200)]


def moment(alpha):
    """int over the reference simplex of lambda^alpha = prod alpha_i! / (|alpha| + 3)!."""
    return arb(fmpq(FACT[alpha[0]] * FACT[alpha[1]] * FACT[alpha[2]] * FACT[alpha[3]], FACT[sum(alpha) + 3]))


def integrate(p):
    s = arb(0)
    for k, v in p.items():
        s += v * moment(k)
    return s


def peval(p, lam):
    s = arb(0)
    for k, v in p.items():
        t = v
        for i in range(4):
            if k[i]:
                t = t * ipow(lam[i], k[i])
        s += t
    return s


def ipow(x, n):
    """x^n by repeated multiplication: a ball's ** is a real power through a logarithm, NaN for negative x."""
    r = arb(1)
    for _ in range(n):
        r = r * x
    return r


def l1(p):
    s = arb(0)
    for v in p.values():
        s += abs(v)
    return s


# Whitney forms as polynomial 3-vectors (integer coefficients), as routeB_m2c.forms_at
WP_POLY = [[lin([DL[j][a] if v == i else (-DL[i][a] if v == j else 0) for v in range(4)]) for a in range(3)]
           for i, j in PAIRS]


def _crossi(u, v):
    return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]


WF_POLY = []
for _i, _j, _k in TRIPLES:
    _c = {_i: _crossi(DL[_j], DL[_k]), _j: _crossi(DL[_k], DL[_i]), _k: _crossi(DL[_i], DL[_j])}
    WF_POLY.append([lin([2 * _c[v][a] if v in _c else 0 for v in range(4)]) for a in range(3)])


def whitney_at(lam):
    Wp = [[lam[i] * DL[j][a] - lam[j] * DL[i][a] for a in range(3)] for i, j in PAIRS]
    Wf = []
    for i, j, k in TRIPLES:
        c = {i: _crossi(DL[j], DL[k]), j: _crossi(DL[k], DL[i]), k: _crossi(DL[i], DL[j])}
        Wf.append([2 * (lam[i] * c[i][a] + lam[j] * c[j][a] + lam[k] * c[k][a]) for a in range(3)])
    return Wp, Wf


# ------------------------------------------------------------------ small dense ball linear algebra
def det3(A):
    return (A[0][0] * (A[1][1] * A[2][2] - A[1][2] * A[2][1]) - A[0][1] * (A[1][0] * A[2][2] - A[1][2] * A[2][0])
            + A[0][2] * (A[1][0] * A[2][1] - A[1][1] * A[2][0]))


def inv3(A):
    d = det3(A)
    C = [[A[(j + 1) % 3][(i + 1) % 3] * A[(j + 2) % 3][(i + 2) % 3] - A[(j + 1) % 3][(i + 2) % 3] * A[(j + 2) % 3][(i + 1) % 3]
          for j in range(3)] for i in range(3)]
    return d, [[C[i][j] / d for j in range(3)] for i in range(3)]


def det4(X):
    s = arb(0)
    for p in permutations(range(4)):
        sgn = 1
        for a in range(4):
            for b in range(a + 1, 4):
                if p[a] > p[b]:
                    sgn = -sgn
        s += sgn * X[0][p[0]] * X[1][p[1]] * X[2][p[2]] * X[3][p[3]]
    return s


def chol_pd(A):
    """True only if the ball Cholesky certifies every pivot positive (A symmetric)."""
    n = len(A)
    Lm = [[arb(0)] * n for _ in range(n)]
    for j in range(n):
        s = A[j][j] - sum((Lm[j][k] * Lm[j][k] for k in range(j)), arb(0))
        if not s > 0:
            return False
        Lm[j][j] = s.sqrt()
        for i in range(j + 1, n):
            Lm[i][j] = (A[i][j] - sum((Lm[i][k] * Lm[j][k] for k in range(j)), arb(0))) / Lm[j][j]
    return True


def mid(A):
    return np.array([[float(a.mid()) for a in row] for row in A])


def sym_sub(A, B, c=1):
    return [[A[i][j] - c * B[i][j] for j in range(len(A))] for i in range(len(A))]


def pencil(M, L):
    """mu = max |lambda - 1| over the pencil (M, L): (lower, upper) as floats rounded outward."""
    n = len(L)
    Dm = sym_sub(M, L)
    w, U = sla.eigh(mid(Dm), mid(L))
    u = U[:, int(np.argmax(np.abs(w)))]
    ua = [arb(float(x)) for x in u]
    num = sum((ua[i] * Dm[i][j] * ua[j] for i in range(n) for j in range(n)), arb(0))
    den = sum((ua[i] * L[i][j] * ua[j] for i in range(n) for j in range(n)), arb(0))
    rq = abs(num / den)
    lo = float(rq.lower())
    lo = math.nextafter(lo, 0.0)
    for m in (1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3):
        mu = rq.upper() * (1 + m)
        if chol_pd([[mu * L[i][j] - Dm[i][j] for j in range(n)] for i in range(n)]) and \
                chol_pd([[mu * L[i][j] + Dm[i][j] for j in range(n)] for i in range(n)]):
            return lo, math.nextafter(float(mu.upper()), math.inf)
    return lo, math.inf


def lam_min_lower(L):
    ev = float(np.linalg.eigvalsh(mid(L)).min())
    for f in (0.999, 0.99, 0.9, 0.5):
        ell = arb(ev * f)
        if chol_pd([[L[i][j] - (ell if i == j else 0) for j in range(len(L))] for i in range(len(L))]):
            return ell
    return None


def frob_upper(A):
    """An upper bound on the Frobenius norm, from each entry's absolute upper bound (finite even when an entry's
    ball contains 0, where the square of the ball itself would straddle 0)."""
    s = arb(0)
    for row in A:
        for a in row:
            u = abs(a).upper()
            s += u * u
    return math.nextafter(float(s.sqrt().upper()), math.inf)


# ------------------------------------------------------------------ rules
_RULES = {}


def certified_rule_n(n, bits):
    """The prototype's construction with n Gauss points per direction (n = 4 is QP.certified_rule)."""
    r = [QP.gauss(a, bits, n) for a in (2, 1, 0)]
    base = []
    for i, j, k in product(range(n), repeat=3):
        x, y, z = [r[q][0][v] for q, v in enumerate((i, j, k))]
        w = r[0][1][i] * r[1][1][j] * r[2][1][k] / 4
        lam = ((1 - x) * (1 - y) * (1 - z), x, (1 - x) * y, (1 - x) * (1 - y) * z)
        assert all(v.lo > 0 for v in lam) and w.lo > 0
        base.append((lam, w))
    return [(tuple(lam[i] for i in p), w) for p in permutations(range(4)) for lam, w in base]


def ball_to_arb(b):
    S = 1 << b.bits
    return arb(fmpq(b.lo, S)).union(arb(fmpq(b.hi, S)))


def rule(kind, prec):
    key = (kind, prec)
    if key not in _RULES:
        if kind == "pin":
            Ls, Ws = MC.symmetric_rule(4)
            pts = [([arb(float(v)) for v in l], arb(float(w))) for l, w in zip(Ls, Ws)]
        else:
            n = {"ideal": 4, "deg5": 3}[kind]
            rr = QP.certified_rule(prec) if n == 4 else certified_rule_n(n, prec)
            pts = [([ball_to_arb(v) for v in l], ball_to_arb(w)) for l, w in rr]
        _RULES[key] = pts
    return _RULES[key]


# ------------------------------------------------------------------ one cell
class Cell:
    def __init__(self, X):
        """X: 4 vertices, each 4 balls."""
        self.X = X
        E = [[X[k + 1][a] - X[0][a] for k in range(3)] for a in range(4)]
        self.E = E
        self.Gam = [[sum((E[a][k] * E[a][l] for a in range(4)), arb(0)) for l in range(3)] for k in range(3)]
        self.detG, self.Gi = inv3(self.Gam)
        self.D = abs(det4(X))
        self.d2 = self.D * self.D / self.detG
        xs = [lin([X[v][a] for v in range(4)]) for a in range(4)]
        self.z = [{} for _ in range(3)]
        for k in range(3):
            for a in range(4):
                self.z[k] = padd(self.z[k], pscale(xs[a], E[a][k]))
        self.v = matvec_p(self.Gi, self.z)
        dots = [[sum((X[i][a] * X[j][a] for a in range(4)), arb(0)) for j in range(4)] for i in range(4)]
        self.r2 = {}
        for i in range(4):
            for j in range(4):
                k = tuple(UNIT[i][c] + UNIT[j][c] for c in range(4))
                self.r2[k] = self.r2[k] + dots[i][j] if k in self.r2 else dots[i][j]
        self.q = {}
        h2 = None
        for i, j in combinations(range(4), 2):
            e2 = sum(((X[i][a] - X[j][a]) * (X[i][a] - X[j][a]) for a in range(4)), arb(0))
            k = tuple(UNIT[i][c] + UNIT[j][c] for c in range(4))
            self.q[k] = e2
            h2 = e2 if h2 is None else h2.union(e2)
        self.h2 = arb(h2.upper())
        self.rho = 3 * self.h2 / 8
        assert self.rho.is_finite() and self.rho < 1, "rho must be a finite ball below 1"

    # the one-form mass numerators P_pq = D W_p^T Gam^-1 W_q + (D/d^2)(W_p . v)(W_q . v): degree 2 and 4 parts
    def mass_polys(self):
        Dd2 = self.D / self.d2
        GW = [matvec_p(self.Gi, W) for W in WP_POLY]
        Wv = [dot3(W, self.v) for W in WP_POLY]
        P2, P4 = {}, {}
        for p in range(6):
            for q in range(p, 6):
                P2[p, q] = pscale(dot3(WP_POLY[p], GW[q]), self.D)
                P4[p, q] = pscale(pmul(Wv[p], Wv[q]), Dd2)
        return P2, P4

    def exact_mass(self, lam_target, nmax=80):
        """L by the series with the certified tail; N grows until the tail is at most lam_target."""
        P2, P4 = self.mass_polys()
        P = {k: padd(P2[k], P4[k]) for k in P2}
        betas = sorted({b for p in P.values() for b in p})
        Pl1 = {k: l1(p) for k, p in P.items()}
        acc = {k: arb(0) for k in P}
        Qj = {(0, 0, 0, 0): arb(1)}
        rho = self.rho
        assert rho < 1
        for j in range(nmax + 1):
            for b in betas:
                mb = arb(0)
                sb = sum(b) + 2 * j + 3
                for g, c in Qj.items():
                    mb += c * FACT[b[0] + g[0]] * FACT[b[1] + g[1]] * FACT[b[2] + g[2]] * FACT[b[3] + g[3]]
                mb = mb / FACT[sb]
                for k, p in P.items():
                    if b in p:
                        acc[k] += p[b] * mb
            tail_fac = ipow(rho, j + 1) / (1 - rho) / 6
            tails = {k: Pl1[k] * tail_fac for k in P}
            tmax = max(float(t.upper()) for t in tails.values())
            if j >= 2:
                Lm = self._sym({k: acc[k] for k in acc})
                lmin = float(np.linalg.eigvalsh(mid(Lm)).min())
                if tmax <= lam_target * lmin:
                    out = {k: acc[k] + arb(0, math.nextafter(float(tails[k].upper()), math.inf)) for k in acc}   # outward
                    return self._sym(out), j, tmax, lmin
            Qj = pmul(Qj, self.q)
        raise RuntimeError("series did not reach the tail target")

    def lead_term(self):
        """The first omitted polynomial terms of the expansion: P2 q^3 + P4 q^2 (degree 8)."""
        P2, P4 = self.mass_polys()
        q2 = pmul(self.q, self.q)
        q3 = pmul(q2, self.q)
        return {k: padd(pmul(P2[k], q3), pmul(P4[k], q2)) for k in P2}

    @staticmethod
    def _sym(d):
        return [[d[min(p, q), max(p, q)] for q in range(6)] for p in range(6)]

    def metric_at(self, lam, flat=False):
        if flat:
            G = self.Gam
        else:
            x = [sum((lam[v] * self.X[v][a] for v in range(4)), arb(0)) for a in range(4)]
            r2 = sum((x[a] * x[a] for a in range(4)), arb(0))
            z = [sum((self.E[a][k] * x[a] for a in range(4)), arb(0)) for k in range(3)]
            r4 = r2 * r2
            G = [[self.Gam[k][l] / r2 - z[k] * z[l] / r4 for l in range(3)] for k in range(3)]
        dG, Gi = inv3(G)
        return G, Gi, dG.sqrt()

    def rule_blocks(self, pts, flat=False, energy=False):
        """M1 (6x6) and, with energy=True, M2 (4x4) and I (4x6x6), by the rule, routeB_m2c.metric_masses' formula."""
        M1 = [[arb(0)] * 6 for _ in range(6)]
        M2b = [[arb(0)] * 4 for _ in range(4)] if energy else None
        Ib = [[[arb(0)] * 6 for _ in range(6)] for _ in range(4)] if energy else None
        for lam, w in pts:
            G, Gi, sd = self.metric_at(lam, flat)
            Wp, Wf = whitney_at(lam)
            ws = w / 6 * sd
            GiW = [[sum((Gi[a][b] * Wp[p][b] for b in range(3)), arb(0)) for a in range(3)] for p in range(6)]
            for p in range(6):
                for q in range(p, 6):
                    M1[p][q] += ws * sum((Wp[p][a] * GiW[q][a] for a in range(3)), arb(0))
            if energy:
                wd = w / 6 / sd
                GWf = [[sum((G[a][b] * Wf[f][b] for b in range(3)), arb(0)) for a in range(3)] for f in range(4)]
                for f in range(4):
                    for g in range(f, 4):
                        M2b[f][g] += wd * sum((GWf[f][a] * Wf[g][a] for a in range(3)), arb(0))
                    for p in range(6):
                        for q in range(p + 1, 6):
                            cx = _crossi(Wp[p], Wp[q])
                            Ib[f][p][q] += wd * sum((GWf[f][a] * cx[a] for a in range(3)), arb(0))
        M1 = [[M1[min(p, q)][max(p, q)] for q in range(6)] for p in range(6)]
        return M1, M2b, Ib

    def exact_energy(self):
        """M2 and I by Dirichlet moments of their polynomial integrands, B = (r^2 Gam - z z^T)/D."""
        B = [[pscale(padd(pscale(self.r2, self.Gam[k][l]), pscale(pmul(self.z[k], self.z[l]), -1)), 1 / self.D)
              for l in range(3)] for k in range(3)]
        BW = [[padd(padd(pmul(B[a][0], W[0]), pmul(B[a][1], W[1])), pmul(B[a][2], W[2])) for a in range(3)]
              for W in WF_POLY]
        M2b = [[integrate(dot3(WF_POLY[g], BW[f])) if g >= f else None for g in range(4)] for f in range(4)]
        Ib = [[[None] * 6 for _ in range(6)] for _ in range(4)]
        for f in range(4):
            for p in range(6):
                for q in range(p + 1, 6):
                    Ib[f][p][q] = integrate(dot3(BW[f], cross3(WP_POLY[p], WP_POLY[q])))
        return M2b, Ib

    def flat_exact(self):
        s = self.detG.sqrt()
        GW = [matvec_p(self.Gi, W) for W in WP_POLY]
        return self._sym({(p, q): integrate(dot3(WP_POLY[p], GW[q])) * s for p in range(6) for q in range(p, 6)})


def mu_T(cell, prec, L=None):
    """(lower, upper) of mu^T for one cell at one precision, with the reference and the ideal block."""
    ctx.prec = prec
    if L is None:
        L, N, tmax, lmin = cell.exact_mass(1e-14)
    M, _, _ = cell.rule_blocks(rule("ideal", prec))
    return pencil(M, L), L, M


# ------------------------------------------------------------------ geometry
def q5_arb(x):
    return arb(fmpq(x.a.numerator, x.a.denominator)) + arb(fmpq(x.b.numerator, x.b.denominator)) * arb(5).sqrt()


def normalized(vs):
    s = [sum((v[a] for v in vs), arb(0)) for a in range(4)]
    n = sum((c * c for c in s), arb(0)).sqrt()
    return [c / n for c in s]


def sha(a):
    return hashlib.sha256(np.ascontiguousarray(np.asarray(a, dtype="<i8")).tobytes()).hexdigest()


def main(out_path):
    res = dict(registration=REGISTRATION, environment=dict(python=sys.version.split()[0], numpy=np.__version__,
                                                           flint=__import__("flint").__version__), level0={}, level1={},
               controls={}, scoring={})
    save = lambda: Path(out_path).write_text(json.dumps(res, indent=1) + "\n")   # noqa: E731
    ex, _ = IE.exact_elements()
    E0, T0 = IE.construction(ex)
    Ls, Ws = MC.symmetric_rule(4)
    res["controls"]["C5_fingerprints"] = dict(
        level0_tets_sha256=sha(T0), level0_tets=len(T0),
        pinned_rule_sha256=hashlib.sha256(np.ascontiguousarray(Ls, "<f8").tobytes()
                                          + np.ascontiguousarray(Ws, "<f8").tobytes()).hexdigest())

    # ---------------- level 0: every cell has the same Gamma, exactly
    def gam_q5(t):
        X = [ex[v] for v in t]
        E = [[X[k + 1][a] - X[0][a] for a in range(4)] for k in range(3)]
        return tuple((sum((E[k][a] * E[l][a] for a in range(1, 4)), E[k][0] * E[l][0])).key()
                     for k in range(3) for l in range(3))
    gams = {gam_q5(t) for t in T0}
    res["level0"]["cells"] = len(T0)
    res["level0"]["distinct_Gamma_exact"] = len(gams)
    log(f"level 0: {len(T0)} cells; distinct edge Gram matrices, exactly in Q(sqrt 5): {len(gams)}")
    assert len(gams) == 1, "the level-0 reduction does not apply"

    for prec in PRECS:
        ctx.prec = prec
        X = [[q5_arb(c) for c in ex[v]] for v in T0[0]]
        cell = Cell(X)
        L, N, tmax, lmin = cell.exact_mass(1e-14)
        Mi, M2r, Ir = cell.rule_blocks(rule("ideal", prec), energy=True)
        Mp, _, _ = cell.rule_blocks(rule("pin", prec))
        lo, hi = pencil(Mi, L)
        ell = lam_min_lower(L)
        delta = sym_sub(Mp, Mi)
        muR = math.nextafter(frob_upper(delta) / float(ell.lower()), math.inf) if ell is not None else math.inf   # outward
        log(f"level 0 at {prec} bits: series N = {N}, tail {tmax:.2e} against smallest eigenvalue {lmin:.6e}; "
            f"mu^T in [{lo:.12e}, {hi:.12e}]; mu^R <= {muR:.3e}")
        if math.isfinite(hi) and math.isfinite(muR):
            break
    res["level0"].update(precision_bits=prec, series_N=N, series_tail_max=tmax, L_smallest_eigenvalue=lmin,
                         edge_squared=float(cell.h2.upper()), rho=float(cell.rho.upper()),
                         muT_lower=lo, muT_upper=hi, muT_width=hi - lo, muR_upper=muR,
                         L_mid=mid(L).tolist(), M_ideal_minus_L_mid=mid(sym_sub(Mi, L)).tolist())
    save()

    # ---------------- controls on the level-0 cell
    E2, Ie = cell.exact_energy()
    c1 = all(M2r[f][g].overlaps(E2[f][g]) and (M2r[f][g] - E2[f][g]).contains(0) for f in range(4) for g in range(f, 4))
    c1 = c1 and all((Ir[f][p][q] - Ie[f][p][q]).contains(0) for f in range(4) for p in range(6) for q in range(p + 1, 6))
    worst_rad = max(max(float((M2r[f][g] - E2[f][g]).rad()) for f in range(4) for g in range(f, 4)),
                    max(float((Ir[f][p][q] - Ie[f][p][q]).rad()) for f in range(4) for p in range(6) for q in range(p + 1, 6)))
    res["controls"]["C1_energy_exactness"] = dict(pass_=bool(c1), widest_difference_radius=worst_rad)
    log(f"C1: ideal rule minus exact moments encloses 0 for all M2 and I entries: {c1} (widest radius {worst_rad:.1e})")
    Lf = cell.flat_exact()
    Mf, _, _ = cell.rule_blocks(rule("ideal", prec), flat=True)
    df = sym_sub(Mf, Lf)
    ellf = lam_min_lower(Lf)
    c2 = all(df[i][j].contains(0) for i in range(6) for j in range(6))
    muf = math.nextafter(frob_upper(df) / float(ellf.lower()), math.inf)   # outward
    res["controls"]["C2_flat_metric"] = dict(pass_=bool(c2), muT_upper=muf)
    log(f"C2: flat metric, every entry of M - L encloses 0: {c2}; mu^T <= {muf:.2e}")
    M5, _, _ = cell.rule_blocks(rule("deg5", prec))
    lo5, hi5 = pencil(M5, L)
    c3 = lo5 > hi
    res["controls"]["C3_truncation_visible"] = dict(pass_=bool(c3), muT5_lower=lo5, muT5_upper=hi5)
    log(f"C3: degree-5 rule mu^T in [{lo5:.6e}, {hi5:.6e}], strictly above the degree-7 enclosure: {c3}")
    R = cell.lead_term()
    El = [[None] * 6 for _ in range(6)]
    for (p, q), poly in R.items():
        ruled = sum((w / 6 * peval(poly, lam) for lam, w in rule("ideal", prec)), arb(0))
        El[p][q] = El[q][p] = ruled - integrate(poly)
    wl = sla.eigh(mid(El), mid(L), eigvals_only=True)
    lead = float(np.max(np.abs(wl)))
    res["level0"]["D1_leading_term_mu"] = lead
    res["level0"]["D1_share_of_muT"] = lead / ((lo + hi) / 2)
    log(f"D1: the degree-8 terms alone give mu {lead:.6e}, a share {lead / ((lo + hi) / 2):.4f} of mu^T")
    save()

    # ---------------- C4: step 2's own reference on every level-0 cell
    import routeB_L1_crime as LC
    C0, Tc = LC.mesh_for("0")
    same = sorted(tuple(sorted(r)) for r in np.asarray(Tc).tolist()) == sorted(T0)
    pts0, dev_P = LC.exact_points("0", C0)
    ref = LC.reference_blocks(C0.P, dev_P, Tc, 0, LC.N_RULE["0"], LC.rule_points(LC.N_RULE["0"], LC.gauss_rule(LC.N_RULE["0"])))
    Lm, Lr = ref["L"].m[:, 0::3, 0::3], ref["L"].r[:, 0::3, 0::3]
    mine_m, mine_r = mid(L), np.array([[float(a.rad()) for a in row] for row in L])
    gap = np.abs(Lm - mine_m[None]) - (Lr + mine_r[None])
    c4 = bool(same and (gap <= 1e-300).all())
    res["controls"]["C4_old_reference"] = dict(pass_=c4, same_cells=bool(same), cells=int(len(Tc)),
                                               worst_separation=float(gap.max()),
                                               step2_widest_radius=float(Lr.max()))
    log(f"C4: step 2's reference (N = {LC.N_RULE['0']}) overlaps L entrywise on all {len(Tc)} cells: {c4}; "
        f"same cells {same}; step 2's widest radius {Lr.max():.2e}")
    save()

    # ---------------- level 1: orbits of the exact action, representatives, and 100 further cells
    C1m, *_ = L2.build(1)
    T1 = np.asarray(M2.tets_of(C1m))
    res["controls"]["C5_fingerprints"].update(level1_tets_sha256=sha(T1), level1_tets=int(len(T1)))
    table = {IE.qkey(q): i for i, q in enumerate(ex)}
    E0i = {e: k for k, e in enumerate(E0)}
    T0i = {t: k for k, t in enumerate(T0)}
    parent = list(range(len(T1)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    missing = 0
    for side in ("L", "R"):
        for g in range(120):
            pi = IE.exact_perm(g, side, ex, table, E0i, T0i, E0, T0, [], {}, 1440)
            tT, _ = IE.signed_perm(T1, pi, 1440)
            missing += int((tT < 0).sum())
            for a, b in enumerate(tT):
                if b >= 0:
                    ra, rb = find(a), find(int(b))
                    if ra != rb:
                        parent[max(ra, rb)] = min(ra, rb)
    orbits = {}
    for c in range(len(T1)):
        orbits.setdefault(find(c), []).append(c)
    res["level1"].update(cells=int(len(T1)), action_images_missing=missing, orbits=len(orbits),
                         orbit_sizes=sorted(len(v) for v in orbits.values()))
    log(f"level 1: {len(T1)} cells; images of fingerprinted cells under all 240 maps missing from the list: {missing}; "
        f"{len(orbits)} orbits, sizes {sorted(len(v) for v in orbits.values())}")
    assert missing == 0

    ctx.prec = PRECS[0]
    P1 = []
    for v in range(1440):
        if v < 120:
            P1.append([q5_arb(c) for c in ex[v]])
        elif v < 840:
            i, j = E0[v - 120]
            P1.append(normalized([[q5_arb(c) for c in ex[i]], [q5_arb(c) for c in ex[j]]]))
        else:
            P1.append(normalized([[q5_arb(c) for c in ex[w]] for w in T0[v - 840]]))
    dev = max(abs(float(P1[v][a].mid()) - C1m.P[v, a]) for v in range(1440) for a in range(4))
    res["level1"]["recipe_vs_construction_max"] = dev
    log(f"level 1: exact recipes against the construction's coordinates, max {dev:.1e}")

    reps = {}
    for root, members in sorted(orbits.items()):
        rep = members[0]
        for prec in PRECS:
            ctx.prec = prec
            (lo1, hi1), _, _ = mu_T(Cell([P1[v] for v in T1[rep]]), prec)
            if math.isfinite(hi1):
                break
        reps[root] = (rep, lo1, hi1, prec)
        log(f"level 1 orbit of {len(members)} (representative {rep}): mu^T in [{lo1:.10e}, {hi1:.10e}] at {prec} bits")
        if time.time() - T0_START > CAP_SECONDS:
            raise RuntimeError("run-time cap")
    res["level1"]["representatives"] = [dict(cell=int(r), size=len(orbits[k]), muT_lower=lo1, muT_upper=hi1, bits=b)
                                        for k, (r, lo1, hi1, b) in reps.items()]
    save()
    rng = random.Random(SEED)
    pool = [c for c in range(len(T1)) if c not in {r[0] for r in reps.values()}]
    sample = rng.sample(pool, 100)
    agree = 0
    worst = 0.0
    for c in sample:
        ctx.prec = PRECS[0]
        (lo1, hi1), _, _ = mu_T(Cell([P1[v] for v in T1[c]]), PRECS[0])
        _, rlo, rhi, _ = reps[find(c)]
        ok = lo1 <= rhi and rlo <= hi1
        agree += ok
        worst = max(worst, abs((lo1 + hi1) / 2 - (rlo + rhi) / 2))
        if time.time() - T0_START > CAP_SECONDS:
            raise RuntimeError("run-time cap")
    res["level1"].update(sample_seed=SEED, sample_cells=sorted(sample), sample_agree=agree,
                         sample_worst_midpoint_difference=worst)
    log(f"level 1: {agree} of 100 sampled cells agree with their representatives (worst midpoint difference {worst:.1e})")
    mx_lo = max(r[1] for r in reps.values())
    mx_hi = max(r[2] for r in reps.values())
    res["level1"].update(muT_max_lower=mx_lo, muT_max_upper=mx_hi)

    # ---------------- scoring
    controls_ok = all(res["controls"][k]["pass_"] for k in ("C1_energy_exactness", "C2_flat_metric", "C3_truncation_visible",
                                                           "C4_old_reference")) and agree == 100 and missing == 0
    p1 = (hi - lo) <= 1e-9 and lo >= W4_LO - 1e-12 and hi <= W4_HI + 1e-12
    p2 = muR <= 1e-12
    p3 = mx_lo >= 1.0e-7 and mx_hi <= 2.0e-7
    res["scoring"] = dict(controls_pass=controls_ok, P1=bool(p1), P2=bool(p2), P3=bool(p3),
                          seconds=time.time() - T0_START)
    save()
    log(f"controls pass: {controls_ok}")
    log(f"P1 (level-0 truncation in W4's interval, width <= 1e-9): {p1}: [{lo:.12e}, {hi:.12e}]")
    log(f"P2 (pinned departure <= 1e-12): {p2}: {muR:.3e}")
    log(f"P3 (level-1 truncation in [1e-7, 2e-7]): {p3}: [{mx_lo:.10e}, {mx_hi:.10e}]")


if __name__ == "__main__":
    main(sys.argv[1])
