"""REG-0 (docs/research/poincare-instanton-regularity-R0-prereg-2026-12-11.md, registered before this code): exact
linearisation of the homogeneous ASD flow M' = B(M) at alpha (M = 1), its gauge kernel, and the number of unstable
eigenvalues u(t) on every interval of t > 0. Writes reg0_unstable.json."""
import json
from pathlib import Path

import sympy as sp

HERE = Path(__file__).resolve().parent
s_ = sp.symbols("s", positive=True)        # s = sqrt(t), so every entry is polynomial in s
t = s_ ** 2
g = [t, 1, 1]
CYC = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]          # (k, i, j)


def B(M):
    rows = [None] * 3
    for k, i, j in CYC:
        rows[k] = (2 * g[k] / s_) * (M.row(i).cross(M.row(j)) - M.row(k))
    return sp.Matrix.vstack(*rows)


def main():
    x = sp.symbols("x0:9")
    M = sp.Matrix(3, 3, x)
    Bv = B(M).reshape(9, 1)
    J = Bv.jacobian(sp.Matrix(x)).subs({x[n]: (1 if n in (0, 4, 8) else 0) for n in range(9)})
    J = sp.simplify(J)
    # flatness and gauge kernel
    assert sp.simplify(B(sp.eye(3))) == sp.zeros(3, 3)
    gauge = []
    for w in sp.eye(3).columns() if hasattr(sp.eye(3), "columns") else [sp.eye(3).col(c) for c in range(3)]:
        dM = sp.Matrix.vstack(*[w.T.cross(sp.eye(3).row(k)) for k in range(3)]).reshape(9, 1)
        gauge.append(sp.simplify(J * dM))
    gauge_ok = all(v == sp.zeros(9, 1) for v in gauge)
    lam = sp.symbols("lam")
    cpoly = J.charpoly(lam)
    cp = sp.factor(cpoly.as_expr())
    # exact eigenvalues
    ev = sp.roots(cpoly)
    evl = [(sp.simplify(e), m) for e, m in ev.items()]
    # count positive real parts on intervals of t > 0: evaluate exactly at sample rationals and find sign-change points
    crit = set()
    for e, _ in evl:
        for sol in sp.solve(sp.Eq(e, 0), s_):
            if sol.is_real and sol > 0:
                crit.add(sol ** 2)
    pts = sorted(crit)
    samples = []
    edges = [sp.Rational(0)] + pts + [None]
    for a, b in zip(edges[:-1], edges[1:]):
        s = (a + b) / 2 if b is not None else (a + 1 if a else sp.Rational(1, 2)) * 2
        if b is None and a == 0:
            s = sp.Rational(1)
        samples.append(s)
    count = {}
    for s in samples + [sp.Rational(1, 10), sp.Rational(1), sp.Rational(3), sp.Rational(9, 2), sp.Rational(20)]:
        u = sum(m for e, m in evl if sp.re(sp.N(e.subs(s_, sp.sqrt(s)), 30)) > 0)
        z = sum(m for e, m in evl if abs(sp.N(e.subs(s_, sp.sqrt(s)), 30)) < 1e-25)
        count[str(s)] = dict(unstable=int(u), zero=int(z))
    exit_rate = sp.sqrt(t + 8) - s_
    control = any(sp.simplify(e - exit_rate) == 0 for e, _ in evl)
    out = dict(char_poly=str(cp), eigenvalues=[[str(e), int(m)] for e, m in evl], gauge_kernel_ok=bool(gauge_ok),
               critical_t=[str(c) for c in pts], counts=count, control_exit_rate_present=bool(control))
    us = {v["unstable"] for v in count.values()}
    out["u_constant_1"] = us == {1}
    (HERE / "reg0_unstable.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
