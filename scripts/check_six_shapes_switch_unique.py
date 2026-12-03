"""Checks behind the uniqueness of the switch (The Six Shapes of the Small Room, Section 8, Theorem thm:switch-unique,
and Appendix C, Corollary cor:switch-location).

Three parts:
  1. exact symbolic arithmetic (sympy) on the full nine-variable potential, t = 3: the dilated potential
     W_s(p') = V^1_s(s p') - v(s) vanishes at a = diag(1/sqrt3, 1, 1) with zero s-derivative and zero gradient of the
     s-derivative there, and its charge-0 Hessian block at a equals s^2 M_s (eq:switch-Ms);
  2. interval arithmetic (mpmath.iv, outward rounding) with forward-mode derivatives, on 400 subintervals of
     J = [s0* - 1/20, 1.15]: a lower bound for d(wC - wH)/ds, and lower bounds for the isolation gaps of the two levels
     (wC; mu+ - wC; 2wH - wC) used in the proof;
  3. interval arithmetic on [1, 1.15]: wC + 2 sqrt(alpha_2) - wH > 0, used in the proof of cor:switch-location.
usage: python scripts/check_six_shapes_switch_unique.py OUT.json"""
import json
import math
import sys
from pathlib import Path

import sympy as sp
from mpmath import iv, mp

mp.dps = 30
iv.dps = 30

# Compare outward lower endpoints against the manuscript thresholds before
# converting anything for JSON. The last gate is strict in Appendix C.
SWITCH_BOUNDS = {
    "slope_lower_bound_on_J": "2.52",
    "wC_lower_bound_on_J": "0.99",
    "mu_minus_wC_lower_bound_on_J": "1.57",
    "two_wH_minus_wC_lower_bound_on_J": "1.07",
}
C3 = "wC_plus_2sqrt_alpha2_minus_wH_lower_bound_on_1_115"


def published_gates(bounds):
    gates = {name: bool(bounds[name] >= iv.mpf(value).b) for name, value in SWITCH_BOUNDS.items()}
    return {**gates, C3: bool(bounds[C3] > 0)}


def symbolic():
    s = sp.symbols("s", positive=True)
    t = sp.Integer(3)
    P = sp.Matrix(3, 3, sp.symbols("p0:9", real=True))
    a1, a2 = s * (5 - 2 * s), s * (5 - 4 * s) / 3                      # Lemma lem:window at t = 3
    S = 5 / sp.sqrt(3)
    rows = [P.row(k) for k in range(3)]
    cof = [rows[1].cross(rows[2]), rows[2].cross(rows[0]), rows[0].cross(rows[1])]
    V = (a1 * (rows[0] * rows[0].T)[0] + a2 * ((rows[1] * rows[1].T)[0] + (rows[2] * rows[2].T)[0])) / 2 \
        - S * P.det() + sum((c * c.T)[0] for c in cof) / 2
    v = -sp.Rational(5, 6) * s ** 3 * (s - 1)
    Ws = V.subs({P[i, j]: s * P[i, j] for i in range(3) for j in range(3)}, simultaneous=True) - v
    at = {P[i, j]: (1 / sp.sqrt(3) if (i, j) == (0, 0) else (1 if i == j else 0)) for i in range(3) for j in range(3)}
    dW = sp.diff(Ws, s)
    out = {
        "W_s_at_a_is_0": sp.simplify(Ws.subs(at)) == 0,
        "dW_s_ds_at_a_is_0": sp.simplify(dW.subs(at)) == 0,
        "grad_dW_s_ds_at_a_is_0": all(sp.simplify(sp.diff(dW, P[i, j]).subs(at)) == 0 for i in range(3) for j in range(3)),
    }
    # charge-0 block in x = dp11, y = (dp22 + dp33)/sqrt2
    x, y = sp.symbols("x y", real=True)
    sub = dict(at)
    sub[P[0, 0]] = 1 / sp.sqrt(3) + x
    sub[P[1, 1]] = 1 + y / sp.sqrt(2)
    sub[P[2, 2]] = 1 + y / sp.sqrt(2)
    f = Ws.subs(sub, simultaneous=True)
    Hb = sp.Matrix([[sp.diff(f, x, 2), sp.diff(f, x, y)], [sp.diff(f, x, y), sp.diff(f, y, 2)]]).subs({x: 0, y: 0})
    beta = (t + 2 - 2 * s) / sp.sqrt(t)
    Ms = sp.Matrix([[s * (t + 2), -sp.sqrt(2) * s * beta], [-sp.sqrt(2) * s * beta, 2 * s ** 2]])
    out["charge0_block_equals_s2_Ms"] = all(sp.simplify(e) == 0 for e in (Hb - s ** 2 * Ms))
    return {k: bool(v_) for k, v_ in out.items()}


class Dual:
    """Forward-mode derivative with interval values."""
    def __init__(self, v, d=0):
        self.v, self.d = v, d
    def _c(self, o):
        return o if isinstance(o, Dual) else Dual(o, 0)
    def __add__(self, o): o = self._c(o); return Dual(self.v + o.v, self.d + o.d)
    __radd__ = __add__
    def __sub__(self, o): o = self._c(o); return Dual(self.v - o.v, self.d - o.d)
    def __rsub__(self, o): return self._c(o) - self
    def __mul__(self, o): o = self._c(o); return Dual(self.v * o.v, self.v * o.d + self.d * o.v)
    __rmul__ = __mul__
    def __truediv__(self, o): o = self._c(o); return Dual(self.v / o.v, (self.d * o.v - self.v * o.d) / (o.v * o.v))
    def sqrt(self):
        r = iv.sqrt(self.v); return Dual(r, self.d / (2 * r))


def freqs(s):
    """wC, mu+, wH, omega_1 at t = 3 as Duals in s (eq:switch-Ms, eq:switch-wH)."""
    three, two = iv.mpf(3), iv.mpf(2)
    r3, r2 = iv.sqrt(three), iv.sqrt(two)
    beta = (5 - 2 * s) / r3
    A, C, B = s * 5, s * s * 2, s * beta * (-r2)
    tr, det = A + C, A * C - B * B
    disc = (tr * tr - det * 4).sqrt()
    wC = ((tr - disc) / two).sqrt()
    mu = ((tr + disc) / two).sqrt()
    wH = (s * 2 * (s * (-1) + iv.mpf(5) / three)).sqrt()
    w1 = (s * (5 - s) * (iv.mpf(4) / three)).sqrt()
    return wC, mu, wH, w1


def interval_checks():
    r3 = iv.sqrt(3)
    s0 = 5 * (iv.sqrt(11) - r3) / (4 * r3)
    lo, hi = (s0 - iv.mpf(1) / 20).a, iv.mpf("1.15").b
    N = 400
    min_slope = min_gC = min_gmu = min_gH = None
    for i in range(N):
        a, b = lo + (hi - lo) * i / N, lo + (hi - lo) * (i + 1) / N
        S = Dual(iv.mpf([a.a, b.b]), iv.mpf(1))
        wC, mu, wH, w1 = freqs(S)
        slope = (wC - wH).d
        vals = [slope.a, wC.v.a, (mu - wC).v.a, (2 * wH - wC).v.a]
        if min_slope is None:
            min_slope, min_gC, min_gmu, min_gH = vals
        else:
            min_slope, min_gC, min_gmu, min_gH = (min(min_slope, vals[0]), min(min_gC, vals[1]),
                                                  min(min_gmu, vals[2]), min(min_gH, vals[3]))
    # part 3 on [1, 1.15]
    min_c3 = None
    for i in range(N):
        a, b = 1 + iv.mpf("0.15") * i / N, 1 + iv.mpf("0.15") * (i + 1) / N
        S = Dual(iv.mpf([a.a, b.b]), iv.mpf(0))
        wC, mu, wH, w1 = freqs(S)
        alpha2 = S * (5 - 4 * S) / 3
        val = (wC + 2 * alpha2.sqrt() - wH).v.a
        min_c3 = val if min_c3 is None else min(min_c3, val)
    return (lo, hi, N, {
        "slope_lower_bound_on_J": min_slope, "wC_lower_bound_on_J": min_gC,
        "mu_minus_wC_lower_bound_on_J": min_gmu, "two_wH_minus_wC_lower_bound_on_J": min_gH,
        C3: min_c3,
    })


def main(out):
    path = Path(out)
    if path.exists():
        raise SystemExit("use a fresh receipt path")
    sym = symbolic()
    lo, hi, n, bounds = interval_checks()
    lower = lambda x: math.nextafter(float(x), -math.inf)
    ia = {"J": [lower(lo), math.nextafter(float(hi), math.inf)], "subintervals": n,
          **{name: lower(value) for name, value in bounds.items()}}
    gates = published_gates(bounds)
    rec = {"symbolic": sym, "interval": ia, "thresholds": {**SWITCH_BOUNDS, C3: ">0"},
           "published_gates": gates, "pass": all(sym.values()) and all(gates.values())}
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(rec, indent=1, allow_nan=False) + "\n")
    print(json.dumps(rec, indent=1))
    if not rec["pass"]:
        raise SystemExit("published switch bounds did not pass")


if __name__ == "__main__":
    main(sys.argv[1])
