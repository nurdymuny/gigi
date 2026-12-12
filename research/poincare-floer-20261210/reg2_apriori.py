"""REG-2 (docs/research/poincare-instanton-regularity-R2-apriori-prereg-2026-12-12.md, registered before this code):
a priori closure of every sector j > 36 at t = 0.4 and t = 3. Writes reg2_apriori.json."""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f2_spectral_flow as F2  # noqa: E402
import reg1_regularity as R  # noqa: E402

EPS = F2.EPS
TS = [0.4, 3.0]
Z = np.zeros((3, 3))


def norm(A):
    return float(np.linalg.norm(A, 2))


def pieces(t):
    s = np.array([np.sqrt(t), 1.0, 1.0])
    E = [np.zeros((4, 4)) for _ in range(3)]
    for i in range(3):
        E[i][0, 1 + i] = -1
        E[i][1 + i, 0] = 1
        for k in range(3):
            for jj in range(3):
                E[i][1 + k, 1 + jj] += EPS[i, jj, k]
    C = np.diag([0.0] + [-2 * s[k] / (s[i] * s[jj]) for k, i, jj in R.CYC])
    B = []
    for l in range(3):
        b = (E[l] @ C + C @ E[l]) / s[l]
        for i in range(3):
            for k in range(3):
                if i < k and EPS[i, k, l]:
                    b = b + 2 * EPS[i, k, l] * E[i] @ E[k] / (s[i] * s[k])
        B.append(b)
    return s, E, C, B


def assemble(j, s, E, C, B):
    """(K^free)^2 rebuilt from the decomposition, in Kop's ordering (block x spin x adjoint)."""
    n = j + 1
    rho = [-2j * Ji for Ji in F2.spin(j)]
    I3, In = np.eye(3), np.eye(n)
    Lam = sum(-(rho[i] @ rho[i]) / s[i] ** 2 for i in range(3))
    out = np.kron(np.eye(4), np.kron(Lam, I3)) + np.kron(C @ C, np.kron(In, I3))
    for l in range(3):
        out = out + np.kron(B[l], np.kron(rho[l], I3))
    return out, Lam


def main():
    t0 = time.time()
    out = dict(registered=True, controls={}, runs={})
    worst_struct, worst_rec, worst_lam = 0.0, 0.0, 0.0
    for t in TS:
        s, E, C, B = pieces(t)
        for i in range(3):
            worst_struct = max(worst_struct, float(np.abs(E[i] @ E[i] + np.eye(4)).max()))
            for k in range(3):
                if i != k:
                    worst_struct = max(worst_struct, float(np.abs(E[i] @ E[k] + E[k] @ E[i]).max()))
        for j in (0, 1, 5, 12):
            K = R.Kop(j, Z, t)
            sq, _ = assemble(j, s, E, C, B)
            worst_rec = max(worst_rec, float(np.abs(K @ K - sq).max() / max(1.0, np.abs(K @ K).max())))
        m = min(1.0, 1.0 / t)
        for j in range(1, 41):
            _, Lam = assemble(j, s, E, C, B)
            worst_lam = min(worst_lam, float(np.linalg.eigvalsh(Lam).min() - m * j * (j + 2)))
    # Amendment 1 (after run 1): sector 1's round gap is sqrt(3), not 1; C-t1 is checked for 2 <= j <= 40, and
    # sector 1 is recorded separately (sqrt(3) >= 1, so "gap >= j" still holds there).
    t1gap = max(abs(float(np.abs(np.linalg.eigvalsh(R.Kop(j, Z, 1.0))).min()) - j) for j in range(2, 41))
    out["controls"]["t1_sector1_gap"] = float(np.abs(np.linalg.eigvalsh(R.Kop(1, Z, 1.0))).min())
    out["controls"].update(C_struct=worst_struct, C_reconstruct_rel=worst_rec, C_Lambda_min_slack=worst_lam,
                           C_t1_gap_max_dev=t1gap)
    taus = np.linspace(-20, 20, 4001)
    all_closed, jspread = True, 0.0
    for t in TS:
        s, E, C, B = pieces(t)
        m = min(1.0, 1.0 / t)
        beta = sum(norm(b) for b in B)
        M, lam, tc = R.instanton(t)
        V = lambda j, Mx: R.Kop(j, Mx, t) - R.Kop(j, Z, t)  # noqa: E731
        X = max(norm(V(0, M(r))) for r in taus)
        Y = max(norm(V(0, R.Bflow(M(r), t))) for r in taus)
        for P in (M(-3.0), M(0.3), M(4.0)):
            vals = [norm(V(j, P)) for j in (0, 1, 3, 12, 20)]
            jspread = max(jspread, max(vals) - min(vals))

        def analytic_ok(j):
            g2 = m * j * (j + 2) - beta * j
            return g2 > 0 and np.sqrt(g2) > X and (np.sqrt(g2) - X) ** 2 > Y
        j0 = 1
        while not (analytic_ok(j0) and all(analytic_ok(j) for j in range(j0, j0 + 2000))):
            j0 += 1
        between = {}
        for j in range(37, j0):
            g = float(np.abs(np.linalg.eigvalsh(R.Kop(j, Z, t))).min())
            ok = g > X and (g - X) ** 2 > Y
            between[str(j)] = dict(free_gap=g, closed=bool(ok))
            all_closed &= ok
        low = {str(j): float(np.abs(np.linalg.eigvalsh(R.Kop(j, Z, t))).min()) for j in (0, 1, 2, 3, 6, 12, 24, 36)}
        out["runs"][str(t)] = dict(m=m, beta=beta, sup_norm_V=X, sup_norm_Kprime=Y, analytic_j0=j0,
                                   between=between, free_gap_samples=low,
                                   first_closed_sector_computed=min([int(k) for k, v in between.items() if v["closed"]],
                                                                    default=j0))
        print(t, dict(beta=beta, X=X, Y=Y, j0=j0, between_all_closed=all(v["closed"] for v in between.values())),
              f"{time.time() - t0:.0f}s", flush=True)
    out["controls"]["C_j_spread"] = jspread
    c = out["controls"]
    ctrl = c["C_struct"] <= 1e-12 and c["C_reconstruct_rel"] <= 1e-9 and c["C_Lambda_min_slack"] >= -1e-9 and \
        c["C_t1_gap_max_dev"] <= 1e-10 and c["C_j_spread"] <= 1e-12
    out.update(controls_pass=bool(ctrl), all_sectors_above_36_closed=bool(all_closed),
               REG2="pass" if ctrl and all_closed else "fail", seconds=time.time() - t0)
    (HERE / "reg2_apriori.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "runs"}, indent=1))


if __name__ == "__main__":
    main()
