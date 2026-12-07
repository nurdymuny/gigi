"""Full sector-12 Hessian (all 117 real directions, plus the 9 homogeneous ones) of the exact energy at a configuration
A* = M* + a*(x) with a* in the soft multiplet. d2E[x,y] = < L_x . L_y > + < F(A*) . Q_xy >, where L_x is the linear
change of F along direction x at A* and Q_xy = (dx_i x dy_j + dy_i x dx_j) its bilinear term (summed over pairs)."""
import json
import numpy as np
from pathlib import Path
import e03_potential as P

S = P.Sector12(Path(__file__).resolve().parents[2])
soft = np.load(str(Path(__file__).resolve().parent / "soft_basis.npy"))
t = 1.0
s = np.ones(3)
PAIRS = [(0, 1), (0, 2), (1, 2)]
N = len(S.W)


def directions():
    D, dD = [], []
    for a in range(9):                       # homogeneous
        i, c = divmod(a, 3)
        x = np.zeros((N, 3, 3)); x[:, i, c] = 2.0
        D.append(x); dD.append(np.zeros((N, 3, 3, 3)))
    for (i, c, r) in P.basis_index():         # all 117 sector-12 coordinates
        x = np.zeros((N, 3, 3)); x[:, i, c] = S.h[:, r]
        dx = np.zeros((N, 3, 3, 3))
        for k in range(3):
            dx[:, k, i, c] = S.dh[k][:, r]
        D.append(x); dD.append(dx)
    return np.array(D), np.array(dD)


def analyse(z, D, dD):
    M = 2 * np.asarray(z[:9]).reshape(3, 3)
    psi = (soft @ np.asarray(z[9:])).reshape(3, 3, 13)
    a, da = P.field(S, psi, t)
    A = M[None] + a
    F = P.curvature(S, z[:9].reshape(3, 3), psi, t)
    n = len(D)
    L = np.zeros((n, N, 3, 3))
    for p, (i, j) in enumerate(PAIRS):
        v = dD[:, :, i, j] - dD[:, :, j, i] + np.cross(A[None, :, i], D[:, :, j]) + np.cross(D[:, :, i], A[None, :, j])
        for k in range(3):
            if P.EPS[i, j, k]:
                v = v - 2 * P.EPS[i, j, k] * D[:, :, k]
        L[:, :, p] = v
    Hm = np.einsum("anpc,n,bnpc->ab", L, S.W, L)
    Fs = np.stack([F[p] for p in PAIRS], 1)              # (N,3,3)
    for p, (i, j) in enumerate(PAIRS):
        Fw = Fs[:, p] * S.W[:, None]
        # Q_xy . F = F . (dx_i x dy_j + dy_i x dx_j)
        Xi, Xj = D[:, :, i], D[:, :, j]
        term = np.einsum("nc,anc,bnc->ab", Fw, Xi[:, :, [1, 2, 0]], Xj[:, :, [2, 0, 1]]) - \
               np.einsum("nc,anc,bnc->ab", Fw, Xi[:, :, [2, 0, 1]], Xj[:, :, [1, 2, 0]])
        Hm += term + term.T
    return 0.5 * (Hm + Hm.T)


if __name__ == "__main__":
    D, dD = directions()
    crit = json.load(open(str(Path(__file__).resolve().parent / "crit_t1.json")))
    out = []
    for c in crit:
        z = np.array(c["z"])
        H = analyse(z, D, dD)
        ev = np.linalg.eigvalsh(H)
        scale = np.abs(ev).max()
        neg = int((ev < -1e-7 * scale).sum()); zero = int((np.abs(ev) <= 1e-7 * scale).sum())
        # the same Hessian restricted to the 18-dim slow space should reproduce the polynomial's index
        P18 = np.zeros((18, len(D))); P18[:9, :9] = np.eye(9); P18[9:, 9:] = soft.T
        ev18 = np.linalg.eigvalsh(P18 @ H @ P18.T)
        neg18 = int((ev18 < -1e-7 * scale).sum())
        out.append(dict(energy=c["energy"], psi_norm=c["psi_norm"], index_18=c["index"], index_18_recomputed=neg18,
                        index_126=neg, zero_126=zero, lowest_126=ev[:5].tolist()))
        print(out[-1], flush=True)
    json.dump(out, open(str(Path(__file__).resolve().parent / "fullhess_t1.json"), "w"), indent=1)
