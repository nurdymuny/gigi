#!/usr/bin/env python3
"""
floor_theorem_check.py

Recomputation of the numbers and statements in

    B. R. Davis, "The Floor Theorem for the Yang-Mills Hessian at the Berger Field:
    A Floor Law Across the Berger Spheres", version 3.3 (2026), doi:10.5281/zenodo.24471504

Parts A to E are built here from the definitions in Section 2 of the paper and import nothing from the
paper's repository:
  * the Hessian of E = (1/2)|F|^2 at a left-invariant field M = (x tau_0, y tau_1, y tau_2) on the Berger
    sphere (t, 1, 1), in the Peter-Weyl sector of spin l = j/2, assembled as (curl_A)^* (curl_A) + (F-term);
  * the gauge map G xi = (e_i xi + [M_i, xi])_i;
  * the charge q = m + c_f + c_l of the rotation about the long axis, and the charge blocks of H + G G^*.
Part F is optional (--repo PATH, the folder that holds scripts/ and research/). It reads the committed
receipts and reruns some of the paper's own certificates. That part is a reproduction of the paper's code,
not an independent check.

Parts
  A  the builder: derivative checks, charge conservation, the twist
  B  exact statements of Sections 3 to 6 and 8 (spin-0 spectra, Weitzenbock term, Landau identities,
     the tail bounds, the Poincare sphere, the round sphere)
  C  Theorem A (the floor law on 2.75 <= t <= 10): a scan of every block, the Gershgorin quantity, t_A, t^*
  D  a second exact level of H + G G^*: (j+2)^2/t - 2t in the blocks q = +-(l+1)   (not in the paper)
  E  Section 7: the family, the edges, the box D of Theorem 7.3
  F  the committed receipts and reruns of the paper's certificates   (needs --repo)

Conventions: frame [e_a, e_b] = 2 eps_abc e_c; orthonormal frame (e_0/sqrt t, e_1, e_2); Lie brackets
[tau_a, tau_b] = eps_abc tau_c; fields ordered (frame, weight m, Lie index); eigenvalues are those of H with
<b, H b> = Q(b) of equation (1), against the L2 mass. The Berger field is x = (2 - t)/sqrt t, y = sqrt t.

Usage
  python floor_theorem_check.py                       Parts A to E (about 10 minutes)
  python floor_theorem_check.py --quick               coarser grids (about 2 minutes)
  python floor_theorem_check.py --repo PATH           also Part F
  python floor_theorem_check.py --only C              one part: A, B, C, D, E or F
  python floor_theorem_check.py --cert-sectors 0,4    the sectors of the block certificate that Part F reruns
  python floor_theorem_check.py --out FILE.json       where to write the receipt
Needs numpy and scipy. sympy and mpmath are used where present (Part F needs both).
Exit code 0 if and only if no gate fails.
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import sys
import time

import numpy as np
import scipy
import scipy.sparse as sps
from scipy.optimize import brentq

VERSION = "1.0 (2026-12-03)"

NOT_COVERED = [
    "Theorem 6.7, sectors j <= 99: only the sectors named by --cert-sectors are rerun in Part F; the scan in Part C is double precision",
    "Theorem 7.3, sectors j < 80: the mean-value interval certificate on D is not rerun; Part E samples D in double precision",
    "the symbolic proofs (the Weitzenbock identity in U(su(2)), the charge-block rows, the floor formula symbolic in j and t): checked here numerically at sample points",
    "the 200-bit inertia certificates of Theorems 5.2 and 6.4 (Table 1): Part B checks the gaps in double precision",
    "Proposition 7.2 (the edge polynomial and its factorisation)",
    "Table 2 (the lattice comparison) and the observations on the flow, the resting fields, the squashed meron and SU(3)",
]

PAPER = {
    "gap_at_2.75": {"j4": 0.16, "j1": 0.18},
    "t_A": 2.7311222782381136231,                 # tstar_exact.txt; Remark 6.8 prints 2.7311222782...
    "t_star": 2.698026940521,
    "edges_HGG": {2: -0.68, 3: -0.38, 4: -0.22},
    "edges_slice": {2: -0.66, 3: -0.36, 4: -0.19},
    "x_star_t3": {"y=sqrt3": -0.3821684822419167, "y=1.5": -0.37158172515020627},      # research note wp3_slice_iff.md
    "undercut_j120": -0.58,
    "cert_j40": {"blocks": 943, "slices": 12596, "margin": 1.7e-5},
    "cert_j41_99": {"blocks": 4307, "slices": 36166, "margin": 2.9e-3},
    "gershgorin": {"boxes_A": 373, "lower_A": 5.9e-4, "boxes_B": 9, "lower_B": 0.85},
    "family_cert": {"boxes": 1640935, "slack": 1.2e-6},
    "spin6_t3": {"floor": 154.0/3, "second_slice": 59.50, "second_H": 59.52},
}

# the paper's table of the nine types (c_f, c_l): C_a, R_a, n_+, n_-   (scripts/ricci_su2_floor_large_j.py)
TYPES = {(-1, -1): ("12-6*t", "0", 2, 0), (-1, 0): ("t+4", "4*t", 2, 1), (-1, 1): ("6*t-4", "4*t", 1, 1),
         (0, -1): ("5*t", "4*t", 2, 1), (0, 0): ("6*t", "8*t", 2, 2), (0, 1): ("5*t", "4*t", 1, 2),
         (1, -1): ("6*t-4", "4*t", 1, 1), (1, 0): ("t+4", "4*t", 1, 2), (1, 1): ("12-6*t", "0", 0, 2)}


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
    """The twist's eigenvalue on the circle-symmetric family (Proposition 7.1)."""
    return (x + (j + 2)/np.sqrt(t))**2 + 2*np.sqrt(t)*x - y*y


def lam_berger(j, t):
    """The floor law (Proposition 6.1)."""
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


def gersh_rows(l, x, y, t):
    """Gershgorin quantity of every row of H + G G^* in the charge basis: diagonal - twist - sum |off-diagonal|."""
    B, present, xs, leak = blocks(l, x, y, t)
    dg = np.real(np.einsum("qaa->qa", B)); rad = np.abs(B).sum(2) - np.abs(dg)
    ok = present.copy(); ok[0, :] = False; ok[-1, :] = False
    return dg - lam_tw(int(round(2*l)), x, y, t) - rad, ok, xs


def G_paper(l, x, t, a):
    """The closed form of Theorem 6.7 for the row (m = l - x, type a) on the Berger path."""
    cf, cl = a; c = cf + cl; Ca, Ra, npl, nmi = TYPES[a]; Ca = eval(Ca, {"t": t}); Ra = eval(Ra, {"t": t})
    E = c*c*(t - 2)**2/t + 4*c*(t - 2)*x/t + Ca - Ra + 2*(t - 2)*(t + 4)/t
    return (4*x*(2*l - x)*(1 - 1/t) + 4*l*(2 - c)*(t - 2)/t + E
            - 2*np.sqrt(2*t)*(nmi*np.sqrt(np.maximum(x*(2*l - x + 1), 0)) + npl*np.sqrt(np.maximum((2*l - x)*(x + 1), 0))))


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
def part_A(rec, args):
    rec.head("A1. The builder: derivatives, sparse against dense, charge blocks")
    rng = np.random.default_rng(1); wh = wg = ws = wb = wl = 0.0
    E9 = np.eye(9); h = 1e-3
    for _ in range(4):
        x, y, t = rng.uniform(-3, 1), rng.uniform(0.3, 3), rng.uniform(0.6, 10)
        H0, G0, _ = sector(0.0, x, y, t); M0 = np.array([[x, 0, 0], [0, y, 0], [0, 0, y]], float).ravel(); f = lambda v: YM(v, t)
        Hfd = np.array([[(f(M0 + h*E9[a] + h*E9[b]) - f(M0 + h*E9[a] - h*E9[b]) - f(M0 - h*E9[a] + h*E9[b]) + f(M0 - h*E9[a] - h*E9[b]))/(4*h*h)
                         for b in range(9)] for a in range(9)])
        grad = np.array([(f(M0 + h*E9[a]) - f(M0 - h*E9[a]))/(2*h) for a in range(9)])
        wh = max(wh, np.abs(Hfd - H0.real).max()/max(1.0, np.abs(H0).max()))
        wg = max(wg, np.abs(G0.conj().T @ grad).max()/max(1.0, np.abs(grad).max()))
    rec.check("sector 0: the Hessian equals the second differences of (1/2)|F|^2 over constant fields (relative)", wh, tol=1e-5)
    rec.check("sector 0: gauge invariance, G^T grad E = 0 (relative)", wg, tol=1e-5)
    for _ in range(12):
        l = rng.integers(0, 16)/2; x, y, t = rng.uniform(-3, 1), rng.uniform(0.3, 3), rng.uniform(0.6, 10)
        Hd, Gd, _ = sector(l, x, y, t); Hs, Gs, _ = sector_sp(l, x, y, t)
        ws = max(ws, np.abs(Hs.toarray() - Hd).max(), np.abs(Gs.toarray() - Gd).max())
        wfull = np.linalg.eigvalsh(Hd + Gd @ Gd.conj().T); w, B, present, xs, leak = block_eigs(l, x, y, t)
        wb = max(wb, np.abs(np.sort(w[~np.isnan(w)]) - wfull).max()/max(1.0, np.abs(wfull).max())); wl = max(wl, leak)
    rec.check("sparse builder equals dense builder", ws, tol=1e-11)
    rec.check("Lemma 6.5: no entry of H + GG^* joins two charges (12 random fields of the family; relative)", wl, tol=1e-11)
    rec.check("eigenvalues from the charge blocks equal those of the full sector (relative)", wb, tol=1e-11)
    sizes = block_eigs(6.0, *berger(3.0), 3.0)[2].sum(1)
    rec.check("block sizes at j = 12: at most nine, the two end blocks 1 x 1", [int(s) for s in sizes], [1, 3, 6, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 8, 6, 3, 1])

    rec.head("A2. The twist")
    wt = wgo = wtb = 0.0
    for _ in range(30):
        j = int(rng.integers(0, 14)); l = j/2; x, y, t = rng.uniform(-3, 2), rng.uniform(0, 3), rng.uniform(0.4, 11)
        H, G, _ = sector(l, x, y, t); T = twist_states(l); lam = lam_tw(j, x, y, t)
        wt = max(wt, np.abs(H @ T - lam*T).max()/max(1.0, abs(lam))); wgo = max(wgo, np.abs(G.conj().T @ T).max())
    rec.check("Proposition 7.1: H T = lambda T with lambda = (x+(j+2)/sqrt t)^2 + 2 sqrt t x - y^2, 30 random (x, y, t, j)", wt, tol=1e-11)
    rec.check("the twist is gauge-orthogonal, G^* T = 0", wgo, tol=1e-11)
    for _ in range(200):
        j = int(rng.integers(0, 120)); t = rng.uniform(0.3, 12); w, B, present, xs, leak = block_eigs(j/2, *berger(t), t)
        assert present[0].sum() == 1 and present[-1].sum() == 1
        wtb = max(wtb, abs(w[0, 0] - lam_berger(j, t))/max(1.0, abs(lam_berger(j, t))), abs(w[-1, 0] - lam_berger(j, t))/max(1.0, abs(lam_berger(j, t))))
    rec.check("Proposition 6.1: both end blocks are 1 x 1 with entry [j(j+2) - 2(t-3)j - 2(t-2)(t+4)]/t, 200 random (j < 120, t in [0.3, 12])", wtb, tol=1e-11)


# ------------------------------------------------------------------------------------------------
def part_B(rec, args):
    r73, r1345, r129 = np.sqrt(73), np.sqrt(1345), np.sqrt(129)
    rec.head("B1. Proposition 3.1: the left-invariant sector at t = 3")
    H, G, Q, P = slice_parts(0.0, *berger(3.0), 3.0)
    wh, V = np.linalg.eigh(H)
    refH = np.sort([-14/3, -14/3, (29 - r1345)/3, (29 - r1345)/3, 16 - 2*r73, 8, (29 + r1345)/3, (29 + r1345)/3, 16 + 2*r73])
    rec.check("spectrum of H: -14/3 (x2), (29 -+ sqrt 1345)/3 (x2 each), 16 -+ 2 sqrt 73, 8", float(np.abs(wh - refH).max()), tol=1e-11)
    rec.check("compression of H to the gauge directions: 8, 12, 12", float(np.abs(np.linalg.eigvalsh(Q.conj().T @ H @ Q) - [8, 12, 12]).max()), tol=1e-11)
    refS = np.sort([-14/3, -14/3, 16 - 2*r73, 22/3, 22/3, 16 + 2*r73])
    rec.check("gauge-orthogonal spectrum: -14/3 (x2), 16 - 2 sqrt 73, 22/3 (x2), 16 + 2 sqrt 73", float(np.abs(np.linalg.eigvalsh(P.conj().T @ H @ P) - refS).max()), tol=1e-11)
    share = np.sum(np.abs(Q.conj().T @ V)**2, 0)
    rec.check("gauge shares: 8 is pure gauge, the pairs (29 -+ sqrt 1345)/3 are 40% and 60% gauge", [round(float(s), 2) for s in share], [0.0, 0.0, 0.4, 0.4, 0.0, 1.0, 0.6, 0.6, 0.0],
              note="exact shares %.4f and %.4f" % (share[2], share[6]))
    w0 = np.linalg.eigvalsh(sector(0.0, 0.0, 0.0, 3.0)[0])
    rec.check("with the commutator dropped: 4/3 (x6) and 12 (x3)", float(np.abs(w0 - np.array([4/3]*6 + [12.0]*3)).max()), tol=1e-11)
    neg = [int((slice_eigs(j/2, *berger(3.0), 3.0) < -1e-9).sum()) for j in range(7)]
    rec.check("negative gauge-orthogonal eigenvalues per sector j = 0..6 at t = 3", neg, [3, 4, 4, 0, 0, 0, 0])

    rec.head("B2. Lemma 5.1 and Proposition 6.2(1): the Weitzenbock term R0(t)")
    wc = we = 0.0
    for t in (3.0, 4.0, 1.3, 12/7, 7.7):
        R9 = R0_of(0.0, *berger(t), t)[0]; R3 = R0_of(1.5, *berger(t), t)[0]
        wc = max(wc, np.abs(R3 - _spread(R9, 4)).max())
        q_ = np.sqrt(2*t*t - 2*t + 1); p_ = np.sqrt(9*t*t - 4*t + 4)
        ref = np.sort([12 - 8*t, 12 - 8*t, 4*(t - 1), -2*(q_ - 1), -2*(q_ - 1), 2*(q_ + 1), 2*(q_ + 1), 3*t - 2 - p_, 3*t - 2 + p_])
        we = max(we, np.abs(np.linalg.eigvalsh(R9) - ref).max())
    rec.check("(H + GG^*) - sum X_i^* X_i is a constant 9 x 9 matrix across the sector (t = 3, 4, 1.3, 12/7, 7.7)", wc, tol=1e-10)
    rec.check("its eigenvalues: 12-8t (x2), 4(t-1), -2(sqrt(2t^2-2t+1) -+ 1) (x2 each, signs as in the paper), 3t-2 -+ sqrt(9t^2-4t+4)", we, tol=1e-10)
    for t, om in ((3.0, 76/3), (4.0, 36.0)):
        Om9 = R0_of(0.0, *berger(t), t)[1]
        rec.check("omega^2 = sum_i ||Omega_i||^2 at t = %g" % t, float(sum(np.linalg.norm(O_, 2)**2 for O_ in Om9)), om, 1e-10)
    lows = []
    for t in np.linspace(12/7, 10, 40):
        lows.append(abs(np.linalg.eigvalsh(R0_of(0.0, *berger(t), t)[0])[0] - (12 - 8*t)))
    rec.check("12 - 8t is the lowest eigenvalue of R0(t) for t >= 12/7 (40 values up to t = 10)", float(max(lows)), tol=1e-10)
    rng = np.random.default_rng(4); wf = wr = 0.0
    for _ in range(6):
        x, y, t = rng.uniform(-3, 1), rng.uniform(0.2, 3), rng.uniform(0.5, 9)
        R9 = R0_of(0.0, x, y, t)[0]; R3 = R0_of(1.0, x, y, t)[0]; wf = max(wf, np.abs(R3 - _spread(R9, 3)).max())
        Ft = Ftilde(field(x, y), t); Tm = np.zeros((9, 9))
        for i in range(3):
            for k in range(3):
                Fik = sum(EPS[i, k, n]*Ft[n] for n in range(3)); Tm[3*i:3*i + 3, 3*k:3*k + 3] = sum(Fik[a]*LC[a] for a in range(3))
        wr = max(wr, np.abs(R9 - (np.kron(np.diag([2*t, 4 - 2*t, 4 - 2*t]), I3) - 2*Tm)).max())
    rec.check("the identity holds on the whole family (6 random x, y, t)", wf, tol=1e-10)
    rec.check("R0 = Ric (x) 1 - 2[F, .] with Ric = diag(2t, 4-2t, 4-2t)", wr, tol=1e-10)

    rec.head("B3. Proposition 6.2(2,3): the twist is a lowest Landau level")
    wl = np.zeros(5)
    for _ in range(30):
        j = int(rng.integers(0, 14)); t = rng.uniform(0.4, 11); l = j/2
        R, Om9, X, H, G = R0_of(l, *berger(t), t); b = twist_states(l)[:, 0]; kap = (2*t - 4 - j)/np.sqrt(t)
        wl = np.maximum(wl, [abs(np.linalg.norm(X[0] @ b)**2 - kap**2), abs(np.linalg.norm(X[1] @ b)**2 + np.linalg.norm(X[2] @ b)**2 - 2*(j + t)),
                             abs(np.real(b.conj() @ R @ b) - (12 - 8*t)), min(np.linalg.norm((X[1] + 1j*X[2]) @ b), np.linalg.norm((X[1] - 1j*X[2]) @ b)),
                             np.linalg.norm(X[0] @ b - (b.conj() @ X[0] @ b)*b)])
    rec.check("fibre term |X_0 b|^2 = kappa^2, kappa = (2t-4-j)/sqrt t", float(wl[0]), tol=1e-9)
    rec.check("transverse term |X_1 b|^2 + |X_2 b|^2 = 2(j+t)", float(wl[1]), tol=1e-9)
    rec.check("curvature term <b, R0 b> = 12 - 8t", float(wl[2]), tol=1e-9)
    rec.check("one transverse ladder operator annihilates the twist, and X_0 b is parallel to b", float(max(wl[3], wl[4])), tol=1e-9)

    rec.head("B4. Theorem 5.2 and Theorem 6.4: gaps, tails, the Poincare sphere")
    g3 = [gap_blocks(j, *berger(3.0), 3.0)[0] for j in range(0, (61 if args.quick else 121))]
    rec.check("t = 3: gap above the floor in the sectors j = 0, 12, 20, 24 is at least 1/3", [round(g3[j], 6) for j in (0, 12, 20, 24)], ok=min(g3[j] for j in (0, 12, 20, 24)) >= 1/3)
    rec.check("t = 3: smallest gap over the sectors j <= %d is 2/3, at j = 1 (Remark after Theorem 5.2)" % (len(g3) - 1), float(min(g3)), 2/3, 1e-10, note="at j = %d" % int(np.argmin(g3)))
    g4 = [gap_blocks(j, *berger(4.0), 4.0)[0] for j in (0, 12, 20, 24, 30, 32)]
    rec.check("t = 4: gap above the floor in the sectors j = 0, 12, 20, 24, 30, 32 is at least 1/3", [round(g, 6) for g in g4], ok=min(g4) >= 1/3)
    om3 = np.sqrt(76/3)
    rec.check("t = 3 tail: (sqrt 320 - sqrt(76/3))^2 - 12 at j = 30", float((np.sqrt(320) - om3)**2 - 12), 153.26, 5e-3)
    rec.check("t = 3 tail: sqrt 320 - sqrt(76/3) - sqrt 154", float(np.sqrt(320) - om3 - np.sqrt(154)), 0.45, 5e-3)
    rec.check("t = 4 tail: sqrt 342 - 6 - sqrt 156 at j = 36", float(np.sqrt(342) - 6 - np.sqrt(156)), 0.0032, 5e-5)
    wbound = min(lam_berger(j, 3.0) - ((np.sqrt(j*(j + 2)/3) - om3)**2 - 12) for j in range(8, 400))
    rec.check("Theorem 5.2(1) is consistent with the floor: lambda(j) - bound >= 0 for 8 <= j < 400", float(wbound), ok=wbound >= 0)
    th = [(np.pi/2, 30), (np.pi/3, 20), (2*np.pi/3, 20), (np.pi/5, 12), (2*np.pi/5, 12), (3*np.pi/5, 12), (4*np.pi/5, 12)]
    surv = []
    for j in range(0, 41):
        dim = ((j + 1) + (-1)**j*(j + 1) + sum(n*np.sin((j + 1)*a)/np.sin(a) for a, n in th))/120.0
        if round(dim) > 0: surv.append(j)
    rec.check("sectors with a 2I-invariant vector, j <= 40 (character average over the binary icosahedral group)", surv, [0, 12, 20, 24, 30, 32, 36, 40])
    co = np.zeros(41); num = np.zeros(41); num[0] = 1; num[30] = 1
    for a in range(0, 41, 12):
        for b in range(0, 41 - a, 20):
            for c_ in (0, 30):
                if a + b + c_ <= 40: co[a + b + c_] += 1
    rec.check("the same from the Molien series (1 + t^30)/((1 - t^12)(1 - t^20))", [int(j) for j in np.nonzero(co)[0]], surv)
    rec.check("floors at t = 3: lambda(12), lambda(20), lambda(24)", [lam_berger(12, 3.0), lam_berger(20, 3.0), lam_berger(24, 3.0)], ok=np.allclose([lam_berger(12, 3.0), lam_berger(20, 3.0), lam_berger(24, 3.0)], [154/3, 142, 610/3]))
    rec.check("floors at t = 4: lambda_4(j) = j^2/4 - 8, so 28, 92, 136 at j = 12, 20, 24", [lam_berger(12, 4.0), lam_berger(20, 4.0), lam_berger(24, 4.0)], ok=np.allclose([lam_berger(12, 4.0), lam_berger(20, 4.0), lam_berger(24, 4.0)], [28, 92, 136]))
    ref4 = np.sort([-8, -8, 22 - 2*r129, 29/5, 29/5, 22 + 2*r129])
    rec.check("t = 4, j = 0: gauge-orthogonal spectrum -8 (x2), 22 -+ 2 sqrt 129, 29/5 (x2)", float(np.abs(slice_eigs(0.0, *berger(4.0), 4.0) - ref4).max()), tol=1e-11)
    R4 = np.linalg.eigvalsh(R0_of(0.0, *berger(4.0), 4.0)[0]); r33 = np.sqrt(33)
    rec.check("t = 4: R0 has eigenvalues -20 (x2), -8 (x2), 12 (x3), 10 -+ 2 sqrt 33", float(np.abs(R4 - np.sort([-20, -20, -8, -8, 12, 12, 12, 10 - 2*r33, 10 + 2*r33])).max()), tol=1e-10)
    ws = slice_eigs(6.0, *berger(3.0), 3.0); wh = np.linalg.eigvalsh(sector(6.0, *berger(3.0), 3.0)[0])
    rec.check("j = 12, t = 3: the floor of the slice is 154/3", float(ws[0]), 154/3, 1e-10)
    rec.check("j = 12, t = 3: the second gauge-orthogonal value (paper: 59.50)", float(np.unique(np.round(ws, 6))[1]), PAPER["spin6_t3"]["second_slice"], 6e-3)
    rec.check("j = 12, t = 3: H has an eigenvalue at 59.52", float(wh[np.argmin(np.abs(wh - 59.52))]), PAPER["spin6_t3"]["second_H"], 6e-3)
    rec.note("j = 12, t = 3: eigenvalues of H below the floor 154/3 (gauge-dominated)", int((wh < 154/3 - 1e-6).sum()))

    rec.head("B5. Corollary 6.9 and Remark 6.10")
    tj = [0.5*(np.sqrt((j + 2)**2 + 2*(j + 4)**2) - (j + 2)) for j in range(5)]
    rec.check("where a twist goes free: t_0 .. t_4 = 2, 2.341, 2.690, 3.045, 3.403", [round(float(v), 3) for v in tj], [2.0, 2.341, 2.69, 3.045, 3.403])
    rec.check("lambda_t(j) vanishes at t_j", float(max(abs(lam_berger(j, tj[j])) for j in range(5))), tol=1e-12)
    rec.check("floor gap lambda_t(12) - lambda_t(0) = (240 - 24t)/t: 56, 36, 0 at t = 3, 4, 10", [lam_berger(12, t) - lam_berger(0, t) for t in (3.0, 4.0, 10.0)], ok=np.allclose([lam_berger(12, t) - lam_berger(0, t) for t in (3.0, 4.0, 10.0)], [56, 36, 0]))
    rec.check("the lift lambda_t(j) - lambda_t(0) equals j(j+2)/t at t = 3 for every j <= 40", float(max(abs(lam_berger(j, 3.0) - lam_berger(0, 3.0) - j*(j + 2)/3) for j in range(41))), tol=1e-10)
    rec.check("and at no other stretch tried (t = 2.9, 3.1): the difference at j = 5 is not zero", [lam_berger(5, t) - lam_berger(0, t) - 35/t for t in (2.9, 3.1)], ok=all(abs(lam_berger(5, t) - lam_berger(0, t) - 35/t) > 0.05 for t in (2.9, 3.1)))
    rec.check("minimum over j of lambda_t(j) is 4 - 3t at j = t - 4 (t = 6: -14 at j = 2)", [lam_berger(2, 6.0), int(np.argmin([lam_berger(j, 6.0) for j in range(20)]))], [-14.0, 2])

    rec.head("B6. Section 8: the round sphere")
    low = [float(slice_eigs(j/2, 1.0, 1.0, 1.0)[0]) for j in range(5)]
    rec.check("lowest gauge-orthogonal eigenvalue of the sectors j = 0..4 at t = 1: -2, 1, 6, 7, 10", float(np.abs(np.array(low) - [-2, 1, 6, 7, 10]).max()), tol=1e-10)
    rec.check("index one: negative gauge-orthogonal eigenvalues per sector j = 0..12", [int((slice_eigs(j/2, 1.0, 1.0, 1.0) < -1e-9).sum()) for j in range(13)], [1] + [0]*12)
    okc = True
    for j in range(6):
        vals = set(np.unique(np.round(np.linalg.eigvalsh(sector(j/2, 0.0, 0.0, 1.0)[0]), 8)).tolist())
        okc &= vals <= {0.0, float(j*j), float((j + 2)**2)} and float((j + 2)**2) in vals
    rec.check("with the commutator dropped, sector j has only the values 0 (gauge), j^2 and (j+2)^2 (j = 0..5)", ok=okc)


# ------------------------------------------------------------------------------------------------
def scan_berger(tgrid, jmax):
    gap = np.zeros((len(tgrid), jmax + 1)); argq = np.zeros((len(tgrid), jmax + 1))
    for it, t in enumerate(tgrid):
        xb, yb = berger(t)
        for j in range(jmax + 1): gap[it, j], argq[it, j] = gap_blocks(j, xb, yb, t)
    return gap, argq


def part_C(rec, args):
    rec.head("C1. Theorem A: every non-twist block of H + GG^* against the twist, 2.75 <= t <= 10")
    step = 0.25 if args.quick else 0.05; jmax = 60 if args.quick else 160
    tgrid = np.unique(np.round(np.concatenate([np.arange(2.75, 10.0001, step), [2.7501, 2.751, 2.755, 2.76, 2.77, 2.78, 3.0, 4.0]]), 6))
    gap, argq = scan_berger(tgrid, jmax); rec.cache["scan"] = (tgrid, gap, argq)
    rec.note("grid", "%d values of t, sectors j = 0..%d, %d blocks at each t" % (len(tgrid), jmax, sum(j + 3 for j in range(jmax + 1))))
    it, j = np.unravel_index(np.argmin(gap), gap.shape)
    rec.check("every gap is positive", float(gap.min()), ok=gap.min() > 0, note="smallest at t = %.4f, j = %d, block q = %g" % (tgrid[it], j, argq[it, j]))
    i0 = int(np.argmin(np.abs(tgrid - 2.75)))
    rec.check("gap at t = 2.75 in the sector j = 4 (paper: 0.16)", float(gap[i0, 4]), PAPER["gap_at_2.75"]["j4"], 5e-3, note="block q = %g" % argq[i0, 4])
    rec.check("gap at t = 2.75 in the sector j = 1 (paper: 0.18)", float(gap[i0, 1]), PAPER["gap_at_2.75"]["j1"], 5e-3, note="block q = %g" % argq[i0, 1])
    rec.check("the two thinnest sectors at t = 2.75 are j = 4 and j = 1", sorted(int(v) for v in np.argsort(gap[i0])[:2]), [1, 4])
    rec.note("smallest gap over all sectors, at t = 2.75, 3, 4, 6, 10", [round(float(gap[int(np.argmin(np.abs(tgrid - t)))].min()), 6) for t in (2.75, 3.0, 4.0, 6.0, 10.0)])
    rec.check("the gap grows with j: at j = %d it exceeds 0.5 j at every t" % jmax, float(gap[:, jmax].min()/jmax), ok=gap[:, jmax].min() > 0.5*jmax)

    rec.head("C2. Theorem 6.7, sectors j >= 100: the Gershgorin quantity")
    rng = np.random.default_rng(3); wd = 0.0
    for _ in range(20 if args.quick else 60):
        l = rng.integers(0, 240)/2; t = rng.uniform(0.5, 12); Gm, ok, xs = gersh_rows(l, *berger(t), t); pres = ~np.isnan(xs)
        for a in range(9):
            sel = pres[:, a]
            if sel.any(): wd = max(wd, np.abs(Gm[sel, a] - G_paper(l, xs[sel, a], t, TYPE_OF[a])).max()/max(1.0, l*l))
    rec.check("the paper's closed form G equals the Gershgorin rows of the matrix built here, every row, random (l, t) (relative to l^2)", wd, tol=1e-10)
    tg = np.concatenate([np.linspace(2.75, 3.2, 10), np.linspace(3.3, 10, 24)]); ls = [50, 50.5, 51, 52, 55, 60, 85, 150, 400] + ([] if args.quick else [51.5, 53, 57.5, 70, 100, 250, 1000, 3000])
    mA = mB = gm = np.inf
    for l in ls:
        for t in tg:
            Gm, ok, xs = gersh_rows(l, *berger(t), t); xx = np.minimum(xs, 2*l - xs)
            gm = min(gm, np.where(ok, Gm, np.inf).min())
            mA = min(mA, np.where(ok & (xx <= 20), Gm/l, np.inf).min()); mB = min(mB, np.where(ok & (xx >= 20), Gm/(l*np.where(xx > 0, xx, 1)), np.inf).min())
    rec.check("G > 0 on every non-twist row, l from 50 to %g, 34 values of t" % max(ls), float(gm), ok=gm > 0)
    rec.check("region x <= 20: min G/l on the grid is above the certified bound 5.9e-4", float(mA), ok=mA >= PAPER["gershgorin"]["lower_A"], note="the certified bound is bisection slack; the margin on this grid is %.4f" % mA)
    rec.check("region x >= 20: min G/(l x) on the grid is above the certified bound 0.85", float(mB), ok=mB >= PAPER["gershgorin"]["lower_B"], note="margin on this grid %.4f" % mB)
    L = np.concatenate([np.arange(50, 200.5, 0.5), np.geomspace(200, 1e6, 400)]); Tg = np.linspace(2.75, 10, 291); fA = np.inf
    for a in TYPES:
        for x in range(21):
            if a == (1, 1) and x == 0: continue
            fA = min(fA, float((G_paper(L[:, None], x, Tg[None, :], a)/L[:, None]).min()))
    rec.check("closed form on a fine grid (l up to 10^6): min G/l over x <= 20", fA, ok=fA > 0, note="attained at l = 50, t = 2.75")
    first = None
    for l in np.arange(49.5, 30, -0.5):
        worst_l = np.inf
        for t in np.linspace(2.75, 10, 30):
            Gm, ok, xs = gersh_rows(l, *berger(t), t); worst_l = min(worst_l, np.where(ok, Gm, np.inf).min())
        if worst_l <= 0:
            first = float(l); break
    rec.note("going down from l = 50, the first l at which a row has G <= 0 somewhere on [2.75, 10]", first)

    rec.head("C3. Remark 6.8: the thresholds t_A and t^*")
    coef = [3, 121, 1066, -2836, -18624, 20992, 181248, -425984, 262144]          # the degree-16 polynomial in s, as a polynomial in t = s^2
    try:
        import mpmath as mpm
        mpm.mp.dps = 40
        rts = [r for r in mpm.polyroots(coef, maxsteps=500, extraprec=200) if abs(mpm.im(r)) < 1e-25 and mpm.re(r) > 0]
        tA = float(max(mpm.re(r) for r in rts)); rec.note("largest positive root (mpmath, 22 digits)", mpm.nstr(max(mpm.re(r) for r in rts), 22))
    except ImportError:
        rts = np.roots(coef); tA = float(max(r.real for r in rts if abs(r.imag) < 1e-9 and r.real > 0))
    rec.check("largest positive root of the polynomial of Remark 6.8, t = s^2", tA, PAPER["t_A"], 1e-11)
    f = lambda t: block_eigs(2.0, *berger(t), t)[0][4, 0] - lam_berger(4, t)                                 # block q = 0 of j = 4
    tA_num = brentq(f, 2.72, 2.74, xtol=1e-15, rtol=1e-15)
    rec.check("crossing of the block (j, q) = (4, 0) with the twist, double precision", float(tA_num), PAPER["t_A"], 1e-11,
              note="Section 7 prints 2.7311222782381144 as the algebraic root; the root is ...8113623, and ...81144 is a double-precision crossing")
    ts = brentq(lambda t: gap_slice(4, *berger(t), t), 2.68, 2.72, xtol=1e-13)
    rec.check("gauge-orthogonal threshold t^* (sector j = 4)", float(ts), PAPER["t_star"], 1e-9)
    lo = [j for j in range(0, 41) if gap_slice(j, *berger(2.7), 2.7) <= 0]; hi = [j for j in range(0, 13) if gap_slice(j, *berger(2.69), 2.69) <= 0]
    rec.check("slice at t = 2.70: the twist is the floor of every sector j <= 40; at t = 2.69 it fails in j = 4 only (j <= 12)", [lo, hi], [[], [4]])


# ------------------------------------------------------------------------------------------------
def mu2(j, t):
    return (j + 2)**2/t - 2*t


def part_D(rec, args):
    rec.head("D1. A second exact level of H + GG^* on the Berger path: (j+2)^2/t - 2t in the blocks q = +-(l+1)")
    worst = 0.0; lowest = True; n = 0
    for j in range(1, (41 if args.quick else 121)):
        for t in (0.4, 0.9, 1.0, 1.7, 2.75, 3.0, 4.2, 6.0, 10.0, 14.0):
            w = block_eigs(j/2, *berger(t), t)[0]
            for q_ in (1, len(w) - 2):
                ev = w[q_][~np.isnan(w[q_])]; worst = max(worst, np.abs(ev - mu2(j, t)).min()/max(1.0, abs(mu2(j, t)))); n += 1
                if 2.75 <= t <= 10: lowest &= bool(abs(ev[0] - mu2(j, t)) < 1e-8*max(1.0, abs(mu2(j, t))))
    rec.check("(j+2)^2/t - 2t is an eigenvalue of both blocks, j = 1..%d, ten values of t in [0.4, 14] (%d blocks; relative)" % ((40 if args.quick else 120), n), worst, tol=1e-10)
    rec.check("it is the lowest eigenvalue of those blocks at the tested t in [2.75, 10]", ok=lowest)
    wr = wz = wc = 0.0; rng = np.random.default_rng(8)
    for _ in range(12):
        j = int(rng.integers(1, 30)); l = j/2; t = rng.uniform(0.5, 12); d = j + 1
        H, G, m = sector(l, *berger(t), t); A = H + G @ G.conj().T
        top = np.eye(d)[0]; nxt = np.eye(d)[1]
        S = np.stack([np.kron(UP, np.kron(top, E0)), np.kron(E0, np.kron(top, UP)), np.kron(UP, np.kron(nxt, UP))], 1)      # (m=l;(1,0)), (m=l;(0,1)), (m=l-1;(1,1))
        B3 = S.conj().T @ A @ S; c = np.sqrt(l/t)
        sig = -B3[1, 2]/(B3[1, 0]*c)                                         # the phase that the (0,1) row fixes
        v = np.array([c*sig, 0, 1]); wz = max(wz, abs(abs(sig) - 1)); v3 = S @ v
        wr = max(wr, np.linalg.norm(A @ v3 - mu2(j, t)*v3)/(np.linalg.norm(v3)*max(1.0, abs(mu2(j, t)))))
        wc = max(wc, abs((v3.conj() @ charge_op(l) @ v3).real/np.linalg.norm(v3)**2 - (l + 1)))
    rec.check("eigenvector: sqrt(l/t) |m=l; (1,0)> + |m=l-1; (1,1)>, with a relative phase of modulus one fixed by the (0,1) row", wz, tol=1e-10)
    rec.check("residual |A v - mu v| / |v| for that vector, 12 random (j, t) (relative)", wr, tol=1e-10)
    rec.check("its charge is l + 1", wc, tol=1e-10)
    rec.note("row check with the paper's rows", "D1 - 4t = D3 - 4l = 4(l+1)^2/t - 2t, and the (0,1) row cancels because 4t sqrt(l/t) = 4 sqrt(t l)")
    wrows = 0.0
    for l in (0.5, 1.0, 4.5, 30.0):
        for t in (0.7, 2.75, 3.0, 9.0):
            D1 = ((t - 2) - 2*l)**2/t + 4*l + (t + 4); D3 = (2*(t - 2) - 2*(l - 1))**2/t + 4*(l*(l + 1) - (l - 1)**2) + 12 - 6*t
            wrows = max(wrows, abs(D1 - 4*t - mu2(2*l, t)), abs(D3 - 4*l - mu2(2*l, t)), abs(4*t*np.sqrt(l/t) - 4*np.sqrt(t*l)))
    rec.check("that row check, numerically", wrows, tol=1e-10)
    j, t = 3, 3.7; dist = {}
    for al in (0.5, 2.0):
        w = block_eigs(j/2, *berger(t), t, alpha=al)[0]; dist[al] = float(np.abs(w[-2][~np.isnan(w[-2])] - mu2(j, t)).min())
    dist["slice"] = float(np.abs(slice_eigs(j/2, *berger(t), t) - mu2(j, t)).min())
    rec.check("it belongs to H + GG^* only: at (j, t) = (3, 3.7) it is not an eigenvalue of H + alpha GG^* for alpha = 0.5, 2, nor of the slice", dist, ok=min(dist.values()) > 0.1)
    H, G, m = sector(1.5, *berger(3.7), 3.7); A = H + G @ G.conj().T; wA, VA = np.linalg.eigh(A); k = np.where(np.abs(wA - mu2(3, 3.7)) < 1e-9)[0]
    Qg = np.linalg.svd(G, full_matrices=False)[0][:, :np.linalg.matrix_rank(G)]
    rec.note("multiplicity in the sector j = 3 at t = 3.7, and gauge share of the eigenvectors", [len(k)] + [round(float(s), 4) for s in np.sum(np.abs(Qg.conj().T @ VA[:, k])**2, 0)])
    rec.note("gap above the twist", "2(j+2) - 4(j+3)/t, zero at t = 2(j+3)/(j+2): 8/3 for j = 1, 5/2 for j = 2, 12/5 for j = 3")

    rec.head("D2. Consequence: the gap of H + GG^* above the floor")
    if "scan" in rec.cache: tgrid, gap, argq = rec.cache["scan"]
    else:
        tgrid = np.unique(np.round(np.concatenate([np.arange(2.75, 10.0001, 0.25), [2.751, 2.755, 2.76]]), 6)); gap, argq = scan_berger(tgrid, 40)
    rec.check("the gap of the sector j = 1 equals 6 - 16/t on the whole grid", float(np.abs(gap[:, 1] - (6 - 16/tgrid)).max()), tol=1e-10)
    i0 = int(np.argmin(np.abs(tgrid - 2.75)))
    rec.check("so the paper's 0.18 at t = 2.75 is 2/11", float(gap[i0, 1]), 2/11, 1e-11)
    sel = tgrid >= 2.7549
    rec.check("for t >= 2.755 the smallest gap over all sectors of the scan is 6 - 16/t, in the sector j = 1", float(np.abs(gap[sel].min(1) - (6 - 16/tgrid[sel])).max()), tol=1e-10,
              note="sectors j <= %d; below t = 2.755 the block (4, 0) is thinner" % (gap.shape[1] - 1))
    try:
        import sympy as sp
    except ImportError:
        sp = None
    if sp is not None and not args.quick:
        tt, z = sp.symbols("t", positive=True), sp.symbols("z"); s_ = sp.sqrt(tt); okf = True
        for j in (1, 2, 3):
            l = sp.Rational(j, 2); d = j + 1; ms = [l - k for k in range(d)]
            Jz = sp.diag(*ms); Jp = sp.zeros(d, d)
            for k in range(1, d): Jp[k - 1, k] = sp.sqrt(l*(l + 1) - ms[k]*(ms[k] + 1))
            Es = [-2*sp.I*Jz/s_, -sp.I*(Jp + Jp.H), -(Jp - Jp.H)]
            LCs = [sp.Matrix(3, 3, lambda a, b, k=k: -int(EPS[k][a][b])) for k in range(3)]; Id = sp.eye(d); I3s = sp.eye(3)
            xb, yb = (2 - tt)/s_, s_; M = [sp.Matrix([xb, 0, 0]), sp.Matrix([0, yb, 0]), sp.Matrix([0, 0, yb])]
            ad = lambda v: sum((v[a]*LCs[a] for a in range(3)), sp.zeros(3, 3))
            Nn = [sp.kronecker_product(Es[i], I3s) + sp.kronecker_product(Id, ad(M[i])) for i in range(3)]; I = sp.eye(3*d)
            Cu = sp.Matrix(sp.BlockMatrix([[-2*s_*I, -Nn[2], Nn[1]], [Nn[2], -(2/s_)*I, -Nn[0]], [-Nn[1], Nn[0], -(2/s_)*I]]))
            Ft = [-2*s_*M[0] + M[1].cross(M[2]), -(2/s_)*M[1] + M[2].cross(M[0]), -(2/s_)*M[2] + M[0].cross(M[1])]
            Rm = sp.Matrix(sp.BlockMatrix([[sp.kronecker_product(Id, -sum((int(EPS[k][i][jj])*ad(Ft[k]) for k in range(3)), sp.zeros(3, 3))) for jj in range(3)] for i in range(3)]))
            Gs = sp.Matrix.vstack(*Nn); A = Cu.H*Cu + Rm + Gs*Gs.H
            U3s = sp.Matrix([[1, 0, 0], [0, 1/sp.sqrt(2), 1/sp.sqrt(2)], [0, sp.I/sp.sqrt(2), -sp.I/sp.sqrt(2)]]); ch = [0, 1, -1]
            cols = [sp.kronecker_product(U3s[:, i], sp.kronecker_product(sp.Matrix([1 if kk == k else 0 for kk in range(d)]), U3s[:, b]))
                    for i in range(3) for k in range(d) for b in range(3) if ms[k] + ch[i] + ch[b] == l + 1]
            P = sp.Matrix.hstack(*cols); B = (P.H*A*P).applyfunc(sp.simplify)
            lam = (j*(j + 2) - 2*(tt - 3)*j - 2*(tt - 2)*(tt + 4))/tt
            det = sp.simplify((B - (lam + 2*(j + 2) - 4*(j + 3)/tt)*sp.eye(B.shape[0])).det())
            okf &= bool(det == 0)
        rec.check("exact (sympy), j = 1, 2, 3: det(B_{j, l+1} - (j+2)^2/t + 2t) = 0 identically in t", ok=okf)


# ------------------------------------------------------------------------------------------------
def part_E(rec, args):
    rec.head("E1. Section 7: the family and the edges (sectors j <= 12)")
    b0 = np.zeros(9); b0[0] = 1.0; rng = np.random.default_rng(6); wq = wo = 0.0
    for _ in range(10):
        x, y, t = rng.uniform(-6, 1), rng.uniform(0, 3), rng.uniform(1, 10); H, G, m = sector(0.0, x, y, t)
        wq = max(wq, abs(b0 @ H.real @ b0 - (2*y*y + 4*t))); wo = max(wo, np.abs(G.conj().T @ b0).max())
    rec.check("the state theta^0 (x) tau_0 of j = 0 is gauge-orthogonal with Rayleigh quotient 2y^2 + 4t, constant in x", float(max(wq, wo)), tol=1e-10)
    for t in (2.0, 3.0, 4.0):
        y = np.sqrt(t)
        for mode, ref in (("H + GG^*", PAPER["edges_HGG"][int(t)]), ("slice", PAPER["edges_slice"][int(t)])):
            f = (lambda x: min(gap_blocks(j, x, y, t)[0] for j in range(13))) if mode != "slice" else (lambda x: min(gap_slice(j, x, y, t) for j in range(13)))
            if f(ref - 0.08) > 0 and f(ref + 0.08) < 0:
                rec.check("upper edge x^* at t = %g, y = sqrt t, %s (paper: %.2f)" % (t, mode, ref), float(brentq(f, ref - 0.08, ref + 0.08, xtol=1e-11)), ref, 6e-3)
            else:
                rec.check("upper edge x^* at t = %g, y = sqrt t, %s: sign change near %.2f" % (t, mode, ref), ok=False)
    for lab, y in (("y=sqrt3", np.sqrt(3.0)), ("y=1.5", 1.5)):
        f = lambda x: min(gap_blocks(j, x, y, 3.0)[0] for j in range(13)); ref = PAPER["x_star_t3"][lab]
        rec.check("edge of H + GG^* at t = 3, %s against the root of P_2 in the research note wp3" % lab, float(brentq(f, ref - 0.05, ref + 0.05, xtol=1e-13)), ref, 1e-9)
    x, y, t = 0.1, np.sqrt(10.0), 10.0
    rec.check("(x, y, t) = (0.1, sqrt 10, 10): the sector j = 120 lies below the twist (paper: 0.58 below)", gap_blocks(120, x, y, t)[0], PAPER["undercut_j120"], 6e-3)
    rec.note("the first sector that undercuts the twist at that field", next(j for j in range(0, 400) if gap_blocks(j, x, y, t)[0] < 0))
    rec.check("at the same field the twist is still the floor of every sector j <= 12", ok=all(gap_blocks(j, x, y, t)[0] > 0 for j in range(13)))

    rec.head("E2. Theorem 7.3: the box D = [-3, -1.5] x [0.5, 3] x [3, 10]")
    D = [(-3.0, -1.5), (0.5, 3.0), (3.0, 10.0)]; rng = np.random.default_rng(2026)
    pts = [(a, b, c) for a in (D[0][0], sum(D[0])/2, D[0][1]) for b in (D[1][0], sum(D[1])/2, D[1][1]) for c in (D[2][0], sum(D[2])/2, D[2][1])]
    pts += [tuple(rng.uniform(lo, hi) for lo, hi in D) for _ in range(20 if args.quick else 220)]
    best = (np.inf,); gbest = (np.inf,)
    for (x, y, t) in pts:
        g = min((gap_blocks(j, x, y, t) + (j,)) for j in range(80))
        if g[0] < best[0]: best = (g[0], g[2], g[1], x, y, t)
        gg = np.inf
        for l in ([40, 40.5, 41, 47, 70, 200] if args.quick else [40, 40.5, 41, 43, 47, 55, 70, 100, 200, 600]):
            Gm, ok, xs = gersh_rows(l, x, y, t); gg = min(gg, float(np.where(ok, Gm, np.inf).min()/l))
        if gg < gbest[0]: gbest = (gg, x, y, t)
    rec.note("points", "%d: the 27 points of the 3 x 3 x 3 grid of corners, edge and face centres, and %d random" % (len(pts), len(pts) - 27))
    rec.check("sectors j < 80: every non-twist block lies above the twist at every point", float(best[0]), ok=best[0] > 0,
              note="smallest gap in sector j = %d, block q = %g, at (x, y, t) = (%.3f, %.3f, %.3f)" % best[1:])
    rec.check("sectors j >= 80: G > 0 on every row for the values of l tried (40 and up)", float(gbest[0]), ok=gbest[0] > 0, note="smallest G/l at (x, y, t) = (%.3f, %.3f, %.3f)" % gbest[1:])
    if not args.quick:
        fb = (np.inf,)
        for (x, y, t) in ([(-1.5, y, t) for y in np.linspace(0.5, 3, 11) for t in np.linspace(3, 10, 15)] + [(x, 3.0, t) for x in np.linspace(-3, -1.5, 7) for t in np.linspace(3, 10, 15)]
                          + [(x, y, 3.0) for x in np.linspace(-3, -1.5, 7) for y in np.linspace(0.5, 3, 11)]):
            g = min((gap_blocks(j, x, y, t) + (j,)) for j in range(21))
            if g[0] < fb[0]: fb = (g[0], g[2], g[1], x, y, t)
        rec.check("the smallest gap on the faces x = -1.5, y = 3 and t = 3 is at the corner (-1.5, 3, 3)", [fb[3], fb[4], fb[5]], [-1.5, 3.0, 3.0], note="gap %.4f in sector j = %d, block q = %g" % fb[:3])
    rec.note("gap at the corner (-1.5, 3, 3), sectors j = 0, 1, 2, 3, 4, 8, 20, 40, 79", [round(gap_blocks(j, -1.5, 3.0, 3.0)[0], 3) for j in (0, 1, 2, 3, 4, 8, 20, 40, 79)])


# ------------------------------------------------------------------------------------------------
def part_F(rec, args):
    repo = os.path.abspath(args.repo); scr = os.path.join(repo, "scripts"); res = os.path.join(repo, "research", "su2-floor-family-20261119")
    rec.head("F1. The committed receipts against the totals quoted in the paper")
    if not (os.path.isdir(scr) and os.path.isdir(res)):
        rec.check("the folder given by --repo holds scripts/ and research/su2-floor-family-20261119/", ok=False); return
    rd = lambda f: json.load(open(os.path.join(res, f)))
    rows = {}
    for f, key in (("block_cert_j40.json", "cert_j40"), ("block_cert_j41_99.json", "cert_j41_99")):
        d = rd(f); rs = d["rows"]; rows.update({r["j"]: r for r in rs}); p = PAPER[key]
        rec.check("%s: every sector present, every non-twist block counted (j + 3 per sector), no failure" % f,
                  ok=d["all_certified"] and [r["j"] for r in rs] == list(range(d["jmin"], d["jmax"] + 1)) and all(r["blocks"] == r["j"] + 3 and not r["fails"] for r in rs))
        rec.check("%s: blocks and block-slices" % f, [sum(r["blocks"] for r in rs), sum(r["slices"] for r in rs)], [p["blocks"], p["slices"]])
        mm = min(r["min_margin_eta_minus_eps"] for r in rs)
        rec.check("%s: smallest margin eta - eps" % f, float(mm), p["margin"], 0.05*p["margin"], note="in the sector j = %d" % min(rs, key=lambda r: r["min_margin_eta_minus_eps"])["j"])
        rec.note("%s: CPU-hours recorded" % f, round(sum(r["seconds"] for r in rs)/3600, 2))
    d = rd("floor_large_j.json"); A, B = d["regionA"], d["regionB"]; p = PAPER["gershgorin"]
    rec.check("floor_large_j.json: boxes in the two regions", [sum(v["pieces"] for v in A.values()), sum(v["pieces"] for v in B.values())], [p["boxes_A"], p["boxes_B"]])
    la, lb = min(v["min_lower_bound"] for v in A.values()), min(v["min_lower_bound"] for v in B.values())
    rec.check("floor_large_j.json: smallest certified lower bounds are at least those quoted (5.9e-4 and 0.85)", [la, lb], ok=d["all_proved"] and p["lower_A"] <= la < 1.03*p["lower_A"] and p["lower_B"] <= lb < 1.03*p["lower_B"])
    d = rd("family_block_cert_j80.json"); rs = d["rows"]; p = PAPER["family_cert"]
    rec.check("family_block_cert_j80.json: 80 sectors j = 0..79, every block, no failure", ok=d["all_certified"] and [r["j"] for r in rs] == list(range(80)) and all(r["blocks"] == r["j"] + 3 and not r["fails"] for r in rs))
    rec.check("family_block_cert_j80.json: boxes", sum(r["certified_boxes"] for r in rs), p["boxes"])
    rec.check("family_block_cert_j80.json: smallest per-box slack", float(min(r["min_margin"] for r in rs)), p["slack"], 0.05*p["slack"])
    rec.note("family_block_cert_j80.json: CPU-hours recorded", round(sum(r["seconds"] for r in rs)/3600, 1))
    rec.note("the block-certificate receipts hold totals per sector, not the slices", "the slices tile [2.75, 10] by construction: four quarters, each bisected until certified or recorded as a failure")

    try:
        import mpmath, sympy                                                  # noqa: F401
    except ImportError:
        rec.note("reruns skipped", "mpmath and sympy are needed to run the paper's certificates"); return
    sys.path.insert(0, scr); argv0 = list(sys.argv)
    try:
        rec.head("F2. The paper's double-precision blocks against the blocks built here")
        sys.argv = [argv0[0]]
        import ricci_su2_block_interval_cert as BC
        Dm = BC.D; rng = np.random.default_rng(12); wd = 0.0
        for _ in range(20):
            j = int(rng.integers(0, 40)); l = j/2; t = float(rng.uniform(2.75, 10)); w = block_eigs(l, *berger(t), t)[0]; fd = Dm.frame_data(t)
            for q_ in range(len(w)):
                st, Bq = Dm.block(t, j, q_ - l - 2, fd); here = w[q_][~np.isnan(w[q_])]
                wd = max(wd, np.abs(np.linalg.eigvalsh(Bq) - here).max()/max(1.0, np.abs(here).max()))
        rec.check("eigenvalues of the paper's blocks (ricci_su2_charge_block_direct.block) equal those built here, 20 random (j < 40, t), every q (relative)", wd, tol=1e-10)

        rec.head("F3. Rerun of the paper's Gershgorin certificate (ricci_su2_floor_large_j.py)")
        import tempfile
        out = os.path.join(tempfile.mkdtemp(), "large_j.json"); sys.argv = ["ricci_su2_floor_large_j.py", out, "50", "20", "2.75", "10"]
        import ricci_su2_floor_large_j as FL
        t0 = time.time()
        with contextlib.redirect_stdout(io.StringIO()): FL.main()
        new = json.load(open(out)); old = rd("floor_large_j.json")
        rec.check("the rerun equals the committed receipt: every box count and every lower bound", ok=all(new[k] == old[k] for k in ("L0", "X0", "t_range", "regionA", "regionB", "all_proved")), note="%.1f s" % (time.time() - t0))

        rec.head("F4. Rerun of the paper's interval block certificate (ricci_su2_block_interval_cert.py), chosen sectors")
        sys.argv = [argv0[0]]
        for j in [int(s) for s in args.cert_sectors.split(",") if s.strip() != ""]:
            r = BC.task((j, 2.75, 10.0)); c = rows[j]
            same = (r["blocks"], r["slices"], len(r["fails"])) == (c["blocks"], c["slices"], len(c["fails"]))
            dm = abs(r["min_margin_eta_minus_eps"] - c["min_margin_eta_minus_eps"])
            rec.check("j = %d: %d blocks, %d slices, no failure, as in the receipt; smallest margin %.6g" % (j, r["blocks"], r["slices"], r["min_margin_eta_minus_eps"]),
                      ok=same and not r["fails"] and dm <= 1e-9*max(1.0, abs(c["min_margin_eta_minus_eps"])), note="margin differs by %.1e; %.1f s here, %.1f s in the receipt" % (dm, r["seconds"], c["seconds"]))
    finally:
        sys.argv = argv0


# ------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Recomputation of 'The Floor Theorem for the Yang-Mills Hessian at the Berger Field' (v3.3)")
    ap.add_argument("--quick", action="store_true", help="coarser grids")
    ap.add_argument("--repo", default=None, help="folder holding scripts/ and research/ of the paper's code and data (enables Part F)")
    ap.add_argument("--cert-sectors", default=None, help="sectors of the block certificate that Part F reruns (default 0,4,37,1,2,52; with --quick: 0)")
    ap.add_argument("--only", choices=list("ABCDEF"), default=None, help="run one part only")
    ap.add_argument("--out", default="floor_theorem_check_receipt.json", help="where to write the receipt")
    args = ap.parse_args()
    if args.cert_sectors is None: args.cert_sectors = "0" if args.quick else "0,4,37,1,2,52"
    rec = Rec()
    print("floor_theorem_check.py %s  --  'The Floor Theorem for the Yang-Mills Hessian at the Berger Field', version 3.3" % VERSION)
    print("python %s, numpy %s, scipy %s" % (sys.version.split()[0], np.__version__, scipy.__version__))
    print("options: %s" % vars(args))
    parts = [("A", part_A), ("B", part_B), ("C", part_C), ("D", part_D), ("E", part_E)]
    for name, fun in parts:
        if args.only in (None, name): fun(rec, args)
    if args.only in (None, "F"):
        if args.repo: part_F(rec, args)
        elif args.only == "F": print("Part F needs --repo PATH")
    npass = sum(1 for c in rec.checks if c["ok"]); nfail = len(rec.checks) - npass
    rec.head("Summary")
    print("%d gates: %d passed, %d failed" % (len(rec.checks), npass, nfail))
    for c in rec.checks:
        if not c["ok"]: print("   FAILED: %s" % c["name"])
    for line in NOT_COVERED: print("   not covered: %s" % line)
    if not args.repo: print("   Part F (receipts and reruns of the paper's certificates) was not run: no --repo")
    receipt = {"script": "floor_theorem_check.py", "version": VERSION, "paper": "The Floor Theorem for the Yang-Mills Hessian at the Berger Field, v3.3, doi:10.5281/zenodo.24471504",
               "not_covered": NOT_COVERED, "reference_numbers": PAPER, "python": sys.version.split()[0], "numpy": np.__version__, "scipy": scipy.__version__,
               "options": vars(args), "script_sha256": _sha256(os.path.abspath(__file__)), "runtime_seconds": round(time.time() - rec.t0, 1),
               "gates": len(rec.checks), "passed": npass, "failed": nfail, "checks": rec.checks, "values": rec.values}
    with open(args.out, "w") as f: json.dump(_js(receipt), f, indent=1)
    print("receipt written to %s" % args.out)
    sys.exit(0 if nfail == 0 else 1)


if __name__ == "__main__":
    main()
