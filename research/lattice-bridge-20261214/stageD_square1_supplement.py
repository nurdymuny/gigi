"""Stage D, square 1, supplement: post hoc diagnostics, written after both level-1 results (stageD_square1.py and
stageD_square1_registered_enclosure.py) and committed before its own runs.

1. The error budget of the registered enclosures: the three terms of each reduced radius (rounding of the reduced
   products, the operator's own error, the block basis), the terms of the inertia radius at the certified endpoints, and
   the slope of the bordered matrix's smallest eigenvalue, which turns that radius into the enclosure half-width.
2. The angle, recomputed with every term computed. The first committed script carried a fixed allowance of 1e-12 for the
   bridge map's quadrature and rounding and for the rounding of the principal angles, without computing either. Here:
   the Gauss-Legendre error through the Bernstein ellipse (the integrand is entire), the eigendecomposition used for
   exp(tau Y) through its residual, the smooth vectors through their constraint residuals, the remaining arithmetic by a
   componentwise bound with generous constants, Wedin's theorem for the 18-dimensional image, the M1-orthogonal
   projection onto the block slice, and the sine of the largest angle computed directly (from the component of the pair
   outside the image) rather than from cosines near 1. An independent recomputation of the image (48 nodes, Hermitian
   eigensolver) is a cross-check.
3. Is the background a critical point of the lattice action at s = 1/2? The analytic gradient (cross-checked by central
   differences), its symmetry blocks and mirror parity, dS/ds, its size against the gradient at s = 0.35, and the
   coupling between the doublet and the gauge directions that a nonzero gradient produces.
Floating-point model: IEEE 754 for +, -, *, /, sqrt; library routines (exp, cos, sin, arccos, scipy's expm, LAPACK) are
checked a posteriori where a residual exists (eigendecompositions, unitarity) and otherwise assumed accurate to 64 ulp.
usage: python research/lattice-bridge-20261214/stageD_square1_supplement.py OUT.json LEVEL
"""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import scipy.linalg as sla
import scipy.sparse as sp
from scipy.spatial import ConvexHull

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stageD_square1 as D     # noqa: E402  (unchanged helpers; also puts lattice.py on the path)
import stageB_measure as SB    # noqa: E402
import smooth_round as SR      # noqa: E402
import identify as ID          # noqa: E402
import lattice as SQ3          # noqa: E402

S = D.S
UR = D.UR
gam = D.gam
nb = D.norm2_bound


# ------------------------------------------------------------------ 1. the registered pipeline, with its budget terms
def pipeline(C, bg, level, log):
    content = (json.load(open(HERE / "lattice_content.json")) if level == 0 else json.load(open(HERE / "stageB_complex.json"))["content"])
    mL, mG = content["link"]["3x3"], content["gauge"].get("3x3", 0)
    pts, _ = D.exact_points(C)
    hull = ConvexHull(C.P)
    tets = [tuple(sorted(int(v) for v in s)) for s in hull.simplices]
    lab_e, lab_t = D.orbits(C, "e"), D.orbits(C, "t")
    dev_s1 = dev_s2 = 0.0
    for o in np.unique(lab_e):
        mem = np.where(lab_e == o)[0]; e = C.edges[mem[0]]
        st = D.stars_iv(pts, [t for t in tets if e[0] in t and e[1] in t], e, None)["star1"]
        dev_s1 = max(dev_s1, float(np.abs(C.star1[mem] - D.mid(st)).max()) + D.rad(st))
    for o in np.unique(lab_t):
        mem = np.where(lab_t == o)[0]; f = C.tris[mem[0]]
        st = D.stars_iv(pts, [t for t in tets if set(f) <= set(t)], None, f)["star2"]
        dev_s2 = max(dev_s2, float(np.abs(C.star2[mem] - D.mid(st)).max()) + D.rad(st))
    dev_U = 1e-15                                                       # as in stageD_square1_registered_enclosure.py
    H = C.hessian(bg); G = C.gauge_map(bg); M1 = C.M1; w = C.w
    Habs = D.hessian_abs(C, bg, np.abs(w)); H1 = D.hessian_abs(C, bg, np.ones_like(w))
    EH = (gam(64) + 3 * 2 * 2 * dev_U * 4) * Habs + (4 * dev_s2) * H1
    dH = nb(EH) + gam(4) * nb(Habs)
    dG = (8 * dev_U + gam(16)) * math.sqrt(6) + gam(4); dM = dev_s1
    Hn = nb(abs(H)); Gn = nb(abs(G))
    rng = np.random.default_rng(7)                                      # the registered script's draws, in its order
    m = 9 * mL
    X = rng.standard_normal((3 * C.nE, m + 6))
    Y = C.apply_proj("L", "3", C.apply_proj("R", "3", X, bg["adU"]), bg["adU"])
    Uq_, _, _ = np.linalg.svd(Y, full_matrices=False)
    V = Uq_[:, :m]
    rV = float(np.linalg.norm(V - C.apply_proj("L", "3", C.apply_proj("R", "3", V, bg["adU"]), bg["adU"]), 2))
    dV = rV + 2 * (2 * 9 * (8 * dev_U + gam(32)) + 2 * gam(240))
    gm = 9 * mG
    Xs = rng.standard_normal((3 * C.n, gm + 6))
    Us_, _, _ = np.linalg.svd(D.site_proj(C, "L", "3", D.site_proj(C, "R", "3", Xs)), full_matrices=False)
    Wb = Us_[:, :gm]
    rW = float(np.linalg.norm(Wb - D.site_proj(C, "L", "3", D.site_proj(C, "R", "3", Wb)), 2))
    dW = rW + 2 * (2 * 9 * gam(32) + 2 * gam(240))
    MV = M1[:, None] * V
    A, gA = D.chunked_tdot(V, H @ V); Bm, gB = D.chunked_tdot(V, MV); Cr, gC = D.chunked_tdot(Wb, G.T @ MV)
    A = 0.5 * (A + A.T); Bm = 0.5 * (Bm + Bm.T)
    absV = np.abs(V)
    AbsA, _ = D.chunked_tdot(absV, abs(H) @ absV)
    AbsB, _ = D.chunked_tdot(absV, M1[:, None] * absV)
    AbsC, _ = D.chunked_tdot(np.abs(Wb), abs(G.T) @ (M1[:, None] * absV))
    Hex = Hn + dH
    tA = dict(reduced_product_rounding=(gA + gam(48)) * nb(AbsA) * 1.01, operator=dH,
              block_basis=2.0 * Hex * (math.sqrt(2) * dV) * 1.01)
    tB = dict(reduced_product_rounding=gB * nb(AbsB) * 1.01, operator=dM,
              block_basis=2.0 * float(M1.max() + dM) * (math.sqrt(2) * dV) * 1.01)
    tC = dict(reduced_product_rounding=gC * nb(AbsC) * 1.01, operator=(dG * float(M1.max()) + Gn * dM),
              block_basis=2.0 * (Gn + dG) * float(M1.max() + dM) * math.sqrt(2) * (dV + dW) * 1.01)
    eA, eB, eC = sum(tA.values()), sum(tB.values()), sum(tC.values())
    log(f"eA = {eA:.2e}: " + ", ".join(f"{k} {v:.2e}" for k, v in tA.items()))
    log(f"eB = {eB:.2e}: " + ", ".join(f"{k} {v:.2e}" for k, v in tB.items()))
    log(f"eC = {eC:.2e}: " + ", ".join(f"{k} {v:.2e}" for k, v in tC.items()))
    log(f"inputs: |*1| dev {dev_s1:.1e}, |*2| dev {dev_s2:.1e}; ||dH|| {dH:.1e}, ||dG|| {dG:.1e}; dV {dV:.1e}, dW {dW:.1e}; "
        f"||H|| <= {Hn:.2f}, ||AbsA|| <= {nb(AbsA):.3e}, gA {gA:.2e}")
    sC = np.linalg.svd(Cr, compute_uv=False)
    assert sC[-1] > 10 * eC
    _, _, VtA = np.linalg.svd(Cr, full_matrices=True)
    Z = VtA[gm:].T
    lam, Uv = sla.eigh(Z.T @ A @ Z, Z.T @ Bm @ Z)
    return dict(H=H, G=G, M1=M1, V=V, Wb=Wb, A=A, Bm=Bm, Cr=Cr, Z=Z, lam=lam, Uv=Uv, gm=gm, eA=eA, eB=eB, eC=eC,
                tA=tA, tB=tB, tC=tC, dH=dH, dG=dG, dM=dM, dV=dV, dW=dW, Hn=Hn, Gn=Gn, Hex=Hex, sC=sC)


def count_detail(P, sigma):
    A, Bm, Cr, gm = P["A"], P["Bm"], P["Cr"], P["gm"]
    K = np.block([[A - sigma * Bm, Cr.T], [Cr, np.zeros((gm, gm))]])
    mu, Q = np.linalg.eigh(K)
    R = K @ Q - Q * mu
    nK = nb(np.abs(K))
    eR = nb(np.abs(R)) + gam(len(K) + 2) * nK * float(np.abs(Q).sum(0).max())
    eO = float(np.abs(Q.T @ Q - np.eye(len(K))).max()) * len(K)
    solver = (eR + nK * eO) * (1 + eO)
    terms = dict(solver=solver, eA=P["eA"], sigma_eB=abs(sigma) * P["eB"], two_eC=2 * P["eC"])
    radius = sum(terms.values())
    return dict(sigma=sigma, count=int((mu < 0).sum()) - gm, certified=bool(float(np.abs(mu).min()) > radius),
                min_abs_eig=float(np.abs(mu).min()), radius=radius, terms=terms)


# ------------------------------------------------------------------ 2. the transported subspace and its error
def image_fields(C, s, j, vecs, bg, nodes=24, how="eig", absmode=False):
    """SB.image's fields before the SVD (how='eig' is SB.image's own route); absmode: every factor replaced by |.|."""
    from scipy.linalg import expm
    d = j + 1
    rho = SR.S.spin_rep(j)
    pis = np.array([expm(sum(z * rho[a] for a, z in enumerate(ID.frame_log(V_)))) for V_ in C.Vm])
    xg, wg = np.polynomial.legendre.leggauss(nodes)
    taus, wts = 0.5 * (xg + 1), 0.5 * wg
    th, u = bg["th"], bg["u"]
    Ya = np.array([SQ3.coords(th[e] * u[e]) / 2.0 for e in range(C.nE)])
    gens = np.einsum("ea,amn->emn", Ya, np.array(rho))
    if how == "eig":
        mu, Wv = np.linalg.eig(gens); Winv = np.linalg.inv(Wv)
    else:                                                               # i*gens is Hermitian
        lam_, Wv = np.linalg.eigh(1j * gens); mu = -1j * lam_; Winv = np.conj(np.transpose(Wv, (0, 2, 1)))
    f = np.abs if absmode else (lambda z: z)
    ex = np.exp(np.einsum("t,ek->tek", taus, mu))
    rows = np.einsum("emk,tek,ekn->etmn", f(Wv), f(ex), f(Winv))
    xs = np.array([e[0] for e in C.edges])
    rows = np.einsum("eab,etbc->etac", f(pis[xs]), rows)
    Ut = np.cos(s * np.outer(th, taus))[..., None, None] * SB.I2 + np.sin(s * np.outer(th, taus))[..., None, None] * u[:, None]
    Ads = f(SB.ad_batch(Ut))
    fields = []
    for v in vecs.T:
        wv = f(v.reshape(3, 3, d))
        for mp in range(d):
            b = np.einsum("etm,icm->etic", rows[:, :, mp, :], wv)
            B = np.einsum("ei,etic->etc", f(Ya), b)
            X = np.einsum("t,etab,etb->ea", wts, Ads, B).reshape(-1)
            if absmode:
                fields.append(np.abs(X)); fields.append(np.abs(X))
            else:
                fields.append(X.real); fields.append(X.imag)
    return np.column_stack(fields), dict(gens=gens, mu=mu, Wv=Wv, Winv=Winv, Ya=Ya, th=th, pis=pis, rho=rho)


def smooth_block_distance(vecs):
    """Distance of span(vecs) to the exact smooth (2,1) slice block, from the builder's own constraints."""
    bg_s = SR.background_family(1.0, 2 * S, 2 * S)
    Hs, Gs = SR.hessian_and_gauge(bg_s, 2)
    T, _ = SR.right_generators(2, (1, 1, 1))
    Tsum = sum(Ta @ Ta for Ta in T)
    cw, cv = np.linalg.eigh(Tsum)
    rr = 2.0                                                            # r(r+1) for r = 1
    cas_res = float(np.linalg.norm(Tsum @ vecs - rr * vecs, 2)) + gam(len(Tsum) + 2) * nb(np.abs(Tsum)) * math.sqrt(vecs.shape[1])
    gap_c = float(np.abs(cw[np.abs(cw - rr) > 1e-6] - rr).min()) - 1e-9
    gau_res = float(np.linalg.norm(Gs.conj().T @ vecs, 2)) + gam(len(Tsum) + 2) * nb(np.abs(Gs)) * math.sqrt(vecs.shape[1])
    Q = cv[:, np.abs(cw - rr) < 1e-6]
    svq = np.linalg.svd(Q.conj().T @ Gs, compute_uv=False)
    smin = float(svq[svq > 1e-10 * svq[0]].min()) * (1 - 1e-6)
    orth = float(np.linalg.norm(vecs.conj().T @ vecs - np.eye(vecs.shape[1]), 2))
    d_vec = cas_res / gap_c + (gau_res + nb(np.abs(Gs)) * cas_res / gap_c) / smin      # per unit vector, 2-norm
    sin_sm = (d_vec * math.sqrt(vecs.shape[1]) + orth) * 1.01
    return dict(casimir_residual=cas_res, casimir_gap=gap_c, gauge_residual=gau_res, gauge_smin=smin,
                orthonormality=orth, sin_to_exact=sin_sm)


def image_error(C, bg, vecs, Mt, aux, Mabs, N, log):
    j, d = 2, 3
    gens, mu, Wv, Winv, Ya, th, pis, rho = (aux[k] for k in ("gens", "mu", "Wv", "Winv", "Ya", "th", "pis", "rho"))
    nf = Mt.shape[1]
    Yn = np.linalg.norm(Ya, axis=1) * (1 + 1e-12)
    # (i) quadrature. f_e(tau) = Ad(U(tau)) B(tau) is entire; for complex tau, |f_e| <= |Ya_e| |w|_F exp(a_e |Im tau|),
    # a_e = 2 s theta_e + ||Y_e||_2 (Ad(exp(s theta tau u)) and exp(tau Y) with skew-Hermitian generators; pi_j unitary).
    # Chebyshev coefficients |c_k| <= 2 M rho^-k on the Bernstein ellipse E_rho; Gauss with N nodes is exact to degree
    # 2N - 1, and |I(T_k) - I_N(T_k)| <= 2 + 2/(k^2 - 1), so the error on [-1, 1] is <= 4 M (1 + 1/(4N^2 - 1)) rho^(1-2N)
    # / (rho - 1); on [0, 1] half of that, with |Im tau| <= (rho - 1/rho)/4.
    a = (2 * S * th + np.linalg.norm(gens, axis=(1, 2))) * (1 + 1e-12)
    best = None
    for r_ in [1.5, 2, 3, 5, 8, 12, 20, 30, 50, 80, 120, 200, 300, 500, 800]:
        Mz = Yn * np.exp(a * (r_ - 1 / r_) / 4)
        per_edge = math.sqrt(3) * 0.5 * 4 * Mz * (1 + 1 / (4 * N * N - 1)) * r_ ** (1 - 2 * N) / (r_ - 1)
        tot = float(np.sqrt((per_edge ** 2).sum()))
        if best is None or tot < best[1]:
            best = (r_, tot)
    quad = best[1]                                                      # per field (unit smooth vector)
    # (ii) exp(tau Y) through the computed eigendecomposition: residuals R = Y W - W diag(mu), P = W Winv - I
    R = np.einsum("emn,enk->emk", gens, Wv) - Wv * mu[:, None, :]
    aR = gam(2 * d + 2) * (np.einsum("emn,enk->emk", np.abs(gens), np.abs(Wv)) + np.abs(Wv) * np.abs(mu)[:, None, :])
    nR = np.linalg.norm(R, axis=(1, 2)) + np.linalg.norm(aR, axis=(1, 2))
    Pm = np.einsum("emk,ekn->emn", Wv, Winv) - np.eye(d)
    aP = gam(d + 2) * (np.einsum("emk,ekn->emn", np.abs(Wv), np.abs(Winv)) + np.eye(d))
    nP = np.linalg.norm(Pm, axis=(1, 2)) + np.linalg.norm(aP, axis=(1, 2))
    assert nP.max() < 0.5
    nW = np.linalg.norm(Wv, axis=(1, 2)) * (1 + 1e-12); nWi = np.linalg.norm(Winv, axis=(1, 2)) * (1 + 1e-12)
    delta = nR * nWi / (1 - nP)
    E_eig = delta * np.exp(delta) + nW * np.exp(np.abs(mu.real).max(axis=1)) * nWi * nP / (1 - nP)
    rhoF = np.array([np.linalg.norm(r) for r in rho])
    dgen = 64 * UR * (np.abs(Ya) @ rhoF) * 2                            # Y_e's inputs (theta, u, rho) at 64 ulp
    E_in = dgen * np.exp(dgen)
    unit = float(np.abs(np.einsum("eba,ebc->eac", pis.conj(), pis) - np.eye(d)).max())
    E_pi = 64 * UR * math.sqrt(d) + unit                                # pi_j(x): 64 ulp normwise, plus its unitarity defect
    expo = float(np.sqrt(((Yn * (E_eig + E_in + E_pi)) ** 2).sum()))   # per field
    # (iii) remaining arithmetic, componentwise: at most ~50 operations per term plus library calls -> gamma_400 |.|
    arith = gam(400) * float(np.linalg.norm(Mabs))
    # (iv) the smooth vectors themselves
    sm = smooth_block_distance(vecs)
    tnorm = float(np.sqrt((Yn ** 2).sum()))                             # ||field(v)|| <= ||Ya||_F ||v||
    smooth = tnorm * sm["sin_to_exact"]
    dM_F = math.sqrt(nf) * (quad + expo + smooth) + arith
    log(f"image error: quadrature {quad:.1e}/field (rho = {best[0]}), exp(tau Y) {expo:.1e}/field (max eig residual "
        f"{float(nR.max()):.1e}, pi_j unitarity {unit:.1e}), smooth vectors {smooth:.1e}/field (sin {sm['sin_to_exact']:.1e}), "
        f"arithmetic {arith:.1e}; ||dM||_F <= {dM_F:.2e}")
    return dict(quadrature_per_field=quad, bernstein_rho=best[0], exp_per_field=expo, eig_residual_max=float(nR.max()),
                pi_unitarity=unit, smooth=sm, smooth_per_field=smooth, arithmetic=arith, dM_F=dM_F)


def m1_orthonormal(X, M1):
    Gm = X.T @ (M1[:, None] * X)
    ev, evec = np.linalg.eigh(Gm)
    return X @ evec @ np.diag(ev ** -0.5) @ evec.T


def angle(C, bg, P, encl_reg, log):
    H, G, M1, V, Z, Uv, lam = P["H"], P["G"], P["M1"], P["V"], P["Z"], P["Uv"], P["lam"]
    kap = float(M1.max() / M1.min())
    grp = [g for g in ID.smooth_groups(S, (1, 1, 1)) if g["j"] == 2 and abs(g["r"] - 1) < 1e-9][0]
    vecs = grp["vecs"]
    N = 24
    Mt, aux = image_fields(C, S, 2, vecs, bg, nodes=N, how="eig")
    Mabs, _ = image_fields(C, S, 2, vecs, bg, nodes=N, how="eig", absmode=True)
    err = image_error(C, bg, vecs, Mt, aux, Mabs, N, log)
    Uu, sv, _ = np.linalg.svd(Mt, full_matrices=False)
    rank = int((sv > 1e-8 * sv[0]).sum())
    assert rank == 18, rank
    TE = Uu[:, :18]
    T0 = SB.image(C, S, 2, vecs, bg)                                    # SB.image itself, as used by stageD_square1.py
    same = float(np.linalg.norm(T0 - TE @ (TE.T @ T0), 2))
    dMn = err["dM_F"]
    wedin_den = float(sv[17] - sv[18] - dMn)
    sin_E = dMn / wedin_den
    sin_M1 = math.sqrt(kap) * sin_E
    # cross-check: 48 nodes and the Hermitian eigensolver
    Mt2, _ = image_fields(C, S, 2, vecs, bg, nodes=48, how="eigh")
    U2, sv2, _ = np.linalg.svd(Mt2, full_matrices=False)
    T2 = U2[:, :18]
    xcheck = float(np.linalg.norm(T2 - TE @ (TE.T @ T2), 2))
    # projection onto the computed block slice, M1-orthogonally
    Zf = V @ Z
    BZ = Zf.T @ (M1[:, None] * Zf)
    TM = m1_orthonormal(TE, M1)
    Ts = Zf @ np.linalg.solve(BZ, Zf.T @ (M1[:, None] * TM))
    cos2 = np.linalg.eigvalsh(Ts.T @ (M1[:, None] * Ts))
    smin = math.sqrt(float(cos2.min()))
    sin_proj = sin_M1 / (smin - sin_M1)
    dZ = P["eC"] / float(P["sC"][-1])
    sin_slice = 2 * (P["dV"] + dZ) * math.sqrt(kap) / smin
    sin_metric = 2 * P["dM"] / float(M1.min())                         # exact M1 vs its double copy, relative
    Tq = m1_orthonormal(Ts, M1)
    # the computed pair, M1-orthonormal per line (as in stageD_square1.py)
    full = V @ (Z @ Uv[:, :18])
    Xp = np.hstack([m1_orthonormal(full[:, 9 * k:9 * (k + 1)], M1) for k in range(2)])
    # the sine directly: the M1-norm of the part of the pair outside span(Tq)
    Ct = Tq.T @ (M1[:, None] * Xp)
    R = Xp - Tq @ Ct
    sq = np.sqrt(M1)[:, None]
    sin_direct = float(np.linalg.norm(sq * R, 2))
    n = len(M1)
    rndC = gam(n + 2) * (np.abs(Tq).T @ (M1[:, None] * np.abs(Xp)))
    rndR = gam(20) * (np.abs(Xp) + np.abs(Tq) @ np.abs(Ct)) + np.abs(Tq) @ rndC
    eps_rnd = float(np.linalg.norm(sq * rndR, 2)) + gam(n + 2) * sin_direct
    EX = float(np.linalg.norm(Xp.T @ (M1[:, None] * Xp) - np.eye(18), 2)) + gam(n + 2) * float(np.linalg.norm(np.abs(Xp).T @ (M1[:, None] * np.abs(Xp)), 2))
    ET = float(np.linalg.norm(Tq.T @ (M1[:, None] * Tq) - np.eye(18), 2)) + gam(n + 2) * float(np.linalg.norm(np.abs(Tq).T @ (M1[:, None] * np.abs(Tq)), 2))
    eps_direct = eps_rnd + 2.1 * EX + 2.1 * ET
    sv_c = np.linalg.svd(Ct, compute_uv=False)
    sin_from_cos = math.sqrt(max(0.0, 1 - float(sv_c.min()) ** 2))
    # the computed pair against the exact pair (Davis-Kahan, as in stageD_square1.py, with the registered enclosures)
    GMG = (G.T @ sp.diags(M1) @ G).toarray()
    ev_GMG = np.linalg.eigvalsh(GMG)
    lmin_GMG = 0.5 * float(ev_GMG.min())
    radii = []
    for k in range(2):
        Xk = Xp[:, 9 * k:9 * (k + 1)]
        Theta = Xk.T @ (H @ Xk); Theta = 0.5 * (Theta + Theta.T)
        thv = np.linalg.eigvalsh(Theta)
        Rk = H @ Xk - (M1[:, None] * Xk) @ Theta
        eta = float(np.linalg.norm(Rk / sq, 2))
        absR = abs(H) @ np.abs(Xk) + (M1[:, None] * np.abs(Xk)) @ np.abs(Theta)
        eta_rnd = gam(64) * float(np.linalg.norm(absR / sq, 2))
        orth = float(np.abs(Xk.T @ (M1[:, None] * Xk) - np.eye(9)).max()) * 9
        slice_res = float(np.linalg.norm(G.T @ (M1[:, None] * Xk), 2))
        Xn2 = 1.0 / math.sqrt(float(M1.min()))
        slice_res += (P["dG"] * float(M1.max()) + P["Gn"] * P["dM"]) * Xn2 * 3
        dX = math.sqrt(2) * P["dV"] * math.sqrt(float(M1.max())) * Xn2 + slice_res / math.sqrt(lmin_GMG)
        rad = (eta + eta_rnd + P["dH"] / float(M1.min()) * 1.01 + (abs(thv).max() * P["dM"] / float(M1.min()))
               + 2 * dX * (P["Hex"] / float(M1.min()) + abs(thv).max()) + gam(64) * abs(thv).max()) * (1 + orth) * 1.01
        radii.append(rad)
    gap_pair = 79.0 - encl_reg[1][1]
    sin_pair = max(radii) * math.sqrt(2) / gap_pair
    bound = sin_direct + eps_direct + sin_pair + sin_proj + sin_slice + sin_metric
    log(f"angle: sin_max directly {sin_direct:.9f} (+- {eps_direct:.1e}); from cosines {sin_from_cos:.9f}; "
        f"pair vs exact {sin_pair:.2e}; image (Wedin, M1, projection) {sin_proj:.2e}; block/slice {sin_slice:.2e}; "
        f"metric {sin_metric:.1e}; certified bound {bound:.6f}")
    log(f"image: sigma_18 {sv[17]:.4e}, sigma_19 {sv[18]:.2e}; M1 cond {kap:.1f}; slice cosine min {smin:.9f}; "
        f"cross-check (48 nodes, Hermitian route) sin {xcheck:.1e}; same span as SB.image: sin {same:.1e}")
    return dict(sin_direct=sin_direct, eps_direct=eps_direct, eps_round=eps_rnd, EX=EX, ET=ET, sin_from_cosines=sin_from_cos,
                sin_pair=sin_pair, pair_radii=radii, sin_image_euclid=sin_E, sin_image_M1=sin_M1, slice_cos_min=smin,
                sin_image_projected=sin_proj, sin_block_slice=sin_slice, sin_metric=sin_metric, bound=bound, sigma18=float(sv[17]),
                sigma19=float(sv[18]), m1_cond=kap, crosscheck_sin=xcheck, same_as_SB_image_sin=same, image_error=err)


# ------------------------------------------------------------------ 3. is the background critical?
def gradient(C, bg):
    U = bg["U"]
    tri = np.array(C.tris)
    slots, V0, D1 = [], [], []
    for (a, b) in ((0, 1), (1, 2), (2, 0)):
        ia, ib = tri[:, a], tri[:, b]
        fwd = ia < ib
        lo_, hi_ = np.where(fwd, ia, ib), np.where(fwd, ib, ia)
        e = np.array([C.eid[(int(p), int(q))] for p, q in zip(lo_, hi_)])
        slots.append(e)
        Us = U[e]; Ud = np.conj(np.transpose(Us, (0, 2, 1)))
        V0.append(np.where(fwd[:, None, None], Us, Ud))
        D1.append(np.stack([np.where(fwd[:, None, None], np.einsum("ab,tbc->tac", SB.TAU[i], Us),
                                     -np.einsum("tab,bc->tac", Ud, SB.TAU[i])) for i in range(3)], 1))
    tr = [np.einsum("tiab,tbc,tca->ti", D1[0], V0[1], V0[2]), np.einsum("tab,tibc,tca->ti", V0[0], D1[1], V0[2]),
          np.einsum("tab,tbc,tica->ti", V0[0], V0[1], D1[2])]
    g = np.zeros(3 * C.nE)
    for k in range(3):
        idx = (3 * slots[k][:, None] + np.arange(3)[None, :]).ravel()
        np.add.at(g, idx, (-(C.w[:, None] / 2) * tr[k].real).ravel())
    return g


def criticality(C, bg, P, log):
    M1 = P["M1"]
    g = gradient(C, bg)
    gn = lambda v: float(np.sqrt((v ** 2 / M1).sum()))                 # noqa: E731  (a covector: M1^-1 norm)
    rng = np.random.default_rng(11)
    B1 = C.apply_proj("L", "1", C.apply_proj("R", "1", rng.standard_normal((3 * C.nE, 12)), bg["adU"]), bg["adU"])
    Ub, sb, _ = np.linalg.svd(B1, full_matrices=False)
    k1 = int((sb > 1e-8 * sb[0]).sum())
    B1 = Ub[:, :k1]
    Mir = D.mirror_matrix(C, bg)
    mev = np.linalg.eigvalsh(0.5 * (B1.T @ (Mir @ B1) + (B1.T @ (Mir @ B1)).T))
    n_even, n_odd = int((mev > 0.5).sum()), int((mev < -0.5).sum())
    P11g = C.apply_proj("L", "1", C.apply_proj("R", "1", g[:, None], bg["adU"]), bg["adU"]).ravel()
    P33g = C.apply_proj("L", "3", C.apply_proj("R", "3", g[:, None], bg["adU"]), bg["adU"]).ravel()
    odd = 0.5 * (g - Mir @ g)
    xs = np.array([SQ3.coords(bg["th"][e] * bg["u"][e]) for e in range(C.nE)]).ravel()   # d/ds of U_s, as a link field
    dSds = float(g @ xs)
    # central differences (Richardson) along a unit direction in the invariant block and along a random direction
    fd = []
    for X in (B1 @ rng.standard_normal(k1), rng.standard_normal(3 * C.nE)):
        X = X / np.linalg.norm(X)
        Dd = lambda e: (C.action(bg, e * X) - C.action(bg, -e * X)) / (2 * e)   # noqa: E731
        ep = 1e-3
        fd.append(dict(analytic=float(g @ X), richardson=(4 * Dd(ep) - Dd(2 * ep)) / 3))
    bg35 = C.background(0.35)
    g35 = gradient(C, bg35)
    xs35 = np.array([SQ3.coords(bg35["th"][e] * bg35["u"][e]) for e in range(C.nE)]).ravel()
    out = dict(grad_norm=gn(g), grad_norm_s035=gn(g35), ratio_to_s035=gn(g) / gn(g35), dS_ds=dSds,
               dS_ds_s035=float(g35 @ xs35), invariant_block_dim=k1, mirror_even=n_even, mirror_odd=n_odd,
               frac_in_1x1=gn(P11g) / max(gn(g), 1e-300), frac_in_3x3=gn(P33g) / max(gn(g), 1e-300),
               frac_mirror_odd=gn(odd) / max(gn(g), 1e-300), fd_checks=fd)
    log(f"gradient at s = 1/2: ||g||_M1^-1 = {out['grad_norm']:.3e} (at s = 0.35: {out['grad_norm_s035']:.3e}; ratio "
        f"{out['ratio_to_s035']:.2e}); dS/ds = {dSds:.1e} (at 0.35: {out['dS_ds_s035']:.3e})")
    log(f"  invariant (1x1) link block: {k1} dims, mirror-even {n_even}, odd {n_odd}; share of g in 1x1 {out['frac_in_1x1']:.6f}, "
        f"in 3x3 {out['frac_in_3x3']:.1e}, mirror-odd part {out['frac_mirror_odd']:.1e}")
    log("  finite differences: " + "; ".join(f"analytic {c['analytic']:+.10e} vs Richardson {c['richardson']:+.10e}" for c in fd))
    # the coupling of the doublet to the gauge directions
    H, G = P["H"], P["G"]
    full = P["V"] @ (P["Z"] @ P["Uv"][:, :18])
    lam = P["lam"]
    Xp = np.hstack([m1_orthonormal(full[:, 9 * k:9 * (k + 1)], M1) for k in range(2)])
    th = np.concatenate([np.full(9, lam[0:9].mean()), np.full(9, lam[9:18].mean())])
    r = H @ Xp - (M1[:, None] * Xp) * th
    GMG = (G.T @ sp.diags(M1) @ G).toarray()
    y = np.linalg.solve(GMG, G.T @ r)
    cpl = M1[:, None] * (G @ y)
    sq = np.sqrt(M1)[:, None]
    coupling = float(np.linalg.norm(cpl / sq, 2))
    rest = float(np.linalg.norm((r - cpl) / sq, 2))
    split = float(lam[9:18].mean() - lam[0:9].mean())
    out.update(coupling=coupling, slice_residual=rest, split=split, coupling_over_split=coupling / split)
    log(f"  doublet-gauge coupling {coupling:.3e} (slice residual {rest:.1e}); coupling / split = {coupling / split:.4f}")
    return out


def main(out, level):
    t0 = time.time()
    log = lambda m: print(f"[{time.time() - t0:7.1f}s] {m}", flush=True)   # noqa: E731
    C = SB.Complex(level)
    bg = C.background(S)
    log(f"level {level}: {C.n} points, {C.nE} links")
    P = pipeline(C, bg, level, log)
    lam = P["lam"]
    rho = [float(lam[0:9].mean()), float(lam[9:18].mean())]
    grid = [10.0 ** (-k / 4) for k in range(8, 52)]
    want = [(rho[0], 0, 9), (rho[1], 9, 18)]
    budget = []
    encl = []
    for (r, below, above) in want:
        best, first_fail = None, None
        for eta in grid:
            cl, ch = count_detail(P, r - eta), count_detail(P, r + eta)
            ok = cl["certified"] and ch["certified"] and cl["count"] == below and ch["count"] == above
            if ok:
                best = (eta, cl, ch)
            elif best is not None and first_fail is None:
                first_fail = (eta, cl, ch)
        eta, cl, ch = best
        encl.append([r - eta, r + eta])
        slope = count_detail(P, r + 1e-6)["min_abs_eig"] / 1e-6
        row = dict(rho=r, eta=eta, endpoints=[cl, ch], slope=slope, eta_predicted=ch["radius"] / slope,
                   next_smaller=dict(eta=first_fail[0], min_abs_eig=[first_fail[1]["min_abs_eig"], first_fail[2]["min_abs_eig"]],
                                     radius=[first_fail[1]["radius"], first_fail[2]["radius"]]) if first_fail else None)
        budget.append(row)
        t = ch["terms"]
        log(f"line at {r:.12f}: eta {eta:.2e}; radius at the upper endpoint {ch['radius']:.2e} = solver {t['solver']:.1e} + eA "
            f"{t['eA']:.2e} + sigma eB {t['sigma_eB']:.1e} + 2 eC {t['two_eC']:.1e}; min|eig K| there {ch['min_abs_eig']:.2e}; "
            f"slope {slope:.4e} -> radius/slope {ch['radius'] / slope:.2e}"
            + (f"; at eta {first_fail[0]:.2e}: min|eig| {min(first_fail[1]['min_abs_eig'], first_fail[2]['min_abs_eig']):.2e} "
               f"vs radius {first_fail[2]['radius']:.2e}" if first_fail else ""))
    ang = angle(C, bg, P, encl, log)
    crit = criticality(C, bg, P, log)
    res = dict(level=level, s=S, eA_terms=P["tA"], eB_terms=P["tB"], eC_terms=P["tC"], eA=P["eA"], eB=P["eB"], eC=P["eC"],
               enclosure_budget=budget, enclosures=encl, angle=ang, criticality=crit, seconds=time.time() - t0)
    json.dump(res, open(out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
