#!/usr/bin/env python3
"""six_shapes_check.py

Recomputation of "The Six Shapes of the Small Room" from the definitions, sharing no code with the paper's scripts.

The paper studies the reduced model H = -(1/2) Laplacian + V on g^3 (three Lie-algebra vectors, one per frame
direction of the Berger sphere S^3_t), with V = (1/2)|grad W|^2 and W = (1/2) sum_k omega_k |X_k|^2 - g <X_1,[X_2,X_3]>,
omega = (sqrt t, 1/sqrt t, 1/sqrt t). Everything here is built from those formulas for su(2), su(3) and so(5), given by
their structure constants in an orthonormal basis.

Parts
  A  setting and superpotential (Sections 2 and 3)
  B  vacua for su(2), su(3), so(5): inertia, kernels, offsets (Section 4)
  C  the six shapes at the winding-one vacuum (Section 5)
  D  the path between the wells, its action, transport, the instanton numbers (Section 6)
  E  the origin splitting: exact annihilation, second-order coefficient, a truncated-basis spectrum (Section 7)
  F  the switch, the minimum set (M), the level ledger, the handoff and the prefactor C_* (Section 8, Appendices C, D, F)
  G  the charge barrier (Section 9)
  H  the ceiling pencil in floating point (Section 9, Appendix A)
  I  with --repo: the paper's receipts and reruns of its quick scripts

Conventions: q is a real 3 x n matrix, rows = frame directions, columns = colour in an orthonormal basis e_a with
[e_a, e_b] = f_abc e_c; for su(2), f = epsilon, C(q) = det q. u = 1/sqrt t, S = sqrt t + 2u.

Usage
  python six_shapes_check.py                      parts A to H (about 5 minutes; needs about 1 GB of memory for Part E)
  python six_shapes_check.py --quick              smaller samples and bases (about 1 minute)
  python six_shapes_check.py --repo PATH          also Part I, on the paper's code-and-data archive (python-flint needed for its certificates)
  python six_shapes_check.py --repo PATH --tex PATH --certify    also scan the LaTeX source for archive paths, and rerun the ceiling certificate
  python six_shapes_check.py --only F             one part
Exit status 0 if and only if no gate fails. A receipt (JSON) is written to --out.
"""
import argparse
import hashlib
import itertools
import json
import math
import os
import subprocess
import sys
import tempfile
import time

import mpmath as mp
import numpy as np
import scipy
import scipy.sparse as sps
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize

VERSION = "1.0 (2026-12-03)"

FINDINGS = []
NOT_COVERED = [
    "the analytic proofs: discreteness, the strict floor, the semiclassical count (S), the handoff and tunnelling theorems, the uniqueness of the switch; a gate says that a stated identity or number is reproduced",
    "the interval (Arb) certificates themselves: the ceiling of Theorem 9.7 is recomputed here in floating point, not enclosed (Part I reruns the paper's certificate with --certify)",
    "the finite-coupling bounds at g = 1e-20 (Cor. 8.15: only the paper's own scripts are rerun, in Part I) and the Lean files",
    "the derivation of the prefactor formula for C_*: its ingredients and the integral are recomputed, the formula is taken as stated",
    "anything at the registered couplings beyond the ceiling pencil; anything about the full Yang-Mills theory",
]

# ------------------------------------------------------------------------------------------------
# bookkeeping
def _js(o):
    if isinstance(o, dict): return {str(k): _js(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [_js(v) for v in o]
    if isinstance(o, np.ndarray): return _js(o.tolist())
    if isinstance(o, (np.bool_, bool)): return bool(o)
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.floating, float)): return float(o)
    if isinstance(o, complex): return [o.real, o.imag]
    if isinstance(o, sp.Basic): return str(o)
    if o is None or isinstance(o, (str, int)): return o
    return str(o)


def _fmt(v):
    v = _js(v)
    if isinstance(v, bool): return str(v)
    if isinstance(v, float): return "%.12g" % v
    if isinstance(v, list): return "[" + ", ".join(_fmt(x) for x in v) + "]"
    return str(v)


class Rec:
    def __init__(self):
        self.checks, self.values, self.t0, self.cache = [], {}, time.time(), {}

    def head(self, title):
        print("\n== %s   [t = %.0f s]" % (title, time.time() - self.t0), flush=True)

    def check(self, name, got=None, want=None, tol=None, kind="abs", ok=None, note=""):
        if ok is None:
            if want is None:
                ok = bool(abs(got) <= tol); line = "got %s, gate %.1e" % (_fmt(got), tol)
            elif tol is None:
                ok = bool(_js(got) == _js(want)); line = "got %s, expected %s" % (_fmt(got), _fmt(want))
            else:
                gate = tol*max(1.0, abs(want)) if kind == "rel" else tol
                d = abs(got - want); ok = bool(d <= gate)
                line = "got %s, reference %s, |diff| %.2e, gate %.1e" % (_fmt(got), _fmt(want), d, gate)
        else:
            ok = bool(ok); line = ("got %s" % _fmt(got)) if got is not None else ""
        self.checks.append({"name": name, "ok": ok, "got": _js(got), "reference": _js(want), "tolerance": tol, "note": note})
        print("[%s] %s%s%s" % ("PASS" if ok else "FAIL", name, (": " + line) if line else "", ("   -- " + note) if note else ""), flush=True)
        return ok

    def note(self, name, value, show=None):
        self.values[name] = _js(value)
        print("       %s: %s" % (name, show if show is not None else _fmt(value)), flush=True)


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------
# Lie algebras by structure constants in an orthonormal basis
def _structure(basis, ip):
    n = len(basis); G = np.array([[ip(a, b) for b in basis] for a in basis]); assert np.allclose(G, np.eye(n), atol=1e-12)
    f = np.zeros((n, n, n))
    for a in range(n):
        for b in range(n):
            c = basis[a] @ basis[b] - basis[b] @ basis[a]
            f[a, b] = [ip(c, e) for e in basis]
    return f


def lie_su2():
    f = np.zeros((3, 3, 3))
    for a, b, c in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]: f[a, b, c] = 1.0; f[b, a, c] = -1.0
    return f


def lie_su3():
    """T_a = -i lambda_a / 2 with <X, Y> = -2 tr(XY)."""
    l = np.zeros((8, 3, 3), complex)
    l[0][0, 1] = l[0][1, 0] = 1; l[1][0, 1] = -1j; l[1][1, 0] = 1j; l[2][0, 0] = 1; l[2][1, 1] = -1
    l[3][0, 2] = l[3][2, 0] = 1; l[4][0, 2] = -1j; l[4][2, 0] = 1j; l[5][1, 2] = l[5][2, 1] = 1
    l[6][1, 2] = -1j; l[6][2, 1] = 1j; l[7] = np.diag([1, 1, -2])/np.sqrt(3)
    T = [-0.5j*m for m in l]
    return _structure(T, lambda x, y: float((-2*np.trace(x @ y)).real))


def lie_so5():
    """L_ij = E_ij - E_ji (i < j) with <X, Y> = -(1/2) tr(XY); returns f and the index map."""
    pairs = list(itertools.combinations(range(5), 2)); B = []
    for i, j in pairs:
        m = np.zeros((5, 5)); m[i, j] = 1; m[j, i] = -1; B.append(m)
    return _structure(B, lambda x, y: float(-0.5*np.trace(x @ y))), pairs, B


def bracket(f, X, Y):
    return np.einsum("abc,a,b->c", f, X, Y)


def omega_of(t):
    return np.array([np.sqrt(t), 1/np.sqrt(t), 1/np.sqrt(t)])


EPS3 = np.zeros((3, 3, 3))
for _a, _b, _c in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
    EPS3[_a, _b, _c] = 1.0; EPS3[_a, _c, _b] = -1.0


class Model:
    """The reduced model for the algebra with structure constants f, at stretch t, coupling g and source s."""

    def __init__(self, f, t, g, s=1.0):
        self.f, self.t, self.g, self.s = f, float(t), float(g), float(s); self.n = f.shape[0]
        self.om = omega_of(t); self.S = self.om.sum()
        self.src = np.array([(1 - s)*(t - 2*s), (1 - s)*((1 - s)/t - s), (1 - s)*((1 - s)/t - s)])
        self.T3 = -g*np.einsum("klm,abc->kalbmc", EPS3, f).reshape(3*self.n, 3*self.n, 3*self.n)      # third derivative of W
        self.Om = np.kron(np.diag(self.om), np.eye(self.n))

    def cubic(self, q):
        return float(np.einsum("abc,a,b,c->", self.f, q[0], q[1], q[2]))

    def Y(self, q):
        return np.array([bracket(self.f, q[1], q[2]), bracket(self.f, q[2], q[0]), bracket(self.f, q[0], q[1])])

    def W(self, q):
        return 0.5*float((self.om[:, None]*q*q).sum()) - self.g*self.cubic(q)

    def gradW(self, q):
        return self.om[:, None]*q - self.g*self.Y(q)

    def hessW(self, q):
        return self.Om + np.einsum("ijk,k->ij", self.T3, q.ravel())

    def V(self, q):
        gw = self.gradW(q); return 0.5*float((gw*gw).sum()) - 0.5*float((self.src[:, None]*q*q).sum())

    def gradV(self, q):
        return (self.hessW(q) @ self.gradW(q).ravel()).reshape(3, self.n) - self.src[:, None]*q

    def hessV(self, q):
        J = self.hessW(q)
        return J @ J + np.einsum("ijk,k->ij", self.T3, self.gradW(q).ravel()) - np.kron(np.diag(self.src), np.eye(self.n))

    def colour_tangent(self, q):
        """Columns: the vectors ([e_c, X_1], [e_c, X_2], [e_c, X_3]) for the basis e_c."""
        return np.array([np.array([bracket(self.f, e, q[k]) for k in range(3)]).ravel() for e in np.eye(self.n)]).T


def circle(phi, n):
    """Rotation of rows 2, 3 by phi, as a 3n x 3n matrix."""
    R = np.array([[1, 0, 0], [0, np.cos(phi), -np.sin(phi)], [0, np.sin(phi), np.cos(phi)]]); return np.kron(R, np.eye(n))


def wC_of(t):
    return 0.5*(np.sqrt(t + 8) - np.sqrt(t))


def inertia(M, tol=1e-9):
    w = np.linalg.eigvalsh(0.5*(M + M.T)); sc = max(1.0, np.abs(w).max())
    return (int((w > tol*sc).sum()), int((np.abs(w) <= tol*sc).sum()), int((w < -tol*sc).sum())), w


def spin_matrices(l):
    d = int(round(2*l + 1)); m = l - np.arange(d); Jz = np.diag(m).astype(complex); Jp = np.zeros((d, d), complex)
    for k in range(1, d): Jp[k - 1, k] = np.sqrt(l*(l + 1) - m[k]*(m[k] + 1))
    return [(Jp + Jp.conj().T)/2, (Jp - Jp.conj().T)/2j, Jz]


def model_block(l, t):
    """D (1 + S.J) D on C^3 (x) V_l: the Hessian of W on one spin-l summand (Step 4 of Section 4)."""
    Sm = [(-1j*EPS3[a]).astype(complex) for a in range(3)]; Jm = spin_matrices(l); d = int(round(2*l + 1))
    SJ = sum(np.kron(Sm[a], Jm[a]) for a in range(3)); D = np.kron(np.diag(np.sqrt(omega_of(t))), np.eye(d))
    return D @ (np.eye(3*d) + SJ) @ D


def embeddings():
    """(name, f, [Z_1, Z_2, Z_3], spin multiplicities {l: m_l}) for the homomorphisms su(2) -> g used here."""
    out = []; f2 = lie_su2(); out.append(("su(2), identity", f2, np.eye(3), {1: 1}))
    f3 = lie_su3(); Z = np.zeros((3, 8)); Z[0, 0] = Z[1, 1] = Z[2, 2] = 1
    out.append(("su(3), block (long root)", f3, Z, {1: 1, 0.5: 2, 0: 1}))
    Z = np.zeros((3, 8)); Z[0, 6] = 2; Z[1, 4] = -2; Z[2, 1] = 2
    out.append(("su(3), principal so(3)", f3, Z, {1: 1, 2: 1}))
    f5, pairs, B = lie_so5(); idx = {p: i for i, p in enumerate(pairs)}

    def vec(M):
        return np.array([-0.5*np.trace(M @ b) for b in B])

    L = lambda i, j: (B[idx[(i, j)]] if i < j else -B[idx[(j, i)]])
    out.append(("so(5), so(3) on three axes (short root)", f5, np.array([vec(-L(1, 2)), vec(-L(2, 0)), vec(-L(0, 1))]), {1: 3, 0: 1}))
    for sg in (1.0, -1.0):                              # the self-dual or anti-self-dual half of so(4); keep the one that closes
        Zl = np.array([vec(0.5*(-L(1, 2) + sg*L(0, 3))), vec(0.5*(-L(2, 0) + sg*L(1, 3))), vec(0.5*(-L(0, 1) + sg*L(2, 3)))])
        if np.abs(bracket(f5, Zl[0], Zl[1]) - Zl[2]).max() < 1e-12: break
    out.append(("so(5), su(2) factor of so(4) (long root)", f5, Zl, {1: 1, 0.5: 2, 0: 3}))
    # principal: so(3) acting on traceless symmetric 3 x 3 matrices
    A = [-EPS3[a] for a in range(3)]; e = lambda i, j: (np.eye(3)[:, [i]] @ np.eye(3)[[j], :])
    sb = [(e(0, 1) + e(1, 0))/np.sqrt(2), (e(0, 2) + e(2, 0))/np.sqrt(2), (e(1, 2) + e(2, 1))/np.sqrt(2),
          (e(0, 0) - e(1, 1))/np.sqrt(2), (e(0, 0) + e(1, 1) - 2*e(2, 2))/np.sqrt(6)]
    rep = [np.array([[np.trace(sb[i].T @ (A[a] @ sb[j] - sb[j] @ A[a])) for j in range(5)] for i in range(5)]) for a in range(3)]
    out.append(("so(5), principal", f5, np.array([vec(r) for r in rep]), {1: 1, 3: 1}))
    return out


# ------------------------------------------------------------------------------------------------
def _sym_su2():
    """Symbols and the su(2) expressions used by the exact checks."""
    r, g, s = sp.symbols("r g s", positive=True)                       # r = sqrt t
    q = sp.Matrix(3, 3, lambda k, a: sp.Symbol("q%d%d" % (k + 1, a + 1), real=True)); t = r**2; u = 1/r
    om = [r, u, u]; cof = q.cofactor_matrix(); det = q.det()
    W = sp.Rational(1, 2)*sum(om[k]*sum(q[k, a]**2 for a in range(3)) for k in range(3)) - g*det
    V0 = sp.Rational(1, 2)*sum((om[k]*q[k, a] - g*cof[k, a])**2 for k in range(3) for a in range(3))
    a_ = (1 - s)*(t - 2*s); b_ = (1 - s)*((1 - s)/t - s)
    V = V0 - sp.Rational(1, 2)*(a_*sum(q[0, a]**2 for a in range(3)) + b_*sum(q[k, a]**2 for k in (1, 2) for a in range(3)))
    return dict(r=r, g=g, s=s, t=t, u=u, q=q, om=om, cof=cof, det=det, W=W, V0=V0, V=V, vars=list(q))


def part_A(rec, args):
    rec.head("Part A. Setting and superpotential (Sections 2 and 3)")
    Y = _sym_su2(); r, g, s, t, u, q, om, W, V0, V = Y["r"], Y["g"], Y["s"], Y["t"], Y["u"], Y["q"], Y["om"], Y["W"], Y["V0"], Y["V"]
    xs = Y["vars"]; S = r + 2*u
    gW = [sp.diff(W, x) for x in xs]
    rec.check("A1 su(2), exact: grad W = omega o q - g cof q, so V_0 = (1/2)|grad W|^2 (Prop. 3.3)",
              ok=all(sp.expand(gW[3*k + a] - (om[k]*q[k, a] - g*Y["cof"][k, a])) == 0 for k in range(3) for a in range(3)) and sp.expand(V0 - sp.Rational(1, 2)*sum(w**2 for w in gW)) == 0)
    rec.check("A2 exact: Laplacian of W = 3S (Lemma 3.2)", ok=sp.simplify(sum(sp.diff(W, x, 2) for x in xs) - 3*S) == 0)
    al1 = s*(t + 2 - 2*s); al2 = s*((t + 2) - s*(t + 1))/t
    Vexp = sp.Rational(1, 2)*(al1*sum(q[0, a]**2 for a in range(3)) + al2*sum(q[k, a]**2 for k in (1, 2) for a in range(3))) - g*S*Y["det"] + g**2/2*sum(c**2 for c in Y["cof"])
    rec.check("A3 exact: V = (1/2) sum alpha_k |q_k|^2 - g S det q + (g^2/2)|cof q|^2 with the stated alpha_1, alpha_2 (Lemma 2.4)", ok=sp.simplify(sp.expand(V - Vexp)) == 0)
    rec.check("A4 exact: alpha_1 - alpha_2 = s (t-1)(t+2-s)/t", ok=sp.simplify(al1 - al2 - s*(t - 1)*(t + 2 - s)/t) == 0)
    lam = sp.Symbol("lam", real=True); qb = {q[k, a]: (lam*[u, 1, 1][k]/g if k == a else 0) for k in range(3) for a in range(3)}
    rec.check("A5 exact: V_0(lam q_MC) = (1 + 2/t)(lam - lam^2)^2 / (2 g^2) and W(lam q_MC) = (3 lam^2 - 2 lam^3)/(2 sqrt t g^2) (Prop. 2.11, Cor. 3.5)",
              ok=sp.simplify(V0.subs(qb) - (1 + 2/t)*(lam - lam**2)**2/(2*g**2)) == 0 and sp.simplify(W.subs(qb) - (3*lam**2 - 2*lam**3)/(2*r*g**2)) == 0)
    gV0 = [sp.diff(V0, x).subs(qb) for x in xs]
    okg = sp.simplify(gV0[0] - lam*(1 - lam)*(t - 2*lam)/(g*r)) == 0 and sp.simplify(gV0[4] + lam*(1 - lam)*((t + 1)*lam - 1)/(g*t)) == 0 and all(sp.simplify(gV0[i]) == 0 for i in (1, 2, 3, 5, 6, 7))
    rec.check("A6 exact: the diagonal gradient of V_0 on the line (Prop. 2.11(iii)); off-diagonal components vanish", ok=okg)
    mid = [sp.nsimplify(sp.simplify(gV0[i].subs({lam: sp.Rational(1, 2), r: sp.sqrt(3), g: 1}))) for i in (0, 4, 8)]
    rec.check("A7 at t = 3, g = 1 the gradient at the midpoint is (sqrt 3/6, -1/12, -1/12)", ok=mid == [sp.sqrt(3)/6, -sp.Rational(1, 12), -sp.Rational(1, 12)])
    qs = {q[k, a]: (s*[u, 1, 1][k]/g if k == a else 0) for k in range(3) for a in range(3)}
    rec.check("A8 exact: q_bg = s q_MC is a critical point of the sourced V for every s, with V(q_bg) = -(t+2) s^3 (s-1)/(2 g^2 t) (Prop. 2.11(iv))",
              ok=all(sp.simplify(sp.diff(V, x).subs(qs)) == 0 for x in xs) and sp.simplify(V.subs(qs) + (t + 2)*s**3*(s - 1)/(2*g**2*t)) == 0)
    z = sp.Symbol("z")
    rec.check("A9 exact: z^4/2 - z^3 + 27/32 = (2z-3)^2 (4z^2+4z+3)/32 (proof of Theorem A)", ok=sp.expand(z**4/2 - z**3 + sp.Rational(27, 32) - (2*z - 3)**2*(4*z**2 + 4*z + 3)/32) == 0)
    # the conjugation identity behind the factorization, on a generic cubic polynomial phi
    rng = np.random.default_rng(1); mons = [x for x in xs] + [xs[i]*xs[j] for i in range(9) for j in range(i, 9)] + [xs[0]*xs[4]*xs[8], xs[1]*xs[5]*xs[6], xs[3]**2*xs[7]]
    phi = sum(sp.Integer(int(c))*m for c, m in zip(rng.integers(-3, 4, len(mons)), mons)) + 1
    lhs = -sp.Rational(1, 2)*sum(sp.diff(sp.exp(-W)*phi, x, 2) for x in xs) + (V0 - sp.Rational(3, 2)*S)*sp.exp(-W)*phi
    rhs = sp.exp(-W)*(-sp.Rational(1, 2)*sum(sp.diff(phi, x, 2) for x in xs) + sum(gW[i]*sp.diff(phi, xs[i]) for i in range(9)))
    rec.check("A10 exact: (H - 3S/2)(e^{-W} phi) = e^{-W}(-(1/2) Laplacian phi + grad W . grad phi) for a random cubic phi (the conjugation identity of Section 7; the factorization of Theorem 3.7)",
              ok=sp.simplify(sp.expand((lhs - rhs)*sp.exp(W))) == 0)
    # numerics, three algebras
    rng = np.random.default_rng(2); worst = dict(grad=0.0, lap=0.0, hv=0.0, cyc=0.0)
    for name, f in (("su(2)", lie_su2()), ("su(3)", lie_su3()), ("so(5)", lie_so5()[0])):
        n = f.shape[0]
        for _ in range(4):
            t_, g_, s_ = rng.uniform(0.3, 6), rng.uniform(0.2, 2), rng.uniform(0.7, 1.3); M = Model(f, t_, g_, s_); x = rng.normal(size=(3, n)); h = 1e-5
            gn = np.array([(M.W(x + h*e.reshape(3, n)) - M.W(x - h*e.reshape(3, n)))/(2*h) for e in np.eye(3*n)])
            worst["grad"] = max(worst["grad"], np.abs(gn - M.gradW(x).ravel()).max()/max(1.0, np.abs(gn).max()))
            worst["lap"] = max(worst["lap"], abs(np.trace(M.hessW(x)) - n*M.S))
            hn = np.array([(M.gradV(x + h*e.reshape(3, n)) - M.gradV(x - h*e.reshape(3, n))).ravel()/(2*h) for e in np.eye(3*n)])
            worst["hv"] = max(worst["hv"], np.abs(hn - M.hessV(x)).max()/max(1.0, np.abs(hn).max()))
            Yq = M.Y(x); worst["cyc"] = max(worst["cyc"], max(abs(float(x[k] @ Yq[k]) - M.cubic(x)) for k in range(3))/max(1.0, abs(M.cubic(x))))
    rec.check("A11 su(2), su(3), so(5): grad W = omega_k X_k - g Y_k against finite differences", worst["grad"], tol=1e-8)
    rec.check("A12 trace of Hess W = n S at random points (Lemma 3.2)", worst["lap"], tol=1e-10)
    rec.check("A13 <X_k, Y_k> = C(q) for each k", worst["cyc"], tol=1e-12)
    rec.check("A14 the Hessian of the sourced V used below against finite differences", worst["hv"], tol=1e-6)
    x = rng.normal(size=(200000, 3, 3))*rng.uniform(0.2, 3, size=(200000, 1, 1)); det = np.linalg.det(x)
    cof = np.stack([np.cross(x[:, 1], x[:, 2]), np.cross(x[:, 2], x[:, 0]), np.cross(x[:, 0], x[:, 1])], 1); Q = (cof**2).sum((1, 2))
    rec.check("A15 su(2): |det q| <= 3^{-3/4} Q^{3/4} on 200,000 random q (Lemma 2.8), with equality at q = 1", float((np.abs(det)/Q**0.75).max()), 3**-0.75, tol=0.0, ok=bool((np.abs(det)/Q**0.75).max() <= 3**-0.75*(1 + 1e-12) and abs(1/3**0.75 - 3**-0.75) < 1e-15))
    worst = np.inf
    for t_, g_, s_ in ((3.0, 0.3, 1.0), (3.0, 0.3, 1.15), (1.0, 1.0, 1.0), (0.4, 0.8, 1.0), (5.0, 0.5, 1.1), (2.0, 2.0, 1.2)):
        M = Model(lie_su2(), t_, g_, s_); al = M.om**2 - M.src; kap = al.min()
        fun = lambda v: M.V(v.reshape(3, 3)) - kap/2*float(v @ v) + M.S**4/(32*g_**2)
        for _ in range(6 if args.quick else 25):
            res = minimize(fun, rng.normal(size=9)*rng.uniform(0.3, 6)/g_, method="BFGS"); worst = min(worst, res.fun)
    rec.check("A16 Theorem A for su(2): V >= (kappa/2)|q|^2 - S^4/(32 g^2); smallest value of the difference found by minimization", ok=worst > -1e-7, got=worst)


def part_B(rec, args):
    rec.head("Part B. The vacua, for su(2), su(3) and so(5) (Section 4)")
    emb = embeddings(); ts = (0.5, 3.0) if args.quick else (0.2, 0.5, 1.0, 3.0, 7.0)
    w_grad = w_ker = w_off = w_half = w_gram = 0.0; ok_in = True; ok_dim = True; rows = {}
    for name, f, Z, ml in emb:
        G = Z @ Z.T; w_gram = max(w_gram, np.abs(G - G[0, 0]*np.eye(3)).max())
        for t in ts:
            g = 0.7; M = Model(f, t, g); a = np.array([1/(g*np.sqrt(t)), 1/g, 1/g]); q = a[:, None]*Z
            (pos, zero, neg), w = inertia(M.hessW(q))
            want = (int(sum(m*{0: 3, 0.5: 4}.get(l, 2*l + 3) for l, m in ml.items())), int(sum(m*{0: 0, 0.5: 2}.get(l, 2*l + 1) for l, m in ml.items())),
                    int(sum(m*(2*l - 1) for l, m in ml.items() if l >= 1)))
            ok_in &= (pos, zero, neg) == want
            T = M.colour_tangent(q); ok_dim &= np.linalg.matrix_rank(T, tol=1e-9) == zero
            w_grad = max(w_grad, np.abs(M.gradW(q)).max()); w_ker = max(w_ker, np.abs(M.hessW(q) @ T).max())
            off = -w[w < -1e-9].sum(); eps = 0.0
            for l, m in ml.items():
                wm = np.linalg.eigvalsh(model_block(l, t)); eps += m*(-wm[wm < -1e-9].sum())
            w_off = max(w_off, abs(off - eps)/max(1.0, eps)); w_half = max(w_half, abs(0.5*np.abs(w).sum() - M.n*M.S/2 - off))
            if t == 3.0: rows[name] = {"inertia": [pos, zero, neg], "Morse index": neg, "offset / omega_C": off/wC_of(t), "metric factor I": G[0, 0]}
    rec.check("B1 X_k = a_k phi(e_k) is a zero of grad W for six homomorphisms su(2) -> g (Thm 4.1 (A1))", w_grad, tol=1e-12)
    rec.check("B2 inertia of Hess W on each vacuum = sum over spins of (3,0,0), (4,2,0), (2l+3, 2l+1, 2l-1) (A4), t in %s" % (ts,), ok=ok_in)
    rec.check("B3 the kernel is the tangent space of the colour orbit: dimensions agree and Hess W annihilates it (A3)", ok=bool(ok_dim and w_ker < 1e-12), got=w_ker)
    rec.check("B4 offset = sum of |negative eigenvalues| = sum m_l eps_l(t), eps_l from the spin-l model block D(1 + S.J)D (A4)", w_off, tol=1e-11)
    rec.check("B5 offset = (1/2) sum |mu| - n S/2", w_half, tol=1e-11)
    rec.check("B6 <Z_a, Z_b> = I delta_ab (Lemma 6.7)", w_gram, tol=1e-12)
    rec.note("vacua at t = 3", rows)
    rec.check("B7 long-root wells (su(2), su(3) block, so(5) factor of so(4)): Morse index 1 and offset omega_C (A5)",
              ok=all(rows[k]["Morse index"] == 1 and abs(rows[k]["offset / omega_C"] - 1) < 1e-11 for k in rows if "long" in k or "identity" in k))
    rec.check("B8 the so(5) short-root well has Morse index 3 and offset 3 omega_C", [rows["so(5), so(3) on three axes (short root)"]["Morse index"], round(rows["so(5), so(3) on three axes (short root)"]["offset / omega_C"], 9)], [3, 3.0])
    w1 = w2 = 0.0
    for t in (0.3, 1.0, 3.0, 8.0):
        r = np.sqrt(t); M = Model(lie_su2(), t, 1.0); ev = np.sort(np.linalg.eigvalsh(M.hessW(np.diag([1/r, 1, 1]))))
        want = np.sort([0, 0, 0, 2/r, 2/r, r + 1/r, r + 1/r, (r + np.sqrt(t + 8))/2, (r - np.sqrt(t + 8))/2]); w1 = max(w1, np.abs(ev - want).max())
        f3 = lie_su3(); Z = embeddings()[1][2]; M3 = Model(f3, t, 1.0); ev = np.sort(np.linalg.eigvalsh(M3.hessW(np.array([1/r, 1, 1])[:, None]*Z)))
        half = [0, 0, 3/(2*r), 3/(2*r), (2*t + 1)/(2*r), (2*t + 1)/(2*r)]; want3 = np.sort(list(want) + half + half + [r, 1/r, 1/r]); w2 = max(w2, np.abs(ev - want3).max())
    rec.check("B9 spin-1 block: roots of lam^3 (r lam - 2)^2 (r lam - r^2 - 1)^2 (lam^2 - r lam - 2) (Step 6)", w1, tol=1e-12)
    rec.check("B10 su(3) block vacuum: spin-1 roots, two copies of the spin-1/2 roots 0, 3/(2r), (2r^2+1)/(2r) (each twice), and omega on the singlet", w2, tol=1e-12)
    wl = 0.0
    for l in (1, 1.5, 2, 3):
        ev = np.sort(np.linalg.eigvalsh(model_block(l, 1.0))); want = np.sort([l + 1]*int(2*l + 3) + [0]*int(2*l + 1) + [-l]*int(2*l - 1)); wl = max(wl, np.abs(ev - want).max())
    rec.check("B11 at t = 1 the model block has eigenvalues l+1, 0, -l with multiplicities 2l+3, 2l+1, 2l-1 (Step 4)", wl, tol=1e-12)
    # su(2): every zero of grad W found by Newton's method lies on the two orbits
    rng = np.random.default_rng(4); found = {"origin": 0, "orbit": 0, "other": 0}
    for t, g in ((3.0, 0.7), (0.5, 1.3)):
        M = Model(lie_su2(), t, g)
        for _ in range(40 if args.quick else 200):
            x = rng.normal(size=9)*rng.uniform(0.2, 3)/g
            for _it in range(80):
                G_ = M.gradW(x.reshape(3, 3)).ravel(); J = M.hessW(x.reshape(3, 3)); x = x - np.linalg.lstsq(J, G_, rcond=1e-10)[0]
                if not np.isfinite(x).all() or np.abs(x).max() > 1e6: break
            if not np.isfinite(x).all() or np.abs(M.gradW(x.reshape(3, 3))).max() > 1e-9: continue
            Q = x.reshape(3, 3)
            if np.abs(Q).max() < 1e-7: found["origin"] += 1
            elif np.abs(Q @ Q.T - np.diag([1/t, 1, 1])/g**2).max() < 1e-6 and np.linalg.det(Q) > 0: found["orbit"] += 1
            else: found["other"] += 1
    rec.check("B12 su(2): Newton searches for zeros of grad W from random starts end only at 0 or on the orbit q_MC SO(3)", ok=found["other"] == 0 and found["origin"] > 0 and found["orbit"] > 0, got=[found["origin"], found["orbit"], found["other"]])
    ok = True
    for t in np.concatenate([np.linspace(0.02, 1, 50), np.linspace(1, 60, 60)]):
        wc = wC_of(t); ok &= wc < 2/np.sqrt(t) and wc < np.sqrt(2) and ((wc <= 2*np.sqrt(t) + 1e-15) == (t >= 1/3 - 1e-12))
    rec.check("B13 omega_C < 2/sqrt t, omega_C < sqrt 2, and omega_C <= 2 sqrt t exactly when t >= 1/3 (Cor. 4.4), on a grid of t; equality at t = 1/3",
              ok=bool(ok and abs(wC_of(1/3) - 2*np.sqrt(1/3)) < 1e-14))
    rec.check("B14 at t = 3: omega_C = 0.79229, 2/sqrt 3 = 1.15470; at t = 0.1: omega_C = 1.2649, 2 sqrt t = 0.6325",
              [round(wC_of(3), 5), round(2/np.sqrt(3), 5), round(wC_of(0.1), 4), round(2*np.sqrt(0.1), 4)], [0.79229, 1.15470, 1.2649, 0.6325])


def part_C(rec, args):
    rec.head("Part C. The six shapes at the winding-one vacuum (Section 5)")
    r = sp.Symbol("r", positive=True); t = r**2; u = 1/r; mp_, mm_ = (r + sp.sqrt(t + 8))/2, (r - sp.sqrt(t + 8))/2
    E = lambda k, c: sp.Matrix(3, 3, lambda i, j: 1 if (i, j) == (k - 1, c - 1) else 0)
    mh = [u, 1, 1]; om = [r, u, u]

    def J(d):                                   # Hess W at q_MC acting on a 3 x 3 matrix, from the cofactor linearization at diag(u, 1, 1)
        q = sp.Matrix(3, 3, lambda i, j: sp.Symbol("x%d%d" % (i, j))); W1 = sp.Rational(1, 2)*sum(om[k]*q[k, a]**2 for k in range(3) for a in range(3)) - q.det()
        at = {q[i, j]: (mh[i] if i == j else 0) for i in range(3) for j in range(3)}
        H = sp.Matrix(9, 9, lambda a, b: sp.diff(W1, list(q)[a], list(q)[b]).subs(at))
        return (H*sp.Matrix(9, 1, list(d))).reshape(3, 3)

    table = [("competitor", 2*E(1, 1) + mp_*(E(2, 2) + E(3, 3)), mm_), ("partner", 2*E(1, 1) + mm_*(E(2, 2) + E(3, 3)), mp_),
             ("Helike a", E(2, 2) - E(3, 3), 2*u), ("Helike b", E(2, 3) + E(3, 2), 2*u), ("pair a", E(1, 2) + u*E(2, 1), r + u), ("pair b", E(1, 3) + u*E(3, 1), r + u),
             ("gauge 0", E(2, 3) - E(3, 2), 0), ("gauge a", u*E(1, 2) - E(2, 1), 0), ("gauge b", u*E(1, 3) - E(3, 1), 0)]
    rec.check("C1 exact in t: the nine eigenpairs of Hess W(q_MC) of Table 1", ok=all(sp.simplify(J(v) - lam*v) == sp.zeros(3, 3) for _, v, lam in table))
    rec.check("C2 exact: mu_+ mu_- = -2 and the trace is 3S", ok=sp.simplify(mp_*mm_ + 2) == 0 and sp.simplify(sum(lam for _, _, lam in table) - 3*(r + 2*u)) == 0)
    w = 0.0; okc = True
    for t_ in (0.4, 1.0, 3.0, 9.0):
        for g_ in (0.3, 1.7):
            M = Model(lie_su2(), t_, g_); q0 = np.diag([1/np.sqrt(t_), 1, 1])/g_; Jn = M.hessW(q0)
            w = max(w, np.abs(Jn - Model(lie_su2(), t_, 1.0).hessW(np.diag([1/np.sqrt(t_), 1, 1]))).max())
            for phi in (0.37, 1.9):
                R = np.array([[1, 0, 0], [0, np.cos(phi), -np.sin(phi)], [0, np.sin(phi), np.cos(phi)]]); L = np.kron(R, R)          # delta -> R delta R^T
                okc &= np.abs(L @ Jn - Jn @ L).max() < 1e-12
    rec.check("C3 Hess W(q_MC) does not depend on g", w, tol=1e-12)
    rec.check("C4 it commutes with the circle delta -> R delta R^T, which fixes q_MC", ok=bool(okc))
    phi = 0.61; R = np.array([[1, 0, 0], [0, np.cos(phi), -np.sin(phi)], [0, np.sin(phi), np.cos(phi)]]); e = lambda k, c: np.outer(np.eye(3)[k - 1], np.eye(3)[c - 1])
    rot = lambda d: R @ d @ R.T; c2, s2 = np.cos(2*phi), np.sin(2*phi); c1, s1 = np.cos(phi), np.sin(phi)
    ch = max(np.abs(rot(e(1, 1)) - e(1, 1)).max(), np.abs(rot(e(2, 2) + e(3, 3)) - e(2, 2) - e(3, 3)).max(), np.abs(rot(e(2, 3) - e(3, 2)) - e(2, 3) + e(3, 2)).max(),
             np.abs(rot(e(2, 2) - e(3, 3)) - (c2*(e(2, 2) - e(3, 3)) + s2*(e(2, 3) + e(3, 2)))).max(), np.abs(rot(e(1, 2)) - (c1*e(1, 2) + s1*e(1, 3))).max(),
             np.abs(rot(e(2, 1)) - (c1*e(2, 1) + s1*e(3, 1))).max())
    rec.check("C5 charges of the matrix units: 0 on E11, E22+E33, E23-E32; +-2 on (E22-E33, E23+E32); +-1 on (E12, E13) and (E21, E31) (Lemma 5.1)", ch, tol=1e-14)
    vals3 = [float(x.subs(r, sp.sqrt(3))) for x in (mm_, mp_, 2*u, r + u)]; vals1 = [float(x.subs(r, 1)) for x in (mm_, mp_, 2*u, r + u)]
    rec.check("C6 Table 1 at t = 3: -0.79229, 2.52434, 1.15470, 2.30940", [round(v, 5) for v in vals3], [-0.79229, 2.52434, 1.15470, 2.30940])
    rec.check("C7 Table 1 at t = 1: -1, 2, 2, 2", [round(v, 12) for v in vals1], [-1.0, 2.0, 2.0, 2.0])
    ok = True
    for t_ in np.concatenate([np.geomspace(1e-3, 1, 60), np.geomspace(1, 1e4, 80)]):
        wc = wC_of(t_); mu = 2/wc; ok &= wc < 2/np.sqrt(t_) and wc < np.sqrt(2) < mu and np.sqrt(t_) + 1/np.sqrt(t_) >= 2
    rec.check("C8 omega_C is the lowest of the six frequencies for every t on a grid from 1e-3 to 1e4 (Cor. 5.4)", ok=bool(ok))
    w = 0.0
    for t_ in (0.3, 1.0, 3.0, 12.0):
        M = Model(lie_su2(), t_, 0.9); ev = np.linalg.eigvalsh(M.hessW(np.diag([1/np.sqrt(t_), 1, 1])/0.9)); e0 = 0.5*np.abs(ev).sum()
        w = max(w, abs(e0 - 1.5*M.S - wC_of(t_)))
    rec.check("C9 the harmonic ground energy at q_MC exceeds 3S/2 by exactly omega_C (Prop. 5.7)", w, tol=1e-12)
    S3 = np.sqrt(3) + 2/np.sqrt(3)
    rec.check("C10 at t = 3: (1/2) sum of the six frequencies = 5.12241, 3S/2 = 4.33013", [round(0.5*(wC_of(3) + 2/wC_of(3) + 2*2/np.sqrt(3) + 2*(np.sqrt(3) + 1/np.sqrt(3))), 5), round(1.5*S3, 5)], [5.12241, 4.33013])
    rec.check("C11 the competitor is parallel to the Maurer-Cartan tangent diag(u, 1, 1) only at t = 1: mu_+ = 2 sqrt t iff t = 1",
              ok=bool(abs(float(mp_.subs(r, 1)) - 2) < 1e-15 and all(abs((np.sqrt(t_) + np.sqrt(t_ + 8))/2 - 2*np.sqrt(t_)) > 1e-3 for t_ in (0.5, 0.9, 1.1, 3.0))))


def gradient_line(t, eps=1e-6, T=None, rtol=1e-12, atol=1e-15):
    """The negative-gradient line of W_1 in the plane diag(x, y, y), started at distance eps from the saddle along its
    unstable direction. Returns the solution with the running action as a third component."""
    u = 1/np.sqrt(t); lam = 0.5*(np.sqrt(1/u**2 + 8) - 1/u); d = np.array([lam, 1.0]); d = d/np.sqrt(d[0]**2 + 2*d[1]**2)

    def rhs(tau, z):
        x, y = z[0], z[1]; f = y*y - x/u; h = (x - u)*y
        return [f, h, f*f + 2*h*h]

    T = T if T is not None else (np.log(1/eps)/lam + 60*max(1.0, 1/min(u, 1/u)))
    return solve_ivp(rhs, [0, T], [u - eps*d[0], 1 - eps*d[1], 0.0], method="DOP853", rtol=rtol, atol=atol, dense_output=True), u, lam


def w_plane(x, y, t):
    u = 1/np.sqrt(t); return x*x/(2*u) + u*y*y - x*y*y


def part_D(rec, args):
    rec.head("Part D. The path between the vacua (Section 6)")
    w_act = w_box = w_end = w_tot = 0.0; ts = (0.5, 1.0, 2.0, 3.0, 5.0)
    for t in ts:
        sol, u, lam = gradient_line(t); x, y, A = sol.y
        w_box = max(w_box, float(max(x.max() - u, y.max() - 1, -x.min(), -y.min())))
        w_end = max(w_end, float(max(abs(x[-1]), abs(y[-1]))))
        w_act = max(w_act, abs(A[-1] - (w_plane(x[0], y[0], t) - w_plane(x[-1], y[-1], t))))
        w_tot = max(w_tot, abs(A[-1] - u/2))
        rec.cache[("lam", t)] = lam
    rec.check("D1 the line from the saddle stays in (0, u) x (0, 1), t = 0.5..5 (Prop. 6.3): largest excursion outside the closed box", ok=w_box < 1e-12, got=w_box)
    rec.check("D2 it ends at the origin", w_end, tol=1e-9)
    rec.check("D3 its action equals the drop of W_1 along it", w_act, tol=1e-11)
    rec.check("D4 its total action is u/2 = 1/(2 sqrt t) (Thm 6.4), up to the 1e-6 offset of the starting point", w_tot, tol=1e-10)
    rec.check("D5 the unstable eigenvalue at the saddle is omega_C(t)", max(abs(rec.cache[("lam", t)] - wC_of(t)) for t in ts), tol=1e-14)
    rng = np.random.default_rng(6); w_inv = 0.0
    for t in ts:
        M = Model(lie_su2(), t, 1.0)
        for _ in range(5):
            x, y = rng.uniform(-1, 2, 2); G = M.gradW(np.diag([x, y, y])); u = 1/np.sqrt(t)
            w_inv = max(w_inv, np.abs(G - np.diag([x/u - y*y, (u - x)*y, (u - x)*y])).max())
    rec.check("D6 grad W_1 on the plane is diag(x/u - y^2, (u-x) y, (u-x) y), so the plane is invariant", w_inv, tol=1e-13)
    # the same line in all nine coordinates, in a rotated colour frame
    t = 3.0; M = Model(lie_su2(), t, 1.0); u = 1/np.sqrt(t); Q, _ = np.linalg.qr(rng.normal(size=(3, 3))); Q = Q*np.sign(np.linalg.det(Q))
    lam = wC_of(t); d = np.diag([lam, 1.0, 1.0])/np.sqrt(lam**2 + 2); p0 = (np.diag([u, 1, 1]) - 1e-6*d) @ Q
    sol9 = solve_ivp(lambda tau, z: np.append(-M.gradW(z[:9].reshape(3, 3)).ravel(), (M.gradW(z[:9].reshape(3, 3))**2).sum()), [0, 120], np.append(p0.ravel(), 0.0), method="DOP853", rtol=1e-12, atol=1e-15)
    rec.check("D7 integrated in all nine coordinates from a rotated starting point at t = 3: action 1/(2 sqrt 3) = 0.288675 and end at 0", [round(float(sol9.y[9, -1]), 6), bool(np.abs(sol9.y[:9, -1]).max() < 1e-9)], [0.288675, True])
    w = 0.0
    for t in (0.5, 1.0, 3.0, 7.0):
        u = 1/np.sqrt(t); M = Model(lie_su2(), t, 1.0); ls, wts = np.polynomial.legendre.leggauss(40); ls = 0.5*(ls + 1); wts = 0.5*wts; pm = np.diag([u, 1, 1])
        A = sum(wi*np.sqrt((M.gradW(l*pm)**2).sum())*np.sqrt((pm**2).sum()) for l, wi in zip(ls, wts))
        w = max(w, abs(A - np.sqrt((u*u + 2)*(1 + 2*u*u))/6), abs(A*A - u*u/4 - (1 - 1/t)**2/18))
    rec.check("D8 straight segment: action sqrt((u^2+2)(1+2u^2))/6 and A^2 - d^2 = (1 - 1/t)^2/18 (Prop. 6.5)", w, tol=1e-13)
    rec.check("D9 at t = 3: d = 0.288675, A_straight = sqrt 35/18 = 0.328671", [round(1/(2*np.sqrt(3)), 6), round(np.sqrt(35)/18, 6)], [0.288675, 0.328671])
    sol, u, lam = gradient_line(1.0); tau = np.linspace(5, 30, 40); x, y, _ = sol.sol(tau); ell = 1/(1 + np.exp(tau - (tau[0] - np.log(1/x[0] - 1))))
    rec.check("D10 at t = 1 the line is the segment x = y = 1/(1 + e^(tau - tau_0)), which is r^2/(r^2+1) with r = e^(-(tau - tau_0)/2) (Prop. 6.10(iii))",
              float(max(np.abs(x - y).max(), np.abs(x - ell).max())), tol=1e-9)
    worst = np.inf; M = Model(lie_su2(), 3.0, 1.0); u = 1/np.sqrt(3.0)
    for _ in range(40 if args.quick else 300):
        Q, _ = np.linalg.qr(rng.normal(size=(3, 3))); Q = Q*np.sign(np.linalg.det(Q)); end = np.diag([u, 1, 1]) @ Q
        pts = [np.zeros((3, 3))] + [end*(k/4) + rng.normal(size=(3, 3))*rng.uniform(0, 0.4) for k in (1, 2, 3)] + [end]; A = 0.0
        ls, wts = np.polynomial.legendre.leggauss(12); ls = 0.5*(ls + 1); wts = 0.5*wts
        for a, b in zip(pts[:-1], pts[1:]):
            A += sum(wi*np.sqrt((M.gradW(a + l*(b - a))**2).sum()) for l, wi in zip(ls, wts))*np.sqrt(((b - a)**2).sum())
        worst = min(worst, A)
    rec.check("D11 Bogomolny bound (Lemma 6.2): random four-segment paths from 0 to the orbit in all nine coordinates cost at least u/2 = 0.288675; cheapest found", ok=worst >= u/2, got=worst)
    w1 = w2 = 0.0
    for name, f, Z, ml in embeddings()[1:]:
        I = float(Z[0] @ Z[0])
        for t in (0.6, 3.0):
            Mg = Model(f, t, 1.0); M2 = Model(lie_su2(), t, 1.0)
            for _ in range(5):
                p = rng.normal(size=(3, 3)); ip = p @ Z
                w1 = max(w1, abs(Mg.W(ip) - I*M2.W(p))/max(1.0, abs(M2.W(p)))); w2 = max(w2, np.abs(Mg.gradW(ip) - M2.gradW(p) @ Z).max())
    rec.check("D12 transport: W_g(iota p) = I W_1(p) for five embeddings into su(3) and so(5), I = 1, 4, 1, 1/2, 5 (Thm 6.8)", w1, tol=1e-12)
    rec.check("D13 transport: grad W_g(iota p) = iota grad W_1(p), with no factor I, so the image is invariant under the flow", w2, tol=1e-12)
    rec.check("D14 the straight-line barrier maximum is (1 + 2/t)/32 at lam = 1/2 (Remark 6.6), t = 3", 0.5*float((Model(lie_su2(), 3.0, 1.0).gradW(0.5*np.diag([u, 1, 1]))**2).sum()), (1 + 2/3)/32, tol=1e-15)
    rec.check("D15 Vol(S^3_t) d = 16 pi^2 sqrt t / (2 sqrt t) = 8 pi^2 for every t (Prop. 6.10(ii)); round radius-2 sphere has volume 2 pi^2 2^3", 2*np.pi**2*8*np.sqrt(3.0)*(1/(2*np.sqrt(3.0))), 8*np.pi**2, tol=1e-12)


def part_G(rec, args):
    rec.head("Part G. The charge barrier (Section 9)")
    Y = _sym_su2(); r, g, q, W = Y["r"], Y["g"], Y["q"], Y["W"]; t = r**2; xs = Y["vars"]
    X = [sp.Matrix(q.row(k)).T for k in range(3)]; cr = lambda a, b: a.cross(b)
    gW2 = sum(sp.diff(W, x)**2 for x in xs)
    rows = [sp.zeros(3, 1), -(X[2] - g*r*cr(X[0], X[1])), X[1] - g*r*cr(X[2], X[0])]
    rhs = sum((v.T*v)[0] for v in rows) + t**2*((X[0] - g/r*cr(X[1], X[2])).T*(X[0] - g/r*cr(X[1], X[2])))[0]
    rec.check("G1 su(2), exact: t |grad W|^2 = |X - Gamma_{Y*}|^2 + t^2 |X_1 - (g/sqrt t)[X_2, X_3]|^2 with Y* = -g sqrt t X_1 (Lemma 9.1)", ok=sp.expand(t*gW2 - rhs) == 0)
    rng = np.random.default_rng(8); w_id = 0.0; slack = np.inf; w_eq = 0.0
    for name, f in (("su(2)", lie_su2()), ("su(3)", lie_su3()), ("so(5)", lie_so5()[0])):
        n = f.shape[0]
        for _ in range(100 if args.quick else 700):
            t_, g_ = rng.uniform(0.2, 8), rng.uniform(-2, 2); M = Model(f, t_, g_); x = rng.normal(size=(3, n))*rng.uniform(0.1, 3)
            Xc = np.array([np.zeros(n), -x[2], x[1]]); Ys = -g_*np.sqrt(t_)*x[0]; Gam = np.array([bracket(f, Ys, x[k]) for k in range(3)])
            lhs = t_*(M.gradW(x)**2).sum(); rhs_ = ((Xc - Gam)**2).sum() + t_**2*((x[0] - g_/np.sqrt(t_)*bracket(f, x[1], x[2]))**2).sum()
            w_id = max(w_id, abs(lhs - rhs_)/max(1.0, lhs))
            T = M.colour_tangent(x); res = Xc.ravel() - T @ np.linalg.lstsq(T, Xc.ravel(), rcond=None)[0]
            slack = min(slack, lhs - float(res @ res))
        e = rng.normal(size=n); e /= np.linalg.norm(e); rho = 1.7; x = np.array([np.zeros(n), rho*e, np.zeros(n)]); M = Model(f, 2.3, 0.9)
        Xc = np.array([np.zeros(n), -x[2], x[1]]); T = M.colour_tangent(x); res = Xc.ravel() - T @ np.linalg.lstsq(T, Xc.ravel(), rcond=None)[0]
        w_eq = max(w_eq, abs((M.gradW(x)**2).sum() - float(res @ res)/2.3), abs(float(res @ res) - rho**2))
    rec.check("G2 the same identity for su(2), su(3), so(5) at random points and couplings of either sign", w_id, tol=1e-12)
    rec.check("G3 |grad W|^2 >= |X_hor|^2 / t (Thm 9.2), X_hor by least squares against the colour tangent space: smallest slack", ok=slack > -1e-9, got=slack)
    rec.check("G4 equality at q = (0, rho e, 0), where |X_hor|^2 = rho^2", w_eq, tol=1e-12)
    # the charge identity behind the floor, on a charge-2 singlet
    f = lie_su2(); t_, g_ = 3.0, 0.6; M = Model(f, t_, g_); w = 0.0
    psi = lambda x: ((x[1] @ x[1]) - (x[2] @ x[2]) + 2j*(x[1] @ x[2]))*np.exp(-0.5*(x*x).sum())
    for _ in range(20):
        x = rng.normal(size=(3, 3)); Xc = np.array([np.zeros(3), -x[2], x[1]]); Gam = np.array([bracket(f, -g_*np.sqrt(t_)*x[0], x[k]) for k in range(3)]); v = Xc - Gam; h = 1e-5
        dd = (psi(x + h*v) - psi(x - h*v))/(2*h); w = max(w, abs(abs(dd) - 2*abs(psi(x)))/max(1e-3, abs(psi(x))), abs((v*M.gradW(x)).sum()))
    rec.check("G5 on the charge-2 singlet P_+ e^{-|q|^2/2}: |(X - Gamma_{Y*}).grad psi| = 2|psi| and (X - Gamma_{Y*}).grad W = 0 (proof of Thm 9.4)", w, tol=1e-7)
    sig = 5*np.sqrt(3)/2; Fm = lambda m: (sig + m*m/(4*3*sig)) if abs(m) <= 15 else abs(m)/np.sqrt(3)
    rec.check("G6 t = 3, su(2): sigma = 5 sqrt 3/2, 2 sqrt t sigma = 15, F_m = (225 + m^2)/(30 sqrt 3) for |m| <= 15; the branches agree at |m| = 15",
              ok=bool(abs(1.5*(np.sqrt(3) + 2/np.sqrt(3)) - sig) < 1e-14 and abs(2*np.sqrt(3)*sig - 15) < 1e-13 and all(abs(Fm(m) - (225 + m*m)/(30*np.sqrt(3))) < 1e-13 for m in range(16)) and abs(Fm(15) - 15/np.sqrt(3)) < 1e-13))
    rec.check("G7 Table 10: the barrier for |m| = 0..9", [round(Fm(m), 4) for m in range(10)], [4.3301, 4.3494, 4.4071, 4.5033, 4.6380, 4.8113, 5.0229, 5.2731, 5.5618, 5.8890])
    rec.check("G8 512221/10^5 < 274/(30 sqrt 3) in integers: (274 10^5)^2 > 3 (30 512221)^2, and F_6 < 5.12221 < F_7", ok=bool((274*10**5)**2 > 3*(30*512221)**2 and Fm(6) < 5.12221 < Fm(7)))
    rec.check("G9 at g = 0 the lowest charge-m singlet is at sigma + |m| u for even m, and F_m <= sigma + |m| u for |m| <= 15", ok=all(Fm(m) <= sig + m/np.sqrt(3) + 1e-12 for m in range(0, 16)))
    worst = np.inf
    for m in (1, 2, 5):
        for _ in range(300):
            x = rng.normal(size=(3, 3))*rng.uniform(0.2, 3); Xc = np.array([np.zeros(3), -x[2], x[1]]); T = M.colour_tangent(x); res = Xc.ravel() - T @ np.linalg.lstsq(T, Xc.ravel(), rcond=None)[0]
            worst = min(worst, 0.5*(M.gradW(x)**2).sum() + m*m/(2*float(res @ res)) - m/np.sqrt(t_))
    rec.check("G10 the pointwise ruler V + m^2/(2|X_hor|^2) >= |m|/sqrt t (Cor. 9.3) at random points: smallest slack", ok=worst > -1e-9, got=worst)


class Fock:
    """Occupation-number basis of d oscillators with at most N quanta, with sparse lowering operators."""

    def __init__(self, d, N):
        states = []

        def gen(prefix, left, k):
            if k == d - 1:
                for m in range(left + 1): states.append(prefix + (m,))
                return
            for m in range(left + 1): gen(prefix + (m,), left - m, k + 1)

        gen((), N, 0)
        self.states = np.array(states, dtype=np.int16); self.M = len(states); self.d = d; self.N = N
        index = {s: i for i, s in enumerate(states)}; self.total = self.states.sum(1); self.vac = index[(0,)*d]
        self.a = []
        for i in range(d):
            rows = np.nonzero(self.states[:, i] > 0)[0]; tgt = self.states[rows].copy(); tgt[:, i] -= 1
            cols = rows; rws = np.fromiter((index[tuple(s)] for s in tgt), dtype=np.int64, count=len(rows))
            self.a.append(sps.csr_matrix((np.sqrt(self.states[rows, i].astype(float)), (rws, cols)), shape=(self.M, self.M)))

    def x(self, freqs):
        return [(self.a[i] + self.a[i].T)/np.sqrt(2*freqs[i]) for i in range(self.d)]


def _su2_poly_ops(F, t):
    """Position operators of the 3 x 3 model on the Fock space, rows with frequencies omega_k."""
    om = omega_of(t); X = F.x(np.repeat(om, 3)); return [[X[3*k + a] for a in range(3)] for k in range(3)], om


def _apply_det(X, v):
    out = 0
    for (a, b, c), sgn in (((0, 1, 2), 1), ((1, 2, 0), 1), ((2, 0, 1), 1), ((0, 2, 1), -1), ((2, 1, 0), -1), ((1, 0, 2), -1)):
        out = out + sgn*(X[0][a] @ (X[1][b] @ (X[2][c] @ v)))
    return out


def _apply_cof(X, v, k, a):
    k1, k2, a1, a2 = (k + 1) % 3, (k + 2) % 3, (a + 1) % 3, (a + 2) % 3
    return X[k1][a1] @ (X[k2][a2] @ v) - X[k1][a2] @ (X[k2][a1] @ v)


def _apply_parts(F, X, om, v):
    """(H_0 v, H_1 v, H_2 v) with H = H_0 + g H_1 + g^2 H_2 on the truncated Fock space; exact when v has at most N - 4 quanta."""
    S = om.sum(); h0 = (F.states*np.repeat(om, 3)).sum(1) + 1.5*S; h2 = 0
    for k in range(3):
        for a in range(3):
            c = _apply_cof(X, v, k, a); h2 = h2 + 0.5*_apply_cof(X, c, k, a)
    return h0*v, -S*_apply_det(X, v), h2


def _gram(X, k, l, v):
    return sum(X[k][a] @ (X[l][a] @ v) for a in range(3))


def origin_ritz(dmax, charge, F, X, om):
    """Rayleigh-Ritz in the colour singlets of the given charge spanned by polynomials of degree <= dmax times the Gaussian.
    Generators: A = |X_1|^2, rho = |X_2|^2 + |X_3|^2, P+- = |X_2|^2 - |X_3|^2 +- 2i X_2.X_3, Z+- = X_1.(X_2 +- i X_3), D = det q."""
    vac = np.zeros(F.M, complex); vac[F.vac] = 1.0
    gens = {"A": (2, 0, lambda v: _gram(X, 0, 0, v)), "rho": (2, 0, lambda v: _gram(X, 1, 1, v) + _gram(X, 2, 2, v)),
            "P+": (2, 2, lambda v: _gram(X, 1, 1, v) - _gram(X, 2, 2, v) + 2j*_gram(X, 1, 2, v)), "P-": (2, -2, lambda v: _gram(X, 1, 1, v) - _gram(X, 2, 2, v) - 2j*_gram(X, 1, 2, v)),
            "Z+": (2, 1, lambda v: _gram(X, 0, 1, v) + 1j*_gram(X, 0, 2, v)), "Z-": (2, -1, lambda v: _gram(X, 0, 1, v) - 1j*_gram(X, 0, 2, v))}
    names = list(gens); cols = []; labels = []

    def rec_(i, v, deg, ch, lab):
        if i == len(names):
            if ch == charge: cols.append(v); labels.append(lab)
            if ch == charge and deg + 3 <= dmax: cols.append(_apply_det(X, v)); labels.append(lab + ("D",))
            return
        dg, c, op = gens[names[i]]; w = v; k = 0
        while deg + k*dg <= dmax:
            rec_(i + 1, w, deg + k*dg, ch + k*c, lab + (names[i],)*k)
            k += 1
            if deg + k*dg <= dmax: w = op(w)

    rec_(0, vac, 0, 0, ())
    B = np.empty((F.M, len(cols)), complex)
    while cols: B[:, len(cols) - 1] = cols.pop()
    B /= np.linalg.norm(B, axis=0); kappa = float(np.linalg.cond(B.conj().T @ B))**0.5; Q, _ = np.linalg.qr(B); del B
    m = Q.shape[1]; Hm = [np.empty((m, m), complex) for _ in range(3)]
    for j in range(m):
        for i, hv in enumerate(_apply_parts(F, X, om, Q[:, j])): Hm[i][:, j] = Q.conj().T @ hv
    Hm = [0.5*(M + M.conj().T) for M in Hm]
    return (lambda g: np.linalg.eigvalsh(Hm[0] + g*Hm[1] + g*g*Hm[2])), m, kappa


def part_E(rec, args):
    rec.head("Part E. The origin splitting (Section 7)")
    Y = _sym_su2(); r, q, xs, om = Y["r"], Y["q"], Y["vars"], Y["om"]; u = 1/r; det = Y["det"]
    X = [sum(q[k, a]**2 for a in range(3)) for k in range(3)]; X23 = sum(q[1, a]*q[2, a] for a in range(3))
    L0 = lambda ph: -sp.Rational(1, 2)*sum(sp.diff(ph, x, 2) for x in xs) + sum(om[k]*q[k, a]*sp.diff(ph, q[k, a]) for k in range(3) for a in range(3))
    L1 = lambda ph: -sum(sp.diff(det, x)*sp.diff(ph, x) for x in xs)
    Pp = X[1] - X[2] + 2*sp.I*X23; rr = X[1] + X[2] - 3/u
    rec.check("E1 su(2), exact: L_1 P_+ = 0 and L_0 P_+ = 2u P_+ (Lemma 7.1)", ok=sp.expand(L1(Pp)) == 0 and sp.simplify(sp.expand(L0(Pp) - 2*u*Pp)) == 0)
    rec.check("E2 exact: L_0 r = 2u r, L_1 r = -4 det q, L_0 det q = S det q, so phi_1 = 4 det q / sqrt t solves the order-g equation (Prop. 7.3)",
              ok=sp.simplify(sp.expand(L0(rr) - 2*u*rr)) == 0 and sp.expand(L1(rr) + 4*det) == 0 and sp.simplify(sp.expand(L0(det) - (r + 2*u)*det)) == 0
              and sp.simplify(sp.expand((L0(4*det/r) - 2*u*4*det/r) + L1(rr))) == 0)
    # the solvability condition by exact Gaussian moments
    var = [1/(2*om[k]) for k in range(3)]

    def gauss(expr):
        P = sp.Poly(sp.expand(expr), *xs); tot = 0
        for mon, c in P.terms():
            if any(m % 2 for m in mon): continue
            term = c
            for i, m in enumerate(mon): term *= sp.factorial2(m - 1)*var[i // 3]**(m // 2) if m else 1
            tot += term
        return sp.simplify(tot)

    nab2 = sum(c**2 for c in Y["cof"]); e2 = sp.simplify(-4/r*gauss(rr*nab2)/gauss(rr*rr))
    rec.check("E3 exact: e_2 = -(4/sqrt t) <r, |grad C|^2> / <r, r> in the Gaussian weight equals -4 (1 + 1/t) for su(2) (Prop. 7.3)", ok=sp.simplify(e2 + 4*(1 + 1/r**2)) == 0)
    rec.check("E4 e_2 = -16/3 at t = 3 and -6 at t = 2", [sp.nsimplify(e2.subs(r, sp.sqrt(3))), sp.nsimplify(e2.subs(r, sp.sqrt(2)))], [sp.Rational(-16, 3), sp.Integer(-6)])
    rng = np.random.default_rng(10); w = 0.0; cas = {}
    for name, f in (("su(2)", lie_su2()), ("su(3)", lie_su3()), ("so(5)", lie_so5()[0])):
        n = f.shape[0]; K = np.einsum("acd,bcd->ab", f, f); cas[name] = float(K[0, 0]); w = max(w, np.abs(K - K[0, 0]*np.eye(n)).max())
        M = Model(f, 2.0, 1.0)
        for _ in range(10):
            x = rng.normal(size=(3, n)); Yq = M.Y(x)
            w = max(w, abs(2*float(x[1] @ Yq[1]) - 2*float(x[2] @ Yq[2])), abs(float(Yq[1] @ x[2]) + float(x[1] @ Yq[2])))
    rec.check("E5 su(2), su(3), so(5): grad C . grad(|X_2|^2 - |X_3|^2) = 0, grad C . grad <X_2, X_3> = 0, and sum_c |[X, e_c]|^2 = kappa |X|^2", w, tol=1e-12)
    rec.check("E6 adjoint Casimir: 2 for su(2), 3 for su(3) in the normalization tr(t_a t_b) = delta/2", [cas["su(2)"], cas["su(3)"]], [2.0, 3.0])
    f = lie_su3(); n = 8; t = 3.0; om_ = omega_of(t); Nmc = 400000 if args.quick else 3000000
    x = rng.normal(size=(Nmc, 3, n))/np.sqrt(2*om_)[None, :, None]
    Yn = [np.einsum("abc,na,nb->nc", f, x[:, 1], x[:, 2]), np.einsum("abc,na,nb->nc", f, x[:, 2], x[:, 0]), np.einsum("abc,na,nb->nc", f, x[:, 0], x[:, 1])]
    nab = sum((y*y).sum(1) for y in Yn); rv = (x[:, 1]**2).sum(1) + (x[:, 2]**2).sum(1) - n*np.sqrt(t)
    e2mc = -4/np.sqrt(t)*float((rv*nab).mean()/(rv*rv).mean())
    rec.check("E7 su(3), Monte Carlo over the Gaussian weight (%d samples): e_2 = -2 kappa (1 + 1/t) = -8 at t = 3" % Nmc, e2mc, -8.0, tol=0.08)
    # second-order perturbation theory in the oscillator basis at the origin, written independently of the conjugation
    F = Fock(9, 5); got = {}; flat = 0.0
    for t in (3.0, 2.0, 1.5, 5.0):
        Xo, om_ = _su2_poly_ops(F, t); S = om_.sum(); u_ = 1/np.sqrt(t); h0 = (F.states*np.repeat(om_, 3)).sum(1)
        vac = np.zeros(F.M); vac[F.vac] = 1.0

        def shift(v):
            v = v/np.linalg.norm(v); E = float(v @ (h0*v)); d = _apply_det(Xo, v); mask = np.abs(h0 - E) > 1e-9
            quart = 0.5*sum(float(np.dot(c, c)) for c in (_apply_cof(Xo, v, k, a) for k in range(3) for a in range(3)))
            return quart - S*S*float((d[mask]**2/(h0[mask] - E)).sum()), float(np.abs(d[~mask]).max()) if (~mask).any() else 0.0

        v0, _ = shift(vac)
        r_state = _gram(Xo, 1, 1, vac) + _gram(Xo, 2, 2, vac); r_state = r_state - (vac @ r_state)*vac
        p_re = _gram(Xo, 1, 1, vac) - _gram(Xo, 2, 2, vac); p_im = _gram(Xo, 1, 2, vac)
        sr, lr = shift(r_state); s1, l1 = shift(p_re); s2, l2 = shift(p_im)
        got[t] = sr - v0; flat = max(flat, abs(s1 - v0), abs(s2 - v0), lr, l1, l2)
    rec.check("E8 su(2), second-order Rayleigh-Schroedinger shift of the charge-0 two-quantum singlet minus the vacuum's, t = 3, 2, 3/2, 5: -16/3, -6, -20/3, -24/5 (Remark 7.9)",
              max(abs(got[t] + 4*(1 + 1/t)) for t in got), tol=1e-10)
    rec.check("E9 the same shift for both real members of the charge +-2 pair is zero, and det q couples none of these states to its own level", flat, tol=1e-10)
    rec.note("second-order coefficients", {str(t): got[t] for t in got})
    # a variational spectrum at the origin well: singlet polynomials of degree <= dmax times the Gaussian
    dmax = 6 if args.quick else 8; F = Fock(9, dmax + 4); Xo, om_ = _su2_poly_ops(F, 3.0); u_ = 1/np.sqrt(3.0); sig = 1.5*om_.sum(); res = {}
    lev0, n0, k0 = origin_ritz(dmax, 0, F, Xo, om_); lev2, n2, k2 = origin_ritz(dmax, 2, F, Xo, om_)
    for g2 in (0.001, 0.002, 0.004):
        e0 = lev0(np.sqrt(g2)); e2_ = lev2(np.sqrt(g2)); res[g2] = (e0[0] - sig, e0[1] - e0[0] - 2*u_, e2_[0] - e0[0] - 2*u_)
    rec.note("variational levels at the origin well, t = 3 (degree <= %d, %d and %d trial functions, Fock dimension %d): g^2 -> (E_vac - sigma, breathing - 2u, charge-2 - 2u)" % (dmax, n0, n2, F.M), {str(k): list(v[:3]) for k, v in res.items()})
    rec.note("condition numbers of the two trial bases after column scaling", [k0, k2])
    f1, f2, f4 = (res[k][1]/k for k in (0.001, 0.002, 0.004)); ch2 = (f4 - 3*f2 + 2*f1)/6.0; bh = (f2 - f1) - 3*ch2; slope = f1 - bh - ch2
    rec.check("E10 variational, t = 3: the charge-0 level near 2u is 2u + e_2 g^2 + ..., with e_2 = -16/3 by three-point extrapolation from g^2 = 0.001, 0.002, 0.004", slope, -16/3, tol=2e-3)
    full = dmax >= 8; expo = math.log(abs(res[0.004][2])/abs(res[0.001][2]))/math.log(4.0)
    rec.check("E11 variational: the charge-2 level minus 2u is below %s at g^2 = 0.001 and vanishes like g^%d, the order this basis resolves (Thm 7.4(1): no shift at any algebraic order): exponent in g^2"
              % (("1e-6", 6) if full else ("1e-4", 4)), ok=abs(res[0.001][2]) < (1e-6 if full else 1e-4) and expo > (2.9 if full else 1.9), got=expo)
    rec.check("E12 variational: the vacuum stays at sigma = 3S/2 (Cor. 7.6(1))", max(abs(res[k][0]) for k in res), tol=5e-6 if full else 1e-3)
    c4 = bh/0.001
    if full: rec.note("fourth-order coefficient of the breathing level at t = 3 suggested by the variational values (not in the paper): about", c4)


def switch_sq(t, s):
    """Squared frequencies (omega_C^2, mu_+^2, omega_H^2, omega_1^2) at source parameter s from the closed forms of Section 8."""
    beta = (t + 2 - 2*s)/math.sqrt(t); lo, hi = np.linalg.eigvalsh(np.array([[s*(t + 2), -math.sqrt(2)*s*beta], [-math.sqrt(2)*s*beta, 2*s*s]]))
    return float(lo), float(hi), 2*s*(1 + 2/t - s), s*(t + 1)*(t + 2 - s)/t


def switch_freqs(t, s):
    return tuple(math.sqrt(v) for v in switch_sq(t, s))


def s_switch(t):
    return (t + 2)*(math.sqrt(t + 8) - math.sqrt(t))/(4*math.sqrt(t))


def switch_bounds(t, lo, hi, n=400):
    """Lower bounds over [lo, hi] of d(omega_C - omega_H)/ds, omega_C, mu_+ - omega_C and 2 omega_H - omega_C, by interval arithmetic."""
    iv = mp.iv; old = iv.dps; iv.dps = 30; T = iv.mpf(t); out = [None]*4
    try:
        for k in range(n):
            s = iv.mpf([lo + (hi - lo)*k/n, lo + (hi - lo)*(k + 1)/n])
            tr = s*(T + 2) + 2*s*s; det = -(2*s*s/T)*(4*s*s - (T + 2)*(T + 4)*s + (T + 2)**2); disc = iv.sqrt(tr*tr - 4*det)
            lam = 2*det/(tr + disc); wC = iv.sqrt(lam); mu = iv.sqrt((tr + disc)/2); wH = iv.sqrt(2*s*(1 + 2/T - s))
            dtr = (T + 2) + 4*s; ddet = -(2/T)*(16*s**3 - 3*(T + 2)*(T + 4)*s*s + 2*(T + 2)**2*s)
            dwC = (ddet - dtr*lam)/disc/(2*wC); dwH = (2*(1 + 2/T) - 4*s)/(2*wH)
            for i, v in enumerate((dwC - dwH, wC, mu - wC, 2*wH - wC)):
                low = float(mp.make_mpf(v._mpi_[0])); out[i] = low if out[i] is None else min(out[i], low)
    finally:
        iv.dps = old
    return out


def origin_singlets(emax):
    """Colour singlets of the origin oscillator at t = 3 by characters: quanta of row 1 cost 3u, circular quanta of rows 2, 3 cost u and carry charge +-1.
    Returns {(E/u, m): count} for E/u < emax."""
    out = {}
    for n1 in range(0, int(emax) + 1):
        for a in range(0, int(emax) + 1):
            for b in range(0, int(emax) + 1):
                E = 3*n1 + a + b
                if E >= emax: continue
                cnt = sum(1 for j1 in range(n1, -1, -2) for j2 in range(a, -1, -2) for j3 in range(b, -1, -2) if abs(j1 - j2) <= j3 <= j1 + j2)
                if cnt: out[(E, a - b)] = out.get((E, a - b), 0) + cnt
    return out


def well_levels(base, modes, emax):
    out = []

    def rec_(i, E, m):
        if i == len(modes): out.append((round(E, 9), m)); return
        w_, c = modes[i]; k = 0
        while E + k*w_ < emax: rec_(i + 1, E + k*w_, m + k*c); k += 1

    rec_(0, base, 0); return sorted(out)


def prefactor_integral(eps=1e-8, ytail=1e-9):
    """Integral of R = lambda_* (x^2/2 - y^2) + y (u - x)/(1 - y) along the gradient line of W in the plane diag(x, y, y)/g, t = 3, from the
    winding-one point (u, 1) to the origin. Near (u, 1) the line is followed in r = 1 - y, w = (u - x)/r - omega_C, which avoids cancellation;
    from r = 1/2 on in (x, y). The two ends beyond the cuts are added to first order."""
    t = 3.0; rt = math.sqrt(t); u = 1/rt; wC = wC_of(t); lam = 2*t*wC/(t + 2)

    def R1(r, w):
        z = wC + w; return w + lam*(-u*r*z + r*r*z*z/2 + 2*r - r*r) - r*z

    f1 = lambda tau, v: [v[0]*(wC + v[1])*(1 - v[0]), -v[0]*(1 - wC*wC) - v[1]*(rt + 2*wC*(1 - v[0])) - v[1]*v[1]*(1 - v[0]), R1(v[0], v[1])]
    e1 = lambda tau, v: v[0] - 0.5
    e1.terminal = True; e1.direction = 1
    v0 = [eps, -(1 - wC*wC)/(rt + 3*wC)*eps, 0.0]
    s1 = solve_ivp(f1, (0, 400), v0, method="DOP853", rtol=1e-12, atol=[1e-22, 1e-22, 1e-15], events=e1)
    r_, w_, I1 = s1.y[:, -1]
    R2 = lambda x, y: lam*(x*x/2 - y*y) + (u - x)/(1 - y)*y
    f2 = lambda tau, v: [v[1]*v[1] - rt*v[0], -v[1]*(u - v[0]), R2(v[0], v[1])]
    e2 = lambda tau, v: v[1] - ytail
    e2.terminal = True; e2.direction = -1
    s2 = solve_ivp(f2, (0, 400), [u - r_*(wC + w_), 1 - r_, I1], method="DOP853", rtol=1e-12, atol=[1e-22, 1e-22, 1e-15], events=e2)
    x1, y1, I = s2.y[:, -1]; ends = (R1(v0[0], v0[1])/wC, R2(x1, y1)/u)
    return I + ends[0] + ends[1], I, ends


def part_F(rec, args):
    rec.head("Part F. The switch, the minimum, the ledger, the handoff and the prefactor (Section 8)")
    Y = _sym_su2(); r, g, s, q, xs = Y["r"], Y["g"], Y["s"], Y["q"], Y["vars"]
    at = {q[k, a]: (s*(1/r if k == 0 else 1)/g if k == a else 0) for k in range(3) for a in range(3)}
    grad = [sp.simplify(sp.diff(Y["V"], x).subs(at)) for x in xs]; val = sp.simplify(Y["V"].subs(at))
    rec.check("F1 su(2), exact: for every t, s, g the point s q_MC is critical for V_s, with value -s^3 (s - 1)(t + 2)/(2 t g^2); at t = 3 this is -(5/6) s^3 (s - 1)/g^2 "
              "(so the dilated-frame identities W_s(a) = 0, grad W_s(a) = 0 of Section 8 hold for all s)",
              ok=all(e == 0 for e in grad) and sp.simplify(val + s**3*(s - 1)*(r**2 + 2)/(2*r**2*g**2)) == 0)
    r1 = sum(q[0, a]**2 for a in range(3)); r23 = sum(q[k, a]**2 for k in (1, 2) for a in range(3))
    Uq = ((r**2 - 2)*r1 - r23)/2; Zq = -r1 - (1 + 1/r**2)*r23/2
    rec.check("F2 exact: V_s = V_1 + (s - 1) U + (s - 1)^2 Z with U = ((t - 2) r_1 - r_23)/2, Z = -r_1 - (1 + 1/t) r_23/2; at t = 3: U = (r_1 - r_23)/2, Z = -r_1 - (2/3) r_23 (Thm 8.12)",
              ok=sp.simplify(sp.expand(Y["V"] - Y["V"].subs(s, 1) - (s - 1)*Uq - (s - 1)**2*Zq)) == 0)
    f = lie_su2(); w = 0.0; wg = 0.0; npts = 0
    for t_ in (1.0, 1.5, 2.0, 3.0, 5.0, 12.0):
        for s_ in [fr*(t_ + 2)/(t_ + 1) for fr in (0.2, 0.5, 0.8, 0.97)] + [1.0]:
            for g_ in (0.4, 1.0):
                M = Model(f, t_, g_, s_); qv = s_*np.diag([1/math.sqrt(t_), 1.0, 1.0])/g_
                ev = np.sort(np.linalg.eigvalsh(M.hessV(qv))); lo, hi, wH2, w12 = switch_sq(t_, s_)
                w = max(w, np.abs(ev - np.sort([0, 0, 0, lo, hi, wH2, wH2, w12, w12])).max()); wg = max(wg, np.abs(M.gradV(qv)).max()); npts += 1
    rec.check("F3 su(2), numerical Hessian of V_s at s q_MC on %d points (t = 1..12, s across the window, g = 0.4, 1): eigenvalues are 0 x 3, eig(M_s), omega_H(s)^2 x 2, omega_1(s)^2 x 2 "
              "(Lemma 8.1), also below s_- where the point is a saddle" % npts, max(w, wg), tol=1e-9)
    u3 = 1/math.sqrt(3.0); M = Model(f, 3.0, 1.0); a0 = np.diag([u3, 1.0, 1.0]); L = np.zeros((3, 3)); L[1, 2], L[2, 1] = 1.0, -1.0
    Tm = np.kron(L, np.eye(3)) + np.kron(np.eye(3), L); evs, vec = np.linalg.eigh(M.hessV(a0)); m2 = [float(np.linalg.norm(Tm @ vec[:, j])**2) for j in range(3, 9)]
    rec.check("F4 charges of the six shapes at t = 3, s = 1 under the rotation fixing q_MC: m^2 = 0 (omega_C), 4, 4 (omega_H), 1, 1 (omega_1), 0 (mu_+)",
              max(abs(a - b) for a, b in zip(m2, [0, 4, 4, 1, 1, 0])), tol=1e-9)
    ts, ss, Xs = sp.symbols("t s X", positive=True); beta = (ts + 2 - 2*ss)/sp.sqrt(ts)
    Ms = sp.Matrix([[ss*(ts + 2), -sp.sqrt(2)*ss*beta], [-sp.sqrt(2)*ss*beta, 2*ss**2]]); wH2 = 2*ss*(1 + 2/ts - ss); w12 = ss*(ts + 1)*(ts + 2 - ss)/ts
    cubic = 2*ts*ss**2 + ts*(ts + 2)*ss - (ts + 2)**2; s0 = (ts + 2)*(sp.sqrt(ts + 8) - sp.sqrt(ts))/(4*sp.sqrt(ts))
    ok = [sp.simplify(Ms.det() + (2*ss**2/ts)*(4*ss**2 - (ts + 2)*(ts + 4)*ss + (ts + 2)**2)) == 0,
          sp.simplify(w12 - wH2 - ss*(ts - 1)*(ts + 2 + ss)/ts) == 0,
          sp.simplify(ts**2*(Ms - wH2*sp.eye(2)).det() - 4*ss**2*(ts - 1)*cubic) == 0,
          sp.simplify(Ms.det().subs(ts, 1) - 2*ss**2*(3 - ss)*(4*ss - 3)) == 0,
          all(sp.simplify(Ms.det().subs(ss, (ts + 2)*(ts + 4 + sg*sp.sqrt(ts*(ts + 8)))/8)) == 0 for sg in (1, -1))]
    rec.check("F5 exact: det M_s, its roots s_-+, omega_1^2 - omega_H^2 = s (t - 1)(t + 2 + s)/t, t^2 det(M_s - omega_H^2) = 4 s^2 (t - 1)(2 t s^2 + t (t + 2) s - (t + 2)^2), and det M_s at t = 1", ok=all(ok))
    rec.check("F6 exact: s_0*(t) = (t + 2)(sqrt(t + 8) - sqrt t)/(4 sqrt t) is the positive root of 2 t s^2 + t (t + 2) s - (t + 2)^2, and s_0*(3) = (5 sqrt 33 - 15)/12 (Thm 8.2)",
              ok=sp.simplify(sp.expand(cubic.subs(ss, s0))) == 0 and sp.simplify(s0.subs(ts, 3) - (5*sp.sqrt(33) - 15)/12) == 0)
    rec.check("F7 s_0*(3) = 1.143568", s_switch(3.0), 1.143568, tol=5e-7)
    w = max(abs(switch_freqs(t_, s_switch(t_))[0] - switch_freqs(t_, s_switch(t_))[2]) for t_ in (1.5, 2.0, 3.0, 5.0, 10.0, 40.0))
    rec.check("F8 at s_0*(t) it is the lower charge-0 frequency omega_C that meets omega_H, t = 1.5..40", w, tol=1e-12)
    inside = min((t_ + 2)/(t_ + 1) - s_switch(t_) for t_ in np.linspace(1.001, 60, 2000))
    rec.note("the switch lies inside the window s < (t + 2)/(t + 1) for t in (1, 60]; smallest margin (it closes as t -> 1, where s_0* = 3/2 is the edge)", inside)
    h = 1e-6; d = lambda s_: switch_freqs(3.0, s_)[0] - switch_freqs(3.0, s_)[2]
    rec.check("F9 d(omega_C - omega_H)/ds at s_0*, t = 3: 2.569240", (d(s_switch(3.0) + h) - d(s_switch(3.0) - h))/(2*h), 2.569240, tol=2e-6)
    a_, b_ = switch_freqs(3.0, 1.0), switch_freqs(3.0, 1.15)
    w = max(np.abs(np.array(a_) - [0.792287, 2.524338, 1.154701, 2.309401]).max(), np.abs(np.array(b_) - [1.106657, 2.677744, 1.090107, 2.429678]).max(),
            abs(a_[2] - a_[0] - 0.362414), abs(b_[0] - b_[2] - 0.016550))
    rec.check("F10 Remark 8.4, t = 3: (omega_C, mu_+, omega_H, omega_1) at s = 1 and s = 1.15 and the two gaps 0.362414, 0.016550", w, tol=6e-7)
    tab8 = [(1.00, 0.7923, 1.1547, -0.3624), (1.04, 0.8798, 1.1417, -0.2619), (1.08, 0.9643, 1.1257, -0.1614), (1.12, 1.0463, 1.1066, -0.0603), (None, 1.0938, 1.0938, 0.0),
            (1.15, 1.1067, 1.0901, 0.0165), (1.16, 1.1266, 1.0842, 0.0424), (1.20, 1.2053, 1.0583, 0.1470), (1.24, 1.2829, 1.0287, 0.2542)]
    w = 0.0
    for s_, c1, c2, c3 in tab8:
        fr = switch_freqs(3.0, s_switch(3.0) if s_ is None else s_); w = max(w, abs(fr[0] - c1), abs(fr[2] - c2), abs(fr[0] - fr[2] - c3))
    rec.check("F11 Table 8 (nine rows of omega_C(s), omega_H(s) and their difference at t = 3; the row printed as s = 1.1436 evaluated at s_0*)", w, tol=6e-5)
    # (M): the global minimum at t = 3, s = 23/20
    vmin = sp.nsimplify(val.subs({r: sp.sqrt(3), g: 1, s: sp.Rational(23, 20)}))
    rec.check("F12 exact: V^1 on the orbit at t = 3, s = 23/20 is -12167/64000 (Prop. 8.6)", vmin, sp.Rational(-12167, 64000))
    M = Model(f, 3.0, 1.0, 1.15); rng = np.random.default_rng(23); vm = -12167/64000; lows = []; worst = 0.0; n_orb = 0
    for _ in range(60 if args.quick else 400):
        res = minimize(lambda z: float(M.V(z.reshape(3, 3))), rng.normal(size=9)*rng.uniform(0.3, 2.5), jac=lambda z: np.asarray(M.gradV(z.reshape(3, 3))).ravel(),
                       method="BFGS", options={"gtol": 1e-10})
        lows.append(float(res.fun))
        if res.fun < vm + 1e-7:
            n_orb += 1; worst = max(worst, np.abs(np.sort(np.linalg.svd(res.x.reshape(3, 3), compute_uv=False)) - np.sort([1.15*u3, 1.15, 1.15])).max(), -min(0.0, float(np.linalg.det(res.x.reshape(3, 3)))))
    rec.check("F13 (M) numerically: %d descents from random starts find no value of V^1 below -12167/64000; lowest found minus that value" % len(lows), ok=min(lows) > vm - 1e-9 and n_orb > 0, got=min(lows) - vm)
    rec.check("F14 every descent that reaches the minimum (%d of them) ends on the orbit: singular values (s u, s, s) and det > 0" % n_orb, worst, tol=1e-5)
    rec.note("distinct end values of the descents (rounded to 6 places)", sorted(set(round(v, 6) for v in lows)))
    a1 = ss*(5 - 2*ss); a2 = ss*(5 - 4*ss)/3; Bx = (5*Xs - Xs**2)/3 - a2; Fx = (a1*Xs**2/3 - Bx**2)/2; Qs = -2*Xs**2 + (15 - 2*ss)*Xs + 20*ss - 25
    rec.check("F15 exact, t = 3: 9 F_s'(X) = (X - s) Q_s(X), B_s(s) = s^2 and F_s(s) = -(5/6) s^3 (s - 1), for all s",
              ok=sp.expand(9*sp.diff(Fx, Xs) - (Xs - ss)*Qs) == 0 and sp.simplify(Bx.subs(Xs, ss) - ss**2) == 0 and sp.simplify(Fx.subs(Xs, ss) + sp.Rational(5, 6)*ss**3*(ss - 1)) == 0)
    sv = sp.Rational(23, 20); rts = np.roots([-2.0, 127/10, -2.0]); Xg = np.linspace(0, 12, 1200001)
    Fg = 0.5*(float(a1.subs(ss, sv))*Xg**2/3 - np.maximum((5*Xg - Xg**2)/3 - float(a2.subs(ss, sv)), 0.0)**2); k = int(np.argmin(Fg))
    rec.check("F16 at s = 23/20: alpha_1 = 621/200, alpha_2 = 23/150, Q has one root in (0, 1) and one above 5, and min over X >= 0 of F is F(23/20) = -12167/64000",
              ok=a1.subs(ss, sv) == sp.Rational(621, 200) and a2.subs(ss, sv) == sp.Rational(23, 150) and 0 < rts.min() < 1 and rts.max() > 5 and abs(Fg[k] - vm) < 1e-9 and abs(Xg[k] - 1.15) < 1e-4,
              got=float(Fg[k]))
    sub = {ts: 3, ss: sv}; Mr = (Ms - wH2*sp.eye(2)).subs(sub)
    rec.check("F17 exact at t = 3, s = 23/20: omega_H^2 = 713/600, first minor 2737/600, det(M_s - omega_H^2) = 19573/90000, (M_s)_22 = 529/200, omega_1^2 = 1771/300",
              [wH2.subs(sub), sp.nsimplify(Mr[0, 0]), sp.nsimplify(sp.simplify(Mr.det())), Ms.subs(sub)[1, 1], w12.subs(sub)],
              [sp.Rational(713, 600), sp.Rational(2737, 600), sp.Rational(19573, 90000), sp.Rational(529, 200), sp.Rational(1771, 300)])
    lb = switch_bounds(3.0, s_switch(3.0) - 0.05, 1.15)
    rec.check("F18 interval arithmetic on J = [s_0* - 1/20, 1.15], t = 3: d(omega_C - omega_H)/ds >= 2.52, omega_C >= 0.99, mu_+ - omega_C >= 1.57, 2 omega_H - omega_C >= 1.07 (Thm 8.11); lower bounds",
              ok=lb[0] >= 2.52 and lb[1] >= 0.99 and lb[2] >= 1.57 and lb[3] >= 1.07, got=lb)
    wC = wC_of(3.0); lam = 1.2*wC
    rec.check("F19 neutral handoff: lambda_* = 2 t omega_C/(t + 2) = (6/5) omega_C = (3/5)(sqrt 11 - sqrt 3) = 0.950744 at t = 3 (Thm 8.12), and 2u - omega_C = (7 - sqrt 33)/(2 sqrt 3) = 0.362413",
              max(abs(lam - 0.6*(math.sqrt(11) - math.sqrt(3))), abs(lam - 0.950744), abs(2*u3 - wC - (7 - math.sqrt(33))/(2*math.sqrt(3))), abs(2*u3 - wC - 0.362413)), tol=6e-7)
    Gm = 0.37; w = 0.0; wt = lambda d_: np.linalg.eigh(np.array([[0.0, Gm/2], [Gm/2, d_]]))[1][0, 0]**2
    for d_ in np.linspace(-3, 3, 25):
        e = np.linalg.eigvalsh(np.array([[0.0, Gm/2], [Gm/2, d_]])); w_ = wt(d_); w = max(w, abs((e[1] - e[0]) - Gm/(2*math.sqrt(w_*(1 - w_)))))
    width = brentq(lambda d_: wt(d_) - 0.25, -5, 5) - brentq(lambda d_: wt(d_) - 0.75, -5, 5)
    rec.check("F20 two-level algebra of Thm 8.13: gap = G_half/(2 sqrt(w (1 - w))) and the quarter-to-three-quarter width in s is (2 G_half/sqrt 3)(6 g^2/5) = (12/(5 sqrt 3)) g^2 G_half",
              max(w, abs(abs(width) - 2*Gm/math.sqrt(3))), tol=1e-9)
    # the level ledger at s = 1, t = 3, in units of u above sigma
    org = origin_singlets(5.5); al = wC/u3; fr = switch_freqs(3.0, 1.0)
    orb = well_levels(al, [(fr[0]/u3, 0), (fr[1]/u3, 0), (fr[2]/u3, 2), (fr[2]/u3, -2), (fr[3]/u3, 1), (fr[3]/u3, -1)], 5.5)
    want_org = {(0, 0): 1, (2, 0): 1, (2, 2): 1, (2, -2): 1, (4, 0): 2, (4, 1): 1, (4, -1): 1, (4, 2): 1, (4, -2): 1, (4, 4): 1, (4, -4): 1, (5, 0): 1}
    want_orb = sorted([(round(k*al, 9), 0) for k in (1, 2, 3, 4)] + [(round(k*al + 2, 9), m) for k in (1, 2) for m in (2, -2)] + [(round(al + 4, 9), m) for m in (0, 1, -1, 4, -4)])
    rec.check("F21 origin well, colour singlets below sigma + 11u/2 counted by characters: (E - sigma)/u = 0: {0}; 2: {0, +-2}; 4: {0 twice, +-1, +-2, +-4}; 5: {0} (Table 5)", ok=org == want_org, got=sum(org.values()))
    rec.check("F22 orbit well, harmonic levels below sigma + 11u/2 from the six shapes and their charges: alpha, 2 alpha, 3 alpha, 4 alpha: {0}; alpha + 2, 2 alpha + 2: {+-2}; alpha + 4: {0, +-1, +-4} (Table 5)",
              ok=orb == want_orb, got=len(orb))
    ch = {}
    for (E, m), c in org.items(): ch[m] = ch.get(m, 0) + c
    for E, m in orb: ch[m] = ch.get(m, 0) + 1
    low = sum(c for (E, m), c in org.items() if E < 1.5) + sum(1 for E, m in orb if E < 1.5)
    rec.check("F23 ledger totals: 26 levels, 13 per well, 10 of charge 0 and 2, 4, 2 of each sign at |m| = 1, 2, 4; exactly two singlets below sigma + 3/(2 sqrt 3)",
              ok=sum(org.values()) == 13 and len(orb) == 13 and ch == {0: 10, 1: 2, -1: 2, 2: 4, -2: 4, 4: 2, -4: 2} and low == 2, got=ch)
    rec.note("margin of the highest counted orbit level 4 alpha below the cut 11/2 (in units of u)", 5.5 - 4*al)
    # the prefactor C_*
    ev = np.linalg.eigvalsh(Model(f, 3.0, 1.0).hessW(a0)); nz = np.sort(np.abs(ev[np.abs(ev) > 1e-9]))
    gens = [np.array([[0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), np.array([[0, 0, 1.0], [0, 0, 0], [-1.0, 0, 0]]), np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 0]])]
    tang = np.array([(a0 @ G_).ravel() for G_ in gens]); gram = math.sqrt(np.linalg.det(tang @ tang.T))
    rec.check("F24 Hess W at q_MC, t = 3: |eigenvalues| are omega_C, 2u, 2u, 4u, 4u, mu_+ and three zeros; det'|J_w| = 128/9; orbit volume factor sqrt(det Gram) = sqrt 2 (1 + u^2)",
              max(np.abs(nz - np.sort([fr[0], 2*u3, 2*u3, 4*u3, 4*u3, fr[1]])).max(), abs(float(np.prod(nz)) - 128/9), abs(gram - math.sqrt(2)*(1 + u3*u3))), tol=1e-10)
    Itot, Imid, ends = prefactor_integral()
    rec.check("F25 integral of R along the gradient line, integrated here: 0.8314311954, inside the paper's enclosure [0.8314311919, 0.8314311989]", ok=abs(Itot - 0.8314311954) < 3e-9 and 0.8314311919 < Itot < 0.8314311989, got=Itot)
    I2 = prefactor_integral(eps=1e-6, ytail=1e-7)[0]
    rec.check("F26 the integral does not depend on where the two ends are cut (cuts moved by a factor 100)", I2 - Itot, tol=2e-9)
    volO = 8*math.pi**2*math.sqrt(2)*(1 + u3*u3); Lst = wC*math.sqrt(wC*wC + 2)*u3**0.75/math.pi**2.25*math.exp(-Itot); Cst = 2*math.pi*math.sqrt(wC*volO)/(128/9)**0.25*Lst
    rec.check("F27 C_* = 2 pi sqrt(omega_C vol(O))/(det'|J_w|)^(1/4) L_* = 0.9905565960, inside (0.9905565925, 0.9905565995); rounds to 0.99056 (Cor. 8.14)",
              ok=abs(Cst - 0.9905565960) < 5e-9 and 0.9905565925 < Cst < 0.9905565995 and round(Cst, 5) == 0.99056, got=Cst)


def gauss_pairs(Om, T3, A1, a1, A2, a2):
    """log <G_1, G_2> and <G_1, H G_2>/<G_1, G_2> for G_i = exp(-(q - a_i)^T A_i (q - a_i)/2) on R^9, batched over the leading axis of A2 and a2,
    with H = -Delta/2 + |Om q + T3 q q/2|^2/2. The product G_1 G_2 is a Gaussian N(c, Sigma); the quartic potential is averaged by Wick's rule."""
    Cm = A1 + A2; Sg = np.linalg.inv(Cm); b = A1 @ a1 + np.einsum("nij,nj->ni", A2, a2); c = np.einsum("nij,nj->ni", Sg, b)
    kap = a1 @ A1 @ a1 + np.einsum("ni,nij,nj->n", a2, A2, a2) - np.einsum("ni,ni->n", b, c)
    logN = 4.5*math.log(2*math.pi) - 0.5*np.linalg.slogdet(Cm)[1] - 0.5*kap
    A12 = A1 @ A2; kin = 0.5*np.einsum("nij,nji->n", A12, Sg) + 0.5*np.einsum("ni,nij,nj->n", c - a1, A12, c - a2)
    gc = c @ Om + 0.5*np.einsum("ijk,nj,nk->ni", T3, c, c); trT = np.einsum("ijk,njk->ni", T3, Sg); Jc = Om + np.einsum("ijk,nk->nij", T3, c)
    P = np.einsum("ijk,nkl->nijl", T3, Sg)
    pot = 0.5*(((gc + 0.5*trT)**2).sum(1) + ((Jc @ Sg)*Jc).sum((1, 2)) + 0.5*np.einsum("nijl,nilj->n", P, P))
    return logN, kin + pot


def _plane_rot(i, j, ang):
    R = np.zeros(np.shape(ang) + (3, 3)); c, s = np.cos(ang), np.sin(ang)
    for k in range(3): R[..., k, k] = 1.0
    R[..., i, i] = c; R[..., j, j] = c; R[..., i, j] = -s; R[..., j, i] = s; return R


class Ceiling:
    """The two-function trial space of Section 9 at t = 3: phi_0 (origin Gaussian) and psi_1 (colour average of the Gaussian phi at q_MC with
    matrix A = |Hess W| + alpha P_ker)."""

    def __init__(self, g2, t=3.0, alpha=1.0):
        self.g = math.sqrt(g2); self.t = t; M = Model(lie_su2(), t, self.g); self.M = M; u = 1/math.sqrt(t)
        self.a = (np.diag([u, 1.0, 1.0])/self.g).ravel(); J = np.asarray(M.hessW(self.a.reshape(3, 3))); w, V = np.linalg.eigh(J); self.Jev = w
        self.A = (V*np.where(np.abs(w) < 1e-9, alpha, np.abs(w))) @ V.T; self.Om = np.kron(np.diag(omega_of(t)), np.eye(3)); self.T3 = np.asarray(M.T3).reshape(9, 9, 9)

    def rotated(self, O):
        RO = np.einsum("kl,nab->nkalb", np.eye(3), O).reshape(-1, 9, 9); return np.einsum("nji,jk,nkl->nil", RO, self.A, RO), np.einsum("nji,j->ni", RO, self.a)

    def N(self, O):
        """log N_1(O) and N_H(O)/N_1(O) for a batch of rotations."""
        A2, a2 = self.rotated(O); out = [np.empty(len(O)), np.empty(len(O))]
        for i in range(0, len(O), 2000):
            l, h = gauss_pairs(self.Om, self.T3, self.A, self.a, A2[i:i + 2000], a2[i:i + 2000]); out[0][i:i + 2000] = l; out[1][i:i + 2000] = h
        return out

    def matrices(self, n_gamma=480, n_gl=20, panels=7):
        """M and K of the pencil. Haar integral in the reduced form: O = R_1(gamma) R_2(beta), measure sin(beta) d beta d gamma/(4 pi), beta in [0, pi],
        gamma in [0, 2 pi): periodic trapezoid in gamma, Gauss-Legendre on panels refined towards beta = 0."""
        xg, wg = np.polynomial.legendre.leggauss(n_gl); edges = [0.0] + [math.pi*2.0**(-k) for k in range(panels - 1, -1, -1)]
        be = np.concatenate([0.5*(hi - lo)*xg + 0.5*(hi + lo) for lo, hi in zip(edges[:-1], edges[1:])])
        wb = np.concatenate([0.5*(hi - lo)*wg for lo, hi in zip(edges[:-1], edges[1:])])*np.sin(be)/(4*math.pi)
        ga = 2*math.pi*np.arange(n_gamma)/n_gamma; B, G = np.meshgrid(be, ga, indexing="ij"); Wt = (wb[:, None]*np.full_like(G, 2*math.pi/n_gamma)).ravel()
        O = _plane_rot(1, 2, G.ravel()) @ _plane_rot(0, 2, B.ravel())
        d2 = ((np.einsum("ka,nab->nkb", self.a.reshape(3, 3), O) - self.a.reshape(3, 3))**2).sum((1, 2)); keep = 0.25*np.linalg.eigvalsh(self.A).min()*d2 < 60.0
        logN, h = self.N(O[keep]); n1 = np.exp(logN); M22 = float((Wt[keep]*n1).sum()); K22 = float((Wt[keep]*n1*h).sum())
        A0 = self.Om[None]; z = np.zeros((1, 9)); l11, h11 = gauss_pairs(self.Om, self.T3, self.Om, np.zeros(9), A0, z)
        l12, h12 = gauss_pairs(self.Om, self.T3, self.Om, np.zeros(9), self.A[None], self.a[None])
        M11 = math.exp(l11[0]); M12 = math.exp(l12[0]); Mm = np.array([[M11, M12], [M12, M22]]); Km = np.array([[M11*h11[0], M12*h12[0]], [M12*h12[0], K22]])
        return Mm, Km, int(keep.sum())

    @staticmethod
    def mu2(Mm, Km):
        a = Mm[0, 0]*Mm[1, 1] - Mm[0, 1]**2; b = Km[0, 0]*Mm[1, 1] + Km[1, 1]*Mm[0, 0] - 2*Km[0, 1]*Mm[0, 1]; c = Km[0, 0]*Km[1, 1] - Km[0, 1]**2
        return (b + math.sqrt(b*b - 4*a*c))/(2*a)


def part_H(rec, args):
    rec.head("Part H. The ceiling: the two-function pencil in floating point (Section 9, Theorem 9.7)")
    rng = np.random.default_rng(97); t = 3.0; S = float(omega_of(t).sum()); u = 1/math.sqrt(t); U = 274/(30*math.sqrt(3))
    # the pair formula against an exact product Gauss-Hermite rule (a quartic integrand needs three nodes per variable)
    C0 = Ceiling(0.49); M = C0.M; w = 0.0; nodes = np.array(list(itertools.product((-math.sqrt(3), 0.0, math.sqrt(3)), repeat=9))); wts = np.prod(np.where(nodes == 0, 2/3, 1/6), axis=1)
    for _ in range(1 if args.quick else 2):
        Q1, Q2 = rng.normal(size=(9, 9)), rng.normal(size=(9, 9)); A1 = Q1 @ Q1.T/9 + 0.5*np.eye(9); A2 = Q2 @ Q2.T/9 + 0.5*np.eye(9); a1, a2 = rng.normal(size=9), rng.normal(size=9)
        logN, h = gauss_pairs(C0.Om, C0.T3, A1, a1, A2[None], a2[None]); Sg = np.linalg.inv(A1 + A2); c = Sg @ (A1 @ a1 + A2 @ a2); Lc = np.linalg.cholesky(Sg); pts = c + nodes @ Lc.T
        loc = np.array([float(M.V(q_.reshape(3, 3))) for q_ in pts]) + 0.5*np.trace(A2) - 0.5*(((pts - a2) @ A2)**2).sum(1)
        w = max(w, abs(float(wts @ loc) - h[0])/abs(h[0]))
        ref = 4.5*math.log(2*math.pi) - 0.5*np.linalg.slogdet(A1 + A2)[1] - 0.5*((c - a1) @ A1 @ (c - a1) + (c - a2) @ A2 @ (c - a2)); w = max(w, abs(ref - logN[0]))
    rec.check("H1 Gaussian pair formula (Section 9): <G_1, H G_2>/<G_1, G_2> with the Wick average of V equals the average of the local energy (H G_2)/G_2 "
              "by an exact 3^9-node Gauss-Hermite rule, for random G_1, G_2; and log <G_1, G_2>", w, tol=1e-10)
    g2s = (0.002, 0.004, 0.03, 0.05, 0.07); cs = {g2: Ceiling(g2) for g2 in g2s}; c0 = cs[0.002]
    ev = np.sort(np.linalg.eigvalsh(c0.A)); wC = wC_of(t); mu = math.sqrt(wC*wC + math.sqrt(t)*math.sqrt(t + 8)); half = 0.5*np.abs(c0.Jev).sum()
    rec.check("H2 A = |Hess W(q_MC)| + P_ker has eigenvalues omega_C, 1 x 3, 2u x 2, 4u x 2, mu_+, the same at every coupling; (1/2) tr|J| = 3S/2 + omega_C = 5.122414010315",
              max(np.abs(ev - np.sort([wC, 1, 1, 1, 2*u, 2*u, 4*u, 4*u, mu])).max(), abs(half - 1.5*S - wC), abs(half - 5.122414010315), max(np.abs(cs[g2].A - c0.A).max() for g2 in g2s)), tol=1e-9)
    O = _plane_rot(1, 2, rng.normal(size=40)*0.08) @ _plane_rot(0, 2, rng.normal(size=40)*0.08) @ _plane_rot(1, 2, rng.normal(size=40)*0.08)
    th = rng.uniform(0, 2*math.pi, size=40); Rz = _plane_rot(1, 2, th); D = np.diag([1.0, 1.0, -1.0]); w = 0.0
    for cc in (c0, cs[0.07]):
        l0, h0 = cc.N(O); l1, h1 = cc.N(Rz @ O @ np.swapaxes(Rz, 1, 2)); l2, h2 = cc.N(D @ O @ D); l3, h3 = cc.N(np.swapaxes(O, 1, 2))
        w = max(w, np.abs(l1 - l0).max(), np.abs(l2 - l0).max(), np.abs(l3 - l0).max(), np.abs(h1 - h0).max(), np.abs(h2 - h0).max(), np.abs(h3 - h0).max())
    rec.check("H3 N_1 and N_H/N_1 are unchanged under O -> R_1(theta) O R_1(-theta), under the reflection O -> D O D, and under O -> O^T (the reduction of the Haar integral to two angles)", w, tol=1e-8)
    res = {}; closed = 0.0
    for g2 in g2s:
        Mm, Km, nk = cs[g2].matrices(); res[g2] = (Mm, Km, Ceiling.mu2(Mm, Km), nk)
        closed = max(closed, abs(Mm[0, 0]/(math.pi**4.5*3**0.75) - 1), abs(Km[0, 0]/Mm[0, 0] - (1.5*S + 3.75*g2)))
    rec.check("H4 M_11 = pi^(9/2) 3^(3/4) and K_11/M_11 = 3S/2 + 15 g^2/4 at the five couplings", closed, tol=1e-12)
    tabM = (0.0012265, 0.0034725, 0.072321, 0.15739, 0.263875); tabK = (0.0062821, 0.017786, 0.37013, 0.80484, 1.3480); tabD = (-1.8515e-4, -5.2512e-4, -0.011226, -0.025080, -0.043451)
    w = max(max(abs(res[g2][0][1, 1]/m_ - 1), abs(res[g2][1][1, 1]/k_ - 1), abs((res[g2][1][1, 1] - U*res[g2][0][1, 1])/d_ - 1)) for g2, m_, k_, d_ in zip(g2s, tabM, tabK, tabD))
    rec.check("H5 Table 4: M_22, K_22 and K_22 - U M_22 at g^2 = 0.002, 0.004, 0.03, 0.05, 0.07, recomputed here in floating point; largest relative difference from the printed midpoints", w, tol=1e-4)
    audit = (5.1221667, 5.1219123, 5.1179046, 5.1138853, 5.1139178); mustar = (5.12221, 5.12196, 5.11796, 5.11395, 5.11399); lower = (5.122071, 5.121802, 5.117808, 5.113689, 5.108386)
    mu2 = [res[g2][2] for g2 in g2s]
    rec.check("H6 the larger root mu_2 of det(K - mu M) = 0 at the five couplings against the paper's floating-point audit values 5.1221667, 5.1219123, 5.1179046, 5.1138853, 5.1139178",
              max(abs(a_ - b_) for a_, b_ in zip(mu2, audit)), tol=1.5e-7)
    rec.note("mu_2 recomputed here", {str(g2): m_ for g2, m_ in zip(g2s, mu2)})
    rec.check("H7 each mu_2 lies in the certified interval of Table 3, below mu_*, and mu_* < U = 274/(30 sqrt 3) = 5.273132 with the printed margins 0.15092, 0.15117, 0.15517, 0.15918, 0.15914",
              ok=all(lo_ < m_ < ms_ < U for lo_, m_, ms_ in zip(lower, mu2, mustar)) and abs(U - 5.273132) < 5e-7
              and max(abs(U - ms_ - d_) for ms_, d_ in zip(mustar, (0.15092, 0.15117, 0.15517, 0.15918, 0.15914))) < 6e-6, got=[m_ - ms_ for m_, ms_ in zip(mu2, mustar)])
    rec.check("H8 mu_2 < 5.12221 at all five couplings (the ceiling E_{1,0} <= mu_2 of Theorem 9.7, here in floating point only)", max(mu2) - 5.12221, ok=max(mu2) < 5.12221)
    w = 0.0
    for g2 in (0.002, 0.07) if not args.quick else (0.002,):
        Mm, Km, nk = cs[g2].matrices(n_gamma=720, n_gl=30, panels=8); w = max(w, abs(Ceiling.mu2(Mm, Km) - res[g2][2]), abs(Mm[1, 1]/res[g2][0][1, 1] - 1))
    rec.check("H9 the quadrature is converged: refining it (720 x 240 nodes instead of 480 x 140) changes mu_2 and M_22 by less than", w, tol=1e-9)
    rec.note("normalised overlap M_12/sqrt(M_11 M_22) (the two trial functions are orthogonal to this accuracy)", {str(g2): res[g2][0][0, 1]/math.sqrt(res[g2][0][0, 0]*res[g2][0][1, 1]) for g2 in g2s})
    rec.note("mu_2 minus the harmonic value 3S/2 + omega_C", {str(g2): m_ - (1.5*S + wC) for g2, m_ in zip(g2s, mu2)})
    rec.note("quadrature nodes kept", {str(g2): res[g2][3] for g2 in g2s})


T8 = {"g2": ("0.002", "0.004", "0.03", "0.05", "0.07"), "det": (0.068151, 0.19174, 3.6683, 7.4501, 11.294), "lower": (5.122071, 5.121802, 5.117808, 5.113689, 5.108386),
      "mustar": (5.12221, 5.12196, 5.11796, 5.11395, 5.11399), "margin": (0.15092, 0.15117, 0.15517, 0.15918, 0.15914), "M22": (0.0012265, 0.0034725, 0.072321, 0.15739, 0.263875),
      "K22": (0.0062821, 0.017786, 0.37013, 0.80484, 1.3480), "D": (-1.8515e-4, -5.2512e-4, -0.011226, -0.025080, -0.043451), "boxes": (1063, 1063, 1163, 1513, 2113),
      "script_sha256": "70d66ef1510e061a958a0319dade6c26efbe6b798398e0e510d4332cbbfe6851", "receipt_sha256": "a2ed357f56db5ecdfa08cd043f872e7d2c967ed5f96b1963c6443d4cb2a9be2a",
      "command": ["--g2", "0.002,0.004,0.03,0.05,0.07", "--tol", "3e-4", "--max-boxes", "6000", "--time-cap", "600"]}
NAMED_IN_PAPER = ["scripts/check_six_shapes_instanton.py", "scripts/check_six_shapes_minimum_window.py", "scripts/check_six_shapes_switch_unique.py",
                  "research/lowest-note-threshold-20261127/receipt.json", "docs/research/helike-flux-background-registration-2026-11-24.md",
                  "scripts/h8_step3_certify.py", "research/h8-step3-certified-20261128/receipt.json"]
QUICK_SCRIPTS = [("check_six_shapes_minimum.py", True), ("check_h8_origin_fock.py", True), ("check_six_shapes_prefactor.py", False), ("certify_six_shapes_prefactor.py", False),
                 ("certify_six_shapes_finite_cut_action.py", False), ("certify_six_shapes_finite_local_flux.py", False)]


def _run(script, extra, cwd, timeout):
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, "-s", "-E", script] + list(extra), cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr, time.time() - t0
    except subprocess.TimeoutExpired:
        return None, "", "timeout", time.time() - t0


def part_I(rec, args):
    rec.head("Part I. The archive: receipts against the paper's tables, reruns of its scripts (--repo)")
    import re
    R = args.repo; J = lambda *p_: os.path.join(R, *p_); cert = J("scripts", "h8_step3_certify.py"); rcp = J("research", "h8-step3-certified-20261128", "receipt.json")
    rec.check("I1 sha256 of scripts/h8_step3_certify.py and of the certificate receipt are the two hashes printed in the paper", ok=_sha256(cert) == T8["script_sha256"] and _sha256(rcp) == T8["receipt_sha256"])
    d = json.load(open(rcp)); cp = d["couplings"]; U = 274/(30*math.sqrt(3))
    rec.check("I2 receipt header: records the script's hash, t = 3, s = 1, alpha = 1, tol 3e-4, 6000 boxes, 600 s cap, python-flint 0.9.0, all five couplings certified, runtime 1996.5 s",
              ok=d["script_sha256"] == T8["script_sha256"] and d["setting"]["t"] == 3 and d["setting"]["s"] == 1 and d["setting"]["alpha"] == 1 and d["params"] == {"tol": 0.0003, "max_boxes": 6000, "time_cap_s": 600.0}
              and d["python_flint"] == "0.9.0" and d["all_certified"] is True and abs(d["runtime_s"] - 1996.5) < 0.05 and [c["g2"] for c in cp] == list(T8["g2"])
              and all(c["verdict"].startswith("CERTIFIED") and c["integration"]["failed_boxes"] == 0 for c in cp))
    ok = all(tb <= c["pencil_at_U"]["det(K-U*M)"]["lower"] and abs(c["pencil_at_U"]["det(K-U*M)"]["lower"]/tb - 1) < 1e-4 and tl <= c["mu2_enclosure"][0] < tl + 1e-6
             and c["mu2_enclosure"][1] == ms == c["mu2_certified_upper"]["mu_star"] and abs(c["margin_U_minus_mu_star"] - mg) < 6e-6 and abs(c["U"]["mid"] - U) < 1e-14
             and c["pencil_at_U"]["M_pos_def"] and c["pencil_at_U"]["K-UM_negative_definite"] and c["mu2_certified_upper"]["K-mu*M_negative_definite"]
             for c, tb, tl, ms, mg in zip(cp, T8["det"], T8["lower"], T8["mustar"], T8["margin"]))
    rec.check("I3 Table 3 is the receipt: det(K - U M) lower bounds, the mu_2 intervals (lower ends truncated downwards), mu_*, U - mu_*, and the two definiteness flags at every coupling", ok=ok)
    ok = all(abs(c["M22"]["mid"]/m_ - 1) < 6e-5 and abs(c["K22"]["mid"]/k_ - 1) < 6e-5 and abs(c["K22_minus_U_M22_direct"]["mid"]/d_ - 1) < 6e-5 and c["integration"]["boxes"] == b_
             for c, m_, k_, d_, b_ in zip(cp, T8["M22"], T8["K22"], T8["D"], T8["boxes"])) and abs(sum(c["seconds"] for c in cp) - d["runtime_s"]) < 2.0
    rec.check("I4 Table 4 is the receipt: midpoints of M_22, K_22, K_22 - U M_22, the box counts 1063, 1063, 1163, 1513, 2113, and the runtime", ok=ok)
    inside = True; worst = 0.0; here = {}
    for c in cp:
        g2 = float(c["g2"]); Mm, Km, nk = Ceiling(g2).matrices(); m2 = Ceiling.mu2(Mm, Km); here[c["g2"]] = m2
        inside = inside and c["M22"]["lower"] <= Mm[1, 1] <= c["M22"]["upper"] and c["K22"]["lower"] <= Km[1, 1] <= c["K22"]["upper"] and c["mu2_enclosure"][0] <= m2 <= c["mu2_enclosure"][1]
        inside = inside and c["K22_minus_U_M22_direct"]["lower"] <= Km[1, 1] - U*Mm[1, 1] <= c["K22_minus_U_M22_direct"]["upper"]
        worst = max(worst, abs(Mm[0, 1]/c["M12"]["mid"] - 1), abs(Km[0, 1]/c["K12"]["mid"] - 1), abs(Mm[0, 0]/c["M11"]["mid"] - 1), abs(Km[0, 0]/c["K11"]["mid"] - 1))
    rec.check("I5 the floating-point M_22, K_22, K_22 - U M_22 and mu_2 computed by this script (Part H) lie inside the receipt's certified balls at all five couplings", ok=inside)
    rec.check("I6 M_11, K_11, M_12, K_12 computed by this script against the receipt's midpoints (M_12 is 3.35e-91 at g^2 = 0.002): largest relative difference", worst, tol=1e-9)
    mn = json.load(open(J("research", "six-shapes-minimum-20261128", "receipt.json"))); fk = json.load(open(J("research", "independent-checks-20261127", "h8_origin_fock.json")))
    rec.check("I7 receipts of the minimum (F_min = -12167/64000, no sampled value below it) and of the origin Fock computation (four t values, charge-0 shift equal to the prediction): both pass",
              ok=mn["pass"] is True and mn["exact"]["F_min"] == "-12167/64000" and mn["direct"]["no_sample_below_min"] is True and fk["pass"] is True and len(fk["results"]) == 4
              and all(abs(r_["charge0"] - r_["predicted_charge0"]) < 1e-9 and abs(r_["charge2_real"]) < 1e-9 for r_ in fk["results"]))
    names = list(NAMED_IN_PAPER)
    if args.tex:
        tex = ""
        for root, _, files in os.walk(args.tex):
            for fn in sorted(files):
                if fn.endswith(".tex"): tex += open(os.path.join(root, fn), encoding="utf-8", errors="replace").read()
        tex = tex.replace("\\_", "_").replace("\\allowbreak", "").replace("\\-", "")
        names = sorted(set(m.rstrip(".,;:)}") for m in re.findall(r"(?:scripts|research|docs|formal)/[A-Za-z0-9_\-./]+", tex)))
    missing = [n_ for n_ in names if not os.path.exists(J(*n_.split("/")))]
    rec.note("archive paths named in the paper (%d %s)" % (len(names), "found in the LaTeX source" if args.tex else "from this script's own list"), len(names))
    if missing: FINDINGS.append("named in the paper but not in the archive: " + ", ".join(missing))
    rec.note("named in the paper but not in the archive", missing)
    if args.no_rerun:
        print("       reruns skipped (--no-rerun)"); return
    try:
        import flint; have_flint = True; rec.note("python-flint", getattr(flint, "__version__", "?"))
    except Exception:
        have_flint = False; print("       python-flint is not installed here: the certificate scripts are skipped")
    tmp = tempfile.mkdtemp(prefix="six_shapes_"); runs = {}; cstar = None
    for name, takes_out in QUICK_SCRIPTS:
        if name.startswith("certify") and not have_flint: continue
        rc, out, err, sec = _run(J("scripts", name), [os.path.join(tmp, name + ".json")] if takes_out else [], tmp, 1800)
        runs[name] = {"exit": rc, "seconds": round(sec, 1), "last_line": (out.strip().splitlines() or [""])[-1][:160], "stderr_tail": err.strip()[-200:]}
        m = re.search(r"C_\*\s+\[([0-9.]+), ([0-9.]+)\]", out)
        if m: cstar = (float(m.group(1)), float(m.group(2)))
    rec.note("reruns of the archive's quick scripts", runs)
    rec.check("I8 the archive's quick scripts rerun here (%d of %d) all exit 0" % (len(runs), len(QUICK_SCRIPTS)), ok=len(runs) > 0 and all(v["exit"] == 0 for v in runs.values()), got=[v["exit"] for v in runs.values()])
    if cstar:
        Itot = prefactor_integral()[0]; u3 = 1/math.sqrt(3.0); wC = wC_of(3.0)
        Cst = 2*math.pi*math.sqrt(wC*8*math.pi**2*math.sqrt(2)*(1 + u3*u3))/(128/9)**0.25*wC*math.sqrt(wC*wC + 2)*u3**0.75/math.pi**2.25*math.exp(-Itot)
        rec.check("I9 the rerun enclosure of C_* is [0.9905565925, 0.9905565995] and contains the value integrated by this script", ok=cstar == (0.9905565925, 0.9905565995) and cstar[0] < Cst < cstar[1], got=Cst)
    if args.certify and have_flint:
        outp = os.path.join(tmp, "t8_rerun.json"); rc, out, err, sec = _run(cert, [outp] + T8["command"], tmp, 6*3600)
        same = False; nd = None
        if rc == 0 and os.path.exists(outp):
            nd = json.load(open(outp)); same = nd["all_certified"] is True and all(a_["mu2_enclosure"] == b_["mu2_enclosure"] and a_["integration"]["boxes"] == b_["integration"]["boxes"]
                                                                                 and a_["M22"]["lower"] == b_["M22"]["lower"] and a_["K22"]["upper"] == b_["K22"]["upper"] for a_, b_ in zip(nd["couplings"], cp))
        rec.check("I10 the ceiling certificate rerun with the paper's command (%.0f s here): all five couplings certified, with the same boxes, the same M_22 and K_22 bounds and the same mu_2 intervals as the archived receipt" % sec,
                  ok=rc == 0 and same, got=rc)
        if nd: rec.note("certificate rerun: mu_2 intervals", {c["g2"]: c["mu2_enclosure"] for c in nd["couplings"]})
    elif args.certify:
        print("       --certify needs python-flint")


def main():
    ap = argparse.ArgumentParser(description="Recomputation of 'The Six Shapes of the Small Room'")
    ap.add_argument("--quick", action="store_true", help="smaller samples and bases")
    ap.add_argument("--repo", default=None, help="root of the paper's code-and-data archive (enables Part I)")
    ap.add_argument("--tex", default=None, help="folder of the paper's LaTeX source: Part I then scans it for archive paths")
    ap.add_argument("--no-rerun", action="store_true", help="in Part I, do not run the archive's scripts")
    ap.add_argument("--certify", action="store_true", help="in Part I, rerun the ceiling certificate (minutes to an hour)")
    ap.add_argument("--only", choices=list("ABCDEFGHI"), default=None, help="run one part only")
    ap.add_argument("--out", default="six_shapes_check_receipt.json", help="where to write the receipt")
    args = ap.parse_args()
    if args.repo: args.repo = os.path.abspath(args.repo)
    if args.tex: args.tex = os.path.abspath(args.tex)
    rec = Rec()
    print("six_shapes_check.py %s  --  'The Six Shapes of the Small Room'" % VERSION)
    print("python %s, numpy %s, scipy %s, sympy %s, mpmath %s" % (sys.version.split()[0], np.__version__, scipy.__version__, sp.__version__, mp.__version__))
    print("options: %s" % vars(args))
    for name, fun in [("A", part_A), ("B", part_B), ("C", part_C), ("D", part_D), ("E", part_E), ("F", part_F), ("G", part_G), ("H", part_H)]:
        if args.only in (None, name): fun(rec, args)
    if args.only in (None, "I"):
        if args.repo: part_I(rec, args)
        elif args.only == "I": print("Part I needs --repo PATH")
    npass = sum(1 for c in rec.checks if c["ok"]); nfail = len(rec.checks) - npass
    rec.head("Summary")
    print("%d gates: %d passed, %d failed" % (len(rec.checks), npass, nfail))
    for c in rec.checks:
        if not c["ok"]: print("   FAILED: %s" % c["name"])
    for line in FINDINGS: print("   finding: %s" % line)
    for line in NOT_COVERED: print("   not covered: %s" % line)
    if not args.repo: print("   Part I (the paper's receipts and scripts) was not run: no --repo")
    receipt = {"script": "six_shapes_check.py", "version": VERSION, "paper": "The Six Shapes of the Small Room", "not_covered": NOT_COVERED, "findings": FINDINGS,
               "python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__, "sympy": sp.__version__, "mpmath": mp.__version__, "options": vars(args),
               "script_sha256": _sha256(os.path.abspath(__file__)), "runtime_seconds": round(time.time() - rec.t0, 1), "gates": len(rec.checks), "passed": npass, "failed": nfail,
               "checks": rec.checks, "values": rec.values}
    with open(args.out, "w") as f: json.dump(_js(receipt), f, indent=1)
    print("receipt written to %s" % args.out)
    sys.exit(0 if nfail == 0 else 1)


if __name__ == "__main__":
    main()
