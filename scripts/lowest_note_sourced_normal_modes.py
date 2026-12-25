"""Step 1 of Statement 23 (61-page revision): the six normal frequencies of U_s at D_s, t = 3, from a direct Hessian."""
import numpy as np
t = 3.0
def U(x, s):
    p = x.reshape(3, 3); a = s * (t + 2 - 2 * s); b = s * (t + 2 - (t + 1) * s) / t; S = (t + 2) / np.sqrt(t)
    return 0.5 * (a * p[0] @ p[0] + b * (p[1] @ p[1] + p[2] @ p[2]) - 2 * S * np.linalg.det(p)
                  + sum(np.cross(p[i], p[j]) @ np.cross(p[i], p[j]) for i, j in ((0, 1), (0, 2), (1, 2))))
def hessian(f, x, h=1e-4):
    n = len(x); Hm = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            e = np.zeros(n); e[i] = h; d = np.zeros(n); d[j] = h
            Hm[i, j] = (f(x + e + d) - f(x + e - d) - f(x - e + d) + f(x - e - d)) / (4 * h * h)
    return 0.5 * (Hm + Hm.T)
for s in (1.0, 1.1, 1.1436, 1.2, 1.249):
    D = np.diag([s / np.sqrt(t), s, s]).ravel(); ev = np.sort(np.linalg.eigvalsh(hessian(lambda x: U(x, s), D)))
    M = np.array([[5 * s, -np.sqrt(2 / 3) * s * (5 - 2 * s)], [-np.sqrt(2 / 3) * s * (5 - 2 * s), 2 * s * s]])
    c2, d2 = np.sort(np.linalg.eigvalsh(M)); b2 = 2 * s * (5 / 3 - s); a2 = 4 * s * (5 - s) / 3
    pred = np.sort([0, 0, 0, c2, d2, b2, b2, a2, a2])
    print(f"s={s}: Hessian eigenvalues {np.round(ev, 6)}  vs  predicted {np.round(pred, 6)}  max dev {np.max(abs(ev - pred)):.1e};"
          f" c-b = {np.sqrt(c2) - np.sqrt(b2):+.5f}, det(M-b^2) = {np.linalg.det(M - b2 * np.eye(2)):+.6f} vs (8/9)s^2(6s^2+15s-25) = {8/9*s*s*(6*s*s+15*s-25):+.6f}")
print("root of 6s^2+15s-25:", (-15 + np.sqrt(825)) / 12, " (5 sqrt33 - 15)/12 =", (5 * np.sqrt(33) - 15) / 12)
