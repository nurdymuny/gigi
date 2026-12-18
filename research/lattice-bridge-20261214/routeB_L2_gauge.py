"""Route B, L2: the gauge slice.
Registration: docs/research/lattice-routeB-L2-gauge-registration-2026-12-17.md (2e7a9fb8).

For variant (c), the lowest 40 generalized eigenvalues of Delta_h = G^T M1W G against the site mass M0W:
- G is the lattice gauge map, (G xi)_e = xi_x - Ad(U_e) xi_y;
- M1W is the scheme's twisted 1-form mass (routeB_m2.m1_average with the sphere metric);
- M0W is the sphere-metric Whitney 0-form mass, times I_3.

Runs at s = 1/2 (scored) and at s = 0 (the normalization control). The smooth reference at s = 1/2 is
2(l(l+1) + r(r+1) - 1): 1 (x4), 2 (x6), 6 (x9), 7 (x16). Floating shift-and-invert at -0.1, with residuals reported.
Gates H0-H3 are as registered.
usage: python3.11 routeB_L2_gauge.py OUT.json MESHES
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1 as L                       # noqa: E402
import routeB_L1_global as LG               # noqa: E402
import routeB_L1_local as LL                # noqa: E402
import routeB_m2 as M2                      # noqa: E402
import routeB_m2c as MC                     # noqa: E402

CHUNK = 6000
K = 40
THRESH = (1.5, 2.5, 6.5, 7.5)
SMOOTH_COUNTS = (4, 10, 19, 35)


def smooth_field(rng, s):
    """A random polynomial adjoint field xi (degree <= 2 on R^4) and its covariant derivative D_A xi (TAU coordinates)."""
    c0 = rng.standard_normal(3); B = rng.standard_normal((3, 4)); Q = rng.standard_normal((3, 4, 4))
    Qs = Q + np.transpose(Q, (0, 2, 1))

    def xi(y):
        return c0 + np.einsum("ik,...k->...i", B, y) + np.einsum("ikl,...k,...l->...i", Q, y, y)

    def DA(y, v):
        d = np.einsum("ik,...k->...i", B, v) + np.einsum("ikl,...k,...l->...i", Qs, y, v)
        if s == 0:
            return d
        th = L.coords(np.conj(np.swapaxes(L.qm(y), -1, -2)) @ L.qm(v))
        return d + s * np.cross(th, xi(y))
    return xi, DA


def gate_exact(C, bg, G, s, rng, n=200):
    """H0: the twisted de Rham map of D_A xi against -G xi on random edges, three random fields."""
    L.S = s
    E = np.array(C.edges)
    pick = rng.choice(len(E), size=min(n, len(E)), replace=False)
    worst = 0.0
    for _ in range(3):
        xi, DA = smooth_field(rng, s)
        X = L.duhamel(DA, C.P[E[pick, 0]], C.P[E[pick, 1]])
        Gxi = (G @ xi(C.P).ravel()).reshape(-1, 3)[pick]
        worst = max(worst, float(np.abs(X + Gxi).max() / np.abs(X).max()))
    return worst


def build(C, s_values):
    T = M2.tets_of(C)
    Lm, _ = LG.conical(6)
    bgs = {s: C.background(s) for s in s_values}
    M1W = {s: sp.csr_matrix((3 * C.nE, 3 * C.nE)) for s in s_values}
    rows, cols, vals = [], [], []
    for c0 in range(0, len(T), CHUNK):
        Tc = T[c0:c0 + CHUNK]
        M1t, _, _, _ = MC.metric_masses(C.P, Tc)
        for s in s_values:
            eidx, A = M2.local_frames(C, bgs[s]["adU"], Tc)
            M1W[s] = M1W[s] + M2.assemble(M2.m1_average(M1t, A), eidx, C.nE)
        _, w = LL.tet_rule(C.P, Tc)
        M0t = np.einsum("tk,ka,kb->tab", w, Lm, Lm)
        rows.append(np.repeat(Tc, 4, axis=1).ravel()); cols.append(np.tile(Tc, (1, 4)).ravel()); vals.append(M0t.ravel())
    M0 = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(C.n, C.n))
    M0 = 0.5 * (M0 + M0.T)
    return T, bgs, {s: m.tocsr() for s, m in M1W.items()}, M0


def gauge_mesh(name, log):
    C, info = L.mesh(name)
    E = np.array(C.edges)
    h = float(np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E[:, 0]], C.P[E[:, 1]]), -1, 1)).max())
    T, bgs, M1W, M0 = build(C, (0.5, 0.0))
    out = dict(info=info, h=h, tets=int(len(T)), sites=int(C.n),
               H1_mass=float(abs(M0.sum() - 2 * math.pi ** 2) / (2 * math.pi ** 2)))
    M0f = sp.kron(M0, sp.eye(3)).tocsr()
    for s in (0.5, 0.0):
        G = C.gauge_map(bgs[s])
        D = (G.T @ M1W[s] @ G).tocsr()
        D = 0.5 * (D + D.T)
        mu, V = sla.eigsh(D, k=K, M=M0f, sigma=-0.1, which="LM")
        order = np.argsort(mu); mu, V = mu[order], V[:, order]
        DV = D @ V
        res = np.linalg.norm(DV - (M0f @ V) * mu, axis=0) / np.maximum(np.linalg.norm(DV, axis=0), 1e-300)
        row = dict(eigenvalues=mu.tolist(), residuals=res.tolist())
        if s == 0.5:
            row["H0_exact"] = gate_exact(C, bgs[s], G, s, np.random.default_rng(41))
            row["counts"] = [int((mu < t).sum()) for t in THRESH]
            row["top_computed"] = float(mu[-1])
            row["cluster_errors"] = [float(abs(mu[:4].mean() - 1)), float(abs(mu[4:10].mean() - 2))]
        out[str(s)] = row
        log(f"mesh {name} (h {h:.4f}), s = {s}: lowest {[round(float(x), 6) for x in mu[:12]]}; "
            f"largest residual {max(res[np.abs(mu) > 1e-8]) if s == 0.5 else max(res):.1e}"
            + (f"; counts below {THRESH}: {row['counts']} (smooth {SMOOTH_COUNTS}); cluster errors {row['cluster_errors']}; "
               f"H0 {row['H0_exact']:.1e}" if s == 0.5 else ""))
    log(f"mesh {name}: H1 (scalar mass against 2 pi^2) {out['H1_mass']:.1e}")
    return out


if __name__ == "__main__":
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    out = dict(registration="2e7a9fb8", meshes={})
    for name in sys.argv[2].split(","):
        out["meshes"][name] = gauge_mesh(name, log)
        json.dump(out, open(sys.argv[1], "w"), indent=1)
