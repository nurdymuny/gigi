"""Route B, L2: the check of the twisted-mass lemma.
Lemma and registration: docs/research/lattice-routeB-L2-mass-lemma-2026-12-17.md (5fb75232).

For each mesh, at s = 1/2:
- kappa_t = || |M1_t| ||_2 / lambda_min(M1_t), for the scalar sphere-metric Whitney 1-form mass of each tetrahedron;
- eps_t = the max over orderings and edge pairs of ||R_p^T R_q - I||_2. These are rotations, so the norm is
  sqrt(3 - tr);
- the lemma's bound delta_h = max_t kappa_t eps_t;
- the actual delta = max |mu| over (M1W - M1) v = mu M1 v. This uses floating extreme eigenvalues, the largest and
  smallest by LOBPCG against the mass, with residuals.
usage: python3.11 routeB_L2_mass.py OUT.json MESHES
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1 as L                       # noqa: E402
import routeB_m2 as M2                      # noqa: E402
import routeB_m2c as MC                     # noqa: E402

CHUNK = 6000


def carries(A, sig):
    """The 3x3 carries R_p of routeB_m2.m1_average for one ordering: (nT, 6, 3, 3)."""
    base = sig[0]; r = {v: k for k, v in enumerate(sig)}
    R = np.empty((len(A), 6, 3, 3))
    for p, (i, j) in enumerate(M2.PAIRS):
        R[:, p] = A[:, base, i] if r[i] < r[j] else A[:, base, j] @ A[:, j, i]
    return R


def cg_solve(M, D):
    def solve(b):
        b = np.asarray(b).ravel()
        try:
            x, info = sla.cg(M, b, rtol=1e-13, maxiter=5000, M=D)
        except TypeError:
            x, info = sla.cg(M, b, tol=1e-13, maxiter=5000, M=D)
        assert info == 0, info
        return x
    return solve


def mass_mesh(name, log):
    C, info = L.mesh(name)
    T = M2.tets_of(C)
    E = np.array(C.edges)
    h_edges = np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E[:, 0]], C.P[E[:, 1]]), -1, 1))
    h = float(h_edges.max())
    bg, bg0 = C.background(0.5), C.background(0.0)
    n3 = 3 * C.nE
    M1W, M1 = sp.csr_matrix((n3, n3)), sp.csr_matrix((n3, n3))
    kap, eps, ht = np.zeros(len(T)), np.zeros(len(T)), np.zeros(len(T))
    for c0 in range(0, len(T), CHUNK):
        Tc = T[c0:c0 + CHUNK]; sl = slice(c0, c0 + len(Tc))
        M1t, _, _, _ = MC.metric_masses(C.P, Tc)
        eidx, A = M2.local_frames(C, bg["adU"], Tc)
        _, A0 = M2.local_frames(C, bg0["adU"], Tc)
        M1W = M1W + M2.assemble(M2.m1_average(M1t, A), eidx, C.nE)
        M1 = M1 + M2.assemble(M2.m1_average(M1t, A0), eidx, C.nE)
        ev = np.linalg.eigvalsh(M1t)
        kap[sl] = np.linalg.eigvalsh(np.abs(M1t))[:, -1] / ev[:, 0]
        e_t = np.zeros(len(Tc))
        for sig in M2.PERMS:
            R = carries(A, sig)
            tr = np.einsum("tpai,tqai->tpq", R, R)
            e_t = np.maximum(e_t, np.sqrt(np.clip(3.0 - tr, 0.0, None)).max(axis=(1, 2)))
        eps[sl] = e_t
        ht[sl] = h_edges[eidx].max(axis=1)
    M1W, M1 = M1W.tocsr(), M1.tocsr()
    D = (M1W - M1).tocsr()
    Pre = sp.diags(1.0 / M1.diagonal())
    rng = np.random.default_rng(43)
    mus, vecs = [], []
    for largest in (True, False):
        X0 = rng.standard_normal((n3, 8))
        w_, V_ = sla.lobpcg(D, X0, B=M1, M=Pre, largest=largest, tol=1e-10, maxiter=2000)
        k = int(np.argmax(w_)) if largest else int(np.argmin(w_))
        mus.append(float(w_[k])); vecs.append(V_[:, k])
    mu, V = np.array(mus), np.stack(vecs, 1)
    res = np.linalg.norm(D @ V - (M1 @ V) * mu, axis=0) / np.linalg.norm(D @ V, axis=0)
    delta = float(np.abs(mu).max())
    bound = float((kap * eps).max())
    out = dict(info=info, h=h, tets=int(len(T)), delta=delta, mu=mu.tolist(), residuals=res.tolist(), bound=bound,
               kappa_max=float(kap.max()), eps_max=float(eps.max()), eps_over_h=float((eps / ht).max()),
               s0_identity=float(abs(M1 - M1).max()))
    log(f"mesh {name} (h {h:.4f}): delta {delta:.4e} (mu {[f'{x:.4e}' for x in mu]}, residuals {[f'{x:.1e}' for x in res]}); "
        f"bound max kappa eps {bound:.4e}; kappa max {out['kappa_max']:.3f}; eps max {out['eps_max']:.4e}; eps/h max "
        f"{out['eps_over_h']:.4f}; delta/h {delta / h:.4f}")
    return out


if __name__ == "__main__":
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    out = dict(registration="5fb75232", meshes={})
    for name in sys.argv[2].split(","):
        out["meshes"][name] = mass_mesh(name, log)
        json.dump(out, open(sys.argv[1], "w"), indent=1)
