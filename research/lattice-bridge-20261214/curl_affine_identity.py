"""The background-gauge operator along A = s theta is affine in the curl (found while reading van Baal & Hari Dass 1992).

van Baal and Hari Dass, Nucl. Phys. B385 (1992) 185, eq. (24), write the Feynman background-gauge fluctuation operator along
the tunnelling path (u = 2s) as 2u(L1+S+T)^2 - 2(u-1)(L1+S)^2 + 2 L1^2 - 2u(u-1) T.S - 2u(2-u). With (L1+S)^2 + u T.S
= L1^2 - *D_A, this is
    M(s) := H(s) + D_A D_A^* = 4s R^2 + 4(1-s) L^2 - 8s(1-s) + 2(2s-1) *D_{A_s},
with L^2 the left Casimir and R^2 the right (with colour) Casimir. This script checks that identity on every block of the
builder, and its corollary on the Coulomb slice, P H P = 4s R^2 + 4(1-s) L^2 - 8s(1-s) + 2(2s-1) P (*D_A) P.
usage: python research/lattice-bridge-20261214/curl_affine_identity.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_round as SR   # noqa: E402

src = open(Path(__file__).resolve().parent / "curl_commutes.py").read()
ns = {"SR": SR, "S": SR.S, "np": np}
exec(src[src.index("def curl_op"):src.index("def hw_space")], ns)       # the same curl as curl_commutes.py
curl_op = ns["curl_op"]

worst = {"[M, C]": 0.0, "M - formula": 0.0, "PHP - slice formula": 0.0}
for s in (0.2, 0.35, 0.5, 0.7, 1.3, -0.4):
    for j in range(7):
        H, G = SR.hessian_and_gauge(SR.background_family(1.0, 2 * s, 2 * s), j)
        C = curl_op(s, j)
        T, _ = SR.right_generators(j, (1, 1, 1))
        R2 = sum(Ta @ Ta for Ta in T)
        L2 = (j / 2) * (j / 2 + 1) * np.eye(H.shape[0])
        I = np.eye(H.shape[0])
        M = H + G @ G.conj().T
        form = 4 * s * R2 + 4 * (1 - s) * L2 - 8 * s * (1 - s) * I + 2 * (2 * s - 1) * C
        sc = max(1.0, np.abs(M).max())
        worst["[M, C]"] = max(worst["[M, C]"], np.abs(M @ C - C @ M).max() / sc ** 2)
        worst["M - formula"] = max(worst["M - formula"], np.abs(M - form).max() / sc)
        U_, sv, _ = np.linalg.svd(G, full_matrices=True)
        Pb = U_[:, int((sv > 1e-10 * max(1.0, sv[0])).sum()):]
        lhs = Pb.conj().T @ H @ Pb
        rhs = Pb.conj().T @ (4 * s * R2 + 4 * (1 - s) * L2 - 8 * s * (1 - s) * I + 2 * (2 * s - 1) * C) @ Pb
        worst["PHP - slice formula"] = max(worst["PHP - slice formula"], np.abs(lhs - rhs).max() / sc)
print("Every block j <= 6, s in {0.2, 0.35, 0.5, 0.7, 1.3, -0.4}; residuals relative to the operator scale:")
for k, v in worst.items():
    print(f"   {k:22s} {v:.1e}")
