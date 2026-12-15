"""Symbolic step of the proof in docs/research/lattice-bridge-curl-crossing-2026-12-14.md (needs sympy).

In the r = j/2 block (j >= 2, A = j(j+2) > 2) the multiplicity space has the orthonormal basis (phi0, psi, q). The
proof derives every entry of C0 = *d and T = *[theta ^ .] in that basis from the identities (4a)-(4c) and (6a)-(6d),
leaving one free complex number tau = <phi0, T q>. This builds C = C0 + s T, H = C^2 + 2s(s-1) T, the gauge line
g = g0 + s j1 and the slice projector P = 1 - g g*/|g|^2, and checks [PHP, PCP] = 0 identically in A, s and tau.
usage: python research/lattice-bridge-20261214/curl_identity.py
"""
import sympy as sp

B = sp.symbols("B", positive=True)          # A = j(j+2) = 2 + B, B > 0 for j >= 1
A = 2 + B
s, ta, tb = sp.symbols("s tau_re tau_im", real=True)
tau = ta + sp.I * tb
al, be = sp.sqrt(A), sp.sqrt(8)
c0 = -4 / (al * be)
s0 = sp.sqrt(1 - c0**2)
t1 = 8 / A
T_pp, T_pq_, T_qq_ = t1, c0 * (2 - t1) / s0, 2 - c0**2 * (2 - t1) / s0**2           # phi-phi, phi-psi, psi-psi
T_psiq = -c0 * tau / s0
C_psipsi = -A / (A - 2)
C_psiq = -(al / be) * tau / s0
T = sp.Matrix([[T_pp, T_pq_, tau],
               [T_pq_, T_qq_, T_psiq],
               [sp.conjugate(tau), sp.conjugate(T_psiq), 4 - T_pp - T_qq_]])
C0 = sp.Matrix([[0, 0, 0],
                [0, C_psipsi, C_psiq],
                [0, sp.conjugate(C_psiq), -2 - C_psipsi]])
mu = 2 * s * (s - 1)
C = C0 + s * T
H = C * C + mu * T
g = sp.Matrix([al + s * be * c0, s * be * s0, 0])                                        # g0 + s j1 in (phi0, psi, q)
P = sp.eye(3) - (g * g.T) / (g.T * g)[0]
X, Y = P * H * P, P * C * P
comm = sp.simplify(X * Y - Y * X)
print("[PHP, PCP] =", comm)
print("check, C g = mu j1:", sp.simplify(C * g - mu * be * sp.Matrix([c0, s0, 0])).T)
print("check, T j1 = 2 j1:", sp.simplify(T * sp.Matrix([c0, s0, 0]) - 2 * sp.Matrix([c0, s0, 0])).T)
