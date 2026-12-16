"""Route B, an exploratory check (not registered): the flat (s = 0) Maxwell spectrum with Whitney forms and the SPHERE's
metric, pulled back to each flat tetrahedron by the radial projection Theta(x) = x / |x| (the setting of Licht's §8 and
Holst-Stern), instead of the flat polytope's metric. Question: does the polytope's positive bias (routeB_flat_high)
disappear, with the clusters converging like h^2 from above (a conforming Rayleigh-Ritz on the exact sphere)?
In the tetrahedron's orthonormal frame Q, at the point x (|x| < 1), with b = Q^T x/|x|:
  G = (I - b b^T) / |x|^2,   G^-1 = |x|^2 (I + b b^T / (1 - |b|^2)),   sqrt(det G) = sqrt(1 - |b|^2) / |x|^3;
  1-forms: <W_p, W_q> = W_p^T G^-1 W_q sqrt(det G);  2-forms (Euclidean proxies): W_f^T G W_h / sqrt(det G).
Quadrature: Stroud's conical product rule with N points per direction (Gauss-Jacobi), checked on monomials.
usage: python3.11 routeB_flat_exact_metric.py OUT.json
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import eigsh
from scipy.special import roots_jacobi, roots_legendre

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_flat_high as FH               # noqa: E402
import routeB_m2 as M2                      # noqa: E402
import stageB_measure as SB                 # noqa: E402
import stageD_level2 as L2                  # noqa: E402

N = 5


def conical_rule(n=N):
    x1, w1 = roots_jacobi(n, 2, 0); x2, w2 = roots_jacobi(n, 1, 0); x3, w3 = roots_legendre(n)
    t1, t2, t3 = (1 + x1) / 2, (1 + x2) / 2, (1 + x3) / 2
    w1, w2, w3 = w1 / 8, w2 / 4, w3 / 2
    L = []; W = []
    for a in range(n):
        for b in range(n):
            for c in range(n):
                l1 = t1[a]; l2 = t2[b] * (1 - t1[a]); l3 = t3[c] * (1 - t1[a]) * (1 - t2[b])
                L.append([1 - l1 - l2 - l3, l1, l2, l3]); W.append(6 * w1[a] * w2[b] * w3[c])
    return np.array(L), np.array(W)


def check_rule(L, W):
    worst = 0.0
    for al in [(3, 0, 0, 0), (1, 1, 1, 0), (2, 2, 1, 1), (4, 0, 2, 1), (0, 3, 3, 2)]:
        exact = math.prod(math.factorial(a) for a in al) * 6 / math.factorial(sum(al) + 3)
        worst = max(worst, abs(float(W @ np.prod(L ** np.array(al), axis=1)) - exact) / exact)
    return worst


def exact_metric_masses(P, T, L, W, flat=False):
    """Whitney 1- and 2-form masses with the pulled-back sphere metric (flat=True: the Euclidean metric, a control)."""
    X = P[T]                                                  # (nT, 4, 4)
    A = X[:, 1:] - X[:, :1]
    Q, _ = np.linalg.qr(np.transpose(A, (0, 2, 1)))           # (nT, 4, 3): the frame
    Y = np.einsum("tva,tak->tvk", X - X[:, :1], Q)
    coef = np.linalg.inv(np.concatenate([Y, np.ones(Y.shape[:2] + (1,))], axis=2))
    g = np.transpose(coef[:, :3, :], (0, 2, 1))               # gradients in that frame
    vol = np.abs(np.linalg.det(Y[:, 1:] - Y[:, :1])) / 6
    nT = len(T); M1 = np.zeros((nT, 6, 6)); M2_ = np.zeros((nT, 4, 4))
    for lam, wq in zip(L, W):
        x = np.einsum("v,tva->ta", lam, X)                   # quadrature points in R^4
        r = np.linalg.norm(x, axis=1)
        b = np.einsum("tak,ta->tk", Q, x / r[:, None])
        bb = np.einsum("ti,tj->tij", b, b); nb2 = np.einsum("ti,ti->t", b, b)
        I3 = np.eye(3)[None]
        G = (I3 - bb) / (r ** 2)[:, None, None]
        Gi = (r ** 2)[:, None, None] * (I3 + bb / (1 - nb2)[:, None, None])
        sq = np.sqrt(1 - nb2) / r ** 3
        if flat:
            G = Gi = np.broadcast_to(I3, (nT, 3, 3)); sq = np.ones(nT)
        Wp = np.stack([lam[i] * g[:, j] - lam[j] * g[:, i] for i, j in M2.PAIRS], 1)                       # (nT, 6, 3)
        Wf = np.stack([2 * (lam[i] * np.cross(g[:, j], g[:, k]) + lam[j] * np.cross(g[:, k], g[:, i])
                            + lam[k] * np.cross(g[:, i], g[:, j])) for i, j, k in M2.TRIPLES], 1)          # (nT, 4, 3)
        M1 += wq * np.einsum("tpa,tab,tqb->tpq", Wp, Gi, Wp) * (vol * sq)[:, None, None]
        M2_ += wq * np.einsum("tfa,tab,thb->tfh", Wf, G, Wf) * (vol / sq)[:, None, None]
    return M1, M2_


if __name__ == "__main__":
    t0 = time.time()
    log = lambda s: print(f"[{time.time() - t0:7.1f}s] {s}", flush=True)       # noqa: E731
    L, W = conical_rule()
    log(f"conical rule, {len(W)} points: weights sum {W.sum():.15f}; worst relative error on degree-3 to degree-8 monomials "
        f"{check_rule(L, W):.1e}")
    poly = json.load(open(HERE / "routeB_flat_high.json"))
    out = {}
    for name in ("0", "1", "2w"):
        C = SB.Complex(int(name)) if name in ("0", "1") else L2.ComplexV2(L2.ALPHA_V2W)
        T = M2.tets_of(C)
        eidx = np.array([[C.eid[(int(t[i]), int(t[j]))] for i, j in M2.PAIRS] for t in T])
        tri = {tuple(int(v) for v in f): k for k, f in enumerate(C.tris)}
        fids = np.array([[tri[(int(t[i]), int(t[j]), int(t[k]))] for i, j, k in M2.TRIPLES] for t in T])
        M1t, M2t = exact_metric_masses(C.P, T, L, W)
        # control: with the Euclidean metric the same quadrature must reproduce the exact Whitney masses
        q1, q2 = exact_metric_masses(C.P, T[:200], L, W, flat=True)
        e1, e2 = M2.whitney_batch(C.P, T[:200])
        ctrl = max(float(np.abs(q1 - e1).max() / np.abs(e1).max()), float(np.abs(q2 - e2).max() / np.abs(e2).max()))
        vol_poly = float(sum(M2.tet_geometry(C.P, T[c0:c0 + 20000])[1].sum() for c0 in range(0, len(T), 20000)))

        def asm(B, idx, n):
            k = idx.shape[1]
            M = sp.csr_matrix((B.ravel(), (np.repeat(idx, k, axis=1).ravel(), np.tile(idx, (1, k)).ravel())), shape=(n, n))
            return 0.5 * (M + M.T)
        Mm1 = asm(M1t, eidx, C.nE); Mm2 = asm(M2t, fids, len(C.tris))
        r_, c_, v_ = [], [], []
        for k, (i, j, l) in enumerate(C.tris):
            for e, s in (((j, l), 1), ((i, l), -1), ((i, j), 1)):
                r_.append(k); c_.append(C.eid[e]); v_.append(s)
        D1 = sp.csr_matrix((v_, (r_, c_)), shape=(len(C.tris), C.nE))
        K = (D1.T @ Mm2 @ D1).tocsr()
        vals = eigsh(K, k=min(110, K.shape[0] - 2), M=Mm1.tocsr(), sigma=14.0, which="LM", return_eigenvectors=False)
        cl = FH.clusters(np.array(vals))
        # the total volume measured by the pulled-back metric (must be 2 pi^2 up to quadrature) vs the polytope's
        vol_exact = 0.0
        for c0 in range(0, len(T), 20000):
            Tc = T[c0:c0 + 20000]; X = C.P[Tc]
            gq, vq = M2.tet_geometry(C.P, Tc)
            Q, _ = np.linalg.qr(np.transpose(X[:, 1:] - X[:, :1], (0, 2, 1)))
            for lam, wq in zip(L, W):
                x = np.einsum("v,tva->ta", lam, X); r = np.linalg.norm(x, axis=1)
                b = np.einsum("tak,ta->tk", Q, x / r[:, None])
                vol_exact += float((wq * vq * np.sqrt(1 - np.einsum("ti,ti->t", b, b)) / r ** 3).sum())
        out[name] = dict(h=poly[name]["h"], exact_metric=cl, polytope=poly[name]["whitney"], volume_exact_metric=vol_exact,
                         volume_polytope=vol_poly, volume_sphere=2 * math.pi ** 2,
                         quadrature_control=ctrl)
        log(f"mesh {name}: quadrature with the Euclidean metric vs the exact Whitney masses: {ctrl:.1e}; volumes: pulled-back "
            f"metric {vol_exact:.10f}, polytope {vol_poly:.8f}, 2 pi^2 {2 * math.pi ** 2:.10f}")
        log(f"  exact metric: " + ", ".join(f"{c['smooth']} -> {c['mean']:.5f} ({c['mean_error']:+.5f}) [{c['lo']:.4f}, {c['hi']:.4f}]" for c in cl))
        log(f"  polytope    : " + ", ".join(f"{c['smooth']} -> {c['mean']:.5f} ({c['mean_error']:+.5f})" for c in poly[name]["whitney"]))
        json.dump(out, open(sys.argv[1], "w"), indent=1)
    for a, b in (("0", "1"), ("1", "2w")):
        ca = {c["smooth"]: c for c in out[a]["exact_metric"]}; cb = {c["smooth"]: c for c in out[b]["exact_metric"]}
        s = []
        for lam in ca:
            if lam in cb:
                rt = ca[lam]["mean_error"] / cb[lam]["mean_error"]
                p = math.log(abs(rt)) / math.log(out[a]["h"] / out[b]["h"]) if rt > 0 else float("nan")
                s.append(f"{lam}: ratio {rt:.2f} (p {p:.2f})")
        log(f"{a} -> {b}, exact metric: " + "; ".join(s))
