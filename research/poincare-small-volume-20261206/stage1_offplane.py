"""Stage 1, off the plane: the second derivatives of V_1 in every direction at points of the instanton plane.

At P = diag(a,b,b), V_1 is invariant under colour rotations and the Berger circle. So its quadratic part on the slice
has four independent coefficients:
  V_aa, V_ab, V_bb  in the plane (directions E00 and E11 + E22),
  kappa_1           along the charge-1 slice normal n1 = (t b E01 + a E10) / |.|_G (kinetic-metric orthogonal to the
                    colour orbit), and its circle rotate in (E02, E20),
  kappa_2           along the charge-2 normal n2 = (E11 - E22) / |.|_G, and its circle rotate (E12 + E21).
By charge conservation the cross terms between charge sectors vanish. |X|_G^2 = sum_ia sqrt(t) g^ii X_ia^2.

Method: the Daleckii-Krein formula for a quadratic family A(e) = A0 + e A1 + e^2 A2,
  d^2/de^2 Tr f(A(e)) at 0 = 2 sum_k f'(l_k) (A2)_kk + sum_{k,l} f^[1](l_k, l_l) |(A1)_kl|^2,
evaluated in the charge-block eigenbasis of A0, for f = the T-split energy function and for the window heat kernels.
The j = 0 part and Gilkey's c2 are differentiated by central differences (h = 1e-3) of exact finite expressions.
usage: python stage1_offplane.py [validate|plane]
"""
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import scipy.sparse as sps
from scipy.special import erfc

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stage1 as S1  # noqa: E402
import stage1_ops as OPS  # noqa: E402

SQPI = math.sqrt(math.pi)
E = lambda i, a: np.eye(3)[i][:, None] * np.eye(3)[a][None, :]  # noqa: E731


def gnorm(X, t):
    w = np.array([1 / math.sqrt(t), math.sqrt(t), math.sqrt(t)])
    return math.sqrt(float((w[:, None] * X * X).sum()))


def directions(t, a, b):
    d = {"a": E(0, 0), "b": E(1, 1) + E(2, 2), "ab": E(0, 0) + E(1, 1) + E(2, 2)}
    n1 = t * b * E(0, 1) + a * E(1, 0) if (a, b) != (0, 0) else E(0, 1)
    d["n1"] = n1 / gnorm(n1, t)
    n2 = E(1, 1) - E(2, 2)
    d["n2"] = n2 / gnorm(n2, t)
    return d


def fT(l, T):
    x = T * l
    return np.exp(-x) * (2 / math.sqrt(T)) - 2 * SQPI * np.sqrt(l) * erfc(np.sqrt(x))


def fT1(l, T):
    return -SQPI * erfc(np.sqrt(T * l)) / np.sqrt(l)


def fT2(l, T):
    return math.sqrt(T) * np.exp(-T * l) / l + 0.5 * SQPI * erfc(np.sqrt(T * l)) * l ** -1.5


def divdiff(f1, f2, x, y):
    """f^[1](x,y) = (f'(x) - f'(y)) / (x - y), with f'' on near-coincident pairs. x: (n,1), y: (1,m)."""
    X, Y = np.broadcast_arrays(x, y)
    out = np.empty(X.shape)
    near = np.abs(X - Y) <= 1e-7 * np.maximum(1.0, np.abs(X))
    out[near] = f2(0.5 * (X[near] + Y[near]))
    far = ~near
    out[far] = (f1(X[far]) - f1(Y[far])) / (X[far] - Y[far])
    return out


def block_struct(Mx, W, q):
    B = (W.conj().T @ Mx @ W).tocsr()
    return B


def dk_sector(j, t, P, u, T, svals):
    """Second derivatives (vector minus ghost) of: Tr f_T, and Tr e^{-s .} for s in svals, along P + e u."""
    return dk_sector_multi(j, t, P, [u], T, svals)[0]


def blocks_of(B, q, pos):
    """All nonzero charge blocks of B as dense arrays, in one pass over the nonzeros. pos[i] = index of i in its block."""
    coo = B.tocoo()
    keep = coo.data != 0
    r, c, v = coo.row[keep], coo.col[keep], coo.data[keep]
    qr, qc = q[r], q[c]
    out = {}
    order = np.lexsort((qc, qr))
    r, c, v, qr, qc = r[order], c[order], v[order], qr[order], qc[order]
    if r.size == 0:
        return out
    cut = np.nonzero((np.diff(qr) != 0) | (np.diff(qc) != 0))[0] + 1
    for s, e in zip(np.r_[0, cut], np.r_[cut, r.size]):
        key = (int(qr[s]), int(qc[s]))
        blk = np.zeros((SIZES[key[0]], SIZES[key[1]]), complex)
        np.add.at(blk, (pos[r[s:e]], pos[c[s:e]]), v[s:e])
        out[key] = blk
    return out


SIZES = {}


def dk_sector_multi(j, t, P, us, T, svals):
    """As dk_sector for several directions, sharing the charge-block eigensystems of A0 and Gh0."""
    global SIZES
    ops0 = OPS.operators_M(j, t, P)
    opsp = [OPS.operators_M(j, t, P + u) for u in us]
    opsm = [OPS.operators_M(j, t, P - u) for u in us]
    Wv, Ws, qv, qs = OPS.charge_basis(j, *S1.SIGNS)
    f1s = [lambda l: fT1(l, T)] + [lambda l, s=s: -s * np.exp(-s * l) for s in svals]
    f2s = [lambda l: fT2(l, T)] + [lambda l, s=s: s * s * np.exp(-s * l) for s in svals]
    res = [np.zeros(1 + len(svals)) for _ in us]
    for which, (W, q, sign) in enumerate(((Wv, qv, 1.0), (Ws, qs, -1.0))):
        charges, counts = np.unique(q, return_counts=True)
        SIZES = dict(zip(charges.tolist(), counts.tolist()))
        pos = np.zeros(q.size, int)
        for c in charges:
            ii = np.nonzero(q == c)[0]
            pos[ii] = np.arange(ii.size)
        Wh = W.conj().T.tocsr()
        X0 = ops0[which]
        b0 = blocks_of((Wh @ X0 @ W).tocsr(), q, pos)
        eig = {}
        for c in charges:
            sub = b0.get((int(c), int(c)), np.zeros((SIZES[int(c)],) * 2, complex))
            eig[int(c)] = np.linalg.eigh(0.5 * (sub + sub.conj().T))
        F1 = {c: [f(eig[c][0]) for f in f1s] for c in eig}
        for n_u in range(len(us)):
            Xp, Xm = opsp[n_u][which], opsm[n_u][which]
            b1 = blocks_of((Wh @ ((Xp - Xm) * 0.5) @ W).tocsr(), q, pos)
            b2 = blocks_of((Wh @ ((Xp + Xm) * 0.5 - X0) @ W).tocsr(), q, pos)
            for (c, c2), blk in b2.items():
                if c != c2:
                    continue
                lam, V = eig[c]
                d2 = np.real(np.einsum("ik,ij,jk->k", V.conj(), blk, V))
                for n in range(len(f1s)):
                    res[n_u][n] += sign * 2 * float((F1[c][n] * d2).sum())
            sv = np.asarray(svals)[:, None, None]
            for (c, c2), blk in b1.items():
                lam1, V1 = eig[c]
                lam2, V2_ = eig[c2]
                w2 = np.abs(V1.conj().T @ blk @ V2_) ** 2
                x, y = lam1[:, None], lam2[None, :]
                res[n_u][0] += sign * float((divdiff(f1s[0], f2s[0], x, y) * w2).sum())
                # heat kernels, all s at once: f' = -s e^{-s l}, f'' = s^2 e^{-s l}
                dx = x - y
                near = np.abs(dx) <= 1e-7 * np.maximum(1.0, np.abs(x))
                ex, ey = np.exp(-sv * x), np.exp(-sv * y)
                safe = np.where(near, 1.0, dx)
                dd = np.where(near, sv * sv * np.exp(-sv * 0.5 * (x + y)), (-sv * ex + sv * ey) / safe)
                res[n_u][1:] += sign * (dd * w2).sum(axis=(1, 2))
    return res


def F_general(t, Mth):
    g = np.array([t, 1.0, 1.0])
    s = np.sqrt(g)
    c = OPS.C * s[None, None, :] / (s[:, None, None] * s[None, :, None])
    M = OPS.background_M(Mth, t)
    return {(i, jj): OPS.adm(M[i]) @ M[jj] - sum(c[i, jj, k] * M[k] for k in range(3)) for i in range(3) for jj in range(3)}


def c2_general(t, Mth):
    F = F_general(t, Mth)
    X = {k: OPS.adm(v) for k, v in F.items()}
    EF = np.zeros((9, 9))
    for i in range(3):
        for jj in range(3):
            EF[3 * i:3 * i + 3, 3 * jj:3 * jj + 3] = -2 * X[(i, jj)]
    trE2 = float(np.trace(EF @ EF))
    trX2 = sum(float(np.trace(X[k] @ X[k])) for k in X)
    vol = 2 * math.pi ** 2 * math.sqrt(t) / 120
    return vol * (4 * math.pi) ** -1.5 * (180 * trE2 + 60 * trX2) / 360


def j0_eigs(t, Mth):
    A, Gh = OPS.operators_M(0, t, Mth)
    return np.linalg.eigvalsh(A.toarray()), np.linalg.eigvalsh(Gh.toarray())


def V2(t, a, b, u, T):
    return V2_multi(t, a, b, [u], T)[0]


def V2_multi(t, a, b, us, T):
    P = np.diag([a, b, b]).astype(float)
    M0 = S1.m0_table(S1.jmax(t) + 2)
    ss = np.linspace(T, 4 * T, 25)
    tots = [np.zeros(1 + len(ss)) for _ in us]
    for j in range(12, S1.jmax(t) + 1, 2):
        if M0[j]:
            for k, r in enumerate(dk_sector_multi(j, t, P, us, T, ss)):
                tots[k] += M0[j] * r
    return [V2_finish(t, P, u, T, ss, tot) for u, tot in zip(us, tots)]


def V2_finish(t, P, u, T, ss, tot):
    IT2, heat2 = tot[0], tot[1:]
    h = 1e-3
    c2pp = (c2_general(t, P + h * u) - 2 * c2_general(t, P) + c2_general(t, P - h * u)) / h ** 2

    def j0_terms(Mth):
        lv, lg = j0_eigs(t, Mth)
        S1.T = T
        J = S1.j0_part(lv) - S1.j0_part(lg)
        hk = np.array([np.exp(-s * lv).sum() - np.exp(-s * lg).sum() for s in ss])
        return J, hk
    Jp, hp = j0_terms(P + h * u)
    J0, h0 = j0_terms(P)
    Jm, hm = j0_terms(P - h * u)
    J2 = (Jp - 2 * J0 + Jm) / h ** 2
    hk2 = (hp - 2 * h0 + hm) / h ** 2
    y = heat2 + hk2                                  # the heat trace over all P sectors, second derivative
    X3 = np.column_stack([ss ** 1.5, ss ** 2.5])
    coef, *_ = np.linalg.lstsq(X3, y - c2pp * np.sqrt(ss), rcond=None)
    V = 0.5 * (S1.G0 * (IT2 + c2pp * math.log(T) + coef[0] * T + coef[1] * T * T / 2 - J2) + S1.G1 * c2pp)
    return float(V)


def plane_point(args):
    t, a, b, kind = args
    if S1.SIGNS is None:
        S1.init()
    T = S1.T
    d = directions(t, a, b)
    out = dict(t=t, a=a, b=b, kind=kind)
    keys = ("a", "b", "ab", "n1", "n2")
    for k, v in zip(keys, V2_multi(t, a, b, [d[k] for k in keys], T)):
        out["d2V_" + k] = v
    out["V_ab_mixed"] = 0.5 * (out["d2V_ab"] - out["d2V_a"] - out["d2V_b"])
    return out


def validate():
    S1.init()
    out = {}
    # V1: DK per sector against dense finite differences of the traces
    rows = []
    for (j, t, a, b, key) in [(12, 1.0, 0.6, 0.5, "n1"), (20, 2.5, 0.8, 0.3, "n2"), (12, 0.4822, 0.4, 0.7, "a")]:
        P = np.diag([a, b, b]).astype(float)
        u = directions(t, a, b)[key]
        T = 5e-4
        dk = dk_sector(j, t, P, u, T, [1e-3])
        h = 1e-4

        def tr(Mth):
            A, G = OPS.operators_M(j, t, Mth)
            la, lg = np.linalg.eigvalsh(A.toarray()), np.linalg.eigvalsh(G.toarray())
            return np.array([fT(la, T).sum() - fT(lg, T).sum(), np.exp(-1e-3 * la).sum() - np.exp(-1e-3 * lg).sum()])
        fd = (tr(P + h * u) - 2 * tr(P) + tr(P - h * u)) / h ** 2
        rows.append(dict(j=j, t=t, a=a, b=b, dir=key, dk=dk.tolist(), fd=fd.tolist(),
                         rel=[abs(dk[i] / fd[i] - 1) for i in range(2)]))
        print("V1", rows[-1], flush=True)
    out["V1_sector_DK_vs_dense_FD"] = rows
    # V2: full V_1'' in-plane (direction a) against central differences of the plane code
    rows = []
    for (t, a, b) in [(1.0, 0.5, 0.5), (2.1117, 0.6, 0.6)]:
        dk = V2(t, a, b, directions(t, a, b)["a"], S1.T)
        h = 1e-3
        M0 = S1.m0_table(S1.jmax(t) + 2)
        th = S1.spectra_set(t, 0.0, 0.0, M0)
        vals = [S1.V_rel(S1.spectra_set(t, a + s, b, M0), th, t, a + s, b)["V1_rel"] for s in (h, 0, -h)]
        fd = (vals[0] - 2 * vals[1] + vals[2]) / h ** 2
        rows.append(dict(t=t, a=a, b=b, dk=dk, fd=float(fd), abs_dev=abs(dk - fd)))
        print("V2", rows[-1], flush=True)
    out["V2_full_DK_vs_plane_FD"] = rows
    return out


def plane():
    jobs = []
    for t in S1.TS:
        for a in np.arange(0, 1.0001, 0.25):
            for b in np.arange(0, 1.0001, 0.25):
                if a * a + 2 * b * b - 2 * a * b * b <= 1 + 1e-12:
                    jobs.append((t, float(a), float(b), "grid"))
        jobs += [(t, a, b, "path") for (a, b) in S1.path_points(t, n=5)]
    jobs.sort(key=lambda x: -x[0])
    print(f"{len(jobs)} points", flush=True)
    with Pool(8, initializer=S1.init) as pool:
        rows = []
        for r in pool.imap_unordered(plane_point, jobs):
            rows.append(r)
            print(f"{len(rows)}/{len(jobs)} t={r['t']} ({r['a']:.3f},{r['b']:.3f}) k1={r['d2V_n1']:.4f} "
                  f"k2={r['d2V_n2']:.4f}", flush=True)
    rows.sort(key=lambda r: (r["t"], r["kind"], r["a"], r["b"]))
    return rows


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "validate"
    t0 = time.time()
    if mode == "validate":
        res = validate()
        (HERE / "stage1_offplane_validate.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    else:
        rows = plane()
        (HERE / "stage1_offplane.json").write_text(json.dumps(dict(T=S1.T, seconds=round(time.time() - t0), rows=rows),
                                                               indent=1, default=float) + "\n")
