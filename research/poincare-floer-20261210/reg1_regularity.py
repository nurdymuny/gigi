"""REG-1 (docs/research/poincare-instanton-regularity-R1-prereg-2026-12-11.md, registered before this code): kernel and
cokernel of the instanton's deformation operator d/dtau -+ K_{A(tau)}, sector by sector (j <= 36 surviving), on the
Berger-Poincare sphere at t in {0.4, 1, 3}. Writes reg1_regularity.json."""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f2_spectral_flow as F2  # noqa: E402

EPS = F2.EPS
CYC = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
SECTORS = [0, 12, 20, 24, 30, 32, 36]
TS = [0.4, 1.0, 3.0]


def Bflow(M, t):
    g = [t, 1, 1]
    s = np.sqrt(t)
    out = np.zeros((3, 3))
    for k, i, j in CYC:
        out[k] = 2 * g[k] / s * (np.cross(M[i], M[j]) - M[k])
    return out


def cross_mat(w):
    return np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]], float)


def Kop(j, M, t):
    n = j + 1
    rho = [-2j * Ji for Ji in F2.spin(j)]
    s = np.array([np.sqrt(t), 1.0, 1.0])
    A = [2 * M[i] / s[i] for i in range(3)]
    D = [np.kron(rho[i] / s[i], np.eye(3)) + np.kron(np.eye(n), cross_mat(A[i])) for i in range(3)]
    N = 3 * n
    K = np.zeros((4 * N, 4 * N), complex)
    blk = lambda a: slice(a * N, (a + 1) * N)  # noqa: E731
    for i in range(3):
        K[blk(0), blk(1 + i)] += -D[i]
        K[blk(1 + i), blk(0)] += D[i]
    for k in range(3):
        for i in range(3):
            for jj in range(3):
                if EPS[i, jj, k]:
                    K[blk(1 + k), blk(1 + jj)] += EPS[i, jj, k] * D[i]
    for k, i, jj in CYC:
        K[blk(1 + k), blk(1 + k)] += -2 * s[k] / (s[i] * s[jj]) * np.eye(N)
    return K


def instanton(t, T=20.0):
    """M(tau) on [-T, T], alpha at -inf, theta at +inf, clock M00(0) = 1/2; dense callable."""
    I = np.eye(3)
    J = np.zeros((9, 9))
    h = 1e-7
    for c in range(9):
        d = np.zeros(9); d[c] = h
        J[:, c] = ((Bflow(I + d.reshape(3, 3), t) - Bflow(I - d.reshape(3, 3), t)) / (2 * h)).ravel()
    w, V = np.linalg.eig(J)
    k = int(np.argmax(np.real(w)))
    lam, v = float(np.real(w[k])), np.real(V[:, k])
    for sign in (1, -1):
        M0 = (I + sign * 1e-9 * v.reshape(3, 3)).ravel()
        sol = solve_ivp(lambda tau, y: Bflow(y.reshape(3, 3), t).ravel(), (0, 120), M0, rtol=1e-12, atol=1e-14,
                        dense_output=True, events=lambda tau, y: np.linalg.norm(y) - 10)
        if sol.status == 0 and np.linalg.norm(sol.y[:, -1]) < 1e-6:
            break
    taus = np.linspace(0, sol.t[-1], 200001)
    m00 = sol.sol(taus)[0]
    tc = taus[np.argmin(np.abs(m00 - 0.5))]

    def M(tau):
        x = tau + tc
        if x >= 0:
            return sol.sol(min(x, sol.t[-1])).reshape(3, 3)
        return (I + sign * 1e-9 * np.exp(lam * x) * v.reshape(3, 3))
    return M, lam, tc


def subspace(j, t, M, sigma, end, T=20.0, seg=0.5):
    """Orthonormal basis at tau = 0 of the solutions of y' = sigma K y decaying at the given end."""
    K0 = Kop(j, M(-T if end == "minus" else T), t)
    ev, V = np.linalg.eigh(K0)
    tol = 1e-8 * max(1.0, np.abs(ev).max())
    if end == "minus":                       # decaying as tau -> -inf: grows forward: sigma*ev > 0
        pick = sigma * ev > tol
    else:                                    # decaying as tau -> +inf: sigma*ev < 0; zero modes count as positive in K
        eff = np.where(np.abs(ev) <= tol, 1.0, ev)
        pick = sigma * eff < 0
    Y = V[:, pick]
    if Y.shape[1] == 0:
        return Y
    grid = np.arange(-T, 0 + 1e-12, seg) if end == "minus" else np.arange(T, 0 - 1e-12, -seg)
    for a, b in zip(grid[:-1], grid[1:]):
        n, d = Y.shape

        def rhs(tau, y):
            return (sigma * Kop(j, M(tau), t) @ y.reshape(n, d)).ravel()
        sol = solve_ivp(rhs, (a, b), Y.ravel(), method="DOP853", rtol=1e-11, atol=1e-13)
        Y, _ = np.linalg.qr(sol.y[:, -1].reshape(n, d))
    return Y


def main():
    t0 = time.time()
    out = dict(controls={}, runs={})
    c0 = max(float(np.abs(Kop(j, lam * np.eye(3), 1.0) - F2.operator(j, lam)).max()) for j in (0, 1, 3, 12) for lam in (0.0, 0.37, 1.0))
    out["controls"]["C0_vs_F2"] = c0
    herm = max(float(np.abs(Kop(j, np.diag([0.3, 0.7, 0.7]), t) - Kop(j, np.diag([0.3, 0.7, 0.7]), t).conj().T).max()) for j in (0, 12) for t in TS)
    out["controls"]["hermitian"] = herm
    for t in TS:
        M, lam, tc = instanton(t)
        s = np.array([np.sqrt(t), 1.0, 1.0])
        # C-trans: y = (0, Adot) in sector 0; test y' = sigma K y for sigma = +1 and -1
        res = {}
        for sigma in (1, -1):
            worst = 0.0
            for tau in np.linspace(-6, 6, 25):
                Mt = M(tau)
                Md = Bflow(Mt, t)                                   # the translation mode is exactly A' = B(M)
                e = 1e-6
                Mdd = (Bflow(Mt + e * Md, t) - Bflow(Mt - e * Md, t)) / (2 * e)   # A'' = DB(M)[B(M)]
                y = np.concatenate([np.zeros(3)] + [2 * Md[i] / s[i] for i in range(3)])
                yd = np.concatenate([np.zeros(3)] + [2 * Mdd[i] / s[i] for i in range(3)])
                r = np.linalg.norm(yd - sigma * Kop(0, M(tau), t) @ y)    # absolute residual (Amendment 1)
                worst = max(worst, float(r))
            res[sigma] = worst
        sigma = 1 if res[1] < res[-1] else -1
        rec = dict(lambda_exit=lam, C_trans_residual={str(k): v for k, v in res.items()}, sigma=sigma, sectors={})
        for j in SECTORS:
            n = 12 * (j + 1)
            U = subspace(j, t, M, sigma, "minus")
            S = subspace(j, t, M, sigma, "plus")
            sv = np.linalg.svd(np.hstack([U, S]), compute_uv=False) if U.shape[1] + S.shape[1] else np.array([1.0])
            rank = int(np.sum(sv > 1e-6 * sv.max()))
            ker = U.shape[1] + S.shape[1] - rank            # nullity of [U S], including any column excess
            idx = U.shape[1] + S.shape[1] - n
            rec["sectors"][str(j)] = dict(n=n, dimU=U.shape[1], dimS=S.shape[1], index=idx, kernel=ker,
                                          cokernel=n - U.shape[1] - S.shape[1] + ker,
                                          smallest_sv=float(sv.min()), next_sv=float(np.sort(sv)[min(1, len(sv) - 1)]))
            print(t, j, rec["sectors"][str(j)], f"{time.time() - t0:.0f}s", flush=True)
        out["runs"][str(t)] = rec
    ok_c = out["controls"]["C0_vs_F2"] <= 1e-12 and out["controls"]["hermitian"] <= 1e-12 and \
        all(min(r["C_trans_residual"].values()) <= 1e-6 for r in out["runs"].values())
    ok_i = all(r["sectors"]["0"]["index"] == 1 and all(r["sectors"][str(j)]["index"] == 0 for j in SECTORS if j)
               for r in out["runs"].values())
    pred = all(r["sectors"]["0"]["kernel"] == 1 and r["sectors"]["0"]["cokernel"] == 0 and
               all(r["sectors"][str(j)]["kernel"] == 0 and r["sectors"][str(j)]["cokernel"] == 0 for j in SECTORS if j)
               for r in out["runs"].values())
    out.update(controls_pass=ok_c, C_index=ok_i, prediction=pred, REG1="pass" if ok_c and ok_i and pred else "fail",
               seconds=time.time() - t0)
    (HERE / "reg1_regularity.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "runs"}, indent=1))


if __name__ == "__main__":
    main()
