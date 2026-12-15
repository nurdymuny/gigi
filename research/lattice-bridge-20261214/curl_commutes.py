"""Exploratory, then proved (docs/research/lattice-bridge-curl-crossing-2026-12-14.md): the slice Hessian commutes with
the slice-compressed covariant curl C = *D_A on the round sphere, A = s theta.

Prints, from the builder (smooth_round.py, unchanged conventions):
  1. the identities the proof uses, in the r = j/2 multiplicity space of sectors j = 2..6;
  2. |[PHP, PCP]| relative, in every sector j <= 6 at nine values of s (the proof's conclusion, checked directly);
  3. the curl eigenvalues of the two (2,1) slice clusters along s, and their sign flip under s -> 1 - s.
usage: python research/lattice-bridge-20261214/curl_commutes.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smooth_round as SR   # noqa: E402
S = SR.S


def curl_op(s, j):
    """C = *D_A on frame x colour x V_j: (C b)_k = (D b)(e_i, e_j) for cyclic (i, j, k), D as in the builder."""
    sq, c, mm, f = SR.background_family(1.0, 2 * s, 2 * s)
    d = j + 1
    rho = S.spin_rep(j); I3, Id = np.eye(3), np.eye(d); N = 9 * d
    idx = lambda i: slice(i * 3 * d, (i + 1) * 3 * d)                # noqa: E731
    deriv = lambda i: np.kron(I3, rho[i] / sq[i])                    # noqa: E731
    ad = lambda v: np.kron(S.cross_mat(v), Id)                       # noqa: E731
    C = np.zeros((N, N), complex)
    for (i, jj), k, sign in (((0, 1), 2, 1), ((1, 2), 0, 1), ((0, 2), 1, -1)):
        D = np.zeros((3 * d, N), complex)
        D[:, idx(jj)] += deriv(i) + ad(mm[i]); D[:, idx(i)] -= deriv(jj) + ad(mm[jj])
        for kk in range(3):
            D[:, idx(kk)] -= c[i, jj, kk] * np.eye(3 * d)
        C[idx(k), :] = sign * D
    return C


def hw_space(Ts, r):
    cas = sum(Ta @ Ta for Ta in Ts)
    cw, cv = np.linalg.eigh(cas)
    Q = cv[:, np.abs(cw - r * (r + 1)) < 1e-6]
    zw, zv = np.linalg.eigh(Q.conj().T @ Ts[2] @ Q)
    return Q @ zv[:, np.abs(zw - r) < 1e-6]


def slice_ops(s, j):
    H, G = SR.hessian_and_gauge(SR.background_family(1.0, 2 * s, 2 * s), j)
    U_, sv, _ = np.linalg.svd(G, full_matrices=True)
    Pb = U_[:, int((sv > 1e-10 * max(1.0, sv[0])).sum()):]
    return Pb.conj().T @ H @ Pb, Pb.conj().T @ curl_op(s, j) @ Pb, Pb


signs = (1, 1, 1)
print("0. Slice multiplicity of each right-spin block (field copies - gauge copies), at s = 0.3:")
for j in range(7):
    rows = SR.labelled_spectrum(j, 0.3, signs)
    print(f"   j={j}: " + "  ".join(f"r={r['r']:g}:{r['block_mult'] - r['gauge_mult']}" for r in rows))
print("1. Identities in the r = j/2 multiplicity space (max residual over j = 2..6 and s in {0.2, 0.7}):")
res = {}
for j in range(2, 7):
    T_, Tg = SR.right_generators(j, signs)
    W = hw_space(T_, j / 2); xi = hw_space(Tg, j / 2)
    assert W.shape[1] == 3 and xi.shape[1] == 1
    G0 = SR.hessian_and_gauge(SR.background_family(1.0, 0.0, 0.0), j)[1]
    Jm = SR.hessian_and_gauge(SR.background_family(1.0, 2.0, 2.0), j)[1] - G0
    g0, j1 = W.conj().T @ (G0 @ xi), W.conj().T @ (Jm @ xi)
    C0 = W.conj().T @ curl_op(0.0, j) @ W
    Tm = W.conj().T @ (curl_op(1.0, j) - curl_op(0.0, j)) @ W
    Hfull = lambda s: W.conj().T @ SR.hessian_and_gauge(SR.background_family(1.0, 2 * s, 2 * s), j)[0] @ W   # noqa: E731
    Cw = lambda s: W.conj().T @ curl_op(s, j) @ W                                                           # noqa: E731
    A = j * (j + 2)
    checks = {
        "C(s) = C0 + s T": max(np.abs(Cw(s) - C0 - s * Tm).max() for s in (0.2, 0.7)),
        "H = C^2 + 2s(s-1) T": max(np.abs(Hfull(s) - Cw(s) @ Cw(s) - 2 * s * (s - 1) * Tm).max() for s in (0.2, 0.7)),
        "C(s) g(s) = 2s(s-1) j1": max(np.abs(Cw(s) @ (g0 + s * j1) - 2 * s * (s - 1) * j1).max() for s in (0.2, 0.7)),
        "C0 g0 = 0": np.abs(C0 @ g0).max(),
        "C0 j1 + T g0 = -2 j1": np.abs(C0 @ j1 + Tm @ g0 + 2 * j1).max(),
        "T j1 = 2 j1": np.abs(Tm @ j1 - 2 * j1).max(),
        "|g0|^2 = j(j+2)": abs(np.vdot(g0, g0).real - A),
        "|j1|^2 = 8": abs(np.vdot(j1, j1).real - 8),
        "<g0, j1> = -4": abs(np.vdot(g0, j1) + 4),
        "tr C0 = -2": abs(np.trace(C0).real + 2),
        "tr T = 4": abs(np.trace(Tm).real - 4),
        "spec C0 = {j, 0, -(j+2)}": np.abs(np.sort(np.linalg.eigvalsh(C0)) - np.array([-(j + 2), 0, j])).max(),
        "spec T = {-2, 2, 4}": np.abs(np.sort(np.linalg.eigvalsh(Tm)) - np.array([-2, 2, 4])).max(),
    }
    for k, v in checks.items():
        res[k] = max(res.get(k, 0.0), float(v))
    # the closed-form entries the proof derives, in the orthonormal basis (phi0, psi, q)
    al, be = np.sqrt(A), np.sqrt(8.0)
    phi0, eps1 = g0[:, 0] / al, j1[:, 0] / be
    c0 = np.vdot(phi0, eps1).real; s0 = np.sqrt(1 - c0 ** 2)
    psi = (eps1 - c0 * phi0) / s0
    q = np.linalg.svd(np.column_stack([phi0, psi]).conj().T)[2][-1].conj()
    tau = np.vdot(phi0, Tm @ q)
    e = lambda a, M, b: np.vdot(a, M @ b)                                                   # noqa: E731
    t1 = 8 / A
    derived = {
        "c0 = -sqrt(2/A)": abs(c0 + np.sqrt(2 / A)),
        "T_phiphi = 8/A": abs(e(phi0, Tm, phi0) - t1),
        "T_phipsi = c0(2-t1)/s0": abs(e(phi0, Tm, psi) - c0 * (2 - t1) / s0),
        "T_psipsi = 2-c0^2(2-t1)/s0^2": abs(e(psi, Tm, psi) - (2 - c0 ** 2 * (2 - t1) / s0 ** 2)),
        "T_psiq = -c0 tau/s0": abs(e(psi, Tm, q) + c0 * tau / s0),
        "C0_psipsi = -A/(A-2)": abs(e(psi, C0, psi) + A / (A - 2)),
        "C0_psiq = -(al/be) tau/s0": abs(e(psi, C0, q) + (al / be) * tau / s0),
        "C0_qq = -2 - C0_psipsi": abs(e(q, C0, q) + 2 + e(psi, C0, psi)),
        "T_qq = 4 - T_phiphi - T_psipsi": abs(e(q, Tm, q) - 4 + e(phi0, Tm, phi0) + e(psi, Tm, psi)),
    }
    for k, v in derived.items():
        res["derived: " + k] = max(res.get("derived: " + k, 0.0), float(v))
for k, v in res.items():
    print(f"   {k:36s} {v:.1e}")

print("\n2. Relative |[PHP, PCP]| on the whole slice of each sector:")
worst = 0.0
for s in (-0.4, 0.1, 0.2, 0.35, 0.5, 0.65, 0.8, 0.93, 1.7):
    row = []
    for j in range(7):
        Hs, Cs, _ = slice_ops(s, j)
        comm = np.abs(Hs @ Cs - Cs @ Hs).max() / max(1.0, np.abs(Hs).max() * np.abs(Cs).max())
        worst = max(worst, comm); row.append(f"{comm:.0e}")
    print(f"   s={s:+.2f}: " + " ".join(f"j{j}:{x}" for j, x in enumerate(row)))
print(f"   worst {worst:.1e}")

print("\n3. The two (2,1) slice clusters: (Hessian eigenvalue, curl eigenvalue) on common eigenvectors:")
j = 2
T_, _ = SR.right_generators(j, signs)
W = hw_space(T_, 1)
for s in (0.2, 0.35, 0.45, 0.5, 0.55, 0.65, 0.8):
    H, G = SR.hessian_and_gauge(SR.background_family(1.0, 2 * s, 2 * s), j)
    C = curl_op(s, j)
    _, Tg = SR.right_generators(j, signs)
    xi = hw_space(Tg, 1)
    g = W.conj().T @ (G @ xi); g = g / np.linalg.norm(g)
    P = np.eye(3) - g @ g.conj().T
    Cw, Hw = W.conj().T @ C @ W, W.conj().T @ H @ W
    # diagonalise the compressed curl on the slice (it is never degenerate here), then read the Hessian on its eigenvectors
    cw, cv = np.linalg.eigh(P @ Cw @ P)
    pairs = sorted((float(np.real(cv[:, k].conj() @ Hw @ cv[:, k])), float(cw[k])) for k in range(3)
                   if abs(cv[:, k].conj() @ g[:, 0]) < 1e-8)
    print(f"   s={s:.2f}: " + "   ".join(f"Hessian {h:.6f}  curl {c:+.6f}" for h, c in pairs))

print("\n4. The sphaleron's closed form (Volkov 1996, eq. 5.14): slice eigenvalue = 2(l(l+1) + r(r+1) - 1), l = j/2, on every block:")
for s in (0.5, 0.2, 0.35):
    worst, follow, total = 0.0, 0, 0
    for j in range(7):
        for row in SR.labelled_spectrum(j, s, signs):
            pred = 2 * ((j / 2) * (j / 2 + 1) + row["r"] * (row["r"] + 1) - 1)
            for v in row["slice"]:
                total += 1
                follow += int(abs(v - pred) < 1e-9)
                worst = max(worst, abs(v - pred))
    print(f"   s={s}: {follow} of {total} slice clusters (j <= 6) follow it; max deviation {worst:.2e}")
