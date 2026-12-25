"""Numerical checks of 'What Survives the Projection?' Theorems 2.1 and 7.1 (random instances)."""
import numpy as np
rng = np.random.default_rng(1225)
def haar_unitary(N, special=False):
    Z = (rng.normal(size=(N, N)) + 1j * rng.normal(size=(N, N))) / np.sqrt(2)
    Q, R = np.linalg.qr(Z); Q = Q @ np.diag(np.diag(R) / abs(np.diag(R)))
    if special: Q = Q / np.linalg.det(Q) ** (1 / N)
    return Q
w = lambda U: 1 - np.trace(U).real / U.shape[0]
worst = 0.0
for trial in range(2000):
    N = rng.integers(2, 6); m = rng.integers(2, 9)
    Us = [haar_unitary(N, special=bool(trial % 2)) for _ in range(m)]
    a = rng.random(m) + 0.05; a /= a.sum()
    P = [np.eye(N)]
    for U in Us: P.append(P[-1] @ U)
    D = [P[i + 1] - P[i] for i in range(m)]
    W = P[-1]
    rhs = sum(w(U) / ai for U, ai in zip(Us, a)) - sum(a[i] * a[j] * np.linalg.norm(D[i] / a[i] - D[j] / a[j]) ** 2
                                                  for i in range(m) for j in range(i + 1, m)) / (2 * N)
    worst = max(worst, abs(w(W) - rhs))
print(f"[Theorem 2.1] 2000 random unitary products (N=2..5, m=2..8, random weights): max |lhs - rhs| = {worst:.2e}")

# Theorem 7.1: build f, Df at the nonzero well numerically for random positive weights and compare
def cross(a, b): return np.cross(a, b)
def f_of(X, u, v, p, q, g):
    x, y, z = X[0:3], X[3:6], X[6:9]
    return np.concatenate([u * x - g * p * cross(y, z), v * y - g * q * cross(z, x), v * z - g * q * cross(x, y)])
worst7 = 0.0; order_ok = True; mono_ok = True
for trial in range(500):
    A, B, C, D_, t, g = rng.uniform(0.2, 3, size=6)
    u = np.sqrt(A * t / C); v = np.sqrt(B / (t * D_)); p = np.sqrt(A) / D_; q = np.sqrt(B) / np.sqrt(C * D_)
    a0 = v / (g * q); b0 = np.sqrt(u * v / (p * q)) / g
    X0 = np.array([a0, 0, 0, 0, b0, 0, 0, 0, b0])
    assert np.linalg.norm(f_of(X0, u, v, p, q, g)) < 1e-9
    J = np.zeros((9, 9)); eps = 1e-6
    for k in range(9):
        e = np.zeros(9); e[k] = eps
        J[:, k] = (f_of(X0 + e, u, v, p, q, g) - f_of(X0 - e, u, v, p, q, g)) / (2 * eps)
    sv = np.sort(np.linalg.svd(J, compute_uv=False))[::-1]
    nz = np.sort(sv[sv > 1e-6])
    d = (p - q) ** 2 / (p * q); L = np.sqrt(u * u + 2 * u * v * d); Jf = np.sqrt((u + v) ** 2 + u * v * d)
    cm, cp = (np.sqrt(L * L + 8 * u * v) - L) / 2, (np.sqrt(L * L + 8 * u * v) + L) / 2
    pred = np.sort([cm, cp, Jf, Jf, 2 * v, 2 * v])
    worst7 = max(worst7, np.max(abs(nz - pred)))
    order_ok &= cm < min(cp, Jf, 2 * v)
    Z = nz.sum() / 2 - (3 * u + 6 * v) / 2
    worst7 = max(worst7, abs((Z - cm) - ((L - u) / 2 + Jf - (u + v))))
print(f"[Theorem 7.1] 500 random positive weight sets: max deviation of the six frequencies and of Z - c_minus from the formulas = {worst7:.2e}; c_minus strictly lowest every time: {order_ok}")
A = B = C = D_ = 1.0; t = 3.0
u, v, p, q = np.sqrt(t), 1 / np.sqrt(t), 1.0, 1.0
kad = 2
dH = kad * (p - q) ** 2 / (2 * v * (u + 2 * v)); split = 2 * kad * q / (u * v) * (p + v * q / u)
print(f"[Theorem 8.1 at the original point, t=3] delta_H = {dH}, delta_C = {dH - split:.6f} (note: -16/3 = {-16/3:.6f})")
