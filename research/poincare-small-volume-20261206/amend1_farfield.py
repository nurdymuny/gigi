"""Amendment 1 input (computed, floating point, not certified): does fast-slow separation survive far from the
valley? rho = sqrt(lowest eigenvalue of H + GG* in sectors 12, 20, 24 / max |eig H| of the nine modes) at sample
backgrounds well outside the certified region. Writes amend1_farfield.json."""
import json
import math
from pathlib import Path

import numpy as np
import scipy.sparse as sps

import stage1_ops as OPS

HERE = Path(__file__).resolve().parent


def nine_mode_hessian(t, M):
    A, _ = OPS.operators_M(0, t, M)
    Mv = OPS.background_M(M, t)
    G = sps.vstack([sps.csr_matrix(OPS.adm(Mv[i])) for i in range(3)])
    return (A - G @ G.conj().T).toarray()


def rho(t, M):
    nine = float(np.abs(np.linalg.eigvalsh(nine_mode_hessian(t, M))).max())
    low = min(float(np.linalg.eigvalsh(OPS.operators_M(j, t, M)[0].toarray())[0]) for j in (12, 20, 24))
    return (math.sqrt(low / nine) if low > 0 else 0.0), low, nine


def main():
    rng = np.random.default_rng(3)
    samples = [("2*1", 2 * np.eye(3)), ("4*1", 4 * np.eye(3)), ("-1", -np.eye(3)), ("-2*1", -2 * np.eye(3)),
               ("diag(3,0,0)", np.diag([3.0, 0, 0]))]
    for norm in (2.0, 4.0):
        X = rng.normal(size=(3, 3))
        samples.append((f"random |M|_F={norm}", X / np.linalg.norm(X) * norm))
    rows = []
    for t in (0.4822, 1.0, 3.0):
        for label, M in samples:
            r, low, nine = rho(t, M)
            rows.append(dict(t=t, background=label, M=M.tolist(), rho=r, tower_floor=low, nine_max=nine))
            print(f"t={t} {label:18s} rho={r:.3f} tower={low:.2f} nine={nine:.2f}")
    (HERE / "amend1_farfield.json").write_text(json.dumps(rows, indent=1) + "\n")


if __name__ == "__main__":
    main()
