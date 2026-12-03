#!/usr/bin/env python3
"""by_enough_check.py

Recomputation of "By Enough, But Not Too Much" (version 1.1) from a builder that shares no code with the paper's.

The paper studies the Yang-Mills Hessian on the Berger spheres (t,1,1) at the circle-symmetric fields
M = (x tau_0, y tau_1, y tau_2) and asks for which x the twist is the lowest eigenvalue. Everything here is built
from the definition: the energy E = (1/2)|F|^2 of a left-invariant field, its Hessian H in the sector of spin
l = j/2, the gauge map G, and the charge q = m + c_f + c_l. The paper's closed-form rows are not used.

Parts
  A  setting, rows and the twist (Sections 2 and 3)
  B  the edge in the sectors j <= 12 (Section 4): Table 1, the Berger crossings, the root of Q16 at 50 digits
  C  bounds on the region (Section 5): positive x, r_lo, the cubic P_lo
  D  the two slices, the slabs, the failure near t = 2, the near-top families (Section 5)
  E  the domain D (Section 6)
  F  the squashed meron in closed form
  G  with --repo: the paper's receipts point by point, its polynomials, and reruns of eight of its proof scripts

Conventions: frame [e_a, e_b] = 2 eps_abc e_c with orthonormal frame (e_0/sqrt t, e_1, e_2); su(2) with
[tau_a, tau_b] = eps_abc tau_c; vectors ordered (frame, weight, Lie index); s = sqrt t.

Usage
  python by_enough_check.py                  parts A-F
  python by_enough_check.py --quick          smaller samples
  python by_enough_check.py --repo PATH      also Part G; PATH holds scripts/ and research/ of the paper's archive
  python by_enough_check.py --only B         one part
Part G runs eight scripts of the archive in a temporary folder (--no-rerun skips that).
Exit status 0 if every gate passes. A receipt (JSON) is written to --out.
Needs numpy, scipy and mpmath; Part G also needs sympy.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

import mpmath as mp
import numpy as np
import scipy
import scipy.sparse as sps
from scipy.optimize import brentq

VERSION = "1.0 (2026-12-03)"

NOT_COVERED = [
    "Tests C, D and F (SU(3), SU(4), Sp(2)) and Test E: the builder here is SU(2) only",
    "the Lean theorems (their files are not in the archive); the two Edge identities are checked with sympy in Part G",
    "the interval certificates themselves (the 13 slab boxes, the domain certificate): sampled in double precision in Parts D and E, not rerun",
    "Proposition 2.1 (generality up to a constant gauge), the slope and first-difference tables of Section 4.2, Tests 4-6",
    "the proofs in the text: a gate says that a stated number or identity is reproduced, not that an argument is complete",
]

# Table 1: (t, height) -> (edge of H + GG^*, gauge-orthogonal edge), sectors j <= 12
TABLE1 = {(2, "0.5"): (-0.613240, -0.605292), (2, "1.5"): (-0.682793, -0.657567), (2, "sqrt"): (-0.677814, -0.655100),
          (3, "0.5"): (-0.335488, -0.318061), (3, "1.5"): (-0.371582, -0.351580), (3, "sqrt"): (-0.382168, -0.355187),
          (4, "0.5"): (-0.202972, -0.191702), (4, "1.5"): (-0.208048, -0.191652), (4, "sqrt"): (-0.221163, -0.189150),
          (6, "0.5"): (-0.082842, -0.078032), (6, "1.5"): (-0.044874, -0.033249), (6, "sqrt"): (-0.035386, 0.008031),
          (8, "0.5"): (-0.033799, -0.031530), (8, "1.5"): (0.031482, 0.040169), (8, "sqrt"): (0.082513, 0.138269)}

# Q16(s), highest power first (Proposition 4.2); its root near 1.6526 is sqrt(t_A)
Q16 = [3, 0, 121, 0, 1066, 0, -2836, 0, -18624, 0, 20992, 0, 181248, 0, -425984, 0, 262144]

# Table 5: box in x, y, t; L_0; delta
SLABS = [((-3, -0.575), (0.5, 3), (3, 4), 20, 0.1006), ((-3, -0.495), (0.5, 3), (3, 4), 20, 0.0206),
         ((-3, -0.355), (0.5, 3), (4, 5), 20, 0.1010), ((-3, -0.274), (0.5, 3), (4, 5), 20, 0.0200),
         ((-3, -0.229), (0.5, 3), (5, 6), 20, 0.1007), ((-3, -0.149), (0.5, 3), (5, 6), 20, 0.0207),
         ((-3, -0.183), (0.5, 3), (6, 7), 20, 0.1002), ((-3, -0.103), (0.5, 3), (6, 7), 20, 0.0202),
         ((-3, -0.154), (0.5, 3), (7, 10), 20, 0.1005), ((-3, -0.074), (0.5, 3), (7, 10), 20, 0.0205),
         ((-3, -0.02), (1, 3), (7, 10), 20, 0.0196), ((-3, -0.6), (0.5, 3), (3, 10), 10, 0.1256)]

PAPER = {"t_A printed": 2.7311222782381144, "t_star printed": 2.6980269405211303,
         "worked value (0.37, 1.3, 2.7, j=6)": -2.87748268961,
         "thresholds at (0.1, sqrt 10, 10)": [152.113883008, 231.091767571],
         "slice edges at t=3": {"sqrt3": [-0.3821684822419167, -0.0650646510788456], "3/2": [-0.37158172515020627, -0.008268340671784679]},
         "meron share -2B at t=2,3,4,6,8": [1.2614, 0.9265, 0.7334, 0.5183, 0.4010],
         "family q=l+1 edges at (12, 2)": {"12": 0.2075, "24": 0.1458, "48": 0.0905, "96": 0.0513, "200": 0.0264, "400": 0.0137, "1000": 0.0056, "2000": 0.0028},
         "cut-off edges at (12, 2.75)": {"12": 0.1825, "24": 0.1825, "48": 0.1706, "96": 0.0969, "192": 0.0519}}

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
    return o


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
# the builder
EPS = np.zeros((3, 3, 3))
for _a, _b, _c in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
    EPS[_a, _b, _c] = 1.0; EPS[_a, _c, _b] = -1.0
LC = [-EPS[a] for a in range(3)]                    # (LC[a] v) = e_a x v, so [LC[a], LC[b]] = eps_abc LC[c]
I3 = np.eye(3)
SGEN = 1j*LC[0]                                     # hermitian generator of the rotation about axis 0 on C^3
E0 = np.array([1, 0, 0], complex)
UP = np.array([0, 1, 1j])/np.sqrt(2); UM = np.array([0, 1, -1j])/np.sqrt(2)          # charges +1, -1
U3 = np.stack([E0, UP, UM], 1); CH = np.array([0, 1, -1])                            # columns of U3: charges 0, +1, -1
TYPE_OF = [(int(CH[a // 3]), int(CH[a % 3])) for a in range(9)]                       # type index -> (c_f, c_l)


def berger(t):
    return (2.0 - t)/np.sqrt(t), np.sqrt(t)


def lam_tw(j, x, y, t):
    """The twist's eigenvalue on the circle-symmetric family (Proposition 3.2)."""
    return (x + (j + 2)/np.sqrt(t))**2 + 2*np.sqrt(t)*x - y*y


def lam_berger(j, t):
    """The twist's eigenvalue on the Berger path."""
    return (j*(j + 2) - 2*(t - 3)*j - 2*(t - 2)*(t + 4))/t


def field(x, y):
    return [np.array([x, 0, 0.0]), np.array([0, y, 0.0]), np.array([0, 0, y])]


def Ftilde(M, t):
    rt = np.sqrt(t)
    return [-2*rt*M[0] + np.cross(M[1], M[2]), -(2/rt)*M[1] + np.cross(M[2], M[0]), -(2/rt)*M[2] + np.cross(M[0], M[1])]


def YM(Mflat, t):
    return 0.5*sum(np.dot(f_, f_) for f_ in Ftilde(Mflat.reshape(3, 3), t))


def Jmats(l):
    d = int(round(2*l + 1)); m = l - np.arange(d)
    Jz = np.diag(m).astype(complex); Jp = np.zeros((d, d), complex)
    for k in range(1, d): Jp[k - 1, k] = np.sqrt(l*(l + 1) - m[k]*(m[k] + 1))
    return Jz, (Jp + Jp.conj().T)/2, (Jp - Jp.conj().T)/2j, m


def sector(l, x, y, t):
    """Sector of spin l = j/2, dense. Returns the Hessian H of (1/2)|F|^2, the gauge map G and the weights."""
    Jz, Jx, Jy, m = Jmats(l); d = len(m); rt = np.sqrt(t); M = field(x, y)
    E = [-2j*Jz/rt, -2j*Jx, -2j*Jy]
    adA = [sum(M[i][a]*LC[a] for a in range(3)) for i in range(3)]
    Nn = [np.kron(E[i], I3) + np.kron(np.eye(d), adA[i]) for i in range(3)]
    nc = 3*d; I = np.eye(nc)
    Cu = np.block([[-2*rt*I, -Nn[2], Nn[1]], [Nn[2], -(2/rt)*I, -Nn[0]], [-Nn[1], Nn[0], -(2/rt)*I]])
    Ft = Ftilde(M, t); adF = [sum(Ft[k][a]*LC[a] for a in range(3)) for k in range(3)]
    Rm = np.zeros((3*nc, 3*nc), complex)
    for i in range(3):
        for j in range(3):
            Rm[i*nc:(i + 1)*nc, j*nc:(j + 1)*nc] = np.kron(np.eye(d), -sum(EPS[k, i, j]*adF[k] for k in range(3)))
    H = Cu.conj().T @ Cu + Rm
    return 0.5*(H + H.conj().T), np.vstack(Nn), m


def sector_sp(l, x, y, t):
    """The same construction in sparse form."""
    d = int(round(2*l + 1)); m = l - np.arange(d); rt = np.sqrt(t); M = field(x, y)
    off = np.sqrt(np.maximum(l*(l + 1) - m[1:]*(m[1:] + 1), 0.0))
    Jp = sps.diags(off, 1, shape=(d, d)).astype(complex); Jz = sps.diags(m).astype(complex)
    E = [-2j*Jz/rt, -2j*(Jp + Jp.conj().T)/2, -2j*(Jp - Jp.conj().T)/2j]
    adA = [sum(M[i][a]*LC[a] for a in range(3)) for i in range(3)]
    Id = sps.identity(d, format="csr")
    Nn = [(sps.kron(E[i], I3) + sps.kron(Id, adA[i])).tocsr() for i in range(3)]
    I = sps.identity(3*d, format="csr")
    Cu = sps.bmat([[-2*rt*I, -Nn[2], Nn[1]], [Nn[2], -(2/rt)*I, -Nn[0]], [-Nn[1], Nn[0], -(2/rt)*I]]).tocsr()
    Ft = Ftilde(M, t); adF = [sum(Ft[k][a]*LC[a] for a in range(3)) for k in range(3)]
    Rm = sps.bmat([[sps.kron(Id, -sum(EPS[k, i, j]*adF[k] for k in range(3))) for j in range(3)] for i in range(3)]).tocsr()
    return (Cu.conj().T @ Cu + Rm).tocsr(), sps.vstack(Nn).tocsr(), m


def twist_states(l):
    d = int(round(2*l + 1)); mt = np.zeros(d); mt[0] = 1; mb = np.zeros(d); mb[-1] = 1
    return np.stack([np.kron(UP, np.kron(mt, UP)), np.kron(UM, np.kron(mb, UM))], 1)       # charges +(l+2), -(l+2)


def charge_op(l):
    Jz, _, _, m = Jmats(l); d = len(m)
    return np.kron(I3, np.kron(Jz, I3)) + np.kron(SGEN, np.eye(3*d)) + np.kron(I3, np.kron(np.eye(d), SGEN))


def blocks(l, x, y, t, alpha=1.0):
    """The charge blocks of H + alpha G G^*: B[qi, a, a'] with qi = q + l + 2 and a the type index of (c_f, c_l)."""
    H, G, m = sector_sp(l, x, y, t); d = len(m)
    A = (H + alpha*(G @ G.conj().T)).tocsr()
    U = sps.kron(U3, sps.kron(sps.identity(d), U3)).tocsr()
    Ac = (U.conj().T @ A @ U).tocoo()
    cf = np.repeat(CH, 3*d); mm = np.tile(np.repeat(m, 3), 3); cl = np.tile(CH, 3*d)
    qi = np.rint(mm + cf + cl + l + 2).astype(int); typ = 3*(cf % 3) + (cl % 3)
    scale = max(1.0, float(np.abs(Ac.data).max()))
    keep = np.abs(Ac.data) > 1e-11*scale
    r, c, v = Ac.row[keep], Ac.col[keep], Ac.data[keep]
    cross = qi[r] != qi[c]
    leak = float(np.abs(v[cross]).max())/scale if cross.any() else 0.0
    nq = int(round(2*l + 5)); B = np.zeros((nq, 9, 9), complex)
    np.add.at(B, (qi[r[~cross]], typ[r[~cross]], typ[c[~cross]]), v[~cross])
    present = np.zeros((nq, 9), bool); present[qi, typ] = True
    xs = np.full((nq, 9), np.nan); xs[qi, typ] = l - mm
    return B, present, xs, leak


def block_eigs(l, x, y, t, alpha=1.0):
    """Eigenvalues of every charge block (rows; missing entries nan), with the block data."""
    B, present, xs, leak = blocks(l, x, y, t, alpha)
    pad = 4*np.abs(np.einsum("qaa->qa", B)).max() + 100.0
    Bp = B.copy()
    for a in range(9): Bp[~present[:, a], a, a] = pad
    w = np.linalg.eigvalsh(Bp); nst = present.sum(1)
    for q_ in range(len(w)): w[q_, nst[q_]:] = np.nan
    return w, B, present, xs, leak


def gap_blocks(j, x, y, t, alpha=1.0):
    """Lowest eigenvalue of the non-twist blocks of H + alpha G G^* minus the twist's eigenvalue, and its charge."""
    l = j/2.0; w = block_eigs(l, x, y, t, alpha)[0]; g = w[1:-1, 0] - lam_tw(j, x, y, t); k = int(np.argmin(g))
    return float(g[k]), (k + 1) - l - 2


def slice_parts(l, x, y, t):
    H, G, m = sector(l, x, y, t)
    uu, ss, vh = np.linalg.svd(G, full_matrices=True); r = int((ss > 1e-9*max(1.0, ss[0])).sum())
    return H, G, uu[:, :r], uu[:, r:]


def slice_eigs(l, x, y, t):
    H, G, Q, P = slice_parts(l, x, y, t)
    return np.linalg.eigvalsh(P.conj().T @ H @ P)


def _complement(T):
    q, _ = np.linalg.qr(T, mode="complete"); return q[:, T.shape[1]:]


def gap_slice(j, x, y, t):
    """Lowest gauge-orthogonal eigenvalue outside the twist pair minus the twist's eigenvalue."""
    l = j/2.0; H, G, Q, P = slice_parts(l, x, y, t); T = twist_states(l)
    Bm = P @ _complement(P.conj().T @ T)
    return float(np.linalg.eigvalsh(Bm.conj().T @ H @ Bm)[0] - lam_tw(j, x, y, t))


def Xops(l, x, y, t):
    """The covariant derivatives X_i = e_i + Omega_i of the Weitzenbock identity, and the 9 x 9 matrices Omega_i."""
    Jz, Jx, Jy, m = Jmats(l); d = len(m); rt = np.sqrt(t); s = [rt, 1.0, 1.0]; M = field(x, y)
    c = np.zeros((3, 3, 3))
    for i in range(3):
        for j in range(3):
            for k in range(3): c[i, j, k] = 2*EPS[i, j, k]*s[k]/(s[i]*s[j])
    E = [-2j*Jz/rt, -2j*Jx, -2j*Jy]; Om9, X = [], []
    for i in range(3):
        adA = sum(M[i][a]*LC[a] for a in range(3))
        Gi = np.array([[0.5*(c[i, a, b] - c[a, b, i] + c[b, i, a]) for b in range(3)] for a in range(3)])       # Christoffel symbols
        Om9.append(np.kron(I3, adA) - np.kron(Gi, I3))
        X.append(np.kron(I3, np.kron(E[i], I3)) + np.kron(I3, np.kron(np.eye(d), adA)) - np.kron(Gi, np.eye(3*d)))
    return X, Om9


def R0_of(l, x, y, t):
    H, G, m = sector(l, x, y, t); X, Om9 = Xops(l, x, y, t)
    return H + G @ G.conj().T - sum(Xi.conj().T @ Xi for Xi in X), Om9, X, H, G


def _spread(R9, d):
    """I_weight (x) R9 in the ordering (frame, weight, Lie)."""
    return np.einsum("ibjc,mn->imbjnc", R9.reshape(3, 3, 3, 3), np.eye(d)).reshape(9*d, 9*d)


# ------------------------------------------------------------------------------------------------


# ------------------------------------------------------------------------------------------------
# helpers on top of the builder
def phi_A(x, y, t, J=12, jmin=0):
    """Smallest gap between a non-twist block of H + GG^* and the twist over the sectors jmin..J, with its (j, q)."""
    best = (np.inf, None, None)
    for j in range(jmin, J + 1):
        g, q = gap_blocks(j, x, y, t)
        if g < best[0]: best = (g, j, q)
    return best


def phi_S(x, y, t, J=12):
    """The same for the gauge-orthogonal spectrum."""
    return min(gap_slice(j, x, y, t) for j in range(J + 1))


def block_gap(j, q, x, y, t):
    """Lowest eigenvalue of the single block (j, q) minus the twist's eigenvalue."""
    l = j/2.0; w = block_eigs(l, x, y, t)[0]
    return float(w[int(round(q + l + 2)), 0] - lam_tw(j, x, y, t))


def same_block(a, b):
    """(j, q) equal up to the mirror q -> -q."""
    return int(a[0]) == int(b[0]) and abs(abs(float(a[1])) - abs(float(b[1]))) < 1e-9


def root(f, a, b, xtol=1e-12):
    """brentq, or nan if the ends do not bracket a sign change."""
    fa, fb = f(a), f(b)
    if not (np.isfinite(fa) and np.isfinite(fb)) or fa*fb > 0: return float("nan")
    return float(brentq(f, a, b, xtol=xtol, rtol=1e-15, maxiter=300))


def P_lo_coeffs(y, s):
    """The cubic P_lo of Proposition 5.4 in x, highest power first."""
    return [2*(s**4 + 2*s*s), 2*(-3*s**3*y*y + 8*s**3 + 10*s), 2*(-4*s**6 - s**4*y*y - 8*s**4 - 2*s*s*y*y + 4*s*s + 8),
            2*(4*s**5*y*y + 3*s**3*y**4 - 8*s**3*y*y - 14*s*y*y)]


def r_1(y, t):
    """Smallest real root of P_lo."""
    r = np.roots(P_lo_coeffs(y, np.sqrt(t))); r = r[np.abs(r.imag) < 1e-9*max(1.0, np.abs(r).max())].real
    return float(r.min())


def x_meron(t):
    return (3*np.sqrt(t) + 4/np.sqrt(t) - np.sqrt(9*t + 16))/2


def y_meron(t):
    return np.sqrt(2 - np.sqrt(t)*x_meron(t))


def sector_mp(j, x, y, s):
    """H + GG^* of the sector j in mpmath numbers (object arrays), by the same construction as sector()."""
    l = mp.mpf(j)/2; d = j + 1; m = [l - k for k in range(d)]; z = mp.mpf(0); o = mp.mpf(1); I = mp.mpc(0, 1)

    def eye(n):
        A = np.full((n, n), z, dtype=object)
        for k in range(n): A[k, k] = o
        return A

    def dag(A):
        return np.array([[mp.conj(v) for v in row] for row in A.T], dtype=object)

    Jz = np.full((d, d), z, dtype=object); Jp = np.full((d, d), z, dtype=object)
    for k in range(d): Jz[k, k] = m[k]
    for k in range(1, d): Jp[k - 1, k] = mp.sqrt(l*(l + 1) - m[k]*(m[k] + 1))
    Jx = (Jp + Jp.T)/2; Jy = (Jp - Jp.T)/(2*I)
    Em = [(-2*I/s)*Jz, (-2*I)*Jx, (-2*I)*Jy]
    eps = np.array(EPS, dtype=int).astype(object); lc = [-eps[a] for a in range(3)]
    M = [[x, z, z], [z, y, z], [z, z, y]]
    cross = lambda u, v: [u[1]*v[2] - u[2]*v[1], u[2]*v[0] - u[0]*v[2], u[0]*v[1] - u[1]*v[0]]
    adA = [sum(M[i][a]*lc[a] for a in range(3)) for i in range(3)]
    Id = eye(d); In = eye(3*d)
    Nn = [np.kron(Em[i], eye(3)) + np.kron(Id, adA[i]) for i in range(3)]
    Cu = np.block([[-2*s*In, -Nn[2], Nn[1]], [Nn[2], -(2/s)*In, -Nn[0]], [-Nn[1], Nn[0], -(2/s)*In]])
    c12 = cross(M[1], M[2]); c20 = cross(M[2], M[0]); c01 = cross(M[0], M[1])
    Ft = [[-2*s*M[0][a] + c12[a] for a in range(3)], [-(2/s)*M[1][a] + c20[a] for a in range(3)], [-(2/s)*M[2][a] + c01[a] for a in range(3)]]
    adF = [sum(Ft[k][a]*lc[a] for a in range(3)) for k in range(3)]
    Rm = np.block([[np.kron(Id, -sum(int(EPS[k, i, jj])*adF[k] for k in range(3))) for jj in range(3)] for i in range(3)])
    G = np.vstack(Nn)
    return dag(Cu) @ Cu + Rm + G @ dag(G), m, eye, dag


def block_mp(j, q, x, y, s):
    """The charge block q of H + GG^* in mpmath numbers."""
    A, m, eye, dag = sector_mp(j, x, y, s); d = j + 1; r2 = mp.sqrt(2); I = mp.mpc(0, 1); z = mp.mpf(0); o = mp.mpf(1)
    u3 = np.array([[o, z, z], [z, 1/r2, 1/r2], [z, I/r2, -I/r2]], dtype=object)          # columns: charges 0, +1, -1
    U = np.kron(u3, np.kron(eye(d), u3))
    idx = [(f, k, c) for f in range(3) for k in range(d) for c in range(3)]
    sel = [n for n, (f, k, c) in enumerate(idx) if m[k] + int(CH[f]) + int(CH[c]) == q]
    Us = U[:, sel]
    return mp.matrix((dag(Us) @ (A @ Us)).tolist())


def det_gap_mp(j, q, x, y, s):
    """det(B_{j,q} - lambda_j) at mpmath precision."""
    B = block_mp(j, q, x, y, s); lam = (x + (j + 2)/s)**2 + 2*s*x - y*y
    return mp.det(B - lam*mp.eye(B.rows))


# ------------------------------------------------------------------------------------------------
def part_A(rec, args):
    rec.head("Part A. Setting, rows and the twist (Sections 2 and 3)")
    rng = np.random.default_rng(11); n = 12 if args.quick else 40
    r_tw = r_g = r_spec = leak = 0.0; sizes_ok = True; ones_ok = True
    for _ in range(n):
        j = int(rng.integers(0, 9)); l = j/2.0
        x, y, t = rng.uniform(-3, 3), rng.uniform(0.2, 3), rng.uniform(0.5, 12)
        H, G, m = sector(l, x, y, t); T = twist_states(l); lam = lam_tw(j, x, y, t); sc = max(1.0, np.abs(H).max())
        r_tw = max(r_tw, np.abs(H @ T - lam*T).max()/sc); r_g = max(r_g, np.abs(G.conj().T @ T).max()/sc)
        w, B, present, xs, lk = block_eigs(l, x, y, t)
        full = np.linalg.eigvalsh(H + G @ G.conj().T); here = np.sort(w[~np.isnan(w)])
        nst = present.sum(1); sizes_ok &= bool(nst.max() <= 9 and nst.sum() == 9*len(m) and len(here) == len(full))
        if len(here) == len(full): r_spec = max(r_spec, np.abs(here - full).max()/sc)
        leak = max(leak, lk)
        ones_ok &= bool(nst[0] == 1 and nst[-1] == 1 and abs(w[0, 0] - lam) <= 1e-10*sc and abs(w[-1, 0] - lam) <= 1e-10*sc)
    rec.check("A1 twist: H b = lambda b with lambda = (x + (j+2)/sqrt t)^2 + 2 sqrt t x - y^2 (Prop. 3.2), %d random points" % n, r_tw, tol=1e-12)
    rec.check("A2 twist is gauge-orthogonal: G^* b = 0 (Prop. 3.1)", r_g, tol=1e-12)
    rec.check("A3 the charge q = m + c_f + c_l is conserved by H + GG^* (Lemma 2.3)", leak, tol=1e-11)
    rec.check("A4 the charge blocks carry the whole spectrum of H + GG^*", r_spec, tol=1e-10)
    rec.check("A5 every block has at most 9 states", ok=sizes_ok)
    rec.check("A6 the blocks of charge +-(l+2) are 1 x 1 with entry lambda", ok=ones_ok)
    x, y, t = -0.7, 1.1, 4.3; X, Om9 = Xops(1.0, x, y, t); U9 = np.kron(U3, U3); W = U9.conj().T @ Om9[0] @ U9
    wform = np.array([cf*(t - 2)/np.sqrt(t) - cl*x for (cf, cl) in TYPE_OF])
    rec.check("A7 Omega_0 is diagonal in the charge basis", np.abs(W - np.diag(np.diag(W))).max(), tol=1e-13)
    rec.check("A8 its entries are i w_a with w_a = c_f (t-2)/sqrt t - c_l x (Lemma 2.3)", np.abs(np.diag(W)/1j - wform).max(), tol=1e-13)
    R9 = R0_of(0.0, x, y, t)[0]; l = 1.5; j = 3; R0, Om9, X, H, G = R0_of(l, x, y, t); d = int(2*l + 1)
    rec.check("A9 H + GG^* - sum X_i^* X_i is one constant 9 x 9 matrix R_0 in every sector (Lemma 2.2)", np.abs(R0 - _spread(R9, d)).max(), tol=1e-11)
    ric = np.einsum("ibjb->ij", R9.reshape(3, 3, 3, 3))/3
    rec.check("A10 the trace of R_0 over the Lie index is Ric = diag(2t, 4-2t, 4-2t)", np.abs(ric - np.diag([2*t, 4 - 2*t, 4 - 2*t])).max(), tol=1e-12)
    T = twist_states(l)[:, 0]; kap = (t - 2)/np.sqrt(t) - x - j/np.sqrt(t); Bf = y*y - 2*np.sqrt(t)*x
    rec.check("A11 X_0 b = i kappa b with kappa = (t-2)/sqrt t - x - j/sqrt t (Prop. 3.4)", np.abs(X[0] @ T - 1j*kap*T).max(), tol=1e-12)
    rec.check("A12 R_0 b = (Ric_perp - 2B) b with Ric_perp = 4 - 2t and B = y^2 - 2 sqrt t x", np.abs(R0 @ T - (4 - 2*t - 2*Bf)*T).max(), tol=1e-11)
    rec.check("A13 lambda = kappa^2 + (2j + t + y^2) + (Ric_perp - 2B)", kap**2 + (2*j + t + y*y) + (4 - 2*t - 2*Bf), lam_tw(j, x, y, t), tol=1e-12)


def _height(h, t):
    return float(np.sqrt(t)) if h == "sqrt" else float(h)


def part_B(rec, args):
    rec.head("Part B. The edge in the sectors j <= 12 (Section 4)")
    keys = sorted(TABLE1) if not args.quick else [k for k in sorted(TABLE1) if k[0] in (2, 3, 8)]
    dA = dS = 0.0; comp_ok = True; shape_ok = True; above = np.inf; rows = {}
    for (t, h) in keys:
        y = _height(h, t); refA, refS = TABLE1[(t, h)]
        xA = root(lambda x: phi_A(x, y, t)[0], refA - 0.05, refA + 0.05, 1e-11)
        xS = root(lambda x: phi_S(x, y, t), refS - 0.05, refS + 0.05, 1e-11)
        comp = phi_A(xA + 1e-7, y, t)[1:]
        want = (3, 0.5) if (t, h) == (2, "0.5") else ((2, 1.0) if (h == "0.5" and t >= 3) else (4, 0.0))
        comp_ok &= same_block(comp, want)
        shape_ok &= all(phi_A(xx, y, t)[0] > 0 for xx in (-3.0, -2.0, -1.2, xA - 0.02)) and all(phi_A(xx, y, t)[0] < 0 for xx in (xA + 0.02, xA + 0.2))
        dA = max(dA, abs(xA - refA)); dS = max(dS, abs(xS - refS)); above = min(above, xS - xA)
        rows["t=%g, y=%s" % (t, h)] = [xA, xS, [int(comp[0]), abs(float(comp[1]))]]
        rec.cache[("edge", t, h)] = xA
    rec.check("B1 Table 1, edge of H + GG^* in j <= 12 at %d points: largest |difference|" % len(keys), dA, tol=6e-7)
    rec.check("B2 Table 1, gauge-orthogonal edge at the same points: largest |difference|", dS, tol=6e-7)
    rec.check("B3 competitors: (3, 1/2) at (2, 0.5), (2, 1) at y = 0.5 for t >= 3, (4, 0) elsewhere", ok=comp_ok)
    rec.check("B4 phi_A > 0 at sampled x in [-3, edge) and < 0 just beyond", ok=shape_ok)
    rec.check("B5 the gauge-orthogonal edge lies above the edge of H + GG^* at every point", ok=above > 0, got=above)
    rec.note("edges (H + GG^*, gauge-orthogonal, competitor)", rows, show="%d rows in the receipt" % len(rows))
    tA = root(lambda t: phi_A(*berger(t), t)[0], 2.70, 2.76, 1e-13)
    tS = root(lambda t: phi_S(*berger(t), t), 2.68, 2.72, 1e-13)
    mp.mp.dps = 50
    sroot = mp.findroot(lambda s: mp.polyval(Q16, s), mp.mpf("1.6526")); tA_exact = sroot**2
    rec.check("B6 Q16 changes sign between s = 1.65261 and 1.65262", ok=bool(mp.polyval(Q16, mp.mpf("1.65261")) < 0 < mp.polyval(Q16, mp.mpf("1.65262"))))
    rec.note("t_A = (root of Q16)^2 to 30 digits", mp.nstr(tA_exact, 30))
    rec.check("B7 Berger crossing of the edge of H + GG^* in j <= 12 (double) against the root of Q16", tA, float(tA_exact), tol=1e-11)
    rec.check("B8 the printed t_A = 2.7311222782381144 against the root of Q16", PAPER["t_A printed"], float(tA_exact), tol=2e-15)
    rec.check("B9 Berger crossing of the gauge-orthogonal edge, t* = 2.69802694052", tS, PAPER["t_star printed"], tol=1e-10)
    d0 = abs(det_gap_mp(4, 0, (2 - sroot**2)/sroot, sroot, sroot)); s1 = sroot + mp.mpf("1e-10")
    d1 = abs(det_gap_mp(4, 0, (2 - s1**2)/s1, s1, s1))
    rec.check("B10 at s = root of Q16 the block (4, 0) built here has det(B - lambda_4) = 0 at 50 digits (Prop. 4.2): |det| relative to |det| at s + 1e-10", float(d0/d1), tol=1e-30)
    worst = 0.0
    for j in range(1, 9):
        for t in (2.2, 8.0/3, 2.755, 3.0, 5.0, 9.0):
            x, y = berger(t); l = j/2.0; w = block_eigs(l, x, y, t)[0]; mu = (j + 2)**2/t - 2*t
            worst = max(worst, float(np.nanmin(np.abs(w[int(round(2*l + 3))] - mu)))/max(1.0, abs(mu)))
    rec.check("B11 on the Berger path the block q = l+1 has the exact eigenvalue (j+2)^2/t - 2t (not stated in the paper), j = 1..8", worst, tol=1e-12)
    rec.check("B12 for j = 1 that level is 6 - 16/t above the twist: the block (1, 3/2) meets the twist at t = 8/3", block_gap(1, 1.5, *berger(8.0/3), 8.0/3), tol=1e-12)


def part_C(rec, args):
    rec.head("Part C. Bounds on the region (Section 5)")
    rng = np.random.default_rng(5); w1 = w2 = w3 = 0.0; n = 15 if args.quick else 60
    for _ in range(n):
        j = int(rng.integers(0, 13)); l = j/2.0; x, y, t = rng.uniform(-3, 3), rng.uniform(0.2, 3), rng.uniform(0.5, 12); rt = np.sqrt(t)
        H, G, m = sector(l, x, y, t); A = H + G @ G.conj().T; top = np.zeros(len(m)); top[0] = 1
        em = np.kron(UP, np.kron(top, UM)); e0 = np.kron(UP, np.kron(top, E0)); lam = lam_tw(j, x, y, t)
        f1 = -8*l*x/rt - 4*rt*x + 4*y*y - 8*x/rt; f2 = -4*l*x/rt - 2*rt*x - x*x + 3*y*y - 4*x/rt
        w1 = max(w1, abs((em.conj() @ A @ em).real - lam - f1)/max(1.0, abs(f1)))
        w2 = max(w2, abs((e0.conj() @ A @ e0).real - lam - f2)/max(1.0, abs(f2)))
        w3 = max(w3, abs(np.linalg.norm(G.conj().T @ em)**2 - y*y)/max(1.0, y*y))
    rec.check("C1 Thm 5.1 item 1: Rayleigh quotient of e_- (m = l, type (1,-1)) minus lambda, %d random points" % n, w1, tol=1e-12)
    rec.check("C2 Thm 5.1 item 2: Rayleigh quotient of e_0 (m = l, type (1,0)) minus lambda", w2, tol=1e-12)
    rec.check("C3 |G^* e_-|^2 = y^2", w3, tol=1e-12)
    x, y, t, j = 0.37, 1.3, 2.7, 6; H, G, m = sector(3.0, x, y, t); top = np.zeros(7); top[0] = 1; em = np.kron(UP, np.kron(top, UM))
    rec.check("C4 worked value at (x, y, t, j) = (0.37, 1.3, 2.7, 6)", float((em.conj() @ (H + G @ G.conj().T) @ em).real - lam_tw(j, x, y, t)), PAPER["worked value (0.37, 1.3, 2.7, j=6)"], tol=1e-10)
    x, y, t = 0.1, np.sqrt(10.0), 10.0; rt = np.sqrt(t)
    K1 = -8*x/rt; c1 = 4*y*y - 4*rt*x - 8*x/rt; K0 = -4*x/rt; c0 = 3*y*y - 2*rt*x - x*x - 4*x/rt
    rec.check("C5 worked example (0.1, sqrt 10, 10): K and constant of type (1,-1)", [round(K1, 12), round(c1, 10)], [-0.252982212813, 38.4821067231])
    rec.check("C6 threshold l > 152.113883008", -c1/K1, 152.113883008, tol=1e-9)
    rec.check("C7 K and constant of type (1,0)", [round(K0, 12), round(c0, 10)], [-0.126491106407, 29.2310533616])
    rec.check("C8 threshold l > 231.091767571", -c0/K0, 231.091767571, tol=1e-9)
    for jj, ref, tol in ((120, -0.58346, 6e-6), (200, -8.9498, 6e-5), (400, -34.100, 6e-4)):
        g, q = gap_blocks(jj, x, y, t)
        rec.check("C9 margin of the sector j = %d at (0.1, sqrt 10, 10)" % jj, g, ref, tol=tol, note="minimising charge %+g" % q)
        if jj == 120: rec.check("C10 the minimising charge at j = 120 is +-61", abs(q), 61.0, tol=1e-9)
    rec.check("C11 the same margin in the gauge-orthogonal spectrum at j = 120", gap_slice(120, x, y, t), -0.581, tol=6e-4)
    near = [(0.0, 2000, 7.7516, 6e-5), (0.01, 2000, -7.67, 6e-3), (0.01, 4000, -32.9, 6e-2)] + ([] if args.quick else [(0.0, 20000, 7.7752, 6e-5)])
    for xx, jj, ref, tol in near:
        rec.check("C12 margin at (t, y) = (10, sqrt 10), x = %g, j = %d" % (xx, jj), gap_blocks(jj, xx, y, t)[0], ref, tol=tol)
    dev = 0.0; below = True
    for (tt, yy, ref) in ((3, 0.5, -7.3308), (3, 3, -9.6691), (10, 0.5, -11.1941), (10, 3, -12.7947)):
        rlo = -(np.sqrt(tt) + 2/np.sqrt(tt)) - np.sqrt(5*tt + 3*yy*yy + 4)
        rec.check("C13 r_lo(t = %g, y = %g)" % (tt, yy), rlo, ref, tol=6e-5)
        H, G, m = sector(0.0, rlo, yy, tt); v = np.kron(E0, np.kron(np.ones(1), E0))
        dev = max(dev, abs((v.conj() @ H @ v).real - (4*tt + 2*yy*yy)), np.linalg.norm(G.conj().T @ v), abs(lam_tw(0, rlo, yy, tt) - (4*tt + 2*yy*yy)))
        below &= gap_slice(0, rlo - 0.05, yy, tt) < 0 and gap_blocks(0, rlo - 0.05, yy, tt)[0] < 0
    rec.check("C14 v = theta^0 (x) tau_0: G^* v = 0, Rayleigh quotient 4t + 2y^2, equal to lambda_0 at x = r_lo (Prop. 5.3)", dev, tol=1e-11)
    rec.check("C15 just below r_lo the twist is not the floor of sector 0, in either spectrum", ok=below)
    dd = 0.0; same = 0.0
    for _ in range(30):
        xx, yy, tt = rng.uniform(-8, 3), rng.uniform(0.2, 3), rng.uniform(1, 12); s = np.sqrt(tt)
        w, B, present, xs, lk = block_eigs(0.0, xx, yy, tt); lam = lam_tw(0, xx, yy, tt)
        dets = []
        for qi in (1, 3):
            sel = np.where(present[qi])[0]; Bq = B[qi][np.ix_(sel, sel)]
            dets.append(float(np.linalg.det(Bq - lam*np.eye(len(sel))).real)*s**3)
        ref = float(np.polyval(P_lo_coeffs(yy, s), xx)); sc = max(1.0, abs(ref))
        dd = max(dd, abs(dets[0] - ref)/sc); same = max(same, abs(dets[0] - dets[1])/sc)
    rec.check("C16 s^3 det(B_{0,-1} - lambda_0) equals the printed cubic P_lo (Prop. 5.4), 30 random points", dd, tol=1e-10)
    rec.check("C17 the block of charge +1 has the same determinant", same, tol=1e-10)
    lo_ok = True; lift = np.inf
    for (yy, tt, ref) in ((3, 3, -4.134033), (0.5, 3, -5.611733), (3, 10, -6.334165), (0.5, 10, -7.514047), (1.5, 6, -5.759238)):
        r = r_1(yy, tt); rec.check("C18 r_1(y = %g, t = %g)" % (yy, tt), r, ref, tol=6e-7)
        a = phi_A(r - 1e-6, yy, tt); b = phi_A(r + 1e-6, yy, tt)
        lo_ok &= bool(a[0] < 0 < b[0] and same_block(a[1:], (0, 1.0)))
        lift = min(lift, r + (np.sqrt(tt) + 2/np.sqrt(tt)) + np.sqrt(5*tt + 3*yy*yy + 4))
    rec.check("C19 at those points r_1 is the lower end of the region in j <= 12, set by the sector-0 block of charge +-1", ok=lo_ok)
    rec.note("smallest r_1 - r_lo at the five points", lift)


def part_D(rec, args):
    rec.head("Part D. Two slices, the slabs, the failure near t = 2, the near-top families (Section 5)")
    t = 3.0
    for name, y, xs, rnext, gref in (("sqrt 3", np.sqrt(3.0), -0.3821684822419167, -0.0650646510788456, 0.051), ("3/2", 1.5, -0.37158172515020627, -0.008268340671784679, 0.121)):
        rec.check("D1 slice t = 3, y = %s: the block (4, 0) meets the twist at the stated x*" % name, block_gap(4, 0, xs, y, t), tol=1e-11)
        rec.check("D2 y = %s: m(x* + 1e-3) = -0.0110" % name, block_gap(4, 0, xs + 1e-3, y, t), -0.0110, tol=6e-5)
        grid = np.linspace(-3.0, rnext - 1e-6, 120 if args.quick else 400); sg = []
        for xx in grid:
            w = block_eigs(2.0, xx, y, t)[0][4]; w = w[~np.isnan(w)]; sg.append(np.sign(np.prod(w - lam_tw(4, xx, y, t))))
        ch = [k for k in range(1, len(sg)) if sg[k] != sg[k - 1]]
        rec.check("D3 y = %s: det(B_{4,0} - lambda_4) changes sign once on [-3, r_next), across x*" % name, ok=bool(len(ch) == 1 and grid[ch[0] - 1] < xs < grid[ch[0]]), got=len(ch))
        w = block_eigs(2.0, rnext, y, t)[0][4]
        rec.check("D4 y = %s: the stated r_next is a zero of that determinant" % name, float(np.nanmin(np.abs(w - lam_tw(4, rnext, y, t)))), tol=1e-10)
        other = (np.inf, None)
        for xx in np.linspace(-3.0, xs + 0.02, 13 if args.quick else 41):
            for j in range(13):
                l = j/2.0; g = block_eigs(l, xx, y, t)[0][1:-1, 0] - lam_tw(j, xx, y, t)
                if j == 4: g[3] = np.inf                                   # leave out the block (4, 0)
                k = int(np.argmin(g))
                if g[k] < other[0]: other = (float(g[k]), (j, (k + 1) - l - 2, float(xx)))
        rec.check("D5 y = %s: smallest gap of every other block of j <= 12 on [-3, x* + 0.02]" % name, other[0], gref, tol=1.5e-3, note="at (j, q, x) = (%d, %+g, %.4f)" % other[1])
        g13 = min(phi_A(xx, y, t, J=40, jmin=13)[0] for xx in np.linspace(-3.0, xs + 0.02, 5 if args.quick else 9))
        rec.check("D6 y = %s: the sectors 13..40 keep a gap of at least 5.50 there" % name, ok=g13 >= 5.495, got=g13)
    rng = np.random.default_rng(3); worst = (np.inf, None); nr = 1 if args.quick else 3; count = 0
    for (xb, yb, tb, L0, dl) in SLABS + [((-3, -0.6), (0.5, 3), (3, 10), 20, 0.1256)]:
        pts = [(xb[1], yy, tt) for yy in yb for tt in tb] + [(xb[1], rng.uniform(*yb), rng.uniform(*tb)) for _ in range(nr)] + [(rng.uniform(*xb), rng.uniform(*yb), rng.uniform(*tb)) for _ in range(nr)]
        for (x, y, t) in pts:
            for j in sorted(set([2*L0, 2*L0 + 1, 2*L0 + 2, 60, 100, 250, 1000, 2500])):
                g = gap_blocks(j, x, y, t)[0]; count += 1
                if g < worst[0]: worst = (g, (x, y, t, j))
    rec.check("D7 slabs of Table 5 (Thm 5.7), sampled: every block of the sectors j >= 2 L_0 lies above the twist, %d sector spectra" % count, ok=worst[0] > 0, got=worst[0],
              note="smallest gap at (x, y, t, j) = (%.3f, %.3f, %.3f, %d)" % worst[1])
    x12 = root(lambda x: phi_A(x, 0.25, 2.0)[0], -0.70, -0.60, 1e-12)
    rec.check("D8 t = 2, y = 0.25: margin of the sector j = 200 at the edge of j <= 12 (paper: -0.423)", gap_blocks(200, x12, 0.25, 2.0)[0], -0.423, tol=6e-4, note="edge of j <= 12 at %.10f" % x12)
    x12 = root(lambda x: phi_A(x, 0.5, 2.0)[0], -0.66, -0.56, 1e-12)
    rec.check("D9 t = 2, y = 0.5: the same margin (paper: -0.0299)", gap_blocks(200, x12, 0.5, 2.0)[0], -0.0299, tol=6e-5)
    x12 = root(lambda x: phi_A(x, 0.25, 2.01)[0], -0.67, -0.58, 1e-12); xx = x12 - 5e-4
    rec.check("D10 (t, y) = (2.01, 0.25): edge of j <= 12", x12, -0.62410, tol=6e-6)
    rec.check("D11 there, at x = edge - 5e-4, phi_A over j <= 12 is still +0.0052", phi_A(xx, 0.25, 2.01)[0], 0.0052, tol=6e-5)
    rec.check("D12 but the block q = 8 of the sector j = 16 lies 0.00492 below the twist", block_gap(16, 8, xx, 0.25, 2.01), -0.00492, tol=6e-6)
    w = block_eigs(8.0, xx, 0.25, 2.01)[0][1:-1]
    rec.check("D13 two eigenvalues of that sector lie below the twist", int(np.sum(w[~np.isnan(w)] < lam_tw(16, xx, 0.25, 2.01) - 1e-10)), 2)
    rec.check("D14 gauge-orthogonal spectrum of j = 16 there: 0.00353 below", gap_slice(16, xx, 0.25, 2.01), -0.00353, tol=6e-6)
    x12 = root(lambda x: phi_A(x, 0.25, 2.001)[0], -0.69, -0.60, 1e-12)
    rec.check("D15 (t, y) = (2.001, 0.25): edge of j <= 12", x12, -0.64213, tol=6e-6)
    rec.check("D16 sector j = 58 at x = -0.64263", gap_blocks(58, -0.64263, 0.25, 2.001)[0], -0.2387, tol=6e-5)
    rec.check("D17 sector j = 58 at x = -0.64513", gap_blocks(58, -0.64513, 0.25, 2.001)[0], -0.2109, tol=6e-5)
    fam = PAPER["family q=l+1 edges at (12, 2)"]; dev = 0.0; got = {}
    for js, ref in fam.items():
        j = int(js)
        if args.quick and j > 400: continue
        e = root(lambda x: block_gap(j, j/2.0 + 1, x, 2.0, 12.0), ref - 0.004, ref + 0.004, 1e-10); got[js] = e
        dev = max(dev, abs(e - ref)) if np.isfinite(e) else np.inf
    rec.check("D18 Table 8: edge of the family q = l+1 at (t, y) = (12, 2), j = 12..2000", dev, tol=6e-5)
    rec.note("family edges", got)
    if not args.quick:
        for yy, ref in ((0.25, -0.68467), (0.5, -0.61843)):
            e = root(lambda x: block_gap(2000, 1000.0, x, yy, 2.0), ref - 0.01, ref + 0.01, 1e-10)
            rec.check("D19 family q = l at t = 2, j = 2000, y = %g" % yy, e, ref, tol=6e-6)
    ok = True; vals = {}
    for Js, ref in PAPER["cut-off edges at (12, 2.75)"].items():
        a = phi_A(ref - 1e-4, 2.75, 12.0, J=int(Js))[0]; b = phi_A(ref + 1e-4, 2.75, 12.0, J=int(Js))[0]; vals[Js] = [a, b]
        ok &= bool(a > 0 > b)
    rec.check("D20 Table 7: at (t, y) = (12, 2.75) the edge of the sectors j <= J lies within 1e-4 of the printed value, J = 12..192", ok=ok)


def part_E(rec, args):
    rec.head("Part E. The domain D = [-3, -1.5] x [0.5, 3] x [3, 10] (Section 6)")
    ys = np.linspace(0.5, 3, 6 if args.quick else 11); ts = np.linspace(3, 10, 8 if args.quick else 15); best = (np.inf, None)
    for x in (-3.0, -2.25, -1.5):
        for y in ys:
            for t in ts:
                g = phi_A(x, y, t)[0]
                if g < best[0]: best = (g, (x, float(y), float(t)))
    rec.check("E1 smallest phi_A (j <= 12) on a 3 x %d x %d grid of D (paper: 2.35)" % (len(ys), len(ts)), best[0], 2.35, tol=6e-3)
    rec.check("E2 it is attained at the corner (x, y, t) = (-1.5, 3, 3)", list(best[1]), [-1.5, 3.0, 3.0])
    gs = min(phi_S(x, y, t) for x in (-3.0, -2.25, -1.5) for y in (0.5, 1.75, 3.0) for t in (3.0, 6.5, 10.0))
    rec.check("E3 smallest phi_S on a 3 x 3 x 3 grid of D (paper: 2.69)", gs, 2.69, tol=6e-3)
    rng = np.random.default_rng(8); worst = (np.inf, None); count = 0
    pts = [(x, y, t) for x in (-3.0, -1.5) for y in (0.5, 3.0) for t in (3.0, 10.0)] + [(rng.uniform(-3, -1.5), rng.uniform(0.5, 3), rng.uniform(3, 10)) for _ in range(6 if args.quick else 24)]
    for (x, y, t) in pts:
        for j in list(range(13, 81, 7)) + [79, 80, 81, 100, 160, 250, 400, 1000, 2500]:
            g = gap_blocks(j, x, y, t)[0]; count += 1
            if g < worst[0]: worst = (g, (x, y, t, j))
    rec.check("E4 Thm 6.1, sampled: every block of the sectors 13..2500 lies above the twist in D, %d sector spectra" % count, ok=worst[0] > 0, got=worst[0],
              note="smallest gap at (x, y, t, j) = (%.3f, %.3f, %.3f, %d)" % worst[1])


def part_F(rec, args):
    rec.head("Part F. The squashed meron in closed form (the paper computes its coordinates numerically)")

    def grad(M, t):
        g = np.zeros(9)
        for k in range(9):
            z = np.array(M, dtype=complex); z[k] += 1e-30j; g[k] = YM(z, t).imag/1e-30
        return g

    gm = gf = 0.0; pos = True
    for t in (0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0):
        xm, ym = x_meron(t), y_meron(t); pos &= bool(xm > 0)
        gm = max(gm, np.abs(grad([xm, 0, 0, 0, ym, 0, 0, 0, ym], t)).max())
        gf = max(gf, np.abs(grad([2/np.sqrt(t), 0, 0, 0, 2.0, 0, 0, 0, 2.0], t)).max())
    rec.check("F1 x_m = (3 sqrt t + 4/sqrt t - sqrt(9t + 16))/2, y_m^2 = 2 - sqrt t x_m is a critical point of the energy: all nine components of the gradient, t = 0.5..12", gm, tol=1e-12)
    rec.check("F2 the flat field (2/sqrt t, 2) is the other critical point with y != 0", gf, tol=1e-12)
    rec.check("F3 x_m > 0 at every t tried", ok=pos)
    dev = 0.0; alg = 0.0
    for t, ref in zip((2, 3, 4, 6, 8), PAPER["meron share -2B at t=2,3,4,6,8"]):
        xm, ym = x_meron(t), y_meron(t); Bf = ym*ym - 2*np.sqrt(t)*xm
        dev = max(dev, abs(-2*Bf - ref)); alg = max(alg, abs(Bf + (xm - 2/np.sqrt(t))**2))
    rec.check("F4 field-strength share -2B on the meron at t = 2, 3, 4, 6, 8 (Rem. 3.6): largest |difference|", dev, tol=6e-5)
    rec.check("F5 on the meron B = -(x_m - 2/sqrt t)^2, so the share 2 (x_m - 2/sqrt t)^2 is positive at every t", alg, tol=1e-13)
    n = 0; tot = 0
    for t in (2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 12.0):
        for j in range(13):
            tot += 1; n += int(gap_slice(j, x_meron(t), y_meron(t), t) > 0)
    rec.check("F6 on the meron the twist is the lowest gauge-orthogonal eigenvalue of its sector at none of %d pairs (t, j <= 12)" % tot, n, 0)


# ------------------------------------------------------------------------------------------------
_SKIP = re.compile(r"(second|time|date|elapsed|runtime|wall|host|platform|version)", re.I)


def jdiff(a, b, path="", out=None, rtol=1e-9, skip=()):
    """Differences between two JSON values; numbers to a relative tolerance; timing keys and the keys in skip left out."""
    if out is None: out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if _SKIP.search(str(k)) or k in skip: continue
            if k not in a or k not in b: out.append("%s.%s on one side only" % (path, k))
            else: jdiff(a[k], b[k], path + "." + str(k), out, rtol, skip)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): out.append("%s: lengths %d and %d" % (path, len(a), len(b)))
        else:
            for i, (u, v) in enumerate(zip(a, b)): jdiff(u, v, "%s[%d]" % (path, i), out, rtol, skip)
    elif isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        if a != b: out.append("%s: %r and %r" % (path, a, b))
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if abs(a - b) > rtol*max(1.0, abs(a), abs(b)): out.append("%s: %r and %r" % (path, a, b))
    elif a != b: out.append("%s: %s and %s" % (path, str(a)[:60], str(b)[:60]))
    return out


def part_G(rec, args):
    import sympy as sp
    rec.head("Part G. The paper's receipts, polynomials and proof scripts (--repo)")
    R = os.path.join(args.repo, "research"); E = os.path.join(R, "edge-theorem-20261121"); F = os.path.join(R, "su2-floor-family-20261119")
    Pr = os.path.join(R, "edge-theorem-20261122-proofs"); Fg = os.path.join(R, "edge-paper-figures-20261122")
    rd = lambda *p: json.load(open(os.path.join(*p)))
    x, y, s, l = sp.symbols("x y s l"); loc = {"x": x, "y": y, "s": s, "l": l}
    step = 4 if args.quick else 1

    # G1 the edge polynomial
    P = sp.sympify(open(os.path.join(F, "edge_polynomial.srepr")).read()); P = sp.expand(P.xreplace({v: loc[v.name] for v in P.free_symbols}))
    lines = open(os.path.join(F, "edge_polynomial.txt")).read().split("\n")
    P1, P2 = [sp.expand(sp.sympify(lines[i + 1].strip(), locals=loc)) for i, L in enumerate(lines) if L.strip().startswith("degree (x,y,s)")][:2]
    shape = lambda p: [len(p.args)] + [int(sp.degree(p, v)) for v in (x, y, s)]
    rec.check("G1 edge polynomial P: terms and degrees in (x, y, s)", shape(P), [473, 12, 14, 28])
    rec.check("G2 factors P1 and P2: terms and degrees", [shape(P1), shape(P2)], [[61, 5, 6, 12], [113, 7, 8, 16]])
    rec.check("G3 P = -16384 P1 P2 exactly (Prop. 4.1)", ok=bool(sp.expand(P + 16384*P1*P2) == 0))
    rec.check("G4 P1 and P2 are even in y", ok=bool(sp.expand(P1 - P1.subs(y, -y)) == 0 and sp.expand(P2 - P2.subs(y, -y)) == 0))
    q16 = sum(c*s**(16 - k) for k, c in enumerate(Q16))
    rec.check("G5 P2 on the Berger path equals -32 (s-1)(s+1) Q16(s) exactly (Prop. 4.2)", ok=bool(sp.cancel(P2.subs({x: (2 - s**2)/s, y: s}) + 32*(s - 1)*(s + 1)*q16) == 0))
    mp.mp.dps = 50; worst = mp.mpf(0)
    for (xv, yv, sv) in (("-3/10", "11/10", "17/10"), ("1/5", "3/5", "23/10"), ("-11/10", "11/5", "19/10")):
        val = P.subs({x: sp.Rational(xv), y: sp.Rational(yv), s: sp.Rational(sv)}); ref = mp.mpf(int(val.p))/mp.mpf(int(val.q))
        xm, ym, sm = [mp.mpf(int(sp.Rational(v).p))/mp.mpf(int(sp.Rational(v).q)) for v in (xv, yv, sv)]
        worst = max(worst, abs(det_gap_mp(4, 0, xm, ym, sm)*sm**18/ref - 1))
    rec.check("G6 det(s^2 (B_{4,0} - lambda_4)) of the block built here equals P at three rational points, 50 digits", float(worst), tol=1e-40)

    # G2 the near-top families
    fams = rd(E, "wp1_top_family.json")["families"]

    def family(key):
        d = fams[key]; e = sp.Integer(sp.sympify(d["content"]))
        for f in d["factors"]: e = e*sp.sympify(f["expr"], locals=loc)**int(f["mult"])
        return sp.expand(e)

    Dp = family("q=l+1"); D0 = family("q=l")
    rec.check("G7 D_+ and D_0: degrees in (x, y, s, l)", [[int(sp.degree(Dp, v)) for v in (x, y, s, l)], [int(sp.degree(D0, v)) for v in (x, y, s, l)]], [[4, 4, 9, 3], [8, 10, 19, 6]])
    cp = -128*s*x*(s - 1)*(s + 1)*(s**2 - 2); c0 = -65536*s*x*(s - 1)*(s + 1)*(s**2 - 2)*(3*s**2 - 4)*(s*x - 2*s**2 + 2)*(s*x - s**2 + 2)
    rec.check("G8 leading coefficients in l: c_+ and c_0 as printed, both zero at t = 2", ok=bool(sp.expand(sp.Poly(Dp, l).LC() - cp) == 0 and sp.expand(sp.Poly(D0, l).LC() - c0) == 0))
    worst = mp.mpf(0)
    for (j, xv, yv, sv) in ((1, "-3/10", "11/10", "17/10"), (2, "1/5", "3/5", "23/10"), (3, "-11/10", "11/5", "19/10"), (7, "-2/5", "3/2", "21/10")):
        val = Dp.subs({x: sp.Rational(xv), y: sp.Rational(yv), s: sp.Rational(sv), l: sp.Rational(j, 2)}); ref = mp.mpf(int(val.p))/mp.mpf(int(val.q))
        xm, ym, sm = [mp.mpf(int(sp.Rational(v).p))/mp.mpf(int(sp.Rational(v).q)) for v in (xv, yv, sv)]
        worst = max(worst, abs(det_gap_mp(j, mp.mpf(j)/2 + 1, xm, ym, sm)*sm**6/ref - 1))
    rec.check("G9 s^6 det(B_{j,l+1} - lambda_j) of the blocks built here equals D_+ at l = j/2, j = 1, 2, 3, 7, 50 digits", float(worst), tol=1e-40)
    Dpb = sp.cancel(Dp.subs({x: (2 - s**2)/s, y: s})); lin = (l + 1)*s**2 - (2*l + 3)
    rec.check("G10 on the Berger path D_+ has the factor (l+1) s^2 - (2l+3) for symbolic l: the exact level of B11, crossing at t = 2(j+3)/(j+2)",
              ok=bool(sp.rem(sp.numer(sp.together(Dpb)), lin, l) == 0))
    b13 = rd(E, "wp1_block_polynomials.json")["blocks"]["j=1,q=1.5"]; f13 = sp.sympify(b13["factors"][-1]["expr"], locals=loc)
    rec.check("G11 the printed factor of B_{1,3/2} vanishes on the Berger path at t = 8/3", ok=bool(sp.simplify(f13.subs({x: (2 - s**2)/s, y: s}).subs(s, sp.sqrt(sp.Rational(8, 3)))) == 0))

    # G3 Test A
    TA = rd(E, "wp4_heldout.json"); pts = TA["points"][::step]
    okA = okC = okS = okL = True; dr = 0.0; m3 = np.inf
    for p in pts:
        t, yy, xm = p["t"], p["y"], p["x_meas"]
        a = phi_A(xm - 1e-7, yy, t); b = phi_A(xm + 1e-7, yy, t)
        okA &= bool(a[0] > 0 > b[0]); okC &= same_block(b[1:], p["competitor"])
        okS &= bool(phi_S(p["x_S"] - 1e-7, yy, t) > 0 > phi_S(p["x_S"] + 1e-7, yy, t))
        la = phi_A(p["x_lo"] - 1e-7, yy, t); lb = phi_A(p["x_lo"] + 1e-7, yy, t)
        okL &= bool(la[0] < 0 < lb[0] and same_block(la[1:], (0, 1.0))); dr = max(dr, abs(p["x_lo"] - r_1(yy, t)))
        m3 = min(m3, min(phi_A(xx, yy, t, J=79, jmin=13)[0] for xx in p["A3_points"]))
    rec.check("G12 Test A, %d points: every stored upper edge is a sign change of phi_A built here" % len(pts), ok=okA)
    rec.check("G13 Test A: stored competitors (up to the mirror)", ok=okC)
    rec.check("G14 Test A: every stored gauge-orthogonal edge is a sign change of phi_S", ok=okS)
    rec.check("G15 Test A: every stored lower end is a sign change set by the sector-0 block of charge +-1", ok=okL)
    rec.check("G16 Test A: lower end = r_1 (paper: to 8.2e-12)", dr, tol=1e-10)
    rec.check("G17 Test A, arm A3: smallest margin of the sectors 13..79 at the stored x, against the receipt (paper: +0.52 over the 48 points)", m3, min(p["A3_min_margin"] for p in pts), tol=1e-7)
    allA = TA["points"]
    rec.check("G18 Test A tallies: 48 points, 20 positive upper edges, 4 A1 failures", [len(allA), sum(1 for p in allA if p["x_meas"] > 0), len(TA["A1_failures"])], [48, 20, 4])

    # G4 Test B
    TB = rd(E, "wp4_general_fields.json"); scored = [p for p in TB["points"] if p.get("x_star") is not None]; pts = scored[::step]
    okE = okLo = True; diff_c = []; diff_l = []; fixed = {}
    for p in pts:
        t, yy, xs = p["t"], p["rho"], p["x_star"]
        a = phi_A(xs - 1e-7, yy, t); b = phi_A(xs + 1e-7, yy, t); okE &= bool(a[0] > 0 > b[0])
        if not same_block(b[1:], p["competitor"]):
            diff_c.append(p["draw"]); h = 1e-5; j, q = b[1], b[2]
            ev = lambda xx: block_gap(j, q, xx, yy, t) + lam_tw(j, xx, yy, t)
            fixed[p["draw"]] = abs((ev(xs + h) - ev(xs - h))/(lam_tw(j, xs + h, yy, t) - lam_tw(j, xs - h, yy, t)))
        la = phi_A(p["x_lo"] - 1e-7, yy, t); lb = phi_A(p["x_lo"] + 1e-7, yy, t); okLo &= bool(la[0] < 0 < lb[0])
        if not same_block(la[1:], p["x_lo_block"]): diff_l.append(p["draw"])
    rec.check("G19 Test B, %d scored points: every stored upper edge is a sign change of phi_A built here" % len(pts), ok=okE)
    rec.check("G20 Test B: every stored lower end is a sign change", ok=okLo)
    nf = sum(1 for p in scored if p["rho_s"] >= 0.5); neg = [p for p in scored if p["x_star"] <= 0]
    neu = [p for p in scored if p["competitor"][1] == 0]; chg = [p for p in scored if p["competitor"][1] != 0]
    rec.check("G21 Test B tallies from the receipt: 193 scored; B-S fails at 129, at 70 of 76 with x* <= 0, at 5 of 61 neutral and 124 of 132 charged",
              [len(scored), nf, sum(1 for p in neg if p["rho_s"] >= 0.5), len(neg), sum(1 for p in neu if p["rho_s"] >= 0.5), len(neu), sum(1 for p in chg if p["rho_s"] >= 0.5), len(chg)],
              [193, 129, 70, 76, 5, 61, 124, 132])
    if not args.quick:
        rec.check("G22 Test B: the block that vanishes at the stored edge is the stored competitor at every draw but 159", diff_c, [159])
        rec.check("G23 Test B: the block that vanishes at the stored lower end is the stored one at every draw but 159", diff_l, [159])
        p = [q_ for q_ in scored if q_["draw"] == 159][0]
        rec.note("draw 159 (t = %.4f, y = %.4f, near the round sphere)" % (p["t"], p["rho"]),
                 {"stored competitor": p["competitor"], "stored slope ratio": p["rho_s"], "slope ratio of the block that vanishes at the edge": fixed.get(159),
                  "stored lower-end block": p["x_lo_block"], "B-S failures with that ratio": nf + int(fixed.get(159, 0) >= 0.5) - int(p["rho_s"] >= 0.5)})

    # G5 the competitor map, G6 the region, G7 the slab margins
    CM = rd(E, "wp1_competitor_map.json"); grid = CM["grid"]; items = (list(grid.values()) if isinstance(grid, dict) else list(grid))
    ok = True
    for g in items[::step]:
        a = phi_A(g["edge_x"] - 1e-7, g["y"], g["t"]); b = phi_A(g["edge_x"] + 1e-7, g["y"], g["t"])
        ok &= bool(a[0] > 0 > b[0] and same_block(b[1:], g["competitor"]))
    rec.check("G24 competitor map, %d of 132 points: stored edge is a sign change with the stored competitor" % len(items[::step]), ok=ok)
    rec.check("G25 competitor map: B_{4,0} sets the edge at 77 points; 58 edges are positive", [sum(1 for g in items if same_block(g["competitor"], (4, 0))), sum(1 for g in items if g["edge_x"] > 0)], [77, 58])
    rows = rd(Fg, "region_j12.json")["rows"][::(20 if args.quick else 3)]; ok = True; dr = 0.0
    for r in rows:
        ok &= len(r["changes"]) == 2
        for c in r["changes"]:
            a = phi_A(c["x"] - 1e-7, r["y"], r["t"])[0]; b = phi_A(c["x"] + 1e-7, r["y"], r["t"])[0]
            ok &= bool(a < 0 < b) if c["dir"] == "up" else bool(a > 0 > b)
        dr = max(dr, abs(r["changes"][0]["x"] - r_1(r["y"], r["t"])))
    rec.check("G26 region receipt, %d of 300 pairs: two sign changes, both reproduced" % len(rows), ok=ok)
    rec.check("G27 region receipt: the lower end equals r_1", dr, tol=1e-9)
    dev = 0.0; last = None
    for (xb, yb, tb, L0, dl) in SLABS:
        d = min(min(g["edge_x"], 0.0) for g in items if tb[0] <= g["t"] <= tb[1] and yb[0] <= g["y"] <= yb[1]) - xb[1]
        if xb[1] == -0.02: last = d
        else: dev = max(dev, abs(d - dl))
    rec.check("G28 Table 5: delta recomputed from the competitor map for the 11 boxes other than [-3, -0.02] x [1, 3] x [7, 10]", dev, tol=6e-5)
    rec.check("G29 for that box the competitor map (y step 0.25) gives delta = 0.0189, from the edge -0.001084 at (t, y) = (7, 1.75); the printed 0.0196 is from the y step 0.5 grid", last, 0.0189, tol=6e-5)
    slabs = sorted(f for f in os.listdir(E) if f.startswith("wp2_interval_proof_") and f.endswith(".json"))
    rec.check("G30 the 13 slab receipts report all_proved", [len(slabs), all(rd(E, f)["all_proved"] for f in slabs)], [13, True])

    # G8 reruns of the paper's proof scripts
    if args.no_rerun: print("       reruns skipped (--no-rerun)"); return
    tmp = tempfile.mkdtemp(prefix="by_enough_rerun_"); env = dict(os.environ, OMP_NUM_THREADS="1")
    jobs = [("ricci_su2_weitzenbock_family_symbolic.py", ["weitzenbock_family.json"], "weitzenbock_family.json", os.path.join(Pr, "weitzenbock_family.json"), ()),
            ("ricci_su2_lower_edge_closed_form.py", ["lower_edge_closed_form.json"], "lower_edge_closed_form.json", os.path.join(Pr, "lower_edge_closed_form.json"), ()),
            ("ricci_su2_direct_rayleigh.py", ["direct_rayleigh.json", "6"], "direct_rayleigh.json", os.path.join(Pr, "direct_rayleigh.json"), ()),
            ("ricci_su2_gershgorin_lemma_symbolic.py", ["gershgorin_lemma.json"], "gershgorin_lemma.json", os.path.join(Pr, "gershgorin_lemma.json"), ()),
            ("ricci_su2_rows_transcription_check.py", ["rows_transcription.json"], "rows_transcription.json", os.path.join(Pr, "rows_transcription.json"), ()),
            ("ricci_su2_family_large_j.py", ["family_large_j.json", "40", "20", "-3", "-1.5", "0.5", "3", "3", "10"], "family_large_j.json", os.path.join(F, "family_large_j.json"), ()),
            ("ricci_su2_family_cert_rounding_bound.py", ["rounding_bound.json", "60"], "rounding_bound.json", os.path.join(Pr, "rounding_bound.json"), ("sample_directed_vs_nearest",)),
            ("edge_wp3_slice_iff.py", ["wp3"], os.path.join("wp3", "wp3_slice_iff.json"), os.path.join(E, "wp3_slice_iff.json"), ())]
    if args.quick: jobs = jobs[1:3]
    for script, argv, new, old, skip in jobs:
        t1 = time.time(); argv = [os.path.join(tmp, argv[0])] + argv[1:]
        rc = subprocess.call([sys.executable, os.path.join("scripts", script)] + argv, cwd=args.repo, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
        newp = os.path.join(tmp, new)
        d = jdiff(json.load(open(newp)), json.load(open(old)), skip=skip) if (rc == 0 and os.path.exists(newp)) else ["no receipt"]
        rec.check("G31 rerun of %s: exit 0 and the receipt equals the committed one%s" % (script, " (its random demonstration sample left out)" if skip else ""),
                  ok=bool(rc == 0 and not d), got=len(d), note="%.0f s%s" % (time.time() - t1, ("; first difference: " + d[0][:120]) if d else ""))


def main():
    ap = argparse.ArgumentParser(description="Recomputation of 'By Enough, But Not Too Much' (v1.1)")
    ap.add_argument("--quick", action="store_true", help="smaller samples")
    ap.add_argument("--repo", default=None, help="folder holding scripts/ and research/ of the paper's code and data (enables Part G)")
    ap.add_argument("--no-rerun", action="store_true", help="in Part G, do not run the archive's scripts")
    ap.add_argument("--only", choices=list("ABCDEFG"), default=None, help="run one part only")
    ap.add_argument("--out", default="by_enough_check_receipt.json", help="where to write the receipt")
    args = ap.parse_args()
    if args.repo: args.repo = os.path.abspath(args.repo)
    rec = Rec()
    print("by_enough_check.py %s  --  'By Enough, But Not Too Much', version 1.1" % VERSION)
    print("python %s, numpy %s, scipy %s, mpmath %s" % (sys.version.split()[0], np.__version__, scipy.__version__, mp.__version__))
    print("options: %s" % vars(args))
    for name, fun in [("A", part_A), ("B", part_B), ("C", part_C), ("D", part_D), ("E", part_E), ("F", part_F)]:
        if args.only in (None, name): fun(rec, args)
    if args.only in (None, "G"):
        if args.repo: part_G(rec, args)
        elif args.only == "G": print("Part G needs --repo PATH")
    npass = sum(1 for c in rec.checks if c["ok"]); nfail = len(rec.checks) - npass
    rec.head("Summary")
    print("%d gates: %d passed, %d failed" % (len(rec.checks), npass, nfail))
    for c in rec.checks:
        if not c["ok"]: print("   FAILED: %s" % c["name"])
    for line in NOT_COVERED: print("   not covered: %s" % line)
    if not args.repo: print("   Part G (the paper's receipts, polynomials and proof scripts) was not run: no --repo")
    receipt = {"script": "by_enough_check.py", "version": VERSION, "paper": "By Enough, But Not Too Much, v1.1",
               "not_covered": NOT_COVERED, "reference_numbers": PAPER, "python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
               "mpmath": mp.__version__, "options": vars(args), "script_sha256": _sha256(os.path.abspath(__file__)), "runtime_seconds": round(time.time() - rec.t0, 1),
               "gates": len(rec.checks), "passed": npass, "failed": nfail, "checks": rec.checks, "values": rec.values}
    with open(args.out, "w") as f: json.dump(_js(receipt), f, indent=1)
    print("receipt written to %s" % args.out)
    sys.exit(0 if nfail == 0 else 1)


if __name__ == "__main__":
    main()
