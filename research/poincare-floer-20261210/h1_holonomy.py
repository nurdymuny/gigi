"""H1-hol (docs/research/poincare-floer-H1hol-prereg-2026-12-11.md, registered before this code): holonomy traces of the
descended beta field around the 120 loops of 2I, against the Galois-conjugate representation. Writes h1_holonomy.json."""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.linalg import expm

HERE = Path(__file__).resolve().parent
PV = HERE.parent / "poincare-small-volume-20261206"
sys.path.insert(0, str(PV))
sys.path.insert(0, str(HERE))
import e03_potential as P  # noqa: E402
import f3_spectral_flow as F3  # noqa: E402

ROOT = HERE.parents[1]
SIG = [np.array([[0, 1], [1, 0]], complex), np.array([[0, -1j], [1j, 0]]), np.array([[1, 0], [0, -1]], complex)]
NSTEP = 400


def Q(q):
    return q[0] * np.eye(2) - 1j * sum(q[k + 1] * SIG[k] for k in range(3))


def quat(M):
    return np.array([np.real(np.trace(M)) / 2] + [np.real(0.5j * np.trace(SIG[k] @ M)) for k in range(3)])


def logm_su2(M):
    q = quat(M)
    c = max(-1.0, min(1.0, q[0]))
    phi = np.arccos(c)
    v = q[1:]
    n = np.linalg.norm(v)
    if n < 1e-14:
        if c > 0:
            return np.zeros((2, 2), complex)
        axis = np.array([1.0, 0, 0])
    else:
        axis = v / n
    return phi * sum(axis[k] * (-1j * SIG[k]) for k in range(3))


class Field:
    def __init__(self, coef, sectors):
        self.coef, self.S = coef, sectors

    def A(self, q):
        H = [1.0]
        for j in (12, 20, 24, 30):
            S = self.S[j]
            g = S.u.conj() @ P.rep(q, S.R)
            H += list(S.h(g[None, :])[0])
        return np.einsum("icf,f->ic", self.coef, np.array(H))


def transport(field, gamma, x0, eps=0.0):
    L = logm_su2(Q(gamma))
    X0 = Q(x0)
    Z = -1j * SIG[1]

    def x(s):
        return expm(s * L) @ expm(eps * np.sin(np.pi * s) * Z) @ X0

    def Amat(s, h=1e-6):
        xs = x(s)
        W = np.linalg.inv(xs) @ (x(s + h) - x(s - h)) / (2 * h)
        v = [np.real(0.5j * np.trace(SIG[i] @ W)) for i in range(3)]
        Aic = field.A(quat(xs))
        return sum(v[i] * Aic[i, c] * (-0.5j * SIG[c]) for i in range(3) for c in range(3))

    U = np.eye(2, dtype=complex)
    ds = 1.0 / NSTEP
    for n in range(NSTEP):
        s = n * ds
        A0, A1, A2 = Amat(s), Amat(s + ds / 2), Amat(s + ds)
        k1 = -A0 @ U
        k2 = -A1 @ (U + ds / 2 * k1)
        k3 = -A1 @ (U + ds / 2 * k2)
        k4 = -A2 @ (U + ds * k3)
        U = U + ds / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    u_, _, vh = np.linalg.svd(U)
    return u_ @ vh


def galois_trace(gamma):
    c = round(float(gamma[0]), 6)
    swap = {round(np.cos(np.pi / 5), 6): np.cos(3 * np.pi / 5), round(np.cos(3 * np.pi / 5), 6): np.cos(np.pi / 5),
            round(np.cos(2 * np.pi / 5), 6): np.cos(4 * np.pi / 5), round(np.cos(4 * np.pi / 5), 6): np.cos(2 * np.pi / 5)}
    return 2 * swap.get(c, gamma[0])


def main():
    t0 = time.time()
    G = [np.asarray(g, float) for g in P.group_2i(ROOT)]
    assert len(G) == 120
    sectors = {j: F3.Sector(j, G) for j in (12, 20, 24, 30)}
    _, Wb, bX1, bX2, biu, bu = F3.hopf_rule(122, 31)
    for j in sectors:
        sectors[j].fit(sectors[j].g(bX1, bX2, biu, bu), Wb)
    coef = np.load(HERE / "t1_beta_coef.npz")["coef"]
    print("fitted", coef.shape, f"{time.time() - t0:.0f}s", flush=True)
    beta = Field(coef, sectors)
    calpha = np.zeros_like(coef)
    calpha[:, :, 0] = 2 * np.eye(3)
    alpha = Field(calpha, sectors)
    theta = Field(np.zeros_like(coef), sectors)
    rng = np.random.default_rng(20261211)
    pts = [v / np.linalg.norm(v) for v in rng.normal(size=(5, 4))]
    cinv = max(float(np.abs(beta.A(quat(Q(g) @ Q(p))) - beta.A(p)).max()) for g in G for p in pts)
    x0s = {"identity": np.array([1.0, 0, 0, 0]), "random": pts[0]}
    out = dict(controls=dict(C_inv_max=cinv), runs={})
    for name, x0 in x0s.items():
        ta = np.array([np.real(np.trace(transport(alpha, g, x0))) for g in G])
        out["controls"][f"C_alpha_{name}_max"] = float(np.abs(ta - np.array([2 * g[0] for g in G])).max())
        out["controls"][f"C_theta_{name}_max"] = float(max(np.abs(transport(theta, g, x0) - np.eye(2)).max() for g in G[:10]))
        tb = np.array([np.real(np.trace(transport(beta, g, x0))) for g in G])
        tb2 = np.array([np.real(np.trace(transport(beta, g, x0, eps=0.3))) for g in G])
        pred = np.array([galois_trace(g) for g in G])
        fund = np.array([2 * g[0] for g in G])
        out["runs"][name] = dict(G1_max_dev_galois=float(np.abs(tb - pred).max()),
                                 max_dev_fundamental=float(np.abs(tb - fund).max()),
                                 G2_path_dependence_max=float(np.abs(tb - tb2).max()),
                                 by_class={f"{round(2 * g0, 4)}": round(float(np.mean(tb[np.isclose([g[0] for g in G], g0)])), 6)
                                           for g0 in sorted({round(g[0], 6) for g in G})})
        print(name, out["runs"][name], f"{time.time() - t0:.0f}s", flush=True)
    c = out["controls"]
    ctrl_ok = c["C_inv_max"] <= 1e-9 and all(v <= 1e-8 for k, v in c.items() if k.startswith("C_alpha")) and \
        all(v <= 1e-12 for k, v in c.items() if k.startswith("C_theta"))
    g1 = all(r["G1_max_dev_galois"] <= 0.05 for r in out["runs"].values())
    g2 = all(r["G2_path_dependence_max"] <= 0.05 for r in out["runs"].values())
    out.update(controls_pass=ctrl_ok, G1=g1, G2=g2, H1hol="pass" if ctrl_ok and g1 and g2 else "fail",
               seconds=time.time() - t0)
    (HERE / "h1_holonomy.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "runs"}, indent=1))


if __name__ == "__main__":
    main()
