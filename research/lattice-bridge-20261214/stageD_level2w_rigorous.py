"""Rigorous replay of sweep step 0 (the 3x3 midpoint doublet on V2w: stageD_level2.py, receipt stageD_level2w.json at
7ed69539).

Step 0's certificate has two gaps, both in floating-point bookkeeping.
1. The sign test, stageD_square1_supplement.count_detail. Its rounding allowance is not a bound as written:
   - it omits the rounding of Q * mu;
   - it scales the rounding of K @ Q by a column sum of |Q| where a 2-norm bound is needed;
   - it takes ||Q^T Q - I|| from a floating product without that product's rounding.
2. The weight-basis distance dV, from stageD_level2.weight_basis:
   - it takes ||V^T V - I|| (a sum over 293,040 rows) from a floating product without its rounding;
   - it takes the residual ||V - P(V)|| from a floating evaluation without its rounding;
   - it takes that residual's 2-norm from a floating SVD rather than an upper bound.

This replay closes both and changes nothing else.
1. Every count, including the parity-sector counts, goes through routeB_newchart.verified_inertia, the test of the
   replacement-chart certificate. It includes the rounding of forming A - sigma B. Each reduced mass is checked positive
   definite with the same test.
2. dV is recomputed from rigorous pieces, on the same V (same seed, same projection).

The multiplicities (369 link and 52 gauge copies) are the review's interval character ranks for this block. They are
conditional on the exact group action, as in the review.

The basis distance. Suppose o >= ||V^T V - I||_2, r >= ||(I - P)V||_2 for the exact weight projector P of rank m, and
o, r < 1/2. Then PV has rank m, so its polar factor Q is an orthonormal basis of the weight space, and
||V - Q|| <= ||(I - P)V|| + ||(PV)^T PV - I|| <= r + o + r^2.
- o: V^T V summed in row chunks (stageD_square1.chunked_tdot), plus that sum's rounding (its gamma factor times
  |V|^T |V|) and the rounding of subtracting I. The 2-norms come from stageD_square1.norm2_bound, inflated for the
  rounding of its own row and column sums.
- r is the sum of three terms:
  - the norm2_bound of the floating residual V - fl(P~ V);
  - the rounding of evaluating P~ V. Each pass is a 120-term sum of at most two 3x3 products per term, so it is bounded
    by gamma_130 times the absolute sum, with the operators bounded by Frobenius norms and the first pass's error carried
    through the second pass;
  - ||(P~ - P) V|| <= dP ||V||, with dP from stageD_level2.wproj_error.

Every bound is inflated by 1e-9 relatively. A sign counts as certified only with a margin above 1 + 1e-9. That covers the
relative rounding (below 1e-10) of the row and column sums inside the norm bounds used upstream.
usage: python3.11 stageD_level2w_rigorous.py OUT.json
"""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import routeB_newchart as NC                # noqa: E402
import stageD_level2 as SD2                 # noqa: E402
import stageD_square1 as D                  # noqa: E402

UR = 2.0 ** -53
SAFE = 1e-9
gam = D.gam
MASS, BASES, LAST_BG = {}, [], [None]


def nb_rig(E):
    """norm2_bound, inflated for the rounding of its own row and column sums."""
    return D.norm2_bound(E) * (1 + 2 * gam(max(E.shape) + 2))


def frob_max(M):
    """An upper bound on the largest Frobenius norm in a stack of 3x3 floating matrices."""
    M = np.asarray(M, dtype=float)
    return float(np.sqrt((M * M).sum(axis=(-2, -1))).max()) * (1 + gam(20))


def mass_check(Bm, eB):
    key = hashlib.sha256(np.ascontiguousarray(Bm).tobytes()).hexdigest()
    if key not in MASS:
        r = NC.verified_inertia(Bm, eB * (1 + SAFE))
        MASS[key] = dict(dim=int(len(Bm)), margin=r.get("margin"),
                         positive_definite=bool(r["certified"] and r["neg"] == 0 and r.get("margin", 0.0) > 1 + SAFE))
    return MASS[key]


def count_rigorous(P, sigma):
    """Verified count of pencil eigenvalues below sigma on the slice: #neg(K) - g, K certified nonsingular, B > 0."""
    A, Bm, Cr, g = P["A"], P["Bm"], P["Cr"], P["gm"]
    mass = mass_check(Bm, P["eB"])
    S = A - sigma * Bm
    K = np.block([[S, Cr.T], [Cr, np.zeros((g, g))]]) if g else S
    form = UR * NC.nb(np.abs(S) + 2 * abs(sigma) * np.abs(Bm))              # rounding of A - sigma B
    epsK = (P["eA"] + abs(sigma) * P["eB"] + (2 * P["eC"] if g else 0.0) + form) * (1 + SAFE)
    r = NC.verified_inertia(K, epsK)
    ok = bool(r["certified"] and r.get("margin", 0.0) > 1 + SAFE and mass["positive_definite"])
    return dict(sigma=float(sigma), count=int(r["neg"]) - g, certified=ok, min_abs_eig=r.get("min_abs", float("nan")),
                radius=r.get("radius", float("nan")), margin=r.get("margin", float("nan")), terms=dict(epsK=epsK))


_wproj = SD2.wproj


def wproj_recording(C, bg, X, chunk=96):
    LAST_BG[0] = bg
    return _wproj(C, bg, X, chunk)


def weight_basis_rigorous(C, Pfun, N, m, dP, seed):
    """stageD_level2.weight_basis with the same V, and dV from rigorous pieces (see the module docstring)."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((N, m + max(6, -(-m // 4))))
    Y = Pfun(X)
    U, sv, _ = np.linalg.svd(Y, full_matrices=False)
    assert sv[m - 1] > 1e-6 * sv[0] and sv[m] < 1e-8 * sv[0], (sv[m - 1], sv[m])
    V = U[:, :m]
    G, g1 = D.chunked_tdot(V, V)
    AG, g2 = D.chunked_tdot(np.abs(V), np.abs(V))
    o = (nb_rig(np.abs(G - np.eye(m))) * (1 + 2 * UR) + g1 * nb_rig(AG) * (1 + 2 * g2)) * (1 + SAFE)
    links = N == 3 * C.nE
    FA = frob_max(np.array(C.adA))
    FU = frob_max(LAST_BG[0]["adU"]) if links else 1.0
    s = float(np.abs([C.adA[k][0, 0] for k in range(120)]).sum()) * (1 + gam(121))
    a = (3 / 120.0) * s * FA * FU * (1 + 2 * UR)                    # one pass, and its absolute version, in norm
    nF = math.sqrt(m * (1 + o))                                     # ||V||_F
    E1 = gam(130) * a * nF
    E2 = gam(130) * a * (a * nF + E1)
    ev = (a * E1 + E2) * (1 + SAFE)
    Yv = Pfun(V)
    rV = nb_rig(np.abs(V - Yv)) * (1 + 2 * UR) + ev
    r = (rV + dP * math.sqrt(1 + o)) * (1 + SAFE)
    assert o < 0.5 and r < 0.5, (o, r)
    dV = (r + o + r * r) * (1 + SAFE)
    BASES.append(dict(kind="links" if links else "sites", N=int(N), m=int(m), orth=o, eval_error=ev, residual=rV,
                      projector_error=dP, dV=dV))
    return V, dV, dict(sigma_m=float(sv[m - 1]), sigma_m1=float(sv[m]), projector_error=dP, dV_wedin=float("inf"),
                       residual=rV, dV_residual=dV, dV=dV, orth=o, eval_error=ev, route="residual, rigorous")


SD2.SUP.count_detail = count_rigorous
SD2.count_any = count_rigorous
SD2.weight_basis = weight_basis_rigorous
SD2.wproj = wproj_recording

if __name__ == "__main__":
    out = sys.argv[1]
    SD2.main(out, "2w")
    R = json.load(open(out))
    old = json.load(open(HERE / "stageD_level2w.json"))
    R["replay"] = dict(of="stageD_level2w.json (sweep step 0, 7ed69539)", sign_test="routeB_newchart.verified_inertia",
                       basis="rigorous residual route", bases=BASES, mass_checks=list(MASS.values()),
                       old=dict(dV=old["dV"], dW=old["dW"], eA=old["eA"], enclosures=old["enclosures"],
                                centre_error=old["centre_error"], split=old["split"], parities_lower=old["parities"]["lower"],
                                angle_bound=old["angle"]["bound"]))
    json.dump(R, open(out, "w"), indent=1, default=float)
    print(f"replay: dV {R['dV']!r} (step 0: {old['dV']!r}); dW {R['dW']!r} (step 0: {old['dW']!r}); eA {R['eA']!r} "
          f"(step 0: {old['eA']!r}); masses positive definite: {all(m['positive_definite'] for m in MASS.values())} "
          f"({len(MASS)} pencils)", flush=True)
    for e_new, e_old in zip(R["enclosures"], old["enclosures"]):
        print(f"line {e_new['rho']!r}: eta {e_new['eta']!r} (step 0: {e_old['eta']!r})", flush=True)
    print(f"centre error {R['centre_error']!r} (step 0: {old['centre_error']!r}); split {R['split']!r} (step 0: {old['split']!r}); "
          f"lower line {R['parities']['lower']} (step 0: {old['parities']['lower']}); angle bound {R['angle']['bound']!r} "
          f"(step 0: {old['angle']['bound']!r}); identification {R['identification']}", flush=True)
