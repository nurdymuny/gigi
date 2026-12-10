"""F2 (registered in docs/research/poincare-floer-F2-prereg-2026-12-10.md, d68e197f, before this code was written):
the spectral flow of K_a = [[0, d_a^*], [d_a, *d_a]] on (Omega^0 + Omega^1) x su(2) along a_s = s a_alpha, s in [0, 1],
on the Poincare sphere 2I \\ SU(2) with the round metric (t = 1).

Construction (unit S^3, left-invariant orthonormal frame X_i with [X_i, X_j] = 2 eps_ijk X_k, orientation (X_1, X_2, X_3)):
- Peter-Weyl: L^2(SU(2)) = sum_j V_j (x) V_j^*; left-invariant fields act on the right factor by rho_i = -2i J_i
  (spin j/2), so [rho_i, rho_j] = 2 eps_ijk rho_k and -sum rho_i^2 = j(j+2). Fields on the left quotient by 2I take the
  left factor's 2I-invariants: sector j appears with multiplicity m_j = dim V_j^{2I} (Molien (1+t^30)/((1-t^12)(1-t^20))).
- The Maurer-Cartan connection a_alpha = sum theta^i (x) X_i is flat; a_s = s a_alpha. Internal adjoint matrices
  (T_i)_{ab} = 2 eps_{iba}; covariant derivative D_i = rho_i (x) 1 + s 1 (x) T_i (anti-Hermitian).
- d_a f = (D_i f)_i; (*d_a b)_k = sum_ij eps_ijk D_i b_j - 2 b_k; d_a^* b = -sum_i D_i b_i.
- Floer's theta rule: the kernel of K at s = 0 counts as positive. SF(theta -> alpha) = N_neg(s=0) - N_neg(s=1), summed
  over sectors with multiplicity; crossings are located along the path and their directions recorded.
Controls C1-C4 run first. Writes f2_spectral_flow.json.
"""
import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EPS = np.zeros((3, 3, 3))
for (i, j, k), v in {(0, 1, 2): 1, (1, 2, 0): 1, (2, 0, 1): 1, (0, 2, 1): -1, (2, 1, 0): -1, (1, 0, 2): -1}.items():
    EPS[i, j, k] = v
T = [np.array([[2 * EPS[i, b, a] for b in range(3)] for a in range(3)]) for i in range(3)]   # (T_i)_{ab} = 2 eps_iba


def spin(j):
    """Hermitian spin-j/2 matrices J_x, J_y, J_z of size j+1."""
    s = j / 2
    m = np.arange(s, -s - 1, -1)
    jp = np.zeros((j + 1, j + 1), complex)
    for k in range(1, j + 1):
        jp[k - 1, k] = np.sqrt(s * (s + 1) - m[k] * (m[k] + 1))
    jm = jp.conj().T
    return [(jp + jm) / 2, (jp - jm) / 2j, np.diag(m).astype(complex)]


def molien(J):
    """m_j = dim V_j^{2I}: coefficients of (1 + t^30) / ((1 - t^12)(1 - t^20))."""
    c = np.zeros(J + 1, int)
    for a in range(0, J // 12 + 1):
        for b in range(0, J // 20 + 1):
            for extra in (0, 30):
                d = 12 * a + 20 * b + extra
                if d <= J:
                    c[d] += 1
    return c


def operator(j, s):
    """K_{a_s} on sector j: blocks [f (3n), b_1 (3n), b_2 (3n), b_3 (3n)], n = j + 1."""
    n = j + 1
    rho = [-2j * Ji for Ji in spin(j)]
    D = [np.kron(rho[i], np.eye(3)) + s * np.kron(np.eye(n), T[i]) for i in range(3)]
    N = 3 * n
    K = np.zeros((4 * N, 4 * N), complex)
    blk = lambda a: slice(a * N, (a + 1) * N)  # noqa: E731  0 = f, 1..3 = b_i
    for i in range(3):
        K[blk(0), blk(1 + i)] += -D[i]          # d^* b = -sum D_i b_i
        K[blk(1 + i), blk(0)] += D[i]           # (d f)_i = D_i f
    for k in range(3):
        for i in range(3):
            for jj in range(3):
                if EPS[i, jj, k]:
                    K[blk(1 + k), blk(1 + jj)] += EPS[i, jj, k] * D[i]
        K[blk(1 + k), blk(1 + k)] += -2 * np.eye(N)
    return K


def curvature_norm(s):
    """F_ij = -2 eps_ijk A_k + [A_i, A_j] in the internal adjoint representation, A_i = s T_i."""
    A = [s * Ti for Ti in T]
    return max(np.abs(-2 * sum(EPS[i, jj, k] * A[k] for k in range(3)) + A[i] @ A[jj] - A[jj] @ A[i]).max()
               for i in range(3) for jj in range(3))


def expected_round(j):
    """Spectrum of K_theta on sector j (each value x3 internal): exact pairs +-sqrt(j(j+2)) mult j+1;
    curl -(j+2) mult j+3; curl +j mult j-1; sector 0: 0 x1 and -2 x3."""
    if j == 0:
        v = [0.0] + [-2.0] * 3
    else:
        r = np.sqrt(j * (j + 2))
        v = [r] * (j + 1) + [-r] * (j + 1) + [-(j + 2.0)] * (j + 3) + [float(j)] * (j - 1)
    return np.sort(np.repeat(v, 3))


def main():
    t0 = time.time()
    J, JT, GRID, TOL = 60, 120, 401, 1e-9
    mult = molien(JT)
    out = dict(controls={}, sectors=[], tail=[], convention="Floer/FS90: theta kernel counts positive; SF = N_neg(0) - N_neg(1)")
    # C4: Hermitian
    herm = max(np.abs(operator(j, s) - operator(j, s).conj().T).max() for j in (0, 1, 12, 20) for s in np.linspace(0, 1, 11))
    out["controls"]["C4_hermitian_max"] = float(herm)
    # C2: round spectrum at s = 0, every j <= J (surviving or not)
    c2 = max(np.abs(np.linalg.eigvalsh(operator(j, 0.0)) - expected_round(j)).max() for j in range(0, J + 1))
    out["controls"]["C2_round_spectrum_max_dev"] = float(c2)
    # C1: theta kernel exactly 3 (sector 0) among surviving sectors j <= J
    k0 = {j: int((np.abs(np.linalg.eigvalsh(operator(j, 0.0))) < TOL).sum()) for j in range(J + 1) if mult[j]}
    out["controls"]["C1_theta_kernel_by_sector"] = k0
    # C3: flat at alpha, no kernel at alpha in surviving sectors
    out["controls"]["C3_curvature_at_alpha"] = float(curvature_norm(1.0))
    out["controls"]["C3_curvature_at_half"] = float(curvature_norm(0.5))
    kA = {j: float(np.abs(np.linalg.eigvalsh(operator(j, 1.0))).min()) for j in range(J + 1) if mult[j]}
    out["controls"]["C3_min_abs_eig_at_alpha"] = kA
    ok = (herm < 1e-12 and c2 < 1e-9 and k0 == {j: (3 if j == 0 else 0) for j in k0}
          and out["controls"]["C3_curvature_at_alpha"] < 1e-12 and min(kA.values()) > 1e-6)
    out["controls"]["pass"] = bool(ok)
    print("controls", json.dumps(out["controls"], default=str)[:600], flush=True)
    # The count, on surviving sectors j <= J, and the tail J < j <= JT.
    grid = np.linspace(0, 1, GRID)
    total = 0
    for j in range(JT + 1):
        if not mult[j]:
            continue
        ev = np.array([np.linalg.eigvalsh(operator(j, s)) for s in (grid if j <= J else grid[::4])])
        nneg = (ev < -TOL).sum(axis=1)          # theta kernel (|ev| < TOL at s = 0) counts as positive
        sf = int(nneg[0] - nneg[-1])
        sg = grid if j <= J else grid[::4]
        crossings = []
        for a in range(len(sg) - 1):
            dn = int(nneg[a] - nneg[a + 1])
            if dn:
                lo, hi = sg[a], sg[a + 1]
                for _ in range(45):
                    mid = 0.5 * (lo + hi)
                    if (np.linalg.eigvalsh(operator(j, mid)) < -TOL).sum() == nneg[a]:
                        lo = mid
                    else:
                        hi = mid
                crossings.append(dict(s=0.5 * (lo + hi), net_neg_to_pos=dn))
        rec = dict(j=j, mult=int(mult[j]), size=12 * (j + 1), sf=sf, sf_weighted=sf * int(mult[j]),
                   min_abs_eig_on_path=float(np.abs(ev[1:]).min()), crossings=crossings)
        (out["sectors"] if j <= J else out["tail"]).append(rec)
        if j <= J:
            total += sf * int(mult[j])
        print({k: rec[k] for k in ("j", "mult", "sf", "min_abs_eig_on_path")}, len(crossings), "crossings",
              f"{round(time.time() - t0)} s", flush=True)
    out["SF_theta_to_alpha"] = total
    out["SF_mod8"] = total % 8
    out["tail_nonzero_sf"] = [r["j"] for r in out["tail"] if r["sf"]]
    out["gate"] = dict(predicted_mod8={4: "FS90 orientation", 1: "reversed orientation"},
                       pass_=bool(ok and total % 8 in (4, 1)),
                       implied_orientation={4: "FS90", 1: "reversed"}.get(total % 8))
    out["seconds"] = round(time.time() - t0)
    (HERE / "f2_spectral_flow.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({k: out[k] for k in ("SF_theta_to_alpha", "SF_mod8", "tail_nonzero_sf", "gate")}, indent=1))


if __name__ == "__main__":
    main()
