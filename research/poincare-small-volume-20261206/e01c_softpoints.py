"""E0.1 off the round sphere: where the soft sector-12 charges reach zero on the ray a = b = lambda (computed,
floating point), from the exact operator of e01b_berger.py restricted to circle-charge blocks; compared with the
first-order prediction lambda*_k(t) = 36/11 - (t-1) (180/14641) (3k^2 - 20). Writes e01c_softpoints.json."""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

import stage1_ops as OPS

HERE = Path(__file__).resolve().parent


def main():
    sg = OPS.fit_signs()
    Wv, _, qv, _ = OPS.charge_basis(12, *sg)
    rows = []
    for t in (0.4822, 0.8, 0.95, 1.0, 1.05, 1.2, 1.5, 2.1117, 3.0):
        for k in (0, 2, 4):
            idx = np.nonzero(qv == 2 * k)[0]

            def low(lam):
                A, _ = OPS.operators(12, t, lam, lam)
                B = (Wv.conj().T @ A @ Wv).tocsr()[idx][:, idx].toarray()
                return float(np.linalg.eigvalsh(0.5 * (B + B.conj().T))[0])
            grid = np.linspace(0.0, 6.0, 121)
            vals = [low(x) for x in grid]
            root = None
            for x0, x1, v0, v1 in zip(grid[:-1], grid[1:], vals[:-1], vals[1:]):
                if v0 > 0 >= v1:
                    root = brentq(low, x0, x1, xtol=1e-12)
                    break
            pred = 36 / 11 - (t - 1) * (180 / 14641) * (3 * k * k - 20)
            rows.append(dict(t=t, k=k, lam_star=root, first_order=pred))
            print(f"t={t} k=+-{k}: lambda* = {root}  first-order {pred:.5f}", flush=True)
    (HERE / "e01c_softpoints.json").write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main()
