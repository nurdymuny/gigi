"""Route B, L1 (registration: docs/research/lattice-routeB-L1-twisted-consistency-registration-2026-12-16.md): the
face-level checks N0 and N1 of twisted consistency.

Background: the round sphaleron midpoint in the lattice's gauge, A = s g^-1 dg with g(y) = y and s = 1/2; along the
geodesic from p to q its transport is T = exp(s log(p^-1 q)), the lattice link. Transport ODE: T' = T A(gamma').
Twisted de Rham map: X_{p->q} = int_0^1 Ad(T(t)) a(gamma'(t)) dt (Duhamel; 20-point Gauss-Legendre), the derivative of
the transport of A + eps a, read at p as U -> exp(eps X) U. Lattice coboundary at base x of the loop x -> b -> c:
L^(x) = X_xb + Ad(U_xb) X_bc + Ad(U_xb U_bc) X_cx. Smooth target: Phi^(x) = int_f Ad(T_{x->y}) (d_A a)_y over the
geodesic triangle (radial image of the flat one), with (d_A a)_y(d_u y, d_v y) from tiny-loop linearised holonomies
(Richardson in the loop size) and a 64-point collapsed Gauss rule on the reference triangle.
Per-face error E^(x) = L^(x) - Phi^(x); base-point average E_bar = mean over the three cyclic base points, carried to
the face's first vertex along its edges.
usage: python3.11 routeB_L1.py OUT.json
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from scipy.special import roots_jacobi, roots_legendre

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_R1 as R1                      # noqa: E402  (moved meshes)
import stageB_measure as SB                 # noqa: E402

S = 0.5
TAU = np.array(SB.TAU)
GL_X, GL_W = roots_legendre(20)
GL_T, GL_W = (GL_X + 1) / 2, GL_W / 2
DELTA = 1e-3


def qm(p):
    """R^4 -> 2x2 complex (q2m), vectorised and linear."""
    a, b, c, d = p[..., 0], p[..., 1], p[..., 2], p[..., 3]
    return np.stack([np.stack([a + 1j * b, c + 1j * d], -1), np.stack([-c + 1j * d, a - 1j * b], -1)], -2)


def mq(M):
    return np.stack([M[..., 0, 0].real, M[..., 0, 0].imag, M[..., 0, 1].real, M[..., 0, 1].imag], -1)


def coords(M):
    return np.stack([(-2 * np.einsum("ab,...ba->...", TAU[i], M)).real for i in range(3)], -1)


def ad(T):
    return SB.ad_batch(T)


def geodesic(P, Q):
    """h = P^dag Q = cos(th) + sin(th) u; returns th, u (2x2) for batches of unit quaternion matrices."""
    h = np.einsum("...ba,...bc->...ac", P.conj(), Q)
    c = np.clip(np.einsum("...aa->...", h).real / 2, -1, 1)
    th = np.arccos(c)
    u = (h - c[..., None, None] * np.eye(2)) / np.sin(th)[..., None, None]
    return th, u


def expu(th, u, t):
    return np.cos(t * th)[..., None, None] * np.eye(2) + np.sin(t * th)[..., None, None] * u


def transport(p, q):
    th, u = geodesic(qm(p), qm(q))
    return expu(th, u, S)


class Field:
    """A random su(2)-valued 1-form, polynomial of degree <= 2 in the coordinates of R^4 (canonical gauge)."""

    def __init__(self, rng):
        self.c = rng.standard_normal((3, 4))
        self.B = rng.standard_normal((3, 4, 4))
        self.Qd = rng.standard_normal((3, 4, 4, 4)) * 0.5

    def __call__(self, y, v):
        al = self.c + np.einsum("ikl,...l->...ik", self.B, y) + np.einsum("iklm,...l,...m->...ik", self.Qd, y, y)
        return np.einsum("...ik,...k->...i", al, v)


def duhamel(fld, p, q):
    """X_{p->q} (TAU coordinates) for batches of edges p -> q (unit 4-vectors)."""
    P, Q = qm(p), qm(q)
    th, u = geodesic(P, Q)
    out = 0.0
    for t, w in zip(GL_T, GL_W):
        E = expu(th, u, t)
        g = mq(np.einsum("...ab,...bc->...ac", P, E))                          # gamma(t)
        dg = mq(np.einsum("...ab,...bc,...cd->...ad", P, E, u) * th[..., None, None])    # gamma'(t)
        out = out + w * np.einsum("...ij,...j->...i", ad(expu(th, u, S * t)), fld(g, dg))
    return out


def lin_hol(fld, x, b, c):
    """Linearised holonomy at x of the loop x -> b -> c -> x, from exact edge transports."""
    Uxb, Ubc = transport(x, b), transport(b, c)
    return (duhamel(fld, x, b) + np.einsum("...ij,...j->...i", ad(Uxb), duhamel(fld, b, c))
            + np.einsum("...ij,...j->...i", ad(Uxb @ Ubc), duhamel(fld, c, x)))


def normalize(p):
    return p / np.linalg.norm(p, axis=-1, keepdims=True)


def tri_rule(n=8):
    x1, w1 = roots_jacobi(n, 1, 0); x2, w2 = roots_legendre(n)
    s1, s2 = (1 + x1) / 2, (1 + x2) / 2
    u = np.repeat(s1, n); v = np.tile(s2, n) * (1 - u)
    w = np.repeat(w1 / 4, n) * np.tile(w2 / 2, n)                        # sums to 1/2, the reference triangle's area
    return u, v, w


TRI = tri_rule()


def dAa(fld, x, b, c, u, v):
    """(d_A a)_y(d_u y, d_v y) at y = normalize(x + u (b - x) + v (c - x)), via tiny loops and Richardson."""
    def point(uu, vv):
        return normalize(x[..., None, :] + uu[..., None] * (b - x)[..., None, :] + vv[..., None] * (c - x)[..., None, :])
    y = point(u, v)
    D = []
    for k in range(3):
        d = DELTA / 2 ** k
        L = lin_hol(fld, y, point(u + d, v), point(u, v + d))
        D.append(2 * L / d ** 2)
    return y, (8 * D[2] - 6 * D[1] + D[0]) / 3


def face_errors(fld, x, b, c):
    """E^(x), E^(b), E^(c) and the base-point average carried to x, for batches of faces (x, b, c)."""
    u, v, w = TRI
    y, Dy = dAa(fld, x, b, c, np.broadcast_to(u, x.shape[:-1] + u.shape), np.broadcast_to(v, x.shape[:-1] + v.shape))
    out = {}
    for name, (p, q, r) in (("x", (x, b, c)), ("b", (b, c, x)), ("c", (c, x, b))):
        Tpy = transport(np.broadcast_to(p[..., None, :], y.shape), y)
        Phi = np.einsum("k,...kij,...kj->...i", w, ad(Tpy), Dy)
        out[name] = lin_hol(fld, p, q, r) - Phi
    Ebar = (out["x"] + np.einsum("...ij,...j->...i", ad(transport(x, b)), out["b"])
            + np.einsum("...ij,...j->...i", ad(transport(x, c)), out["c"])) / 3
    return out, Ebar


def checks_N0(C, fld, rng, n=40):
    """Transport ODE (RK4) against the lattice links; Duhamel against a finite difference of the perturbed ODE."""
    bg = C.background(S)
    E = np.array(C.edges)
    pick = rng.choice(len(E), size=min(n, len(E)), replace=False)
    worst_U = worst_X = 0.0
    for e in pick:
        p, q = C.P[E[e, 0]], C.P[E[e, 1]]
        P, Q = qm(p), qm(q)
        th, u = geodesic(P, Q)

        def rhs(t, T, eps):
            Et = expu(th, u, t)
            g = mq(P @ Et); dg = mq(P @ Et @ u * th)
            A = S * np.conj(qm(g)).T @ qm(dg)
            if eps:
                A = A + eps * np.einsum("i,iab->ab", fld(g, dg), TAU)
            return T @ A

        def rk4(eps, n_steps=400):
            T = np.eye(2, dtype=complex); h = 1.0 / n_steps
            for k in range(n_steps):
                t = k * h
                k1 = rhs(t, T, eps); k2 = rhs(t + h / 2, T + h / 2 * k1, eps)
                k3 = rhs(t + h / 2, T + h / 2 * k2, eps); k4 = rhs(t + h, T + h * k3, eps)
                T = T + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            return T
        T0 = rk4(0.0)
        worst_U = max(worst_U, float(np.abs(T0 - bg["U"][e]).max()))
        eps = 1e-5
        Xp, Xm = rk4(eps) @ np.conj(T0).T, rk4(-eps) @ np.conj(T0).T
        Xfd = coords((Xp - Xm) / (2 * eps))
        Xd = duhamel(fld, p[None], q[None])[0]
        worst_X = max(worst_X, float(np.abs(Xfd - Xd).max() / np.abs(Xd).max()))
    return worst_U, worst_X


def mesh(name):
    if name == "0":
        C = SB.Complex(0); return C, {}
    if name in ("1", "2w"):
        C, _, info = R1.make_mesh(name, False); return C, info
    C, _, info = R1.make_mesh(name.split("m")[0], True); return C, info


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    fields = [Field(np.random.default_rng(7 + k)) for k in range(3)]
    out = {}
    for name in ("0", "1", "2w", "1m", "2wm"):
        C, info = mesh(name)
        rng = np.random.default_rng(11)
        wU, wX = checks_N0(C, fields[0], rng)
        tris = np.array(C.tris)
        pick = rng.choice(len(tris), size=min(2000, len(tris)), replace=False)
        F = tris[pick]
        x, b, c = C.P[F[:, 0]], C.P[F[:, 1]], C.P[F[:, 2]]
        hf = np.max([np.arccos(np.clip(np.einsum("ka,ka->k", p, q), -1, 1)) for p, q in ((x, b), (b, c), (c, x))], axis=0)
        r3, r4, rb = [], [], []
        for fld in fields:
            for c0 in range(0, len(F), 250):
                sl = slice(c0, c0 + 250)
                Es, Eb = face_errors(fld, x[sl], b[sl], c[sl])
                h = hf[sl]
                for nm in ("x", "b", "c"):
                    nE = np.linalg.norm(Es[nm], axis=-1)
                    r3.append(nE / h ** 3); r4.append(nE / h ** 4)
                rb.append(np.linalg.norm(Eb, axis=-1) / h ** 4)
        r3, r4, rb = np.concatenate(r3), np.concatenate(r4), np.concatenate(rb)
        stat = lambda z: dict(max=float(z.max()), rms=float(np.sqrt((z ** 2).mean())))     # noqa: E731
        out[name] = dict(info=info, faces=int(len(F)), h_max=float(hf.max()), h_mean=float(hf.mean()), N0_U=wU, N0_X=wX,
                         E_over_h3=stat(r3), E_over_h4=stat(r4), Ebar_over_h4=stat(rb))
        log(f"mesh {name}: {len(F)} faces, h mean {hf.mean():.4f}, max {hf.max():.4f}; N0: |ODE - link| {wU:.1e}, "
            f"|Duhamel - finite difference| {wX:.1e}; |E|/h^3 max {r3.max():.4f} rms {np.sqrt((r3**2).mean()):.4f}; "
            f"|E|/h^4 rms {np.sqrt((r4**2).mean()):.4f}; |Ebar|/h^4 max {rb.max():.4f} rms {np.sqrt((rb**2).mean()):.4f}")
        json.dump(out, open(sys.argv[1], "w"), indent=1)
