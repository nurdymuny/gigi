"""Checks for 'Does the Matching Survive?': Berger curl blocks (eigenvalue list, W1, W2, b-branch selection rule)
and the free isolation bound delta(t). Exact linear algebra on the operator as written in the note.
The 'three quanta' entry is only the lower bound 3 v0: three transverse quanta cannot form a colour singlet."""
import numpy as np
def spin(l):
    ms = np.arange(l, -l - 1, -1); n = len(ms)
    Jz = np.diag(ms); Jp = np.zeros((n, n))
    for k in range(1, n): Jp[k - 1, k] = np.sqrt(l * (l + 1) - ms[k] * (ms[k] + 1))
    Jx = (Jp + Jp.T) / 2; Jy = (Jp - Jp.T) / (2j)
    return Jz, Jx, Jy                                     # J1 = axial = z here
eps = np.zeros((3, 3, 3))
for a, b, c in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]: eps[a, b, c] = 1; eps[a, c, b] = -1
S = [1j * np.array([[eps[j, i, k] for k in range(3)] for j in range(3)]) for i in range(3)]
# S_i v = i (e_i x v): (e_i x v)_j = eps_{j i k} v_k ; index 0 = axial
def L_op(l, t):
    Jz, Jx, Jy = spin(l); J = [Jz, Jx, Jy]; I = np.eye(len(Jz))
    c = np.array([2 * np.sqrt(t), 2 / np.sqrt(t), 2 / np.sqrt(t)])
    L = -np.kron(np.diag(c), I) - 2 * (np.kron(S[0], J[0]) / np.sqrt(t) + np.kron(S[1], J[1]) + np.kron(S[2], J[2]))
    return L, I
def predicted(l, t):
    out = []
    for m in np.arange(-(l + 1), l + 1.5, 1):
        if abs(abs(m) - (l + 1)) < 1e-9: out.append(-(2 * l + 2) / np.sqrt(t))
        elif abs(abs(m) - l) < 1e-9: out += [-2 * np.sqrt(t) - 2 * l / np.sqrt(t), 0.0]
        else:
            r = np.sqrt(t + 4 * (l * (l + 1) - (1 - 1 / t) * m * m)); out += [-np.sqrt(t) + r, -np.sqrt(t) - r, 0.0]
    return np.sort(out)
worst = 0
for t in (1.0, 1.5, 3.0, 4.5, 7.0):
    for j in range(1, 8):
        l = j / 2; L, I = L_op(l, t)
        assert np.allclose(L, L.conj().T)
        ev = np.sort(np.linalg.eigvalsh(L)); worst = max(worst, np.max(abs(ev - predicted(l, t))))
print(f"[curl blocks] j = 1..7, t in {{1, 1.5, 3, 4.5, 7}}: max deviation from the listed eigenvalues = {worst:.1e}")

for t in (1.5, 3.0, 4.5, 7.0):
    # extreme j=1 doublet: eigenvalue -(2l+2)/sqrt(t) = -3/sqrt(t)
    L, I = L_op(0.5, t); ev, V = np.linalg.eigh(L); w = 3 / np.sqrt(t)
    D = V[:, np.isclose(ev, -w)]
    W1 = sum(abs(D[:, a].conj() @ np.kron(S[0], I) @ D[:, b]) ** 2 for a in range(2) for b in range(2))
    W2 = sum(abs(D[:, a].conj() @ np.kron(S[1], I) @ D[:, b]) ** 2 for a in range(2) for b in range(2))
    c1 = 2 * np.sqrt(t)
    W1full = W1 * 2 * 2 * (2 * w + c1) ** 2           # colour ||ad T0||^2 = 2, left multiplicity 2, eq. (3) factor
    # b branch: j=2 (l=1), the eigenvalue sqrt(t+8)-sqrt(t) at m=0
    L2, I2 = L_op(1.0, t); ev2, V2 = np.linalg.eigh(L2); bval = np.sqrt(t + 8) - np.sqrt(t)
    vb = V2[:, np.isclose(ev2, bval)]
    comp = max(abs(vb[:, 0].conj() @ np.kron(S[i], I2) @ vb[:, 0]) for i in range(3)) if vb.shape[1] == 1 else None
    print(f"  t={t}: extreme doublet S1 weight {W1.real:.6f} (expect 2), S2 weight {W2.real:.2e} (expect 0); "
          f"W1 = {W1full.real:.6f} vs 32(t+3)^2/t = {32 * (t + 3) ** 2 / t:.6f}; b-branch multiplicity {vb.shape[1]}, max |<b,S_i b>| = {comp:.1e}")

print("\n[isolation bound] free left-invariant colour-singlet states vs the competitors at 2v (reduced units)")
for t in (1.01, 1.2, 2.0, 3.0, 4.5, 6.0, 20.0):
    u, v = np.sqrt(t), 1 / np.sqrt(t); f = 0.5 * min(np.sqrt(t + 8) - np.sqrt(t), 3 / np.sqrt(t))
    gaps = {"vacuum": 2 * v, "two axial": 2 * u - 2 * v, "axial+transverse": u - v, "two fast": 2 * f - 2 * v, "three quanta": v}
    delta = min(np.sqrt(t + 8) - np.sqrt(t) - 2 / np.sqrt(t), 1 / np.sqrt(t))
    lo = min(gaps.values()); at = [k for k, x in gaps.items() if abs(x - lo) < 1e-12]
    print(f"  t={t}: min over listed states {lo:.6f}, delta(t) {delta:.6f}, equal {np.isclose(lo, delta)}; "
          f"attained by: {' = '.join(at)}; every fast quantum above v: {f > v}")
print("  delta(3) =", min(np.sqrt(11) - np.sqrt(3) - 2 / np.sqrt(3), 1 / np.sqrt(3)), " (sqrt(33)-5)/sqrt(3) =", (np.sqrt(33) - 5) / np.sqrt(3))
