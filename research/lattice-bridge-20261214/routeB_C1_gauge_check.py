"""Compactness C1 (registration docs/research/lattice-routeB-C1-gauge-lift-registration-2026-12-17.md, 618d183f):
the registered floating check of Lemmas G and G'. For every mesh and field (24 rough, 6 smooth):
  rho_L2   = || lift(-G zeta) - D_A zeta_h || / || zeta_h ||_H1,
  rho_curl = || d_A(lift(-G zeta) - D_A zeta_h) || / || zeta_h ||_H1,
for the midpoint lift and the pinned lift, over all of S^3, with a collapsed Gauss-Legendre rule (8 per direction) on
every cell. d_A(D_A zeta) = [F, zeta] is used for the exact part; a finite-difference self-check of that identity, with
the reference's F, runs first.
usage: python3.11 routeB_C1_gauge_check.py mesh NAME OUT.json   (one mesh)
       python3.11 routeB_C1_gauge_check.py score OUT.json PARTS...
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.special import roots_legendre

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_L1_crime as R                 # noqa: E402
import routeB_m2 as M2                      # noqa: E402

PAIRS = M2.PAIRS
S = 0.5
NR, NS = 24, 6
EPS3, TH, DLX, DP = R.EPS3, R.TH, R.DLX, R.DP


def rule(N=8):
    x, w = roots_legendre(N)
    u, w = (x + 1) / 2, w / 2
    pts = []
    for i in range(N):
        for j in range(N):
            for k in range(N):
                u1, u2, u3 = u[i], u[j], u[k]
                lam = np.array([(1 - u1) * (1 - u2) * (1 - u3), u1, u2 * (1 - u1), u3 * (1 - u1) * (1 - u2)])
                pts.append((w[i] * w[j] * w[k] * (1 - u1) ** 2 * (1 - u2), lam))
    return pts


def fields(C, seed):
    rng = np.random.default_rng(seed)
    P = C.P / np.linalg.norm(C.P, axis=1)[:, None]
    rough = rng.standard_normal((NR, C.n, 3))
    smooth = []
    for _ in range(NS):
        c0 = rng.standard_normal(3); c1 = rng.standard_normal((3, 4)); c2 = rng.standard_normal((3, 4, 4)) * 0.5
        smooth.append(c0[None] + P @ c1.T + np.einsum("kab,va,vb->vk", c2, P, P))
    return np.concatenate([rough, np.array(smooth)])                        # (F, V, 3)


def cell_data(C, Tc, Z, adU, adV):
    X = C.P[Tc]                                                              # (n, 4, 4)
    E = X[:, 1:] - X[:, :1]
    Gam = np.einsum("tka,tla->tkl", E, E)
    Gi = np.linalg.inv(Gam)
    sdd = np.abs(np.linalg.det(X))
    d2 = sdd ** 2 / np.linalg.det(Gam)
    eidx = np.array([[C.eid[(int(t[i]), int(t[j]))] for i, j in PAIRS] for t in Tc])
    zv = Z[:, Tc]                                                            # (F, n, 4, 3)
    zv = np.transpose(zv, (1, 0, 2, 3))                                      # (n, F, 4, 3)
    Ys = {}
    for lift in ("mid", "pin"):
        Y = np.zeros(zv.shape[:2] + (6, 3))
        for p, (i, j) in enumerate(PAIRS):
            g = np.einsum("tab,tfb->tfa", adU[eidx[:, p]], zv[:, :, j]) - zv[:, :, i]   # Ad(U) zeta_y - zeta_x
            Y[:, :, p] = np.einsum("tba,tfb->tfa", adV[eidx[:, p]], g) if lift == "mid" else g
        Ys[lift] = Y
    h = np.max([np.linalg.norm(X[:, i] - X[:, j], axis=1) for i, j in PAIRS], axis=0)
    return dict(X=X, E=E, Gam=Gam, Gi=Gi, sdd=sdd, d2=d2, zv=zv, Y=Ys, h=h)


def point_terms(cd, lam):
    X, E = cd["X"], cd["E"]
    x = np.einsum("v,tva->ta", lam, X)
    r2 = np.einsum("ta,ta->t", x, x)
    c = np.einsum("tka,ta->tk", E, x)
    Th = np.einsum("iab,ta,tkb->tki", TH, x, E)                              # r2 theta(d_a y), TAU
    v = np.einsum("tkl,tl->tk", cd["Gi"], c)
    H = (cd["Gi"] + np.einsum("t,tk,tl->tkl", 1 / cd["d2"], v, v)) * (cd["sdd"] / r2)[:, None, None]
    Qm = r2[:, None, None] * cd["Gam"] - np.einsum("tk,tl->tkl", c, c)
    Psi = (S * S - S) / 2 / r2[:, None, None] ** 2 * np.einsum("cab,ijk,taj,tbk->tci", EPS3, EPS3, Th, Th)
    return x, r2, Th, H, Qm, Psi


def check_identity(C, T):
    """Finite-difference check of d_A(D_A zeta) = [F, zeta] with the reference's theta and F, on one cell."""
    rng = np.random.default_rng(3)
    t = T[len(T) // 3]
    X = C.P[t]; E = X[1:] - X[0]
    z = rng.standard_normal((4, 3))
    def DA(xi):
        lam = np.concatenate([[1 - xi.sum()], xi])
        x = lam @ X; r2 = x @ x
        Th = np.einsum("iab,a,kb->ki", TH, x, E) / r2
        zeta = lam @ z
        dz = DLX.T @ z                                                       # (3 a, 3)
        return dz + S * np.cross(Th, zeta[None]), Th, zeta, r2, x
    xi0 = np.array([0.21, 0.27, 0.19]); hs = 1e-5
    w0, Th, zeta, r2, x = DA(xi0)
    der = [(DA(xi0 + hs * np.eye(3)[a])[0] - DA(xi0 - hs * np.eye(3)[a])[0]) / (2 * hs) for a in range(3)]
    dual = np.zeros((3, 3))
    for cc, (a, b) in ((2, (0, 1)), (0, (1, 2)), (1, (2, 0))):
        dual[cc] = der[a][b] - der[b][a] + S * (np.cross(Th[a], w0[b]) - np.cross(Th[b], w0[a]))
    Psi = (S * S - S) / 2 * np.einsum("cab,ijk,aj,bk->ci", EPS3, EPS3, Th, Th)
    ref = np.cross(Psi, zeta[None])
    return float(np.abs(dual - ref).max() / np.abs(ref).max())


def mesh_check(name, pts, seed, chunk=1500, lo=0, hi=None):
    C, T = R.mesh_for(name)
    T = T[lo:hi]
    Z = fields(C, seed)
    adU = C.background(0.5)["adU"]; adV = C.background(0.25)["adU"]
    Fn = Z.shape[0]
    tot = {k: np.zeros(Fn) for k in ("H1", "L2_mid", "L2_pin", "curl_mid", "curl_pin")}
    loc = dict(L2_mid=0.0, L2_pin=0.0, curl_mid=0.0, curl_pin=0.0)
    for c0 in range(0, len(T), chunk):
        Tc = T[c0:c0 + chunk]
        cd = cell_data(C, Tc, Z, adU, adV)
        n = len(Tc)
        acc = {k: np.zeros((n, Fn)) for k in tot}
        dz = np.einsum("va,tfvk->tfak", DLX, cd["zv"])                        # (n, F, 3 a, 3), constant per cell
        dWY = {lift: np.einsum("pc,tfpk->tfck", DP, cd["Y"][lift]) for lift in ("mid", "pin")}   # d of the lift, constant
        for wt, lam in pts:
            x, r2, Th, H, Qm, Psi = point_terms(cd, lam)
            zeta = np.einsum("v,tfvk->tfk", lam, cd["zv"])
            Thn = (Th / r2[:, None, None])[:, None]                                         # theta(d_a y), (n, 1, 3, 3)
            DAz = dz + S * np.cross(Thn, zeta[:, :, None])                                   # (n, F, 3, 3)
            acc["H1"] += wt * (np.einsum("tfk,tfk->tf", zeta, zeta) * (cd["sdd"] / r2 ** 2)[:, None]
                               + np.einsum("tfak,tab,tfbk->tf", dz, H, dz))
            Wp = np.array([lam[i] * DLX[j] - lam[j] * DLX[i] for i, j in PAIRS])            # (6, 3)
            Fz = np.cross(Psi[:, None], zeta[:, :, None])                                  # [F, zeta] dual (n, F, 3 c, 3)
            for lift in ("mid", "pin"):
                Lf = np.einsum("pa,tfpk->tfak", Wp, cd["Y"][lift])
                e = Lf - DAz
                acc[f"L2_{lift}"] += wt * np.einsum("tfak,tab,tfbk->tf", e, H, e)
                tw = np.stack([np.cross(Thn[:, :, (c + 1) % 3], Lf[:, :, (c + 2) % 3]) - np.cross(Thn[:, :, (c + 2) % 3], Lf[:, :, (c + 1) % 3])
                               for c in range(3)], 2)                                          # dual of [theta ^ L]
                dPhi = dWY[lift] + S * tw - Fz
                acc[f"curl_{lift}"] += wt * np.einsum("tfck,tcd,tfdk->tf", dPhi, Qm, dPhi) / cd["sdd"][:, None]
        for k in tot:
            tot[k] += acc[k].sum(0)
        for k in loc:
            loc[k] = max(loc[k], float((np.sqrt(np.maximum(acc[k], 0)) / (cd["h"][:, None] * np.sqrt(acc["H1"]))).max()))
    out = dict(mesh=name, lo=lo, hi=int(lo + len(T)), sums={k: v.tolist() for k, v in tot.items()}, local_max_over_h=loc,
               h_max=float(max(np.max(np.linalg.norm(C.P[T][:, i] - C.P[T][:, j], axis=1)) for i, j in PAIRS)))
    return out


def finish(parts):
    """Combine cell-range parts of one mesh: sum the integrals, take the local maxima."""
    tot = {k: np.sum([np.array(p["sums"][k]) for p in parts], axis=0) for k in parts[0]["sums"]}
    loc = {k: max(p["local_max_over_h"][k] for p in parts) for k in parts[0]["local_max_over_h"]}
    rho = {k: np.sqrt(tot[k] / tot["H1"]) for k in tot if k != "H1"}
    out = dict(mesh=parts[0]["mesh"], cells=sum(p["hi"] - p["lo"] for p in parts), h_max=max(p["h_max"] for p in parts))
    for k, v in rho.items():
        out[k] = dict(rough_max=float(v[:NR].max()), rough_median=float(np.median(v[:NR])), smooth_max=float(v[NR:].max()),
                      smooth_median=float(np.median(v[NR:])))
    out["local_max_over_h"] = loc
    return out


def score(out_path, parts):
    res = dict(meshes={})
    by = {}
    for pth in parts:
        d = json.load(open(pth))
        by.setdefault(d["mesh"], []).append(d)
        if "identity_check" in d:
            res["identity_check"] = d["identity_check"]
    for name, ps in by.items():
        res["meshes"][name] = finish(sorted(ps, key=lambda p: p["lo"]))
    M = res["meshes"]
    fall = lambda k, kind: M["1"][k][f"{kind}_max"] / M["2w"][k][f"{kind}_max"]           # noqa: E731
    res["scores"] = dict(
        GA=dict(rough=fall("L2_mid", "rough"), smooth=fall("L2_mid", "smooth"), met=fall("L2_mid", "rough") >= 1.6 and fall("L2_mid", "smooth") >= 1.6),
        GB=dict(rough=fall("curl_mid", "rough"), smooth=fall("curl_mid", "smooth"), met=fall("curl_mid", "rough") >= 1.6 and fall("curl_mid", "smooth") >= 1.6),
        GC=dict(rough=fall("curl_pin", "rough"), met=fall("curl_pin", "rough") < 1.2),
        reported_pinned_L2=dict(rough=fall("L2_pin", "rough"), smooth=fall("L2_pin", "smooth")))
    print(json.dumps(res["scores"], indent=1), flush=True)
    json.dump(res, open(out_path, "w"), indent=1)


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "mesh":
        name = sys.argv[2]
        lo, hi = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, None)
        out = mesh_check(name, rule(8), 20261223 + R.MESHES.index(name), lo=lo, hi=hi)
        if name == "1" and lo == 0:
            C1, T1 = R.mesh_for("1")
            out["identity_check"] = check_identity(C1, T1)
        out["seconds"] = time.time() - t0
        print(json.dumps(out), flush=True)
        json.dump(out, open(sys.argv[3], "w"), indent=1)
    else:
        score(sys.argv[2], sys.argv[3:])
