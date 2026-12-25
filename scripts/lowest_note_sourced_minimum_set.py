"""Independent checks of Proposition 4.1 (the whole minimum set) of the 61-page revision."""
import numpy as np, sympy as sp
t, s, w = sp.symbols('t s w', positive=True)
al = s * (t + 2 - 2 * s); be = s * (t + 2 - (t + 1) * s) / t; S = (t + 2) / sp.sqrt(t); m = -(t + 2) / (2 * t) * s**3 * (s - 1)
lhs = 2 * be * w + w**2 - S**2 * w**2 / (al + 2 * w) - 2 * m               # the x-free part after completing the square, minus 2m
rhs = (w - s**2)**2 * (1 - al**2 / (t * s**2 * (al + 2 * w)))
print("identity for the w-part:", sp.simplify(lhs - rhs) == 0, "| alpha + 2 s^2 = s(t+2):", sp.simplify(al + 2 * s**2 - s * (t + 2)) == 0,
      "| 1 - alpha/(t s^2) = (t+2)(s-1)/(t s):", sp.simplify(1 - al / (t * s**2) - (t + 2) * (s - 1) / (t * s)) == 0)
def U2(p, t, s):   # 2 U_s from (4.1)
    a = s * (t + 2 - 2 * s); b = s * (t + 2 - (t + 1) * s) / t; S = (t + 2) / np.sqrt(t)
    return a * p[0] @ p[0] + b * (p[1] @ p[1] + p[2] @ p[2]) - 2 * S * np.linalg.det(p) + sum(np.cross(p[i], p[j]) @ np.cross(p[i], p[j]) for i, j in ((0, 1), (0, 2), (1, 2)))
def rhs42(p, t, s):
    a = s * (t + 2 - 2 * s); b = s * (t + 2 - (t + 1) * s) / t; S = (t + 2) / np.sqrt(t); m = -(t + 2) / (2 * t) * s**3 * (s - 1)
    n = np.cross(p[1], p[2]); w = np.linalg.norm(n)
    if w > 1e-9 * (1 + np.linalg.norm(p[1]) * np.linalg.norm(p[2])): nu = n / w
    else:
        w = 0.0
        cand = np.linalg.svd(np.vstack([p[1], p[2], np.zeros(3)]))[2][-1]; nu = cand / np.linalg.norm(cand)
    x = p[0] @ nu; z = p[0] - x * nu; L = p[1] @ p[1] + p[2] @ p[2]
    E = a * z @ z + (b + x * x) * (L - 2 * w) + sum(np.cross(z, p[i]) @ np.cross(z, p[i]) for i in (1, 2))
    return E + (a + 2 * w) * (x - S * w / (a + 2 * w))**2 + (w - s * s)**2 * (1 - a * a / (t * s * s * (a + 2 * w))) + 2 * m, E
rng = np.random.default_rng(4); worst = 0.0; minE = np.inf
for trial in range(20000):
    t_ = rng.uniform(1, 9); s_ = rng.uniform(1, (t_ + 2) / (t_ + 1)); p = rng.normal(size=(3, 3)) * rng.uniform(0.1, 3)
    kind = trial % 4
    if kind == 1: p[2] = rng.normal() * p[1]                       # collinear rows 2, 3
    if kind == 2: p[1] = 0 * p[1]                                  # a vanishing row
    if kind == 3: p[0] = -p[0]                                      # flip orientation half the time
    r, E = rhs42(p, t_, s_); worst = max(worst, abs(U2(p, t_, s_) - r) / (1 + abs(U2(p, t_, s_)))); minE = min(minE, E)
print(f"(4.2) on 20000 random real matrices (incl. collinear rows, a zero row, both orientations): max relative error {worst:.1e}; min of E {minE:.2e} (>= 0)")
for t_, s_ in ((3.0, 1.15), (1.0, 1.3), (6.0, 1.1)):
    D = np.diag([s_ / np.sqrt(t_), s_, s_]); R = np.linalg.qr(rng.normal(size=(3, 3)))[0]; R *= np.sign(np.linalg.det(R))
    m = -(t_ + 2) / (2 * t_) * s_**3 * (s_ - 1)
    print(f"t={t_} s={s_}: 2U at D_s R = {U2(D @ R, t_, s_):+.12f}, 2 m_s = {2*m:+.12f}; at the origin 0; on the negative sheet sample min 2U = {min(U2(q if np.linalg.det(q) <= 0 else np.diag([-1., 1, 1]) @ q, t_, s_) for q in rng.normal(size=(4000, 3, 3)) * rng.uniform(0.05, 3)):+.4f}")
