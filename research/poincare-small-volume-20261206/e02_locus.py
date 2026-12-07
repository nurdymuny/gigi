"""E0.2: map the sector-12 instability locus Sigma_t in the nine-mode family (computed, floating point).

Sigma_t = { M : lowest eigenvalue of the slice Hessian in sector 12 = 0 }, where the slice Hessian is H = A - G G^*
compressed to ker G^* (directions orthogonal to the gauge orbit). From a base point B in {theta = 0, alpha = 1, points
on the alpha -> theta instanton}, along unit Frobenius directions u, find the first r in (0, 6] with
f(r) = lambda_min(slice, B + r u) <= 0 (bracketed on a 0.1 grid, then brentq). The minimum over sampled directions
is an UPPER bound on the distance from B to Sigma_t; the certified LOWER bound is e02_certify.py.
Also: the Feynman-gauge first zero on each ray, and, on named rays and a subset of random ones, the first zero of
sectors 20 and 24, to check that sector 12 goes first. Writes e02_locus.json."""
import json
import math
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

import stage1_ops as OPS

HERE = Path(__file__).resolve().parent
TS = [0.40, 0.4822, 0.60, 1.0, 1.5, 2.0, 2.1117, 2.5, 3.0]
NAMED = {"+1": np.eye(3), "-1": -np.eye(3), "+diag(1,0,0)": np.diag([1.0, 0, 0]), "-diag(1,0,0)": np.diag([-1.0, 0, 0]),
         "+diag(0,1,1)": np.diag([0, 1.0, 1]), "-diag(0,1,1)": np.diag([0, -1.0, -1]),
         "E01+E10": np.eye(3)[0][:, None] * np.eye(3)[1][None, :] + np.eye(3)[1][:, None] * np.eye(3)[0][None, :],
         "E11-E22": np.diag([0, 1.0, -1])}
N_RANDOM = 160
N_CHECK_HIGHER = 24
RMAX, STEP = 6.0, 0.1


def slice_min(j, t, M):
    A, _, G = OPS.operators_M(j, t, M, with_G=True)
    A, G = A.toarray(), G.toarray()
    H = A - G @ G.conj().T
    U, s, _ = np.linalg.svd(G, full_matrices=True)
    r = int((s > 1e-9 * max(s.max(), 1e-300)).sum())
    Qp = U[:, r:]
    return float(np.linalg.eigvalsh(Qp.conj().T @ H @ Qp)[0])


def feynman_min(j, t, M):
    return float(np.linalg.eigvalsh(OPS.operators_M(j, t, M)[0].toarray())[0])


def first_zero(f, rmax=RMAX, step=STEP):
    prev_r, prev = 0.0, f(0.0)
    if prev <= 0:
        return 0.0
    r = step
    while r <= rmax + 1e-12:
        v = f(r)
        if v <= 0:
            return brentq(f, prev_r, r, xtol=1e-9)
        prev_r, prev = r, v
        r += step
    return None


def unit(X):
    return X / np.linalg.norm(X)


def path_points(t, n=5):
    f = lambda tau, y: [-2 * math.sqrt(t) * (y[0] - y[1] ** 2), -(2 / math.sqrt(t)) * y[1] * (1 - y[0])]  # noqa: E731
    mu = -math.sqrt(t) + math.sqrt(t + 8)
    v = np.array([1.0, 2 / (math.sqrt(t) * mu)])
    v /= np.linalg.norm(v)
    ev = lambda tau, y: max(abs(y[0]), abs(y[1])) - 1e-6  # noqa: E731
    ev.terminal = True
    sol = solve_ivp(f, [0, 500], np.array([1.0, 1.0]) - 1e-6 * v, method="DOP853", rtol=1e-12, atol=1e-14,
                    dense_output=True, events=ev)
    tt = np.linspace(0, sol.t[-1], 4001)
    Y = sol.sol(tt)
    ds = np.r_[0, np.cumsum(np.hypot(*np.diff(Y, axis=1)))]
    return [tuple(map(float, sol.sol(np.interp(s, ds, tt)))) for s in np.linspace(0, ds[-1], n)[1:-1]]


def job(args):
    t, base_name, B, dname, U, higher = args
    out = dict(t=t, base=base_name, direction=dname)
    out["r12_slice"] = first_zero(lambda r: slice_min(12, t, B + r * U))
    out["r12_feynman"] = first_zero(lambda r: feynman_min(12, t, B + r * U))
    if higher:
        for j in (20, 24):
            out[f"r{j}_slice"] = first_zero(lambda r: slice_min(j, t, B + r * U), step=0.2)
    return out


def main():
    rng = np.random.default_rng(20261207)
    randoms = [unit(rng.standard_normal((3, 3))) for _ in range(N_RANDOM)]
    jobs = []
    for t in TS:
        bases = {"theta": np.zeros((3, 3)), "alpha": np.eye(3)}
        for i, (a, b) in enumerate(path_points(t)):
            bases[f"path{i + 1}"] = np.diag([a, b, b])
        for bname, B in bases.items():
            for dname, D in NAMED.items():
                jobs.append((t, bname, B, dname, unit(D), bname in ("theta", "alpha")))
            for i, U in enumerate(randoms):
                jobs.append((t, bname, B, f"rand{i}", U, bname in ("theta", "alpha") and i < N_CHECK_HIGHER))
    print(f"{len(jobs)} rays", flush=True)
    with Pool(12) as pool:
        rows = []
        for r in pool.imap_unordered(job, jobs, chunksize=4):
            rows.append(r)
            if len(rows) % 500 == 0:
                print(f"{len(rows)}/{len(jobs)}", flush=True)
    summary = []
    for t in TS:
        for bname in sorted({r["base"] for r in rows if r["t"] == t}):
            rs = [r for r in rows if r["t"] == t and r["base"] == bname and r["r12_slice"] is not None]
            allr = [r for r in rows if r["t"] == t and r["base"] == bname]
            best = min(rs, key=lambda r: r["r12_slice"]) if rs else None
            hi = [r for r in allr if "r20_slice" in r]
            first12 = sum(1 for r in hi if r["r12_slice"] is not None and
                          all(r.get(f"r{j}_slice") is None or r[f"r{j}_slice"] >= r["r12_slice"] for j in (20, 24)))
            summary.append(dict(t=t, base=bname, rays=len(allr), rays_reaching_sigma=len(rs),
                                min_r=best["r12_slice"] if best else None, min_direction=best["direction"] if best else None,
                                median_r=float(np.median([r["r12_slice"] for r in rs])) if rs else None,
                                max_slice_feynman_gap=max(abs(r["r12_slice"] - r["r12_feynman"]) for r in rs
                                                          if r["r12_feynman"] is not None) if rs else None,
                                sector12_first_on_checked_rays=f"{first12}/{len(hi)}"))
            print(summary[-1], flush=True)
    (HERE / "e02_locus.json").write_text(json.dumps(dict(summary=summary, rays=rows), indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
