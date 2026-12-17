"""Route B, L2: check 2 of the twisted-mass lemma, the certified local constant.
Registration: docs/research/lattice-routeB-L2-mass-lemma-2026-12-17.md, "Check 2" (8e158e3c).

For every tetrahedron t, at s = 1/2, take the scheme's local 18x18 matrices as computed:
- M1_t = (scalar sphere-metric Whitney 1-form mass) (x) I_3;
- M1W_t = the 24-ordering average of the carried form (routeB_m2.m1_average).

The floating extremes of the local pencil (M1W_t, M1_t) give rho_t+ and rho_t-, pushed out by a relative 1e-6. Then
(1 + rho_t+) M1_t - M1W_t and M1W_t - (1 - rho_t-) M1_t are each proved positive definite by
routeB_newchart.verified_inertia, with the rounding of forming them included. Reported per mesh:
- whether every tetrahedron is certified;
- rho = max_t rho_t (target 1: rho < 1 gives a certified positive lower mass bound on that mesh);
- max_t rho_t / h_t (evidence on target 2);
- the first check's Ritz deviation, for the consistency check rho >= delta.
usage: python3.11 routeB_L2_mass_cert.py OUT.json MESHES
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1 as L                       # noqa: E402
import routeB_m2 as M2                      # noqa: E402
import routeB_m2c as MC                     # noqa: E402
import routeB_newchart as NC                # noqa: E402

CHUNK = 6000
PUSH = 1e-6


def local_matrices(M1t, A):
    """(M1_t, M1W_t) as (n, 18, 18), rows (edge p, component i), as routeB_m2.m1_average assembles them."""
    n = len(M1t)
    W = M2.m1_average(M1t, A)                                               # (n, 6, 6, 3, 3) [t, p, q, i, j]
    M1W = np.transpose(W, (0, 1, 3, 2, 4)).reshape(n, 18, 18)
    M1 = np.einsum("tpq,ij->tpiqj", M1t, np.eye(3)).reshape(n, 18, 18)
    return M1, M1W


def pencil_extremes(M1t, M1W):
    """Floating extreme eigenvalues of (M1W_t, M1t (x) I_3) for every t, via the Cholesky factor of M1t."""
    n = len(M1t)
    Li = np.linalg.inv(np.linalg.cholesky(M1t))
    W5 = M1W.reshape(n, 6, 3, 6, 3)
    Cm = np.einsum("tap,tpiqj,tbq->taibj", Li, W5, Li).reshape(n, 18, 18)
    ev = np.linalg.eigvalsh(0.5 * (Cm + np.transpose(Cm, (0, 2, 1))))
    return ev[:, 0], ev[:, -1]


def certify_pd(K, scale):
    """verified_inertia on K, with the rounding of forming it; True if every eigenvalue is certified positive."""
    epsK = (2 * NC.UR * NC.nb(np.abs(scale)) + NC.UR * NC.nb(np.abs(K))) * (1 + 1e-10)
    r = NC.verified_inertia(K, epsK)
    return bool(r["certified"] and r["neg"] == 0), r.get("margin", 0.0)


def cert_mesh(name, ritz, log):
    C, info = L.mesh(name)
    T = M2.tets_of(C)
    E = np.array(C.edges)
    h_edges = np.arccos(np.clip(np.einsum("ea,ea->e", C.P[E[:, 0]], C.P[E[:, 1]]), -1, 1))
    bg = C.background(0.5)
    nT = len(T)
    rho_p, rho_m, ht = np.zeros(nT), np.zeros(nT), np.zeros(nT)
    ok, margin = np.zeros(nT, bool), np.full(nT, np.inf)
    for c0 in range(0, nT, CHUNK):
        Tc = T[c0:c0 + CHUNK]; sl = slice(c0, c0 + len(Tc))
        M1t, _, _, _ = MC.metric_masses(C.P, Tc)
        eidx, A = M2.local_frames(C, bg["adU"], Tc)
        M1, M1W = local_matrices(M1t, A)
        lo, hi = pencil_extremes(M1t, M1W)
        rp = np.maximum(hi - 1, 0) * (1 + PUSH) + 1e-12
        rm = np.maximum(1 - lo, 0) * (1 + PUSH) + 1e-12
        rho_p[sl], rho_m[sl] = rp, rm
        ht[sl] = h_edges[eidx].max(axis=1)
        for k in range(len(Tc)):
            Sp = (1 + rp[k]) * M1[k]
            okp, mp = certify_pd(Sp - M1W[k], Sp)
            Sm = (1 - rm[k]) * M1[k]
            okm, mm = certify_pd(M1W[k] - Sm, Sm)
            ok[c0 + k] = okp and okm
            margin[c0 + k] = min(mp, mm)
    rho = np.maximum(rho_p, rho_m)
    out = dict(info=info, tets=int(nT), h=float(h_edges.max()), all_certified=bool(ok.all()), failures=int((~ok).sum()),
               min_margin=float(margin.min()), rho=float(rho.max()), rho_plus=float(rho_p.max()), rho_minus=float(rho_m.max()),
               rho_over_h=float((rho / ht).max()), tets_rho_ge_1=int((rho >= 1).sum()),
               rho_quantiles=[float(np.quantile(rho, q)) for q in (0.5, 0.9, 0.99, 0.999)], ritz_delta=ritz)
    log(f"mesh {name} ({nT} tets, h {out['h']:.4f}): all certified {out['all_certified']} (failures {out['failures']}, smallest "
        f"margin {out['min_margin']:.3g}); rho {out['rho']:.4e} (+ {out['rho_plus']:.4e}, - {out['rho_minus']:.4e}); "
        f"max rho_t/h_t {out['rho_over_h']:.4f}; tets with rho_t >= 1: {out['tets_rho_ge_1']}; quantiles (50, 90, 99, 99.9%) "
        f"{[f'{q:.3e}' for q in out['rho_quantiles']]}; Ritz delta {ritz:.4e}")
    return out


if __name__ == "__main__":
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)       # noqa: E731
    ritz = {}
    for part in ("a", "2w", "2wm"):
        for k, v in json.load(open(HERE / f"routeB_L2_mass_{part}.json"))["meshes"].items():
            ritz[k] = v["delta"]
    out = dict(registration="8e158e3c", meshes={})
    for name in sys.argv[2].split(","):
        out["meshes"][name] = cert_mesh(name, ritz[name], log)
        json.dump(out, open(sys.argv[1], "w"), indent=1)
