"""The ray integral R = int_0^{3/4} |Y(omega r)|^2 Q(21 r) r^(-5/2) dr of The Lowest Note (omega = exp(2 pi i/3)), and the
grouped-remainder norm ||Z||_E, E = (0, 7/10), Z = Y - (I_* + P_ax) - H_0, from computed points of Y on the ray
(lowest_note_berger_tower_ray_driver.py ray). A computed value, not a proof.

Usage:  python3 -I lowest_note_berger_tower_ray_integral.py RAY_POINTS.json
Points whose window spread exceeds 5% of |Y| are dropped (the large-N fits lose precision for |t| >~ 100). F = Y/eta = tU is
interpolated by cubic splines in log r. Below the smallest kept r, F is either held at its last value or continued from
the real-axis large-t form F = a log t + b + (c log t + d)/t (fitted to the deep tower records t >= 20); the two are
printed together, with the check of that form against the computed ray points. Q is the regularized upper incomplete
gamma function of order 3/2."""
import sys, json, math, cmath
import numpy as np, mpmath as mp
from scipy.interpolate import CubicSpline
om = cmath.exp(2j * math.pi / 3)
pts = sorted((p for p in json.load(open(sys.argv[1])) if p["absY_err"] < 0.05 * p["absY"]), key=lambda p: p["r"])
r = np.array([p["r"] for p in pts]); Y = np.array([complex(*p["Y"]) for p in pts]); F = Y / (om * r); lr = np.log(r)
print(f"{len(pts)} ray points kept, r from {r[0]:g} to {r[-1]:g}")
Treal = np.array([20, 30, 50, 100, 200, 500.0]); Ureal = np.array([0.0029565, 0.0031425, 0.0026192, 0.0016704, 0.0009505, 0.0004146])
X = np.vstack([np.log(Treal), Treal ** 0, np.log(Treal) / Treal, 1 / Treal]).T; c = np.linalg.lstsq(X, Treal * Ureal, rcond=None)[0]
Fas = lambda t: c[0] * cmath.log(t) + c[1] + (c[2] * cmath.log(t) + c[3]) / t
print("   r       |t|    F computed on the ray      F from the real-axis large-t form   |diff|/|F|")
for x, f in zip(r, F):
    fa = Fas(1 / (om * x)); print(f"   {x:<7g} {1 / x:6.1f}  {f.real:+.5f}{f.imag:+.5f}i      {fa.real:+.5f}{fa.imag:+.5f}i            {abs(f - fa) / abs(f):.3f}")
Q = lambda s: float(mp.gammainc(1.5, s, mp.inf, regularized=True))
def weighted(Fv, upper, cont):
    sre, sim = CubicSpline(lr, Fv.real), CubicSpline(lr, Fv.imag)
    nodes = [x for x in r if x <= upper] + ([upper] if upper not in r else [])
    main = float(mp.quad(lambda x: float(x) ** -0.5 * abs(complex(sre(math.log(float(x))), sim(math.log(float(x))))) ** 2 * Q(21 * float(x)), nodes))
    hold = abs(Fv[0]) ** 2 * float(mp.quad(lambda x: x ** -0.5 * Q(21 * x), [0, r[0]]))
    asym = float(mp.quad(lambda x: float(x) ** -0.5 * abs(cont(float(x))) ** 2 * Q(21 * float(x)), [1e-12, 1e-6, 1e-3, r[0]])) if cont else None
    return main, hold, asym
m, h, a = weighted(F, 0.75, lambda x: Fas(1 / (om * x)))
print(f"R = {m + h:.4f} (F held below r = {r[0]:g}) or {m + a:.4f} (large-t form below);  on [{r[0]:g}, 0.75]: {m:.4f}")
print("   Theorem B.57 needs R <= 840; Proposition B.54 needs R <= 139")
def IP(eta, kmax=80):
    rr = abs(eta); tot = 0j
    for k in range(1, kmax + 1):
        p, q = 2 * k + 1, k * (k + 1); Ym = min(int(80 * p / rr) + 400, 4_000_000)
        y = np.arange(1, 2 * Ym + 1) / 2.0; M = p * y + q; Lm = M + eta * y * y; N = 2 * y + p
        tot += np.sum(2 * N * y * y * (1 / M**5 - 1 / Lm**5 - eta / Lm**4))
        tot += 2 * float(mp.quad(lambda v: 2 * (2 * v + p) * v * v / (p * v + q) ** 5, [Ym, mp.inf]))
    return tot / 32
def H0(eta):
    e = mp.mpc(eta.real, eta.imag)
    I1 = mp.quad(lambda z: z * z / mp.sqrt(1 - z * z + e * z * z), [0, 1]); I2 = mp.quad(lambda z: (1 - z * z) / mp.sqrt(1 - z * z + e * z * z), [0, 1]) / 2
    return complex(-mp.mpf(13) / 12 * (e ** 2.5 * I1 + mp.sqrt(e) * (mp.pi / 8 - I2)))
Z = np.array([y - IP(om * x) - H0(om * x) for x, y in zip(r, Y)])
mz, hz, _ = weighted(Z / (om * r), 0.7, None)
print(f"||Z||_E = {math.sqrt(mz + hz):.4f} (F_Z held below r = {r[0]:g});  Theorem B.57 needs ||Z||_E <= 27.7, the 139 route <= 8.5")
