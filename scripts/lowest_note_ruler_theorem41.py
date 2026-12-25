"""Checks for 'A Ruler in Charge Four', Theorem 4.1 and the Sec. 5 expansions (numerical)."""
import itertools, numpy as np
from scipy import integrate, special, optimize
t = 3.0; v0sq = 1 / t; s = 1 / 32; a = 8 * s; taus = (1.0, 2.0, 3.0)

def K_fourier(m, tau):   # 2 * int dxi/2pi cos(xi tau) e^{-8s(xi^2+v0^2)}/(xi^2+m)
    f = lambda xi: np.cos(xi * tau) * np.exp(-a * (xi**2 + v0sq)) / (xi**2 + m)
    return 2 * integrate.quad(f, 0, np.inf, limit=400)[0] / np.pi
def K_r(m, tau):         # note's r-integral, written with u = m (r - a) so it is stable for every m
    f = lambda u: (a + u / m)**-0.5 * np.exp(-u - tau**2 / (4 * (a + u / m)))
    return np.exp(-a * v0sq) / np.sqrt(np.pi) * integrate.quad(f, 0, np.inf, limit=400, epsabs=0, epsrel=1e-13)[0] / m
dev = max(abs(K_fourier(m, tau) / K_r(m, tau) - 1) for m in (0.05, 1 / 3, 1.0, 4.0) for tau in taus)
print(f"[K_s] Fourier form vs r-integral form, 12 (m,tau) pairs: max relative deviation {dev:.1e}")
m0 = 1.0
K0 = lambda m, tau: np.exp(-np.sqrt(m) * tau) / np.sqrt(m)
print(f"[K_0] unflowed shortcut e^(-v tau)/v vs Fourier with s=0: "
      f"{abs(2*integrate.quad(lambda xi: 1/(xi**2+m0),0,np.inf,weight='cos',wvar=2.0)[0]/np.pi / K0(m0,2.0)-1):.1e}")

# 120: Wick sum over cross contractions of (zbar.zbar)^2 (z.z)^2 with <zbar_a z_b> = delta_ab
pairs = [(0, 1), (2, 3)]; tot = 0
for perm in itertools.permutations(range(4)):
    for A in itertools.product(range(3), repeat=4):
        if A[0] != A[1] or A[2] != A[3]: continue
        B = [None] * 4
        for k in range(4): B[perm[k]] = A[k]
        tot += (B[0] == B[1]) and (B[2] == B[3])
print(f"[120] exact Wick count of colour-weighted cross contractions: {tot}  (8n(n+2) at n=3 = {8*3*5})")
rng = np.random.default_rng(1); N = 4_000_000
Z = (rng.standard_normal((N, 3)) + 1j * rng.standard_normal((N, 3))) / np.sqrt(2)
mc = np.mean(np.abs(np.sum(Z * Z, axis=1))**4)
print(f"[120] Monte Carlo E|z.z|^4 with <zbar z> = 1, <z z> = 0: {mc:.2f} +- {np.std(np.abs(np.sum(Z*Z,axis=1))**4)/np.sqrt(N):.2f}")

# monotonicity and range of the kernel ratio
ms = np.logspace(-4, 4, 400); R = np.array([K_r(m, 1.0) / K_r(m, 2.0) for m in ms])
print(f"[ratio] K(m,1)/K(m,2) strictly increasing on m in [1e-4,1e4]: {np.all(np.diff(R) > 0)}; "
      f"ends {R[0]:.5f} -> {R[-1]:.4f}; predicted range (1, e^3 = {np.exp(3):.4f})")

# round trip: harmonic data -> (m_hat, x_hat)
def invert(G1, G2):
    target = (G1 / G2)**0.25
    lm = optimize.brentq(lambda lm: np.log(K_r(np.exp(lm), 1.0) / K_r(np.exp(lm), 2.0)) - np.log(target), -8, 8, xtol=1e-14)
    mh = np.exp(lm); return mh, (G1 / 120)**0.25 / (2 * K_r(mh, 1.0))
worst = 0
for x, m in zip(rng.uniform(0.01, 1, 12), rng.uniform(0.05, 5, 12)):
    G = [120 * (2 * x * K_r(m, tau))**4 for tau in (1.0, 2.0)]
    mh, xh = invert(*G); worst = max(worst, abs(mh / m - 1), abs(xh / x - 1))
print(f"[inversion] 12 random harmonic data sets: max relative error in (m_hat, x_hat) {worst:.1e}")

# derivatives l_i at m = v0^2, and what the third time can see
h = 1e-5
l = [(np.log(K_r(v0sq + h, tau)) - np.log(K_r(v0sq - h, tau))) / (2 * h) for tau in taus]
print(f"[l_i] l1, l2, l3 at m = 1/3: {l[0]:.5f}, {l[1]:.5f}, {l[2]:.5f};  l1 - l2 = {l[0]-l[1]:.5f} > 0")
# a correction h(tau) = -e*tau (a common energy shift of the four-quantum state, amplitude untouched)
N_lin = -(2 + (l[2] - l[0]) / (l[0] - l[1])) / 4          # coefficient of y*e in N
r_lin = -(l[0] * 2.0 - l[1] * 1.0) / (4 * (l[0] - l[1]))  # coefficient of e in r
lu = [-tau / (2 * np.sqrt(v0sq)) - 1 / (2 * v0sq) for tau in taus]
print(f"[third time] response of N to h = -e*tau: {N_lin:.5f} * y*e at s=1/32; at s=0: "
      f"{-(2 + (lu[2]-lu[0])/(lu[0]-lu[1]))/4:.1e} (identically blind)")
print(f"[third time] same shift moves r by {r_lin:.4f} * e (s=1/32); s=0 value 1/(4 v0) = {1/(4*np.sqrt(v0sq)):.4f}")
