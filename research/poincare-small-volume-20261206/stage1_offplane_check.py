"""How far the quadratic expansion off the plane holds: dense V_1 at P + delta n against V_1(P) + kappa delta^2 / 2.

Off the plane the circle symmetry is broken, so each sector is diagonalised densely. To keep that affordable this
check uses the split T = 2e-3 (the sector cutoff follows T), and kappa is recomputed at the same T, so the comparison
is like for like. Writes stage1_offplane_check.json.
"""
import json
import math
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import stage1 as S1
import stage1_offplane as O
import stage1_ops as OPS

HERE = Path(__file__).resolve().parent
T = 2e-3
POINTS = [(1.0, 0.5, 0.5), (2.1117, 0.6, 0.6), (0.4822, 0.5, 0.45)]
DELTAS = [0.1, 0.2, 0.3]


def dense_set(t, Mth, M0):
    vec, gh, wv, wg = [], [], [], []
    for j in range(12, S1.jmax(t) + 1, 2):
        if M0[j] == 0:
            continue
        A, G = OPS.operators_M(j, t, Mth)
        ev, eg = np.linalg.eigvalsh(A.toarray()), np.linalg.eigvalsh(G.toarray())
        vec.append(ev)
        gh.append(eg)
        wv.append(np.full(ev.size, M0[j], float))
        wg.append(np.full(eg.size, M0[j], float))
    e0v, e0g = O.j0_eigs(t, Mth)
    return dict(vec=np.concatenate(vec), gh=np.concatenate(gh), wv=np.concatenate(wv), wg=np.concatenate(wg),
                j0v=e0v, j0g=e0g)


def V_dense(args):
    t, Mth = args
    S1.T = T
    S1.init()
    M0 = S1.m0_table(S1.jmax(t) + 2)
    S = dense_set(t, Mth, M0)
    S0 = dense_set(t, np.zeros((3, 3)), M0)
    # Gilkey c2 at a general M
    c2 = O.c2_general(t, Mth)
    I_T = (S1.upper_part(S["vec"], S["wv"]) - S1.upper_part(S["gh"], S["wg"])) - (
        S1.upper_part(S0["vec"], S0["wv"]) - S1.upper_part(S0["gh"], S0["wg"]))
    J_T = (S1.j0_part(S["j0v"]) - S1.j0_part(S["j0g"])) - (S1.j0_part(S0["j0v"]) - S1.j0_part(S0["j0g"]))
    ss = np.linspace(T, 4 * T, 25)
    y = np.array([S1.heat(S, s) - S1.heat(S0, s) + (S1.heat_j0(S, s) - S1.heat_j0(S0, s)) for s in ss])
    X3 = np.column_stack([ss ** 1.5, ss ** 2.5])
    coef, *_ = np.linalg.lstsq(X3, y - c2 * np.sqrt(ss), rcond=None)
    return float(0.5 * (S1.G0 * (I_T + c2 * math.log(T) + coef[0] * T + coef[1] * T * T / 2 - J_T) + S1.G1 * c2))


def kappas(args):
    t, a, b = args
    S1.T = T
    S1.init()
    d = O.directions(t, a, b)
    return O.V2_multi(t, a, b, [d["n1"], d["n2"]], T)


def main():
    jobs, keys = [], []
    for (t, a, b) in POINTS:
        P = np.diag([a, b, b]).astype(float)
        d = O.directions(t, a, b)
        jobs.append((t, P))
        keys.append((t, a, b, "P", 0.0))
        for name in ("n1", "n2"):
            for de in DELTAS:
                jobs.append((t, P + de * d[name]))
                keys.append((t, a, b, name, de))
    with Pool(8) as pool:
        vals = pool.map(V_dense, jobs)
        ks = pool.map(kappas, POINTS)
    base = {(k[0], k[1], k[2]): v for k, v in zip(keys, vals) if k[3] == "P"}
    rows = []
    for (t, a, b), (k1, k2) in zip(POINTS, ks):
        for name, kap in (("n1", k1), ("n2", k2)):
            for de in DELTAS:
                v = [x for k, x in zip(keys, vals) if k == (t, a, b, name, de)][0]
                dv = v - base[(t, a, b)]
                quad = 0.5 * kap * de * de
                rows.append(dict(t=t, a=a, b=b, dir=name, delta=de, kappa=kap, dV_dense=dv, dV_quadratic=quad,
                                 relative_error=(dv - quad) / dv if dv else None))
                print(rows[-1], flush=True)
    (HERE / "stage1_offplane_check.json").write_text(json.dumps(dict(T=T, rows=rows), indent=1) + "\n")


if __name__ == "__main__":
    main()
