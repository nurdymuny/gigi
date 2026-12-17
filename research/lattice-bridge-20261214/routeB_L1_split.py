"""Route B, L1: the twisted curl-energy split.
Registration: docs/research/lattice-routeB-L1-curl-split-registration-2026-12-16.md (414ef811).

For variant (c) and a test field a with interpolant X = I_h a:
- C = the continuum energy of d_A a;
- E_scheme = X.K_W.X;
- E_exact = the same form rebuilt from face values, with the exact twisted face integrals Phi in place of the
  lattice face values.

The rebuild mirrors routeB_m2.k_average reading by reading:
- for each tetrahedron and each of its 24 vertex orderings, each face is read at its first vertex in its ordered
  orientation (signed as in k_average);
- the value is carried to the ordering's base vertex by the lattice transports;
- the four carried values are paired through the sphere-metric 2-form mass, and the result is averaged.

For an ordered face, the sign times the exact value is the cyclic exact value at the first vertex, because a 2-form
integral only changes sign with orientation. The lattice value of a reversed loop also picks up Ad(hol^-1), and that
is part of the face error.

The signed parts share one denominator: r_int = (E_exact - C)/C and r_face = (E_scheme - E_exact)/C. The density
(d_A a)(U, V) = da(U, V) + s (theta(U) x a(V) - theta(V) x a(U)), theta = y^-1 dy, is used in closed form. Gates G1-G5
are as registered.
usage: python3.11 routeB_L1_split.py OUT.json [MESHES [nogates]]   (default meshes: 0,1,1m,2w,2wm)
With "nogates", G1 and G2 (which do not depend on the mesh list) are skipped, for meshes run in a parallel process.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1 as L                       # noqa: E402
import routeB_L1_global as LG               # noqa: E402
import routeB_m2 as M2                      # noqa: E402
import routeB_m2c as MC                     # noqa: E402

RULE, RULE_FINE = L.tri_rule(8), L.tri_rule(12)
CHUNK = 3000


def density(fld, y, U, V, s):
    """(d_A a)_y(U, V) in TAU coordinates, in closed form."""
    Qs = fld.Qd + np.transpose(fld.Qd, (0, 1, 3, 2))
    dal = fld.B + np.einsum("ikjm,...m->...ikj", Qs, y)                         # d_j al[i, k]
    da = np.einsum("...ikj,...j,...k->...i", dal, U, V) - np.einsum("...ikj,...j,...k->...i", dal, V, U)
    if s == 0:
        return da
    Yd = np.conj(np.swapaxes(L.qm(y), -1, -2))
    thU, thV = L.coords(Yd @ L.qm(U)), L.coords(Yd @ L.qm(V))
    return da + s * (np.cross(thU, fld(y, V)) - np.cross(thV, fld(y, U)))


def param(x, b, c, u, v):
    """y = normalize(x + u (b - x) + v (c - x)) and its derivatives in u and v."""
    eb, ec = (b - x)[..., None, :], (c - x)[..., None, :]
    p = x[..., None, :] + u[..., None] * eb + v[..., None] * ec
    r = np.linalg.norm(p, axis=-1, keepdims=True)
    y = p / r
    du = (eb - y * np.sum(y * eb, -1, keepdims=True)) / r
    dv = (ec - y * np.sum(y * ec, -1, keepdims=True)) / r
    return y, du, dv


def phi(fld, x, b, c, s, rule=RULE):
    """Phi^(x) = int over the geodesic face (x, b, c) of Ad(T_{x->y}) d_A a, read at x (N1's rule and transports)."""
    u, v, w = rule
    y, du, dv = param(x, b, c, u, v)
    D = density(fld, y, du, dv, s)
    T = L.transport(np.broadcast_to(x[..., None, :], y.shape), y)
    return np.einsum("k,...kij,...kj->...i", w, L.ad(T), D)


def continuum(fld, y, w, s, chunk=20000):
    tot = 0.0
    for c0 in range(0, len(y), chunk):
        yy, ww = y[c0:c0 + chunk], w[c0:c0 + chunk]
        e = LG.frame(yy)
        dens = sum((density(fld, yy, e[:, i], e[:, j], s) ** 2).sum(-1) for i, j in ((0, 1), (0, 2), (1, 2)))
        tot += float(ww @ dens)
    return tot


def gate_density(C, fields, rng, n=100):
    """G1: the closed form against N1's tiny-loop density at s = 1/2, one random point on each of n random faces."""
    L.S = 0.5
    tris = np.array(C.tris)
    worst = 0.0
    for fld in fields:
        F = tris[rng.choice(len(tris), size=n, replace=False)]
        x, b, c = C.P[F[:, 0]], C.P[F[:, 1]], C.P[F[:, 2]]
        uu = rng.uniform(0, 1, (n, 1)); vv = rng.uniform(0, 1, (n, 1)) * (1 - uu)
        _, Dt = L.dAa(fld, x, b, c, uu, vv)
        y, du, dv = param(x, b, c, uu, vv)
        Dc = density(fld, y, du, dv, 0.5)
        worst = max(worst, float(np.abs(Dc - Dt).max() / np.abs(Dt).max()))
    return worst


def split_mesh(name, fields, cont, log):
    C, info = L.mesh(name)
    T = M2.tets_of(C)
    E = np.array(C.edges)
    h = float(np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E[:, 0]], C.P[E[:, 1]]), -1, 1)).max())
    out = dict(info=info, h=h, tets=int(len(T)))
    rng = np.random.default_rng(23)
    # G4: the face rule
    L.S = 0.5
    tris = np.array(C.tris)
    F = tris[rng.choice(len(tris), size=min(2000, len(tris)), replace=False)]
    g4 = 0.0
    for fld in fields:
        a64 = phi(fld, C.P[F[:, 0]], C.P[F[:, 1]], C.P[F[:, 2]], 0.5, RULE)
        a144 = phi(fld, C.P[F[:, 0]], C.P[F[:, 1]], C.P[F[:, 2]], 0.5, RULE_FINE)
        g4 = max(g4, float(np.abs(a64 - a144).max() / np.abs(a144).max()))
    out["G4_rule"] = g4
    for s in (0.5, 0.0):
        L.S = s
        bg = C.background(s)
        X = [LG.interpolant(C, f) for f in fields]
        xKx, EL, EP = np.zeros(3), np.zeros(3), np.zeros(3)
        for c0 in range(0, len(T), CHUNK):
            Tc = T[c0:c0 + CHUNK]
            _, M2t, _, _ = MC.metric_masses(C.P, Tc)
            eidx, A = M2.local_frames(C, bg["adU"], Tc)
            KWc = M2.assemble(M2.k_average(M2t, A), eidx, C.nE)
            for k, fld in enumerate(fields):
                xKx[k] += float(X[k] @ (KWc @ X[k]))
                xt = X[k].reshape(-1, 3)[eidx]
                Phi = np.zeros((len(Tc), 4, 4, 3))
                for f, (i, j, l) in enumerate(M2.TRIPLES):
                    for a, b, c in ((i, j, l), (j, l, i), (l, i, j)):
                        Phi[:, f, a] = phi(fld, C.P[Tc[:, a]], C.P[Tc[:, b]], C.P[Tc[:, c]], s)
                for sig in M2.PERMS:
                    base = sig[0]; r = {v: q for q, v in enumerate(sig)}
                    WL = np.empty((len(Tc), 4, 3)); WP = np.empty((len(Tc), 4, 3))
                    for f, tri in enumerate(M2.TRIPLES):
                        order = tuple(sorted(tri, key=lambda v: r[v]))
                        carry = A[:, base, order[0]]
                        val = sum(np.einsum("tij,tj->ti", blk, xt[:, M2.PAIRS.index(e)])
                                  for e, blk in M2.face_blocks(A, order).items())
                        WL[:, f] = M2.perm_sign(order) * np.einsum("tij,tj->ti", carry, val)
                        WP[:, f] = np.einsum("tij,tj->ti", carry, Phi[:, f, order[0]])
                    EL[k] += float(np.einsum("tfg,tfi,tgi->", M2t, WL, WL)) / 24
                    EP[k] += float(np.einsum("tfg,tfi,tgi->", M2t, WP, WP)) / 24
        Cs = np.array(cont[str(s)])
        row = dict(C=Cs.tolist(), xKx=xKx.tolist(), E_rebuilt=EL.tolist(), E_exact=EP.tolist(),
                   G3_rebuild=float(np.abs(EL - xKx).max() / np.abs(xKx).max()),
                   r_total=((xKx - Cs) / Cs).tolist(), r_int=((EP - Cs) / Cs).tolist(), r_face=((xKx - EP) / Cs).tolist())
        out[str(s)] = row
        log(f"mesh {name} (h {h:.4f}, {len(T)} tets), s = {s}: rebuild {row['G3_rebuild']:.1e}; r_total "
            f"{[round(v, 6) for v in row['r_total']]}, r_int {[round(v, 6) for v in row['r_int']]}, r_face "
            f"{[f'{v:.3e}' for v in row['r_face']]}")
    log(f"mesh {name}: face rule 64 vs 144 points {g4:.1e}")
    return out


if __name__ == "__main__":
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    meshes = sys.argv[2].split(",") if len(sys.argv) > 2 else ["0", "1", "1m", "2w", "2wm"]
    fields = [L.Field(np.random.default_rng(7 + k)) for k in range(3)]
    rec = json.load(open(HERE / "routeB_L1_global.json"))["continuum"]
    out = dict(registration="414ef811", meshes={})
    recorded = {str(s): [r["curl"] for r in rec[str(s)]] for s in (0.5, 0.0)}
    if not (len(sys.argv) > 3 and sys.argv[3] == "nogates"):
        C1, _ = L.mesh("1")
        out["G1_density"] = gate_density(C1, fields, np.random.default_rng(29))
        log(f"G1, closed-form density against the tiny loops: {out['G1_density']:.1e}")
        y, w = LG.sphere_points(8)
        cont = {}
        for s in (0.5, 0.0):
            cont[str(s)] = [continuum(f, y, w, s) for f in fields]
        out["continuum_closed"] = cont
        out["G2_continuum"] = max(abs(a - b) / abs(b) for s in ("0.5", "0.0") for a, b in zip(cont[s], recorded[s]))
        log(f"G2, continuum recomputed in closed form: {cont}; against the recorded values {out['G2_continuum']:.1e}")
    for name in meshes:
        out["meshes"][name] = split_mesh(name, fields, recorded, log)
        json.dump(out, open(sys.argv[1], "w"), indent=1)
