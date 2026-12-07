"""Amendment 1 input: harmonic ground-state widths of the nine-mode model at both wells, and the largest coupling
for which 99.9% of the |delta M|_F distribution lies inside a radius r.

BVQ units (paper/2): H = -(G/2) Delta_K + V/G, V = (1/8) grad c^T K^{-1} grad c, c = |M|^2 - 2 det M, G = 120 g^2,
K = row weights (1/sqrt t, sqrt t, sqrt t). Checks: theta frequencies sqrt t (x3) and 1/sqrt t (x6); alpha the six
band frequencies halved. Gauge directions at alpha are excluded (the wavefunction is uniform along the colour orbit,
which the symmetry-closed region contains). Monte Carlo quantile, fixed seed. Writes amend1_widths.json."""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TS = [0.40, 0.4822, 0.60, 1.0, 1.5, 2.0, 2.1117, 2.5, 3.0]
RADII = [0.10, 0.25, 0.50, 1.00]


def c(M):
    return float((M * M).sum() - 2 * np.linalg.det(M))


def hess(f, x, h=1e-4):
    n = x.size
    H = np.zeros((n, n))
    E = np.eye(n) * h
    for i in range(n):
        for j in range(n):
            H[i, j] = (f(x + E[i] + E[j]) - f(x + E[i] - E[j]) - f(x - E[i] + E[j]) + f(x - E[i] - E[j])) / (4 * h * h)
    return 0.5 * (H + H.T)


def main():
    Z = np.random.default_rng(20261207).standard_normal((400000, 9))
    rows = []
    for t in TS:
        K = np.kron(np.diag([1 / math.sqrt(t), math.sqrt(t), math.sqrt(t)]), np.eye(3))
        L = np.linalg.cholesky(K)
        Li = np.linalg.inv(L)
        row = {"t": t}
        for name, M0 in (("theta", np.zeros(9)), ("alpha", np.eye(3).ravel())):
            Hc = hess(lambda x: c(x.reshape(3, 3)), M0)
            HV = 0.25 * Hc @ np.linalg.inv(K) @ Hc
            w2, U = np.linalg.eigh(Li @ HV @ Li.T)
            V = Li.T @ U
            keep = w2 > 1e-8
            w = np.sqrt(w2[keep])
            Sig = (V[:, keep] * (1 / (2 * w))) @ V[:, keep].T
            ev = np.clip(np.linalg.eigvalsh(Sig), 0, None)
            r1 = float(np.quantile(np.linalg.norm(Z * np.sqrt(ev), axis=1), 0.999))
            row[name] = {"bvq_frequencies": sorted(np.round(w, 6).tolist()), "r999_at_G1": r1}
        row["g2_max"] = {str(r): min((r / row["theta"]["r999_at_G1"]) ** 2, (r / row["alpha"]["r999_at_G1"]) ** 2) / 120
                         for r in RADII}
        rows.append(row)
        print(t, row["theta"]["r999_at_G1"], row["alpha"]["r999_at_G1"], row["g2_max"])
    (HERE / "amend1_widths.json").write_text(json.dumps({"radii": RADII, "rows": rows}, indent=1) + "\n")


if __name__ == "__main__":
    main()
