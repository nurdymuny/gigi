"""B7 (docs/research/poincare-beta-closed-form-prereg-2026-12-12.md, registered before this code): the degree-7
holomorphic intertwiner P: 2 -> 2' and the flat connection A_P = G^{-1} dG, G(X)e1 = P(Xe1)/|P(Xe1)|.
Writes b7_closed_form.json."""
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np
import sympy as sp
from sympy.polys.matrices import DomainMatrix

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research/poincare-floer-20261210"))
sys.path.insert(0, str(ROOT / "research/poincare-small-volume-20261206"))
import e03_potential as E03  # noqa: E402
from h1_holonomy import galois_trace  # noqa: E402

S5 = sp.sqrt(5)
PHI = (1 + S5) / 2
K = sp.QQ.algebraic_field(S5, sp.I)
v1, v2 = sp.symbols("v1 v2")
D = 7


def quats_exact():
    d = json.loads((ROOT / "docs/papers/berger-poincare/model-2i.json").read_text())
    return [tuple((sp.Integer(a) + sp.Integer(b) * PHI) / 2 for a, b in qq) for qq in d["quaternions"]]


def sigma(q):
    return tuple(sp.expand(x.subs(S5, -S5)) for x in q)


def Qmat(q):
    q0, q1, q2, q3 = q
    return sp.Matrix([[q0 - sp.I * q3, -sp.I * q1 - q2], [-sp.I * q1 + q2, q0 + sp.I * q3]])


def Qnum(q):
    q0, q1, q2, q3 = [float(x) for x in q]
    return np.array([[q0 - 1j * q3, -1j * q1 - q2], [-1j * q1 + q2, q0 + 1j * q3]])


def qmul(a, b):
    a0, a1, a2, a3 = a
    b0, b1, b2, b3 = b
    return np.array([a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3, a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
                     a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1, a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0])


def mono(d):
    return [v1 ** k * v2 ** (d - k) for k in range(d + 1)]


def sym_matrix(Q, d):
    """S[k, k'] = coefficient of mono_k' in mono_k(Q v)."""
    w1 = Q[0, 0] * v1 + Q[0, 1] * v2
    w2 = Q[1, 0] * v1 + Q[1, 1] * v2
    S = sp.zeros(d + 1, d + 1)
    for k in range(d + 1):
        poly = sp.Poly(sp.expand(w1 ** k * w2 ** (d - k)), v1, v2)
        for kk in range(d + 1):
            S[k, kk] = poly.coeff_monomial(v1 ** kk * v2 ** (d - kk))
    return S


def sym_matrix_num(Q, d):
    S = np.zeros((d + 1, d + 1), complex)
    for k in range(d + 1):
        p = np.array([1.0 + 0j])
        for _ in range(k):
            p = np.convolve(p, [Q[0, 1], Q[0, 0]])      # coefficients in ascending powers of v1 (v2 = 1)
        for _ in range(d - k):
            p = np.convolve(p, [Q[1, 1], Q[1, 0]])
        S[k, :] = p
    return S


def equiv_system(Ss, Qps, d):
    """Unknown C (2 x (d+1)), equations C S - Q' C = 0 for each group element; returns the stacked real-free matrix."""
    rows = []
    for S, Qp in zip(Ss, Qps):
        # vec(C S) = (S^T kron I2) vec(C), vec(Q' C) = (I kron Q') vec(C), column-major vec
        rows.append(np.kron(S.T, np.eye(2)) - np.kron(np.eye(d + 1), Qp))
    return np.vstack(rows)


def main():
    t0 = time.time()
    out = {}
    qs = quats_exact()
    qn = [np.array([float(x) for x in q]) for q in qs]
    ref = [np.asarray(g, float) for g in E03.group_2i(ROOT)]
    out["C_group_matches_code"] = float(max(min(np.abs(a - b).max() for b in ref) for a in qn))
    # two generators that close to 2I
    idx = {tuple(np.round(q, 9)) for q in qn}
    gens = None
    for a, b in itertools.combinations(range(len(qn)), 2):
        S = {tuple(np.round(qn[a], 9)), tuple(np.round(qn[b], 9))}
        frontier = list(S)
        while frontier:
            new = []
            for x in frontier:
                for g in (qn[a], qn[b]):
                    y = tuple(np.round(qmul(np.array(x), g), 9))
                    if y not in S:
                        S.add(y); new.append(y)
            frontier = new
        if len(S) == 120 and S == idx:
            gens = (a, b); break
    out["generators"] = [[str(x) for x in qs[i]] for i in gens]
    # C-sigma: homomorphism and traces
    qpn = [np.array([float(x) for x in sigma(q)]) for q in qs]
    lut = {tuple(np.round(q, 9)): i for i, q in enumerate(qn)}
    hom = 0.0
    for a in range(120):
        for b in range(120):
            c = lut[tuple(np.round(qmul(qn[a], qn[b]), 9))]
            hom = max(hom, float(np.abs(Qnum(qpn[a]) @ Qnum(qpn[b]) - Qnum(qpn[c])).max()))
    out["C_sigma_hom"] = hom
    out["C_sigma_trace_vs_H1"] = float(max(abs(np.trace(Qnum(qpn[i])).real - galois_trace(qn[i])) for i in range(120)))
    out["C_sigma_differs_from_2"] = float(max(abs(np.trace(Qnum(qpn[i])).real - np.trace(Qnum(qn[i])).real)
                                              for i in range(120)))
    # E1: dimensions for d = 1..7 (floating point, all 120 elements)
    dims = {}
    for d in range(1, D + 1):
        A = equiv_system([sym_matrix_num(Qnum(q), d) for q in qn], [Qnum(q) for q in qpn], d)
        sv = np.linalg.svd(A, compute_uv=False)
        dims[str(d)] = int(np.sum(sv < 1e-9 * sv.max())) + max(0, A.shape[1] - len(sv))
    out["E1_dims_float"] = dims
    # E1 exact at d = 7 from the two generators, then exact check on all 120
    def exact_rows(q):
        S = sym_matrix(Qmat(q), D)
        Qp = Qmat(sigma(q))
        M = sp.kronecker_product(S.T, sp.eye(2)) - sp.kronecker_product(sp.eye(D + 1), Qp)
        return [[K.from_sympy(sp.nsimplify(sp.expand(x), [S5])) if False else K.from_sympy(sp.expand(x)) for x in row]
                for row in M.tolist()]
    rows = exact_rows(qs[gens[0]]) + exact_rows(qs[gens[1]])
    Mx = DomainMatrix(rows, (len(rows), 2 * (D + 1)), K)
    ns = Mx.nullspace()
    out["E1_dim_exact_d7"] = ns.shape[0]
    vec = list(ns.to_Matrix().row(0))
    C = sp.Matrix(2, D + 1, lambda a, k: vec[k * 2 + a])    # column-major vec
    # normalise: first nonzero coefficient = 1
    piv = next(x for x in C if x != 0)
    C = (C / piv).applyfunc(lambda x: sp.nsimplify(sp.radsimp(sp.expand(x))))
    P = [sp.expand(sum(C[a, k] * v1 ** k * v2 ** (D - k) for k in range(D + 1))) for a in range(2)]
    out["P"] = [str(p) for p in P]
    bad = 0
    for q in qs:
        S = sym_matrix(Qmat(q), D)
        R = C * S - Qmat(sigma(q)) * C
        if any(sp.simplify(sp.expand(x)) != 0 for x in R):
            bad += 1
    out["E1_exact_equivariance_failures_of_120"] = bad
    # E2: homogeneous resultant via the 14 x 14 Sylvester matrix, exact
    a = [C[0, k] for k in range(D, -1, -1)]   # coefficients of v1^7 .. v1^0 (times v2 powers)
    b = [C[1, k] for k in range(D, -1, -1)]
    Syl = sp.zeros(2 * D, 2 * D)
    for r in range(D):
        for k in range(D + 1):
            Syl[r, r + k] = a[k]
            Syl[D + r, r + k] = b[k]
    detK = DomainMatrix([[K.from_sympy(sp.expand(x)) for x in row] for row in Syl.tolist()], (2 * D, 2 * D), K).det()
    res = sp.nsimplify(sp.radsimp(sp.expand(K.to_sympy(detK))))
    out["E2_resultant"] = str(res)
    out["E2_resultant_nonzero"] = bool(res != 0)
    out["E2_resultant_abs_float"] = float(abs(complex(sp.N(res, 30))))
    # numerical P
    Cn = np.array([[complex(sp.N(C[a, k], 30)) for k in range(D + 1)] for a in range(2)])

    def Pnum(v):
        m = np.array([v[0] ** k * v[1] ** (D - k) for k in range(D + 1)])
        return Cn @ m

    def JPnum(v):
        J = np.zeros((2, 2), complex)
        for k in range(D + 1):
            d1 = k * v[0] ** (k - 1) * v[1] ** (D - k) if k else 0
            d2 = (D - k) * v[0] ** k * v[1] ** (D - k - 1) if D - k else 0
            J[:, 0] += Cn[:, k] * d1
            J[:, 1] += Cn[:, k] * d2
        return J
    rng = np.random.default_rng(20261212)
    # min |P| on S^3 (sampled), for scale
    smp = rng.normal(size=(200000, 4)); smp /= np.linalg.norm(smp, axis=1)[:, None]
    vs = smp[:, 0] + 1j * smp[:, 1], smp[:, 2] + 1j * smp[:, 3]
    mons = np.stack([vs[0] ** k * vs[1] ** (D - k) for k in range(D + 1)])
    Pn = Cn @ mons
    out["min_abs_P_on_S3_sampled"] = float(np.linalg.norm(Pn, axis=0).min())
    # E3b: preimages of three regular values
    pre = []
    for _ in range(3):
        y = rng.normal(size=4); y /= np.linalg.norm(y); y0 = np.array([y[0] + 1j * y[1], y[2] + 1j * y[3]])
        # v = (z, s z): P(1, s) parallel to y0  ->  P1(1,s) y0_2 - P2(1,s) y0_1 = 0 (degree <= 7 in s)
        # P_a(1, s) = sum_k C[a,k] s^(7-k)
        coeff = [Cn[0, k] * y0[1] - Cn[1, k] * y0[0] for k in range(D + 1)]   # coefficient of s^(7-k)
        roots = np.roots(coeff)
        sols = []
        for s in roots:
            w = np.array([Cn[a] @ np.array([s ** (D - k) for k in range(D + 1)]) for a in range(2)])
            lam = (w @ y0.conj())                       # w = lam * y0
            for r in range(D):
                z = (1 / lam) ** (1 / D) * np.exp(2j * np.pi * r / D)
                v = np.array([z, s * z]); v = v / np.linalg.norm(v)
                F = Pnum(v); F = F / np.linalg.norm(F)
                sols.append((v, float(np.linalg.norm(F - y0)), float(abs(np.linalg.det(JPnum(v))))))
        pts = np.array([np.concatenate([s[0].real, s[0].imag]) for s in sols])
        dmin = min(np.linalg.norm(pts[i] - pts[j]) for i in range(len(pts)) for j in range(i))
        pre.append(dict(count=len(sols), max_residual=max(s[1] for s in sols), min_abs_detJ=min(s[2] for s in sols),
                        min_separation=float(dmin), s_infinity_coeff=float(abs(coeff[0]))))
    out["E3b_preimages"] = pre
    # E3c: degree by integrating det[F, dF] over S^3 in Hopf coordinates

    def degree(Pf, JPf, n_eta=96, n_xi=192):
        xg, wg = np.polynomial.legendre.leggauss(n_eta)
        eta = (xg + 1) * np.pi / 4; weta = wg * np.pi / 4
        xi = np.arange(n_xi) * 2 * np.pi / n_xi; wxi = 2 * np.pi / n_xi
        num = den = 0.0
        for e, we in zip(eta, weta):
            X1, X2 = np.meshgrid(xi, xi, indexing="ij")
            V = np.stack([np.cos(e) * np.exp(1j * X1), np.sin(e) * np.exp(1j * X2)])      # (2, n, n)
            dV = [np.stack([-np.sin(e) * np.exp(1j * X1), np.cos(e) * np.exp(1j * X2)]),
                  np.stack([1j * np.cos(e) * np.exp(1j * X1), 0 * X2]),
                  np.stack([0 * X1, 1j * np.sin(e) * np.exp(1j * X2)])]
            Pv = Pf(V); J = JPf(V)
            nrm = np.linalg.norm(Pv, axis=0)
            F = Pv / nrm
            dF = []
            for dv in dV:
                dP = np.einsum("abij,bij->aij", J, dv)
                re = np.real(np.sum(Pv.conj() * dP, axis=0))
                dF.append(dP / nrm - Pv * re / nrm ** 3)

            def R4(x):
                return np.stack([x[0].real, x[0].imag, x[1].real, x[1].imag])
            Mf = np.stack([R4(F)] + [R4(x) for x in dF])            # (4 vectors, 4 comps, n, n)
            Mv = np.stack([R4(V)] + [R4(x) for x in dV])
            detf = np.linalg.det(np.moveaxis(Mf, (0, 1), (-1, -2)))
            detv = np.linalg.det(np.moveaxis(Mv, (0, 1), (-1, -2)))
            num += we * wxi ** 2 * detf.sum(); den += we * wxi ** 2 * detv.sum()
        return float(num / den)

    def Pgrid(V):
        return np.einsum("ak,kij->aij", Cn, np.stack([V[0] ** k * V[1] ** (D - k) for k in range(D + 1)]))

    def JPgrid(V):
        J = np.zeros((2, 2) + V.shape[1:], complex)
        for k in range(D + 1):
            if k:
                J[:, 0] += Cn[:, k, None, None] * (k * V[0] ** (k - 1) * V[1] ** (D - k))
            if D - k:
                J[:, 1] += Cn[:, k, None, None] * ((D - k) * V[0] ** k * V[1] ** (D - k - 1))
        return J
    out["E3c_degree_P"] = degree(Pgrid, JPgrid)
    out["E3c_degree_identity"] = degree(lambda V: V, lambda V: np.broadcast_to(np.eye(2)[:, :, None, None],
                                                                              (2, 2) + V.shape[1:]))
    # E4: equivariance of G on SU(2)

    def G(X):
        u = Pnum(X[:, 0]); u = u / np.linalg.norm(u)
        return np.array([[u[0], -u[1].conjugate()], [u[1], u[0].conjugate()]])
    worst = 0.0
    for _ in range(20):
        q = rng.normal(size=4); q /= np.linalg.norm(q); X = Qnum(q)
        for i in range(120):
            worst = max(worst, float(np.abs(G(Qnum(qn[i]) @ X) - Qnum(qpn[i]) @ G(X)).max()))
    out["E4_equivariance_max"] = worst
    g = out
    ok = dict(C_group=g["C_group_matches_code"] < 1e-12 and gens is not None,
              C_sigma=g["C_sigma_hom"] < 1e-12 and g["C_sigma_trace_vs_H1"] < 1e-12 and g["C_sigma_differs_from_2"] > 1,
              E1=all(dims[str(d)] == 0 for d in range(1, D)) and dims[str(D)] == 1 and g["E1_dim_exact_d7"] == 1
              and g["E1_exact_equivariance_failures_of_120"] == 0,
              E2=g["E2_resultant_nonzero"],
              E3=all(p["count"] == 49 and p["max_residual"] < 1e-9 and p["min_separation"] > 1e-6 for p in pre)
              and abs(g["E3c_degree_P"] - 49) < 1e-6 and abs(g["E3c_degree_identity"] - 1) < 1e-6,
              E4=worst < 1e-12)
    out.update(gates=ok, B7="pass" if all(ok.values()) else "fail", seconds=time.time() - t0)
    (HERE / "b7_closed_form.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("P",)}, indent=1))
    print("P =", out["P"])


if __name__ == "__main__":
    main()
