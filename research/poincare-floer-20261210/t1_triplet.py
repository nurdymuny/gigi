"""T1 (registered in docs/research/poincare-floer-T1-triplet-prereg-2026-12-10.md, 88b2acc8, before this code):
is F3's triplet at s = 0.538890 exactly degenerate, and which irreducible family of the path's symmetry group is it?

Symmetry candidates: right translation by g in 2I (60 rotations) with a constant gauge rotation C of the colour index.
On the F3 basis (J_K = 36), right translation acts by a block-diagonal orthogonal M(g) (M = <h, h(.g)> per sector),
the frame by the SO(3) image O(g); T = blockdiag(C (x) M, O (x) C (x) M) on [f | b_0 b_1 b_2].
S0 fixes the conventions (O vs O^T, M vs M^T) by requiring [T, K_alpha] = 0 for all g with C = O.
Writes t1_triplet.json.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PV = HERE.parent / "poincare-small-volume-20261206"
sys.path.insert(0, str(PV))
sys.path.insert(0, str(HERE))
import e03_potential as P  # noqa: E402
import f3_spectral_flow as F3  # noqa: E402

ROOT = HERE.parents[1]
JK = 36
PHI = (1 + 5 ** 0.5) / 2
CHAR = {"T1": {0: 3, 72: PHI, 144: 1 - PHI, 120: 0, 180: -1}, "T2": {0: 3, 72: 1 - PHI, 144: PHI, 120: 0, 180: -1},
        "A": {0: 1, 72: 1, 144: 1, 120: 1, 180: 1}, "G4": {0: 4, 72: -1, 144: -1, 120: 1, 180: 0},
        "H5": {0: 5, 72: 0, 144: 0, 120: -1, 180: 1}}


def quat_rot(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def angle(q):
    a = 2 * np.degrees(np.arccos(min(1.0, abs(q[0]))))
    return int(min((0, 72, 144, 120, 180), key=lambda c: abs(c - a)))


def main():
    t0 = time.time()
    out = {}
    G2I = P.group_2i(ROOT)
    rots, seen = [], []
    for q in G2I:                                            # 60 rotations (q and -q act alike on integer spins)
        q = np.asarray(q, float)
        if not any(np.allclose(q, s) or np.allclose(q, -s) for s in seen):
            seen.append(q); rots.append(q)
    assert len(rots) == 60
    js = [j for j in F3.SURV if j <= JK]
    sectors = {j: F3.Sector(j, G2I) for j in js if j}
    _, Wb, bX1, bX2, biu, bu = F3.hopf_rule(122, 31)
    gv = {}
    for j in sectors:
        gv[j] = sectors[j].g(bX1, bX2, biu, bu)
        sectors[j].fit(gv[j], Wb)
    cache = HERE / "t1_beta_coef.npz"
    if cache.exists():
        coef = np.load(cache)["coef"]
    else:
        import e03b_sectors as B
        Sb = B.Sectors(ROOT, js=(12, 20, 24, 30), n_xi=122, n_u=31)
        Ab, _, _ = Sb.fields(np.load(PV / "y819_descended.npy"), 1.0)
        Hb = np.concatenate([np.ones((len(Wb), 1))] + [sectors[j].h(gv[j]) for j in (12, 20, 24, 30)], 1)
        coef = np.einsum("nf,n,nic->icf", Hb, Wb, Ab)
        np.savez(cache, coef=coef)
        del Sb, Ab
    print("beta coefficients", coef.shape, f"{round(time.time() - t0)} s", flush=True)
    off, o = {}, 0
    for j in js:
        off[j] = o; o += j + 1
    nf = o

    def Mfull(q):
        M = np.zeros((nf, nf))
        M[0, 0] = 1.0
        for j in js:
            if not j:
                continue
            S = sectors[j]
            h = S.h(gv[j])
            hr = np.real(gv[j] @ (P.rep(q, S.R) @ S.Wr))
            M[off[j]:off[j] + j + 1, off[j]:off[j] + j + 1] = h.T @ (Wb[:, None] * hr)
        return M
    Ms = [Mfull(q) for q in rots]
    out["M_orthogonality_max"] = max(float(np.abs(M @ M.T - np.eye(nf)).max()) for M in Ms)
    D = 2 * JK + 30
    js_, off_, nf_, Gram, Cd, Gb = F3.build(JK, sectors, coef, D + 2, D // 4 + 2)
    assert nf_ == nf
    Ga = np.zeros((3, 3, nf, nf))
    for i in range(3):
        Ga[i, i] = 2 * Gram
    Ka, Kb = F3.kmat(Cd, Ga), F3.kmat(Cd, Gb)
    K = lambda s: (1 - s) * Ka + s * Kb  # noqa: E731

    def Tmat(O, Ccol, M):
        A = np.kron(Ccol, M)
        return np.block([[A, np.zeros((3 * nf, 9 * nf))], [np.zeros((9 * nf, 3 * nf)), np.kron(O, A)]])
    # S0: conventions
    conv = {}
    for oname, ofun in (("O", lambda q: quat_rot(q)), ("OT", lambda q: quat_rot(q).T)):
        for mname, mfun in (("M", lambda k: Ms[k]), ("MT", lambda k: Ms[k].T)):
            worst = 0.0
            for k in range(0, 60, 7):
                O = ofun(rots[k]); T = Tmat(O, O, mfun(k))
                worst = max(worst, float(np.abs(T @ Ka @ T.T - Ka).max()))
            conv[oname + "," + mname] = worst
    out["S0_conventions"] = conv
    best = min(conv, key=conv.get)
    oname, mname = best.split(",")
    ofun = (lambda q: quat_rot(q)) if oname == "O" else (lambda q: quat_rot(q).T)
    mfun = (lambda k: Ms[k]) if mname == "M" else (lambda k: Ms[k].T)
    S0 = max(float(np.abs(Tmat(ofun(q), ofun(q), mfun(k)) @ Ka @ Tmat(ofun(q), ofun(q), mfun(k)).T - Ka).max())
             for k, q in enumerate(rots))
    out["S0_convention"], out["S0_all_g_max"] = best, S0
    print("S0", best, S0, flush=True)
    # beta's symmetries
    nb = coef.shape[-1]
    sym = []
    for k, q in enumerate(rots):
        O, Mx = ofun(q), mfun(k)[:nb, :nb]
        X = np.einsum("ik,nm,kcm->cin", O, Mx, coef).reshape(3, -1)
        Y = np.transpose(coef, (1, 0, 2)).reshape(3, -1)
        U, s_, Vt = np.linalg.svd(Y @ X.T)
        Cb = U @ np.diag([1, 1, np.sign(np.linalg.det(U @ Vt))]) @ Vt
        res_best = float(np.linalg.norm(Cb @ X - Y) / np.linalg.norm(Y))
        res_diag = float(np.linalg.norm(O @ X - Y) / np.linalg.norm(Y))
        sym.append(dict(k=k, angle=angle(q), residual_best_C=res_best, residual_C_equals_frame=res_diag,
                        C_minus_frame=float(np.abs(Cb - O).max())))
    out["beta_symmetry_scan"] = sym
    H = [d["k"] for d in sym if d["residual_C_equals_frame"] < 1e-6]
    out["H_path"] = dict(size=len(H), angles=sorted({sym[k]["angle"] for k in H}),
                         class_sizes={a: sum(1 for k in H if sym[k]["angle"] == a) for a in (0, 72, 144, 120, 180)})
    # closure of H (as rotations)
    R = {k: quat_rot(rots[k]) for k in H}
    closed = all(any(np.allclose(R[a] @ R[b], R[c], atol=1e-9) for c in H) for a in H for b in H)
    out["H_path"]["closed"] = bool(closed)
    print("H", out["H_path"], flush=True)
    Th = {k: Tmat(ofun(rots[k]), ofun(rots[k]), mfun(k)) for k in H}
    nK = float(np.abs(Kb).max())
    out["S1_max_rel"] = max(float(np.abs(T @ Kb @ T.T - Kb).max()) / nK for T in Th.values())
    # D: the triplet, and the lone crossing
    nneg = lambda s: int((np.linalg.eigvalsh(K(s)) < -1e-9).sum())  # noqa: E731

    def bisect(lo, hi, tol=1e-12):
        n0 = nneg(lo)
        while hi - lo > tol:
            mid = 0.5 * (lo + hi)
            if nneg(mid) == n0:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    res = {}
    for name, lo, hi in (("triplet", 0.5385, 0.5393), ("lone", 0.4990, 0.4999)):
        s_star = bisect(lo, hi)
        w, V = np.linalg.eigh(K(s_star))
        idx = np.argsort(np.abs(w))[:4]
        k = 3 if name == "triplet" else 1
        Vk = V[:, idx[:k]]
        slope = [float(v @ (Kb - Ka) @ v) for v in Vk.T]
        along = {}
        for s in (0.52, 0.53, 0.55, 0.56):
            ws = np.linalg.eigvalsh(K(s))
            pred = np.mean(slope) * (s - s_star)
            near = np.sort(ws[np.argsort(np.abs(ws - pred))[:k]])
            along[s] = dict(predicted=pred, values=near.tolist(), spread=float(near.max() - near.min()))
        chars = {}
        for kk in H:
            chars.setdefault(sym[kk]["angle"], []).append(float(np.trace(Vk.T @ Th[kk] @ Vk)))
        chi = {a: (float(np.mean(v)), float(np.ptp(v))) for a, v in chars.items()}
        norm = float(sum(len(chars[a]) * chi[a][0] ** 2 for a in chars) / len(H))
        match = {nm: max(abs(chi[a][0] - tab[a]) for a in chi) for nm, tab in CHAR.items() if CHAR[nm][0] == k}
        res[name] = dict(s_star=s_star, nearest_eigs=w[idx].tolist(), spread_at_crossing=float(np.ptp(w[idx[:k]])),
                         next_eig=float(abs(w[idx[k]])), slopes=slope, along_path=along,
                         character_by_angle=chi, character_norm=norm, irrep_match_max_dev=match)
        print(name, {x: res[name][x] for x in ("s_star", "spread_at_crossing", "character_by_angle", "irrep_match_max_dev")}, flush=True)
    out["crossings"] = res
    tr = res["triplet"]
    D_ok = tr["spread_at_crossing"] < 1e-9 and all(v["spread"] < 1e-9 for v in tr["along_path"].values())
    named = [nm for nm, dev in tr["irrep_match_max_dev"].items() if dev < 1e-8]
    out["gate"] = dict(S0=S0 < 1e-10, S1=out["S1_max_rel"] < 1e-6, D=bool(D_ok),
                       F=bool(abs(tr["character_norm"] - 1) < 1e-6 and (len(H) < 60 or named)), family=named,
                       H_size=len(H))
    out["gate"]["pass_"] = all(out["gate"][x] for x in ("S0", "S1", "D", "F"))
    out["seconds"] = round(time.time() - t0)
    (HERE / "t1_triplet.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(out["gate"], indent=1))


if __name__ == "__main__":
    main()
