"""First look for the enlarged-slow-space study (computed, floating point, not certified).

1. Along rays M = lam * u in the nine-mode family: the first lam where the lowest sector-12 eigenvalue of H + GG*
   falls below the largest nine-mode |eigenvalue| (rho < 1), and where it becomes negative.
2. On the symmetric ray at t = 1 and t = 3: the charge of the softest sector-12 block, its degeneracy, and the sector-20
   floor; how many sector-12 modes lie below that floor.
3. At t = 1 on M = lam * 1: test the observed law that a nine-fold sector-12 multiplet has eigenvalue 144 - 44 lam
   (zero at lam = 36/11).
Writes e0_firstlook.json."""
import json
from pathlib import Path

import numpy as np
import scipy.sparse as sps

import stage1_ops as OPS

HERE = Path(__file__).resolve().parent
RAYS = {"1": np.eye(3), "-1": -np.eye(3), "diag(1,0,0)": np.diag([1.0, 0, 0]), "diag(0,1,1)": np.diag([0, 1.0, 1]),
        "diag(1,-1,-1)": np.diag([1.0, -1, -1])}


def nine_max(t, M):
    A, _ = OPS.operators_M(0, t, M)
    Mv = OPS.background_M(M, t)
    G = sps.vstack([sps.csr_matrix(OPS.adm(Mv[i])) for i in range(3)])
    return float(np.abs(np.linalg.eigvalsh((A - G @ G.conj().T).toarray())).max())


def floor(j, t, M):
    return float(np.linalg.eigvalsh(OPS.operators_M(j, t, M)[0].toarray())[0])


def main():
    out = {"rays": [], "charges": [], "linear_law": []}
    for t in (0.4822, 1.0, 2.1117, 3.0):
        for name, u in RAYS.items():
            lam_rho = lam_neg = None
            for lam in np.round(np.arange(0.1, 6.01, 0.1), 10):
                M = lam * u
                low = floor(12, t, M)
                if lam_rho is None and low < nine_max(t, M):
                    lam_rho = float(lam)
                if low < 0:
                    lam_neg = float(lam)
                    break
            out["rays"].append(dict(t=t, ray=name, first_lam_rho_below_1=lam_rho, first_lam_sector12_negative=lam_neg))
            print(t, name, lam_rho, lam_neg, flush=True)
    sg = OPS.fit_signs()
    for t in (1.0, 3.0):
        for lam in (0.0, 1.0, 2.0, 3.0, 3.5):
            rows = {}
            for j in (12, 20):
                A, _ = OPS.operators(j, t, lam, lam)
                Wv, _, qv, _ = OPS.charge_basis(j, *sg)
                B = (Wv.conj().T @ A @ Wv).tocsr()
                rows[j] = {int(q): np.linalg.eigvalsh(B[np.nonzero(qv == q)[0]][:, np.nonzero(qv == q)[0]].toarray())
                           for q in np.unique(qv)}
            q12 = min(rows[12], key=lambda q: rows[12][q][0])
            q20 = min(rows[20], key=lambda q: rows[20][q][0])
            f20 = float(rows[20][q20][0])
            out["charges"].append(dict(t=t, lam=lam, sector12_min=float(rows[12][q12][0]), sector12_min_charge2=q12,
                                       sector20_min=f20, sector20_min_charge2=q20,
                                       sector12_modes_below_sector20_floor=int(sum((v < f20).sum() for v in rows[12].values()))))
    for lam in (0.0, 0.25, 0.5, 1.0, 1.5, 2.5, 36 / 11, 4.0, -1.0, -2.0):
        e = np.linalg.eigvalsh(OPS.operators_M(12, 1.0, lam * np.eye(3))[0].toarray())
        line = 144 - 44 * lam
        k = int(np.abs(e - line).argmin())
        out["linear_law"].append(dict(lam=lam, predicted=line, nearest=float(e[k]),
                                      multiplicity=int((np.abs(e - e[k]) < 1e-8).sum()), global_min=float(e[0])))
    (HERE / "e0_firstlook.json").write_text(json.dumps(out, indent=1) + "\n")
    print("max |nearest - (144 - 44 lam)| =", max(abs(r["nearest"] - r["predicted"]) for r in out["linear_law"]))


if __name__ == "__main__":
    main()
