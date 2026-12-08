"""Chern-Simons value of the relaxed configurations, to identify the flat sector they approach.

Conventions (as e03b_sectors.py): A = A_i theta^i in the orthonormal frame, gauge vectors with [ , ] = cross product,
F_ij = E_i A_j - E_j A_i - c_ij^k A_k + A_i x A_j = (dA + 1/2 [A ^ A])_ij, c_ij^k = 2 eps_ijk s_k/(s_i s_j).
CS form <A ^ dA> + 1/3 <A ^ [A ^ A]> on theta^1 ^ theta^2 ^ theta^3:
    omega = eps^{ijk} A_i . (E_j A_k) - 1/2 eps^{ijk} c_jk^l A_i . A_l + 2 A_1 . (A_2 x A_3).
Calibration on the homogeneous family A_i = lam e_i (t = 1): omega = -6 lam^2 + 2 lam^3, flat at lam = 0 and 2, where
omega = 0 and -8. lam = 2 is g^{-1} dg for the identity map S^3 -> SU(2) (degree 1), left-invariant, so it descends to
2I\\S^3 with CS = 1/120. Hence CS(2I\\S^3) = -<omega> / (8 * 120) (mod 1, up to orientation), <.> the Haar average.
The flat sectors: theta 0, alpha 1/120, beta 49/120 (Stage 0); with the other orientation, -1/120 and -49/120.
Checks: the quadrature weights sum to 1; the calibration reproduces lam = 0, 2 through the same code path.
Writes e03f_cs.json.
Audit 2026-12-08: the volume factor sqrt(t) was missing for t != 1 (no run so far used t != 1)."""
import json
from pathlib import Path

import numpy as np

import e03_potential as P
import e03b_sectors as B

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def omega_avg(S, y, t=1.0):
    A, dA, s = S.fields(y, t)                      # A[n,i,c], dA[n,k,i,c] = E_k A_i
    om = np.zeros(len(S.W))
    for i in range(3):
        for j in range(3):
            for k in range(3):
                e = P.EPS[i, j, k]
                if e:
                    om += e * np.einsum("nc,nc->n", A[:, i], dA[:, j, k])
                    for l in range(3):
                        cl = 2 * P.EPS[j, k, l] * s[l] / (s[j] * s[k])
                        if cl:
                            om -= 0.5 * e * cl * np.einsum("nc,nc->n", A[:, i], A[:, l])
    om += 2 * np.einsum("nc,nc->n", A[:, 0], np.cross(A[:, 1], A[:, 2]))
    return float((S.W * om).sum()) * float(np.prod(s))   # volume factor sqrt(t): the frame coefficient of
                                                          # theta^1^theta^2^theta^3 against the unit-sphere Haar measure


def cs(S, y, t=1.0):
    return -omega_avg(S, y, t) / (8 * 120)


def report(name, S, y):
    E = S.energy_grad(y)[0]
    v = cs(S, y)
    near = min(((abs(((v - f) + 0.5) % 1 - 0.5), lab) for f, lab in
                ((0, "theta 0"), (1 / 120, "alpha 1/120"), (49 / 120, "beta 49/120"),
                 (-1 / 120, "alpha' -1/120"), (-49 / 120, "beta' -49/120"))))
    r = dict(config=name, energy=E, CS=v, CS_times_120=120 * v, nearest_flat=near[1], distance_mod_1=near[0])
    print(r, flush=True)
    return r


def main():
    out = {}
    S5 = B.Sectors(ROOT)                                                     # 540: sectors 12, 20, 24
    assert abs(S5.W.sum() - 1) < 1e-12
    cal = []
    for lam in (0.0, 1.0, 2.0):
        y = np.zeros(S5.n)
        y[:9] = (lam / 2 * np.eye(3)).ravel()        # builder M_i = 2 M_theta / s_i, so M_theta = lam/2 gives A_i = lam e_i
        cal.append(dict(lam=lam, omega=omega_avg(S5, y), expected=-6 * lam ** 2 + 2 * lam ** 3, energy=S5.energy_grad(y)[0]))
        print(cal[-1], flush=True)
    assert all(abs(c["omega"] - c["expected"]) < 1e-9 for c in cal)
    out["calibration"] = cal
    rows = [report("540-dim end", S5, np.load(HERE / "y540_end.npy"))]
    del S5
    S8 = B.Sectors(ROOT, js=(12, 20, 24, 30), n_xi=122, n_u=31)
    y8 = np.load(HERE / "y819_end.npy")
    rows.append(report("819-dim end (with sector 30)", S8, y8))
    out["configs"] = rows
    (HERE / "e03f_cs.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
