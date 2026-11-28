"""Check that the gradient line is a Yang--Mills instanton (The Six Shapes of the Small Room, Section 6,
Proposition prop:path-instanton).

Three parts:
  1. exact symbolic arithmetic (sympy), for symbolic t, g and a generic 3x3 matrix q: the magnetic field of
     Lemma lem:curv, B_k = g Y_k - omega_k X_k, equals -grad_{X_k} W(q). With E_k = dX_k/dtau this makes self-duality
     E = B the same equation as the gradient flow dq/dtau = -grad W(q);
  2. numerics: integrate dp/dtau = -grad W_1(p) in all nine coordinates (not only the plane diag(x, y, y)) from the
     winding-one vacuum along its downhill direction to the origin, at several t. The Euclidean action
     int (|dp/dtau|^2/2 + V_1) dtau must equal d = 1/(2 sqrt t), and Vol(S^3_t) d = 16 pi^2 sqrt(t) d must equal 8 pi^2;
  3. at t = 1, the line is p = l(tau) p_MC with l = r^2/(r^2 + 1), r = exp(-(tau - tau_0)/2): the BPST profile.
usage: python scripts/check_six_shapes_instanton.py OUT.json"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp


def symbolic():
    t, g = sp.symbols("t g", positive=True)
    q = sp.Matrix(3, 3, sp.symbols("q0:9", real=True))
    om = [sp.sqrt(t), 1 / sp.sqrt(t), 1 / sp.sqrt(t)]
    rows = [q.row(k) for k in range(3)]
    W = sum(om[k] * (rows[k] * rows[k].T)[0] for k in range(3)) / 2 - g * q.det()
    ok = True
    for k in range(3):
        l, m = (k + 1) % 3, (k + 2) % 3
        Y = rows[l].cross(rows[m])                                     # [X_l, X_m] in the basis T_a: cross product
        B = g * Y - om[k] * rows[k]
        grad = sp.Matrix([[sp.diff(W, q[k, a]) for a in range(3)]])
        ok = ok and all(sp.simplify(B[a] + grad[a]) == 0 for a in range(3))
    return {"B_equals_minus_grad_W": bool(ok)}


def gradW1(p, om):
    cof = np.array([np.cross(p[1], p[2]), np.cross(p[2], p[0]), np.cross(p[0], p[1])])
    return om[:, None] * p - cof


def line(t, eps=1e-7):
    u = 1 / math.sqrt(t); om = np.array([math.sqrt(t), u, u])
    pmc = np.diag([u, 1.0, 1.0])
    # downhill direction of W_1 at p_MC: eigenvector of Hess W_1 with negative eigenvalue, in all nine coordinates
    H = np.zeros((9, 9)); h = 1e-5
    for i in range(9):
        e = np.zeros(9); e[i] = h
        H[:, i] = (gradW1((pmc.ravel() + e).reshape(3, 3), om) - gradW1((pmc.ravel() - e).reshape(3, 3), om)).ravel() / (2 * h)
    H = (H + H.T) / 2
    w, V = np.linalg.eigh(H)
    v = V[:, 0]
    if np.trace(v.reshape(3, 3)) > 0: v = -v                            # toward the origin
    def f(tau, z):
        p = z[:9].reshape(3, 3); gW = gradW1(p, om)
        return np.concatenate([-gW.ravel(), [np.sum(gW ** 2)]])          # action density |pdot|^2/2 + V_1 = |grad W_1|^2
    z0 = np.concatenate([pmc.ravel() + eps * v, [0.0]])
    sol = solve_ivp(f, (0, 80), z0, method="DOP853", rtol=1e-12, atol=1e-14)
    p_end = sol.y[:9, -1]; act = sol.y[9, -1]
    W1 = lambda p: 0.5 * np.sum(om[:, None] * p ** 2) - np.linalg.det(p)
    act_tail = W1(pmc + eps * v.reshape(3, 3)) - W1(np.zeros((3, 3)))   # what the line must collect from its start
    return {"t": t, "downhill_eigenvalue": float(w[0]), "end_norm": float(np.linalg.norm(p_end)),
            "action_numeric": float(act), "drop_in_W1_from_start": float(act_tail), "d_exact": 1 / (2 * math.sqrt(t)),
            "Vol_times_action_over_8pi2": float(16 * math.pi ** 2 * math.sqrt(t) * act / (8 * math.pi ** 2))}


def bpst_profile():
    # t = 1: the line is l(tau) p_MC with dl/dtau = l^2 - l (Proposition prop:path-straight); compare with r^2/(r^2+1)
    taus = np.linspace(-8, 8, 33); tau0 = 0.0
    l_line = 1 / (1 + np.exp(taus - tau0))
    r = np.exp(-(taus - tau0) / 2)
    l_bpst = r ** 2 / (r ** 2 + 1)
    sol = solve_ivp(lambda tau, l: l ** 2 - l, (0, 8), [0.5], rtol=1e-12, atol=1e-14, dense_output=True)
    sol_b = solve_ivp(lambda tau, l: l ** 2 - l, (0, -8), [0.5], rtol=1e-12, atol=1e-14, dense_output=True)
    l_ode = np.array([sol.sol(x)[0] if x >= 0 else sol_b.sol(x)[0] for x in taus])
    return {"max_abs_line_minus_bpst": float(np.max(np.abs(l_line - l_bpst))),
            "max_abs_ode_minus_bpst": float(np.max(np.abs(l_ode - l_bpst)))}


def main(out):
    sym = symbolic()
    lines = [line(t) for t in (0.5, 1.0, 2.0, 3.0, 5.0)]
    prof = bpst_profile()
    rec = {"symbolic": sym, "lines": lines, "bpst_t1": prof}
    rec["pass"] = bool(sym["B_equals_minus_grad_W"]
                       and all(abs(L["action_numeric"] - L["drop_in_W1_from_start"]) < 1e-8 and L["end_norm"] < 1e-6
                               and abs(L["Vol_times_action_over_8pi2"] - 1) < 1e-5 for L in lines)
                       and prof["max_abs_ode_minus_bpst"] < 1e-9)
    Path(out).write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))
    assert rec["pass"], rec


if __name__ == "__main__":
    main(sys.argv[1])
