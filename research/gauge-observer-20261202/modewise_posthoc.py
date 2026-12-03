"""POST HOC (not registered) for modewise.py. Replays the exact random sequence of modewise.main, then:
(a) M0: the finite-difference Hessian check on T4 at steps 1e-3, 1e-4, 1e-5 (truncation error should scale like d^2);
(b) M1: for the worst-scoring mode of each background that failed the 1% gate, the shift lambda_A(alpha) - lambda_S
    from the Schur complement to second order in the slice basis (no large-alpha cancellation), checked against direct
    diagonalisation at alpha = 64, 128 and carried to alpha = 1e9; plus the regime parameter
    rho = (||H_QQ|| + |lambda_S|) / (alpha sigma_min^2) at alpha = 128.
Writes modewise_posthoc.json."""
import json
import numpy as np
import modewise as M

ALPHAS = [64, 128, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9]


def shift2(S_ev, X, HQQ, K, i, al):
    R = np.linalg.inv(HQQ + al * K - S_ev[i] * np.eye(K.shape[0]))
    row = X[i] @ R @ X.T                           # couplings of mode i to every slice mode
    first = -row[i]
    mask = np.arange(len(S_ev)) != i
    second = np.sum(row[mask] ** 2 / (S_ev[i] - S_ev[mask]))
    return first + second


def study(g, U, beta, label, rel_by_index):
    H = M.hessian(g, U, beta); G = M.gauge_map(g, U)
    Uu, sv, _ = np.linalg.svd(G, full_matrices=True)
    r = int(np.sum(sv > 1e-10 * sv.max())); Q, P = Uu[:, :r], Uu[:, r:]
    K = Q.T @ G @ G.T @ Q; HQQ = Q.T @ H @ Q
    ev, vs = np.linalg.eigh(P.T @ H @ P)
    X = vs.T @ (P.T @ H @ Q)                        # slice eigenbasis x gauge range
    i = max(rel_by_index, key=rel_by_index.get)
    c = float(-X[i] @ np.linalg.solve(K, X[i]))
    v = P @ vs[:, i]
    direct = {}
    for al in (64, 128):
        e, w = np.linalg.eigh(H + al * G @ G.T)
        j = int(np.argmax(np.abs(w.T @ v))); direct[al] = float(e[j] - ev[i])
    series = {str(al): float(al * shift2(ev, X, HQQ, K, i, al)) for al in ALPHAS}
    nh = float(np.linalg.norm(HQQ, 2)); smin2 = float(sv[r - 1] ** 2)
    gaps = np.abs(ev[i] - np.delete(ev, i)).min()
    rec = dict(label=label, mode=int(i), registered_rel=rel_by_index[i], c=c,
               direct_alpha_shift={str(k): k * v_ for k, v_ in direct.items()},
               second_order_alpha_shift=series,
               check_vs_direct={str(al): abs(al * shift2(ev, X, HQQ, K, i, al) - al * direct[al]) / abs(al * direct[al]) for al in (64, 128)},
               rho_128=(nh + abs(ev[i])) / (128 * smin2), nearest_gap=float(gaps),
               rel_err_1e6=abs(series["1000000.0"] - c) / abs(c), rel_err_1e9=abs(series["1000000000.0"] - c) / abs(c))
    print(json.dumps(rec), flush=True)
    return rec


def main():
    reg = json.load(open("modewise.json"))
    rng = np.random.default_rng(20261202)
    T4 = M.cubic(); C60 = M.buckyball()
    out = {"fd": {}, "m1": []}
    for name, g in (("T4", T4), ("C60", C60)):         # replay M0's draws exactly
        Ut = np.broadcast_to(M.I2, (g.nE, 2, 2)).copy()
        Ur = M.expx(rng.normal(scale=0.7, size=(g.nE, 3))) @ Ut
        pairs = [tuple(rng.integers(0, 3 * g.nE, 2)) for _ in range(40)]
        for _ in range(20):
            rng.integers(0, 3 * g.nE)
        if name == "T4":
            Hr = M.hessian(g, Ur, 1.0); hsc = np.abs(Hr).max(); res = {}
            for d in (1e-3, 1e-4, 1e-5):
                worst = 0.0
                for (i, j) in pairs:
                    def Sx(di, dj):
                        A = np.zeros(3 * g.nE); A[i] += di; A[j] += dj
                        return M.action(g, M.expx(A.reshape(-1, 3)) @ Ur, 1.0)
                    val = (Sx(d, d) - Sx(d, -d) - Sx(-d, d) + Sx(-d, -d)) / (4 * d * d)
                    worst = max(worst, abs(val - Hr[i, j]) / hsc)
                res[str(d)] = worst
            out["fd"]["T4"] = res
            print("fd T4", res, flush=True)
    first = None; k = 0
    for name, g, betas in (("T4", T4, (2.2, 2.5)), ("C60", C60, (2.0, 4.0))):
        for beta in betas:
            for rep in range(2):
                U = M.heatbath(g, beta, 200, rng)
                if first is None:
                    first = (g, U.copy(), beta)
                th = reg["thermal"][k]; k += 1
                gn = float(np.linalg.norm(M.gradient(g, U, beta)))
                assert abs(gn - th["grad_norm"]) <= 1e-9 * gn, (gn, th["grad_norm"])    # replay is exact
                rel = {m["index"]: abs(m["c_richardson"] - m["c"]) / abs(m["c"]) for m in th["modes"] if abs(m["c"]) > 1e-10}
                if max(rel.values()) > 0.01:
                    out["m1"].append(study(g, U, beta, th["label"], rel))
    g, U, beta = first
    want = {s["step"]: s for s in reg["flow"]["samples"] if (s["M1_worst"] or 0) > 0.01}
    step = 0
    while want and step <= max(want):
        if step in want:
            s = want.pop(step)
            # per-mode rel errors for the flow sample are not stored per mode; recompute them
            o, modes, _ = M.analyse(g, U, beta, s["label"])
            rel = {m["index"]: abs(m["c_richardson"] - m["c"]) / abs(m["c"]) for m in modes if abs(m["c"]) > 1e-10}
            out["m1"].append(study(g, U, beta, s["label"], rel))
        U = M.expx((-0.01 * M.gradient(g, U, beta)).reshape(-1, 3)) @ U
        step += 1
    json.dump(out, open("modewise_posthoc.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
