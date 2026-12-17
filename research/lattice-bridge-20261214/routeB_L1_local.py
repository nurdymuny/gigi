"""Route B, L1: local versus global errors, and the ordering average.
Registration: docs/research/lattice-routeB-L1-local-registration-2026-12-16.md (e29608dd).

Variant (c) at s = 1/2, the three fields of the global checks, interpolant X = I_h a. For every tetrahedron t:
- the curvature term: the scheme's curvature energy on t (the 24-ordering average, and separately the single ordering
  by vertex index) minus the integral over t of <F, [a ^ a]>;
- the face-error part: Q_t(L) - Q_t(Phi), as in the split;
- the interpolation part: Q_t(Phi) minus the integral over t of |d_A a|^2.

The continuum integrals use a conical Gauss rule on each tetrahedron, pulled back to the sphere. The densities are in
closed form: d_A a as in the split, and F(e_i, e_j) = (s^2 - s) theta(e_i) x theta(e_j), constant in the left-invariant
frame. The local measures are RMS error densities over tetrahedra (e_t / vol_t) and over vertex stars, with the global
relative error alongside. Gates GA-GD are as registered.
usage: python3.11 routeB_L1_local.py OUT.json MESHES [nogates]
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
import routeB_L1_split as SP                # noqa: E402
import routeB_m2 as M2                      # noqa: E402
import routeB_m2c as MC                     # noqa: E402

S = 0.5
CHUNK = 3000
PAIRS3 = ((0, 1), (0, 2), (1, 2))


def theta_frame(y):
    """theta(e_k) for the left-invariant orthonormal frame e_k = y i_k, TAU coordinates: (..., 3 frames, 3)."""
    e = LG.frame(y)
    Yd = np.conj(np.swapaxes(L.qm(y), -1, -2))
    return np.stack([L.coords(Yd @ L.qm(e[..., k, :])) for k in range(3)], -2)


def curvature_frame(y, s):
    """F(e_i, e_j) for (i, j) in PAIRS3, in closed form: (..., 3 pairs, 3)."""
    th = theta_frame(y)
    return (s * s - s) * np.stack([np.cross(th[..., i, :], th[..., j, :]) for i, j in PAIRS3], -2)


def gate_curvature(rng, n=100):
    """GA: the closed-form F against the tiny-loop curvature of the global checks."""
    L.S = S
    y = L.normalize(rng.standard_normal((n, 4)))
    e = LG.frame(y)
    ref = np.stack([LG.two_form(LG.curvature_loop, y, e[:, i], e[:, j]) for i, j in PAIRS3], 1)
    got = curvature_frame(y, S)
    return float(np.abs(got - ref).max() / np.abs(ref).max())


def tet_rule(P, T, n=6):
    """Points (nT, k, 4) and weights (nT, k) of a conical Gauss rule on each tetrahedron, pulled back to the sphere."""
    Lm, W = LG.conical(n)
    X = P[T]
    E = np.transpose(X[:, 1:] - X[:, :1], (0, 2, 1))
    Gam = np.einsum("tak,tal->tkl", E, E)
    ys, ws = [], []
    for lam, w in zip(Lm, W):
        x = np.einsum("v,tva->ta", lam, X); r = np.linalg.norm(x, axis=1)
        c = np.einsum("tak,ta->tk", E, x / r[:, None])
        G = (Gam - np.einsum("tk,tl->tkl", c, c)) / (r ** 2)[:, None, None]
        ys.append(x / r[:, None]); ws.append(w / 6 * np.sqrt(np.linalg.det(G)))
    return np.stack(ys, 1), np.stack(ws, 1)


def continuum_local(fld, y, w):
    """Per-tetrahedron integrals of |d_A a|^2 and <F, [a ^ a]>."""
    e = LG.frame(y)
    curl = sum((SP.density(fld, y, e[..., i, :], e[..., j, :], S) ** 2).sum(-1) for i, j in PAIRS3)
    Fy = curvature_frame(y, S)
    a = [fld(y, e[..., k, :]) for k in range(3)]
    curv = sum((Fy[..., q, :] * 2 * np.cross(a[i], a[j])).sum(-1) for q, (i, j) in enumerate(PAIRS3))
    return (w * curl).sum(-1), (w * curv).sum(-1)


def cw_single(I, A, Ul, sig=(0, 1, 2, 3)):
    """routeB_m2.cw_average for one ordering (by vertex index), not averaged."""
    base = sig[0]; r = {v: k for k, v in enumerate(sig)}
    R = np.empty((len(I), 6, 3, 3))
    for p, (i, j) in enumerate(M2.PAIRS):
        R[:, p] = A[:, base, i] if r[i] < r[j] else A[:, base, j] @ A[:, j, i]
    Fx = np.zeros((len(I), 4, 3, 3))
    for f, tri in enumerate(M2.TRIPLES):
        a, b, c = sorted(tri, key=lambda v: r[v])
        W0 = Ul[:, a, b] @ Ul[:, b, c] @ Ul[:, c, a]
        Fx[:, f] = M2.cross_mat(M2.perm_sign((a, b, c)) * np.einsum("tij,tj->ti", A[:, base, a], M2.su2_log_coords(W0)))
    Sm = -np.einsum("tfpq,tfij->tpqij", I, Fx)
    return np.einsum("tpai,tpqab,tqbj->tpqij", R, Sm, R, optimize=True)


def quad(xt, blocks):
    return np.einsum("tpi,tpqij,tqj->t", xt, blocks, xt)


def local_mesh(name, fields, recorded, split_rec, log):
    L.S = S
    C, info = L.mesh(name)
    T = M2.tets_of(C)
    E = np.array(C.edges)
    h = float(np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E[:, 0]], C.P[E[:, 1]]), -1, 1)).max())
    bg = C.background(S)
    X = [LG.interpolant(C, f) for f in fields]
    nT, nf = len(T), len(fields)
    keys = ("curv_avg", "curv_one", "face", "interp")
    err = {k: np.zeros((nf, nT)) for k in keys}
    vol = np.zeros(nT)
    sums = {k: np.zeros(nf) for k in ("cont_curl", "cont_curv", "curl_t", "curv_t", "xKx", "xCx", "EL", "EP")}
    for c0 in range(0, nT, CHUNK):
        Tc = T[c0:c0 + CHUNK]; sl = slice(c0, c0 + len(Tc))
        _, M2t, It, _ = MC.metric_masses(C.P, Tc)
        eidx, A = M2.local_frames(C, bg["adU"], Tc)
        Ul = M2.local_U(bg["U"], eidx)
        kb, cb, cb1 = M2.k_average(M2t, A), M2.cw_average(It, A, Ul), cw_single(It, A, Ul)
        Kc, Cc = M2.assemble(kb, eidx, C.nE), M2.assemble(cb, eidx, C.nE)
        y, w = tet_rule(C.P, Tc)
        vol[sl] = w.sum(-1)
        for k, fld in enumerate(fields):
            xt = X[k].reshape(-1, 3)[eidx]
            cc, cv = continuum_local(fld, y, w)
            curl_t, curv_t, curv1_t = quad(xt, kb), quad(xt, cb), quad(xt, cb1)
            Phi = np.zeros((len(Tc), 4, 4, 3))
            for f, (i, j, l) in enumerate(M2.TRIPLES):
                for a, b, c in ((i, j, l), (j, l, i), (l, i, j)):
                    Phi[:, f, a] = SP.phi(fld, C.P[Tc[:, a]], C.P[Tc[:, b]], C.P[Tc[:, c]], S)
            EL_t, EP_t = np.zeros(len(Tc)), np.zeros(len(Tc))
            for sig in M2.PERMS:
                base = sig[0]; r = {v: q for q, v in enumerate(sig)}
                WL = np.empty((len(Tc), 4, 3)); WP = np.empty((len(Tc), 4, 3))
                for f, tri in enumerate(M2.TRIPLES):
                    order = tuple(sorted(tri, key=lambda v: r[v]))
                    carry = A[:, base, order[0]]
                    val = sum(np.einsum("tij,tj->ti", blk, xt[:, M2.PAIRS.index(e_)])
                              for e_, blk in M2.face_blocks(A, order).items())
                    WL[:, f] = M2.perm_sign(order) * np.einsum("tij,tj->ti", carry, val)
                    WP[:, f] = np.einsum("tij,tj->ti", carry, Phi[:, f, order[0]])
                EL_t += np.einsum("tfg,tfi,tgi->t", M2t, WL, WL) / 24
                EP_t += np.einsum("tfg,tfi,tgi->t", M2t, WP, WP) / 24
            err["curv_avg"][k, sl] = curv_t - cv
            err["curv_one"][k, sl] = curv1_t - cv
            err["face"][k, sl] = EL_t - EP_t
            err["interp"][k, sl] = EP_t - cc
            for nm, v in (("cont_curl", cc.sum()), ("cont_curv", cv.sum()), ("curl_t", curl_t.sum()), ("curv_t", curv_t.sum()),
                          ("xKx", X[k] @ (Kc @ X[k])), ("xCx", X[k] @ (Cc @ X[k])), ("EL", EL_t.sum()), ("EP", EP_t.sum())):
                sums[nm][k] += float(v)
    star_e = {k: np.zeros((nf, C.n)) for k in keys}
    star_v = np.zeros(C.n)
    for q in range(4):
        np.add.at(star_v, T[:, q], vol)
        for k in keys:
            for m in range(nf):
                np.add.at(star_e[k][m], T[:, q], err[k][m])
    Cc_, Cv_ = np.array(recorded["curl"]), np.array(recorded["curv"])
    sr = split_rec
    out = dict(info=info, h=h, tets=int(nT), volume=float(vol.sum()),
               GB=float(max(np.abs(sums["cont_curl"] - Cc_).max() / np.abs(Cc_).max(), np.abs(sums["cont_curv"] - Cv_).max() / np.abs(Cv_).max())),
               GC=float(max(np.abs(sums["curl_t"] - sums["xKx"]).max() / np.abs(sums["xKx"]).max(),
                            np.abs(sums["curv_t"] - sums["xCx"]).max() / np.abs(sums["xCx"]).max(),
                            np.abs(sums["EL"] - sums["xKx"]).max() / np.abs(sums["xKx"]).max())),
               GD=float((np.abs((sums["EL"] - sums["EP"]) - (np.array(sr["xKx"]) - np.array(sr["E_exact"]))) / np.array(sr["C"])).max()),
               sums={k: v.tolist() for k, v in sums.items()})
    for k in keys:
        dens = err[k] / vol[None, :]
        sdens = star_e[k] / star_v[None, :]
        denom = Cv_ if k.startswith("curv") else Cc_
        out[k] = dict(tet_rms=np.sqrt((dens ** 2).mean(1)).tolist(), star_rms=np.sqrt((sdens ** 2).mean(1)).tolist(),
                      global_rel=(err[k].sum(1) / denom).tolist())
    log(f"mesh {name} (h {h:.4f}, {nT} tets): gates GB {out['GB']:.1e}, GC {out['GC']:.1e}, GD {out['GD']:.1e}; "
        + "; ".join(f"{k}: tet {[f'{v:.3e}' for v in out[k]['tet_rms']]}, star {[f'{v:.3e}' for v in out[k]['star_rms']]}, "
                    f"global {[f'{v:.2e}' for v in out[k]['global_rel']]}" for k in keys))
    return out


if __name__ == "__main__":
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    meshes = sys.argv[2].split(",")
    fields = [L.Field(np.random.default_rng(7 + k)) for k in range(3)]
    rec = json.load(open(HERE / "routeB_L1_global.json"))["continuum"]["0.5"]
    recorded = dict(curl=[r["curl"] for r in rec], curv=[r["curv"] for r in rec])
    split = {}
    for part in ("a", "2w", "2wm"):
        split.update(json.load(open(HERE / f"routeB_L1_split_{part}.json"))["meshes"])
    out = dict(registration="e29608dd", meshes={})
    if not (len(sys.argv) > 3 and sys.argv[3] == "nogates"):
        out["GA"] = gate_curvature(np.random.default_rng(31))
        log(f"GA, closed-form curvature against the tiny loops: {out['GA']:.1e}")
    for name in meshes:
        out["meshes"][name] = local_mesh(name, fields, recorded, split[name]["0.5"], log)
        json.dump(out, open(sys.argv[1], "w"), indent=1)
