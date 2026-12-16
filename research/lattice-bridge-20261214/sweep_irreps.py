"""All-blocks sweep, step A: the nine irreducible representations of 2I as explicit unitary matrices, in the code's
own convention (element k acts by its SU(2) matrix A_k = q2m(q_k); both the left action X -> A X and the right action
X -> X A^-1 are homomorphisms, so pi(a, b) = D_alpha(A_a) (x) D_beta(A_b)).
  1, 2, 3, 4s, 5, 6 : spin j = 0, 1/2, 1, 3/2, 2, 5/2 of A
  2', 3'            : spin 1/2, 1 of the Galois conjugate A' (sqrt 5 -> -sqrt 5 in the quaternion coordinates)
  4                 : 2 (x) 2'
Real structures J = eps . conj, eps_{m,m'} = (-1)^(j-m) delta_{m,-m'} (J^2 = (-1)^(2j)); for 4, J_2 (x) J_2'.
"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import expm, logm

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stageB_measure as SB                 # noqa: E402  (puts lattice.py on the path)
import lattice as SQ3                      # noqa: E402

PHI = (1 + math.sqrt(5)) / 2
NAMES = ["1", "2", "2'", "3", "3'", "4", "4s", "5", "6"]
SPIN = {"1": 0, "2": 0.5, "3": 1, "4s": 1.5, "5": 2, "6": 2.5, "2'": 0.5, "3'": 1}
SPINORIAL = {"2", "2'", "4s", "6"}


def galois(q):
    """sqrt 5 -> -sqrt 5 on coordinates in {0, +-1/2, +-1, +-phi/2, +-1/(2 phi)}: phi/2 <-> -1/(2 phi)."""
    out = []
    for x in q:
        a = abs(x)
        if abs(a - PHI / 2) < 1e-9:
            out.append(math.copysign(1, x) * (-1 / (2 * PHI)))
        elif abs(a - 1 / (2 * PHI)) < 1e-9:
            out.append(math.copysign(1, x) * (-PHI / 2))
        else:
            out.append(x)
    return tuple(out)


def spin_generators(j):
    """J_x, J_y, J_z of spin j in the basis m = j, j-1, ..., -j."""
    d = int(round(2 * j + 1))
    m = j - np.arange(d)
    Jp = np.zeros((d, d), complex)
    for i in range(1, d):
        Jp[i - 1, i] = math.sqrt(j * (j + 1) - m[i] * (m[i] + 1))
    Jx = (Jp + Jp.conj().T) / 2
    Jy = (Jp - Jp.conj().T) / (2j)
    return Jx, Jy, np.diag(m).astype(complex)


def spin_matrix(A, j):
    """D^j(A) for A in SU(2): A = exp(-i theta n.sigma/2) -> D^j = exp(-i theta n.J). For j = 1/2 it returns A itself."""
    if j == 0:
        return np.ones((1, 1), complex)
    if abs(np.trace(A).real + 2) < 1e-12:                               # A = -1: D^j = (-1)^(2j)
        return ((-1) ** int(round(2 * j))) * np.eye(int(round(2 * j + 1)), dtype=complex)
    L = logm(A)                                                          # = -i theta n.sigma / 2 (traceless anti-Hermitian)
    sx = np.array([[0, 1], [1, 0]], complex); sy = np.array([[0, -1j], [1j, 0]]); sz = np.array([[1, 0], [0, -1]], complex)
    c = [np.trace(L @ s) / 2 for s in (sx, sy, sz)]                       # L = sum c_k sigma_k, c_k = -i theta n_k / 2
    Jx, Jy, Jz = spin_generators(j)
    return expm(2 * (c[0] * Jx + c[1] * Jy + c[2] * Jz))


def irreps(els):
    """dict name -> array (120, d, d) of unitary matrices, from the 120 quaternions els (the code's order)."""
    A = [SQ3.q2m(q) for q in els]
    Ag = [SQ3.q2m(galois(q)) for q in els]
    out = {}
    for name in ("1", "2", "3", "4s", "5", "6"):
        out[name] = np.array([spin_matrix(a, SPIN[name]) for a in A])
    out["2'"] = np.array([spin_matrix(a, 0.5) for a in Ag])
    out["3'"] = np.array([spin_matrix(a, 1) for a in Ag])
    out["4"] = np.array([np.kron(x, y) for x, y in zip(out["2"], out["2'"])])
    return out, np.array(A)


def eps(j):
    d = int(round(2 * j + 1))
    E = np.zeros((d, d))
    for i in range(d):
        m = j - i
        E[i, d - 1 - i] = (-1) ** int(round(j - m))
    return E


def real_structure(name):
    """The matrix E with J v = E conj(v); J^2 = E conj(E) = +1 (real type) or -1 (quaternionic)."""
    if name == "4":
        return np.kron(eps(0.5), eps(0.5))
    return eps(SPIN[name])


if __name__ == "__main__":
    import json
    C1 = SB.Complex(1)
    els = [tuple(q) for q in C1.P[:120]]
    R, A = irreps(els)
    T = json.load(open(Path(__file__).resolve().parent / "smooth_round.json"))["two_i"]
    # classes by trace of A
    tr = np.round(np.trace(A, axis1=1, axis2=2).real, 6)
    ok_all = True
    for name in NAMES:
        D = R[name]
        d = D.shape[1]
        hom = max(float(np.abs(D[i] @ D[k] - D[[n for n in range(120) if np.allclose(A[n], A[i] @ A[k])][0]]).max())
                  for i in range(0, 120, 7) for k in range(0, 120, 11))
        uni = float(np.abs(np.einsum("kij,kil->kjl", D.conj(), D) - np.eye(d)).max())
        chi = np.trace(D, axis1=1, axis2=2)
        # compare with the stage-B table: classes in its order are identified by angle -> trace 2 cos(angle)
        tab = T["irreps"][name]
        ang = T["angles"]
        dev = 0.0
        for c, a in enumerate(ang):
            members = np.where(np.isclose(tr, round(2 * math.cos(a), 6), atol=1e-5))[0]
            if len(members) == 0:
                continue
            dev = max(dev, float(np.abs(chi[members] - tab[c]).max()))
        E = real_structure(name)
        J2 = float(np.abs(E @ E.conj() - (-1 if name in SPINORIAL else 1) * np.eye(d)).max())
        Jc = float(np.abs(np.einsum("ij,kjl->kil", E, D.conj()) - np.einsum("kij,jl->kil", D, E)).max())   # J D = D J
        ok = hom < 1e-10 and uni < 1e-10 and dev < 1e-9 and J2 < 1e-12 and Jc < 1e-10
        ok_all &= ok
        print(f"{name:3s} d={d}: homomorphism {hom:.1e}, unitarity {uni:.1e}, characters vs stage B {dev:.1e}, "
              f"J^2 {'-1' if name in SPINORIAL else '+1'} {J2:.1e}, J commutes {Jc:.1e} -> {'ok' if ok else 'FAIL'}")
    G = sum(np.abs(np.trace(R[n], axis1=1, axis2=2)) ** 2 for n in NAMES)
    print(f"sum over irreps of |chi|^2 at the identity = {float(G[[i for i in range(120) if np.allclose(A[i], np.eye(2))][0]]):.6f} (120 expected); all ok: {ok_all}")
