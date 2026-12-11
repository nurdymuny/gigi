"""F2-cert (docs/research/poincare-floer-F2cert-prereg-2026-12-10.md, Amendments 1-2, registered before this code):
SF(theta -> alpha) = 1 on the Poincare sphere, by exact arithmetic.

K_{a_s} = sum_i E_i (x) (rho_i (x) 1 + s 1 (x) T_i) - 2 Pb (x) 1 (x) 1   (frame (x) spin (x) adjoint; f2_spectral_flow.py)
in a similar basis with Gaussian-rational entries: spin g_k = e_k / (c_1...c_k) (J+ g_k = g_{k-1}, J- g_{k-1} =
k(j-k+1) g_k) and unnormalised spherical bases for the adjoint and frame indices. The diagonal U(1) charge splits each
room into blocks; each block's characteristic polynomial is computed exactly (FLINT) through the real form, and signs are
counted exactly by Descartes (all roots real). Writes f2cert.json.
"""
import json
import time
from fractions import Fraction as Fr
from pathlib import Path

import flint
import sympy as sp

HERE = Path(__file__).resolve().parent
JMAX = 60
I = sp.I


def eps(i, j, k):
    return int(sp.LeviCivita(i, j, k))


# ---- small exact factors ---------------------------------------------------------------------------------------------
T = [sp.Matrix(3, 3, lambda a, b: 2 * eps(i, b, a)) for i in range(3)]          # (T_i)_{ab} = 2 eps_iba
Pa = sp.Matrix([[1, 0, 1], [I, 0, -I], [0, 1, 0]])                               # columns (1,i,0), (0,0,1), (1,-i,0)
Pai = Pa.inv()
Tp = [sp.simplify(Pai * Ti * Pa) for Ti in T]
Jadj = sp.simplify(Pai * (I / 2 * T[2]) * Pa)
E = []
for i in range(3):
    Ei = sp.zeros(4, 4)
    Ei[0, 1 + i] += -1
    Ei[1 + i, 0] += 1
    for jj in range(3):
        for k in range(3):
            if eps(i, jj, k):
                Ei[1 + k, 1 + jj] += eps(i, jj, k)
    E.append(Ei)
Pf = sp.diag(1, Pa)
Pfi = Pf.inv()
Ep = [sp.simplify(Pfi * Ei * Pf) for Ei in E]
Pb = sp.diag(0, 1, 1, 1)
Pbp = sp.simplify(Pfi * Pb * Pf)
Lfr = sp.diag(0, I / 2 * T[2])
Lfrp = sp.simplify(Pfi * Lfr * Pf)
for M in (Jadj, Lfrp):
    assert M.is_diagonal(), "charge generator not diagonal in the spherical basis"
assert Pbp == Pb


def g(x):
    x = sp.nsimplify(x)
    return (Fr(str(sp.re(x))), Fr(str(sp.im(x))))


def sparse(M):
    return {(r, c): g(M[r, c]) for r in range(M.rows) for c in range(M.cols) if M[r, c] != 0}


EP = [sparse(M) for M in Ep]
TP = [sparse(M) for M in Tp]
QADJ = [g(Jadj[c, c])[0] for c in range(3)]
QFR = [g(Lfrp[a, a])[0] for a in range(4)]
assert all(g(Jadj[c, c])[1] == 0 for c in range(3)) and all(g(Lfrp[a, a])[1] == 0 for a in range(4))


def gmul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def gadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def rho(j):
    """rho_i = -2i J_i in the g basis (sparse, Gaussian rationals)."""
    n = j + 1
    Jp = {(k - 1, k): (Fr(1), Fr(0)) for k in range(1, n)}
    Jm = {(k, k - 1): (Fr(k * (j - k + 1)), Fr(0)) for k in range(1, n)}
    out = [{}, {}, {}]
    for d, w in ((Jp, (Fr(0), Fr(-1))), (Jm, (Fr(0), Fr(-1)))):          # rho_x = -i (J+ + J-)
        for key, v in d.items():
            out[0][key] = gadd(out[0].get(key, (Fr(0), Fr(0))), gmul(w, v))
    for d, w in ((Jp, (Fr(-1), Fr(0))), (Jm, (Fr(1), Fr(0)))):           # rho_y = -(J+ - J-)
        for key, v in d.items():
            out[1][key] = gadd(out[1].get(key, (Fr(0), Fr(0))), gmul(w, v))
    for k in range(n):                                                    # rho_z = -2i J_z, J_z g_k = (j/2 - k) g_k
        m = Fr(j, 2) - k
        if m:
            out[2][(k, k)] = (Fr(0), -2 * m)
    return out


def operator(j, s):
    """Sparse exact K' for room j at rational s: dict (row, col) -> Gaussian rational. Index (a, k, c) -> a*3n + 3k + c."""
    n = j + 1
    N = 3 * n
    R = rho(j)
    K = {}

    def add(key, v):
        if v != (0, 0):
            K[key] = gadd(K.get(key, (Fr(0), Fr(0))), v)
    for i in range(3):
        for (a, b), e in EP[i].items():
            for (k, l), r in R[i].items():                               # E_i (x) rho_i (x) 1
                for c in range(3):
                    add((a * N + 3 * k + c, b * N + 3 * l + c), gmul(e, r))
            if s:
                for (c, d), t in TP[i].items():                         # s E_i (x) 1 (x) T_i
                    for k in range(n):
                        add((a * N + 3 * k + c, b * N + 3 * k + d), gmul((Fr(s), Fr(0)), gmul(e, t)))
    for a in (1, 2, 3):                                                   # -2 Pb (x) 1 (x) 1
        for k in range(n):
            for c in range(3):
                add((a * N + 3 * k + c, a * N + 3 * k + c), (Fr(-2), Fr(0)))
    return {k: v for k, v in K.items() if v != (0, 0)}


def charge(j, idx):
    n = j + 1
    a, rem = divmod(idx, 3 * n)
    k, c = divmod(rem, 3)
    return QFR[a] + (Fr(j, 2) - k) + QADJ[c]


def blocks(j, K):
    n = 4 * 3 * (j + 1)
    q = [charge(j, i) for i in range(n)]
    groups = {}
    for i, qi in enumerate(q):
        groups.setdefault(qi, []).append(i)
    for (r, c) in K:
        assert q[r] == q[c], f"charge not conserved at j={j}: entry ({r},{c})"
    out = []
    for qi, ids in sorted(groups.items()):
        pos = {x: t for t, x in enumerate(ids)}
        m = len(ids)
        A = [[Fr(0)] * m for _ in range(m)]
        B = [[Fr(0)] * m for _ in range(m)]
        for (r, c), v in K.items():
            if r in pos and c in pos:
                A[pos[r]][pos[c]], B[pos[r]][pos[c]] = v
        out.append((qi, A, B))
    return out


def real_charpoly(A, B):
    m = len(A)
    rows = [[A[r][c] for c in range(m)] + [-B[r][c] for c in range(m)] for r in range(m)] + \
           [[B[r][c] for c in range(m)] + [A[r][c] for c in range(m)] for r in range(m)]
    M = flint.fmpq_mat(2 * m, 2 * m, [flint.fmpq(x.numerator, x.denominator) for row in rows for x in row])
    return M.charpoly()


def variations(coeffs):
    s = [x for x in coeffs if x != 0]
    return sum(1 for a, b in zip(s, s[1:]) if (a > 0) != (b > 0))


def inertia(P):
    """(neg, zero, pos) of p where P = p^2 has only real roots."""
    c = [P[i] for i in range(P.degree() + 1)]
    z = next(i for i, x in enumerate(c) if x != 0)
    pos = variations(c)
    neg = variations([x if i % 2 == 0 else -x for i, x in enumerate(c)])
    assert pos + neg + z == P.degree()
    assert pos % 2 == neg % 2 == z % 2 == 0
    return neg // 2, z // 2, pos // 2


def S(k):
    zz = flint.fmpq_poly([0, 1])
    if k < 0:
        return flint.fmpq_poly([1])
    if k == 0:
        return zz * (zz + 2) ** 3
    return (zz ** 2 - k * (k + 2)) ** (k + 1) * (zz + k + 2) ** (k + 3) * (zz - k) ** (k - 1)


def closed(j, end):
    if end == "theta":
        return S(j) ** 3
    if j == 0:
        return S(2)                      # registered E1(b): room 0 at alpha is S(2) only (dimension 12)
    return S(j + 2) * S(j) * (S(j - 2) if j >= 2 else flint.fmpq_poly([1]))


def closed_counts(j, end):
    """(neg, zero) from the closed forms."""
    def neg0(k):
        if k < 0:
            return 0, 0
        if k == 0:
            return 3, 1
        return (k + 1) + (k + 3), 0  # per copy of S(k); theta multiplies by 3
    if end == "theta":
        n, z = neg0(j)
        return 3 * n, 3 * z
    parts = [neg0(2)] if j == 0 else [neg0(j + 2), neg0(j)] + ([neg0(j - 2)] if j >= 2 else [])
    return sum(p[0] for p in parts), sum(p[1] for p in parts)


def molien(J):
    c = [0] * (J + 1)
    for a in range(J // 12 + 1):
        for b in range(J // 20 + 1):
            for extra in (0, 30):
                d = 12 * a + 20 * b + extra
                if d <= J:
                    c[d] += 1
    return c


def e4():
    s = sp.symbols("s")
    n = 12
    Kd = {}
    for i in range(3):
        for (a, b), e in EP[i].items():
            for (c, d), t in TP[i].items():
                key = (a * 3 + c, b * 3 + d)
                ev = e[0] + I * e[1]
                tv = t[0] + I * t[1]
                Kd[key] = Kd.get(key, 0) + s * sp.nsimplify(ev) * sp.nsimplify(tv)
    for a in (1, 2, 3):
        for c in range(3):
            Kd[(a * 3 + c, a * 3 + c)] = Kd.get((a * 3 + c, a * 3 + c), 0) - 2
    M = sp.zeros(n, n)
    for (r, c), v in Kd.items():
        M[r, c] = v
    det = sp.factor(sp.expand(M.det()))
    poly = sp.Poly(sp.expand(det), s)
    roots = [r for r in sp.real_roots(poly) if 0 <= r <= 1]
    out = dict(det_room0=str(det), roots_in_0_1=[str(r) for r in roots])
    for r in roots:
        for side, x in (("before", r - sp.Rational(1, 1000)), ("after", r + sp.Rational(1, 1000))):
            Kx = operator(0, Fr(str(x)))
            neg = zero = pos = 0
            for _, A, B in blocks(0, Kx):
                a_, b_, c_ = inertia(real_charpoly(A, B))
                neg, zero, pos = neg + a_, zero + b_, pos + c_
            out[f"inertia_{side}_{r}"] = dict(neg=neg, zero=zero, pos=pos)
        out[f"multiplicity_{r}"] = int(sp.roots(poly)[r]) if r in sp.roots(poly) else None
    return out


def main():
    t0 = time.time()
    m = molien(JMAX)
    rec, ok_e1, ok_c = [], True, True
    for j in range(JMAX + 1):
        row = dict(j=j, m=m[j])
        for end, s in (("theta", 0), ("alpha", 1)):
            K = operator(j, Fr(s))
            prod = flint.fmpq_poly([1])
            neg = zero = pos = 0
            bl = blocks(j, K)
            for _, A, B in bl:
                P = real_charpoly(A, B)
                prod *= P
                a_, b_, c_ = inertia(P)
                neg, zero, pos = neg + a_, zero + b_, pos + c_
            e1 = prod == closed(j, end) ** 2
            cn, cz = closed_counts(j, end)
            row[end] = dict(neg=neg, zero=zero, pos=pos, max_block=max(len(A) for _, A, _ in bl), e1_identity=e1,
                            counts_match_closed=(neg, zero) == (cn, cz))
            ok_e1 &= e1
            ok_c &= (neg, zero) == (cn, cz)
        rec.append(row)
        if j % 10 == 0:
            print(f"j={j}: theta {row['theta']} alpha {row['alpha']}  ({time.time() - t0:.0f}s)", flush=True)
    zeros_ok = rec[0]["theta"]["zero"] == 3 and all(r["theta"]["zero"] == 0 for r in rec[1:]) and \
        all(r["alpha"]["zero"] == 0 for r in rec if r["m"] > 0 or r["j"] <= 1)
    sf_rooms = sum(r["m"] * (r["theta"]["neg"] - r["alpha"]["neg"]) for r in rec)
    tail_zero = all(closed_counts(j, "theta")[0] == closed_counts(j, "alpha")[0] for j in range(3, 2000))
    out = dict(jmax=JMAX, m1=m[1], m2=m[2], G_a=ok_e1, G_b=dict(sf_rooms_le_60=sf_rooms, m1_m2_zero=m[1] == m[2] == 0,
               closed_form_tail_equal_counts_j3_to_1999=tail_zero, SF=sf_rooms if tail_zero else None),
               G_c=dict(counts_match_closed_all=ok_c, zero_modes_only_theta_room0=zeros_ok),
               E4=e4(), rooms=rec, seconds=time.time() - t0)
    out["F2cert"] = "pass" if (ok_e1 and ok_c and zeros_ok and sf_rooms == 1 and m[1] == m[2] == 0 and tail_zero) else "fail"
    (HERE / "f2cert.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rooms"}, indent=1, default=str))


if __name__ == "__main__":
    main()
