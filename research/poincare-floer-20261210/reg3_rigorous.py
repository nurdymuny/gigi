"""REG-3 (docs/research/poincare-instanton-regularity-R3-rigorous-prereg-2026-12-12.md, registered before this code):
rigorous bounds X(t), Y(t), beta(t) for the high-sector a priori bound, for every t > 0, from the forward-invariant box
0 <= a, b <= 1. Writes reg3_rigorous.json."""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f2_spectral_flow as F2  # noqa: E402
import reg1_regularity as R  # noqa: E402
import reg2_apriori as R2  # noqa: E402

u = sp.symbols("u", positive=True)            # u = sqrt(t)
EPS = F2.EPS
CYC = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]
TS = [sp.Rational(1, 10), sp.Rational(1, 5), sp.Rational(2, 5), sp.Rational(1, 2), sp.Integer(1), sp.Integer(2),
      sp.Integer(3), sp.Integer(5), sp.Integer(10)]


def cross_sym(w):
    return sp.Matrix([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])


def W(M):
    """Connection term V(M) on the internal 12-dim space (blocks f, b1, b2, b3, each 3-dim adjoint), exact in u."""
    s = [u, 1, 1]
    A = [[2 * M[i][c] / s[i] for c in range(3)] for i in range(3)]
    D = [cross_sym(A[i]) for i in range(3)]
    K = sp.zeros(12, 12)

    def put(r, c, blk):
        K[3 * r:3 * r + 3, 3 * c:3 * c + 3] = K[3 * r:3 * r + 3, 3 * c:3 * c + 3] + blk
    for i in range(3):
        put(0, 1 + i, -D[i])
        put(1 + i, 0, D[i])
    for k in range(3):
        for i in range(3):
            for jj in range(3):
                if EPS[i, jj, k]:
                    put(1 + k, 1 + jj, int(EPS[i, jj, k]) * D[i])
    return K


def opnorm_exact(Mx):
    """Operator norm of a real matrix with entries in Q(u): sqrt of the largest eigenvalue of M^T M, exact."""
    ev = sp.Matrix(Mx).T * sp.Matrix(Mx)
    vals = list(sp.roots(sp.factor(ev.charpoly().as_expr()), sp.symbols("lambda")).keys()) if False else None
    lam = sp.symbols("lam")
    cp = sp.factor((ev - lam * sp.eye(ev.shape[0])).det())
    roots = sp.solve(cp, lam)
    return roots, cp


def main():
    t0 = time.time()
    out = dict(registered=True, controls={}, closed_forms={}, table={})
    diag = lambda a, b: [[a, 0, 0], [0, b, 0], [0, 0, b]]  # noqa: E731
    corners = {"(1,1)": diag(1, 1), "(1,0)": diag(1, 0), "(0,1)": diag(0, 1), "(0,0)": diag(0, 0)}
    # exact eigenvalues of W at corners and of the directional pieces (W is real antisymmetric*i? check Hermitian)
    lam = sp.symbols("lam")
    norms = {}
    for name, M in list(corners.items()) + [("E11", diag(1, 0)), ("E22+E33", diag(0, 1))]:
        Wm = W(M)
        assert Wm.T == -Wm or Wm.T == Wm, "W must be symmetric or antisymmetric"
        G = sp.simplify(Wm.T * Wm)
        cp = sp.factor(G.charpoly(lam).as_expr())
        rts = [r for r in sp.solve(cp, lam)]
        nrm = sp.sqrt(sp.Max(*[sp.simplify(r) for r in rts])) if rts else sp.Integer(0)
        norms[name] = dict(charpoly_WtW=str(cp), norm=str(sp.simplify(nrm)))
        norms[name]["_expr"] = nrm
    out["closed_forms"]["corner_and_direction_norms"] = {k: {kk: vv for kk, vv in v.items() if kk != "_expr"}
                                                         for k, v in norms.items()}
    Xexpr = sp.Max(*[norms[c]["_expr"] for c in corners])
    Yexpr = 2 * u * norms["E11"]["_expr"] + (2 / u) * norms["E22+E33"]["_expr"]
    out["closed_forms"]["X_bound"] = str(sp.simplify(Xexpr))
    out["closed_forms"]["Y_bound"] = str(sp.simplify(Yexpr))
    # beta(t): exact singular values of B_l(t)
    s = [u, 1, 1]
    E = [sp.zeros(4, 4) for _ in range(3)]
    for i in range(3):
        E[i][0, 1 + i] = -1
        E[i][1 + i, 0] = 1
        for k in range(3):
            for jj in range(3):
                E[i][1 + k, 1 + jj] += int(EPS[i, jj, k])
    C = sp.diag(0, *[-2 * s[k] / (s[i] * s[jj]) for k, i, jj in CYC])
    Bn = []
    for l in range(3):
        b = (E[l] * C + C * E[l]) / s[l]
        for i in range(3):
            for k in range(3):
                if i < k and EPS[i, k, l]:
                    b = b + 2 * int(EPS[i, k, l]) * E[i] * E[k] / (s[i] * s[k])
        G = sp.simplify(b.T * b)
        rts = sp.solve(sp.factor(G.charpoly(lam).as_expr()), lam)
        Bn.append(sp.sqrt(sp.Max(*[sp.simplify(r) for r in rts])))
    beta = sp.simplify(sum(Bn))
    out["closed_forms"]["beta"] = str(beta)
    out["closed_forms"]["B_norms"] = [str(sp.simplify(x)) for x in Bn]

    def num(expr, t):
        return float(sp.N(expr.subs(u, sp.sqrt(t)), 30))

    def j0_of(t):
        X, Y, bt = num(Xexpr, t), num(Yexpr, t), num(beta, t)
        m = min(1.0, 1.0 / float(t))
        def ok(j):
            g2 = m * j * (j + 2) - bt * j
            return g2 > 0 and math.sqrt(g2) > X and (math.sqrt(g2) - X) ** 2 > Y
        jinc = max(1, math.ceil((bt / m - 2) / 2))        # sqrt(m j(j+2) - bt j) increasing for j >= jinc
        j = 1
        while not (ok(j) and j >= jinc):
            j += 1
        # j0 = smallest j such that ok holds for all j' >= j: walk back while ok
        while j > 1 and ok(j - 1):
            j -= 1
        return j, X, Y, bt
    for t in TS:
        j0, X, Y, bt = j0_of(t)
        out["table"][str(t)] = dict(j0=j0, X=X, Y=Y, beta=bt)
        print("t", t, out["table"][str(t)], flush=True)
    # interval of t on which j0 <= 36 (scan)
    grid = [sp.Rational(k, 100) for k in range(5, 1001, 1)]
    good = [float(t) for t in grid if j0_of(t)[0] <= 36]
    out["t_range_j0_le_36_scan_step_0.01"] = [min(good), max(good)] if good else None
    # controls
    box = 0.0
    for t in (0.4, 1.0, 3.0):
        M, lam_, tc = R.instanton(t)
        for r in np.linspace(-20, 20, 2001):
            Mr = M(r)
            a, b = Mr[0, 0], Mr[1, 1]
            off = np.abs(Mr - np.diag(np.diag(Mr))).max() + abs(Mr[1, 1] - Mr[2, 2])
            box = max(box, max(0.0, a - 1, -a, b - 1, -b), off)
    out["controls"]["C_box_max_violation"] = box
    reg2 = json.loads((HERE / "reg2_apriori.json").read_text())["runs"]
    reg1 = json.loads((HERE / "reg1_apriori.json").read_text())
    cmp = {"0.4": (reg2["0.4"]["sup_norm_V"], reg2["0.4"]["sup_norm_Kprime"]),
           "3.0": (reg2["3.0"]["sup_norm_V"], reg2["3.0"]["sup_norm_Kprime"]),
           "1.0": (reg1["sup_norm_V_along_instanton"], reg1["sup_norm_Kprime_along_instanton"])}
    creg = {}
    for ts, (Xc, Yc) in cmp.items():
        t = sp.nsimplify(float(ts))
        creg[ts] = dict(X_rig=num(Xexpr, t), X_computed=Xc, Y_rig=num(Yexpr, t), Y_computed=Yc,
                        upper=bool(num(Xexpr, t) >= Xc - 1e-12 and num(Yexpr, t) >= Yc - 1e-12))
    out["controls"]["C_REG2"] = creg
    exact_vs_float = 0.0
    for t in (0.4, 1.0, 3.0):
        tt = sp.nsimplify(t)
        for name, M in corners.items():
            Wf = R.Kop(0, np.array(M, float), t) - R.Kop(0, np.zeros((3, 3)), t)
            exact_vs_float = max(exact_vs_float, abs(np.linalg.norm(Wf, 2) - num(norms[name]["_expr"], tt)))
        bt = sum(np.linalg.norm(b, 2) for b in R2.pieces(t)[3])
        exact_vs_float = max(exact_vs_float, abs(bt - num(beta, tt)))
    out["controls"]["C_exact_vs_float"] = exact_vs_float
    gates = dict(C_box=bool(box <= 1e-12), C_REG2=all(v["upper"] for v in creg.values()), C_exact=bool(exact_vs_float <= 1e-12),
                 j0_le_36_at_REG1_squashings=all(out["table"][k]["j0"] <= 36 for k in ("2/5", "1", "3")))
    out.update(gates=gates, REG3="pass" if all(gates.values()) else "fail", seconds=time.time() - t0)
    (HERE / "reg3_rigorous.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("closed_forms",)}, indent=1))
    print(json.dumps(out["closed_forms"], indent=1)[:3000])


if __name__ == "__main__":
    main()
