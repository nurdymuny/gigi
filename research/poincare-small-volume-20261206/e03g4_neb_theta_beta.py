"""Pass to beta, pair 2 (theta -> beta*), Amendment 2: Amendment 1's global L-BFGS NEB from the registered linear path.
Endpoints: theta = zero field (y = 0); beta* = y540_end.npy. Climbing image switches on when max |F_NEB| < 0.05.
Writes e03g4_neb_theta_beta.json, neb_theta_beta_path.npy, neb_theta_beta_saddle.npy.
(Derived from e03g2_neb_lbfgs.py; its docstring follows.)
Pass to beta, Amendment 1: the same climbing-image NEB as e03g_neb.py, with global L-BFGS on the NEB force.

Registered in docs/research/poincare-pass-to-beta-prereg-2026-12-07.md (Amendment 1) before this script was run.
Unchanged from the registration: endpoints (alpha = M_theta = I; beta* = y540_end.npy), 11 images, improved tangent,
spring k = 1, climbing image on the highest movable image, convergence max |F_NEB| < 1e-3.
Changed: optimiser = global L-BFGS on the stacked movable coordinates (Sheppard, Terrell and Henkelman, J. Chem.
Phys. 128, 134106 (2008)): memory 20, initial inverse curvature 0.01, step capped at 0.1 per image, memory reset when
the step is not a descent direction for the NEB force; start = the final band of the failed run
(neb_alpha_beta_path.npy); climbing image on from the start (the failed run had it on); cap 10,000 iterations.
Then (gates G2, G3): the 540 x 540 Hessian at the climbing image and the CS value of the end images.
Writes e03g2_neb_alpha_beta.json, neb2_alpha_beta_path.npy, neb2_saddle.npy."""
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import e03g_neb as N  # noqa: E402  (tangent, worker init and energy-gradient call)

HERE = Path(__file__).resolve().parent
K, F_TOL, MAX_IT, MEM, H0, MAXSTEP = 1.0, 1e-3, 10000, 20, 0.01, 0.1


def neb_force(R, E, G, climb):
    n = len(R)
    imax = int(np.argmax(E[1:-1])) + 1
    F = np.zeros_like(R)
    for i in range(1, n - 1):
        tau = N.tangent(R, E, i)
        if climb and i == imax:
            F[i] = -G[i] + 2 * (G[i] @ tau) * tau
        else:
            F[i] = -G[i] + (G[i] @ tau) * tau + K * (np.linalg.norm(R[i + 1] - R[i]) - np.linalg.norm(R[i] - R[i - 1])) * tau
    return F, imax


def main():
    t0 = time.time()
    yb = np.load(HERE / "y540_end.npy")
    R = np.array([yb * s for s in np.linspace(0, 1, 11)])     # registered linear path from theta (y = 0)
    n = len(R)
    climb = False
    S_hist, Y_hist, log = [], [], []
    with Pool(n - 2, initializer=N._init) as pool:
        ends = pool.map(N._eg, [R[0], R[-1]])

        def evaluate(R):
            res = pool.map(N._eg, list(R[1:-1]))
            E = np.array([ends[0][0]] + [r[0] for r in res] + [ends[1][0]])
            G = np.array([np.zeros_like(R[0])] + [r[1] for r in res] + [np.zeros_like(R[0])])
            return E, G
        E, G = evaluate(R)
        F, imax = neb_force(R, E, G, climb)
        x, g = R[1:-1].ravel().copy(), -F[1:-1].ravel()
        print("endpoint energies", ends[0][0], ends[1][0], flush=True)
        for it in range(MAX_IT):
            fmax = float(np.max(np.linalg.norm(F[1:-1], axis=1)))
            if not climb and fmax < 0.05:                # registered switch-on; the force changes, so reset memory
                climb = True; S_hist, Y_hist = [], []
                F, imax = neb_force(R, E, G, climb); g = -F[1:-1].ravel()
                fmax = float(np.max(np.linalg.norm(F[1:-1], axis=1)))
                log.append(dict(it=it, climbing_on=True, fmax=fmax)); print(log[-1], flush=True)
            if it % 25 == 0:
                log.append(dict(it=it, fmax=fmax, Emax=float(E[imax]), imax=imax, climb=climb))
                print(log[-1], f"{round(time.time() - t0)} s", flush=True)
            if climb and fmax < F_TOL:
                break
            # two-loop recursion
            q, al = g.copy(), []
            for s, y in reversed(list(zip(S_hist, Y_hist))):
                a = (s @ q) / (y @ s); al.append(a); q -= a * y
            r = q * ((S_hist[-1] @ Y_hist[-1]) / (Y_hist[-1] @ Y_hist[-1]) if S_hist else H0)
            for (s, y), a in zip(zip(S_hist, Y_hist), reversed(al)):
                b = (y @ r) / (y @ s); r += s * (a - b)
            d = -r
            if d @ g >= 0:                              # not a descent direction for the NEB force: reset
                S_hist, Y_hist = [], []
                d = -H0 * g
            step = d.reshape(n - 2, -1)
            scale = min(1.0, MAXSTEP / float(np.max(np.linalg.norm(step, axis=1))))
            d = d * scale
            R_new = R.copy(); R_new[1:-1] = (x + d).reshape(n - 2, -1)
            E_new, G_new = evaluate(R_new)
            F_new, imax_new = neb_force(R_new, E_new, G_new, climb)
            g_new = -F_new[1:-1].ravel()
            s, y = d, g_new - g
            if s @ y > 1e-12:
                S_hist.append(s); Y_hist.append(y)
                if len(S_hist) > MEM:
                    S_hist.pop(0); Y_hist.pop(0)
            else:
                S_hist, Y_hist = [], []
            R, E, G, F, imax, x, g = R_new, E_new, G_new, F_new, imax_new, R_new[1:-1].ravel().copy(), g_new
            if it % 100 == 0:
                np.save(HERE / "neb_theta_beta_path.npy", R)
    np.save(HERE / "neb_theta_beta_path.npy", R)
    np.save(HERE / "neb_theta_beta_saddle.npy", R[imax])
    out = dict(pair="theta_beta", amendment=2, converged=bool(climb and fmax < F_TOL), climbing=climb, iterations=it, fmax=fmax,
               energies=E.tolist(), climbing_image=imax, barrier=float(E[imax] - E[0]), log=log,
               seconds=round(time.time() - t0))
    (HERE / "e03g4_neb_theta_beta.json").write_text(json.dumps(out, indent=1) + "\n")
    print({k: v for k, v in out.items() if k != "log"}, flush=True)


if __name__ == "__main__":
    main()
