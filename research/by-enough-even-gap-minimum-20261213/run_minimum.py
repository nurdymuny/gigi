"""Enclose all global minimizers of the even-pair gap on the pinned slab."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

from flint import acb_mat, arb, ctx, __version__ as flint_version
import numpy as np
import sympy as sp

from minimum_bounds import (RESEARCH, derivative, even_gap_lower, exterior_detuning, local_coupling_lower,
                            require_separation, witness_gap)
from verify_minimum_controls import REGISTRATION, SPEC_SHA, hashes, registration


SYM = "by-enough-detuning-symmetry-20261213"
SLAB = "by-enough-detuning-slab-20261213"
FINITE = "by-enough-finite-gaps-20261213"
TRANSVERSE = "by-enough-transverse-certificate-20261212"
PINS = {
    f"{SYM}/receipt.json": "48154768e655fd0a5058cc92dd85cf2a5c955337a611798652bda82ff95da0dc",
    f"{SYM}/controls.json": "db488abebc8365cd254ccea59f409d861e71e740bca1933a180fe21cd705bb37",
    f"{SYM}/run_symmetry_slab.py": "5668104f8a7a7249e5a0cc5befe3ea5fe3a47b247b7910093eaceaf4d09c384d",
    f"{SLAB}/detuning_slab.py": "0cd01a4dc9577b5f4d042d0527092a3720e6a616d9173ef6579e8ff8c38971e1",
    f"{FINITE}/receipt.json": "09af27c99a4993f5bfa616389e751c9007852892d162dbf283a01a70fe7970d4",
    f"{FINITE}/finite_gaps.py": "ab84a79ea089e4236afa8e493fe82059bccd8ee71391a8e4814838581c313e49",
    f"{FINITE}/run_finite_gaps.py": "9808d55dd31815f66d8694f065a4242c5bdb833bb182df8cb11e149f39bcc4bb",
    f"{TRANSVERSE}/model.py": "64b722f83ead7c378096d70fe8e190d9cedb234ce1edf58264194c7f9cda4372",
    f"{TRANSVERSE}/coupling.py": "df3ee00771e5dffb92ee7aca6191e1d355acf78f3bbca73495c55b6a46e60765",
    f"{TRANSVERSE}/run_certificate.py": "db5f1d1909d6a2ba9eba95bec81fa944e2070f1190b55f11cb8c7e0be6a20da8",
    f"{TRANSVERSE}/crossing_check.py": "49d145215c1dc2140c0ac8b61d4a58ee7ac9e1596d6d6ce119c6061de5489e33",
}
EPS, R, MLO, MHI = Q(1, 200), Q("5e-8"), Q("-3e-5"), Q("4e-5")
WINDOWS = tuple(tuple(map(Q, ends)) for ends in (("1.40027e-6", "1.40030e-6"),
                                                ("9.76232e-6", "9.76237e-6")))


def preflight(controls_bytes, report):
    from coupling import require

    controls, source_hashes = json.loads(controls_bytes), hashes()
    require(source_hashes["SPEC.md"] == SPEC_SHA and controls["hashes"] == source_hashes
            and controls["registration_commit"] == registration() == REGISTRATION
            and controls["initial_green"] == controls["restored_green"] == 6
            and set(controls["mutations"]) == {"inverse_derivative", "center_offset"}
            and all(m["killed"] for m in controls["mutations"].values()),
            "registration or planted controls did not pass")
    for name, want in PINS.items():
        require(sha256((RESEARCH/name).read_bytes()).hexdigest() == want, f"prior input changed: {name}")
    prior = json.loads((RESEARCH/SYM/"receipt.json").read_bytes())
    narrow = json.loads((RESEARCH/FINITE/"receipt.json").read_bytes())
    win = prior["per_x_weyl_windows"]
    require(prior["status"] == narrow["status"] == "CERTIFIED"
            and prior["inputs"]["precision_bits"] == 160
            and [prior["inputs"][key] for key in ("t", "sector", "y", "epsilon")] == [3, 4, "3/2", str(EPS)]
            and list(map(Q, prior["inputs"]["relative_spectral_box"])) == [MLO, MHI]
            and prior["exact_structure"]["gauge_rank"] == prior["total_complement_negative"] == 15
            and win["halfturn_parities"] == [1, -1, 1] and win["disjoint"] and win["inside_spectral_box"]
            and win["physical_negative_counts_at_edges"] == [[0, 1], [1, 2], [2, 3]]
            and prior["offset_symmetry"]["model_offset_when_invertible"] == "0"
            and prior["offset_symmetry"]["inverse_verified_in_halfturn_blocks"] == [-1, 1],
            "inherited pair identification or domain changed")
    require(prior["symmetry_inputs"]["controls_sha"] == PINS[f"{SYM}/controls.json"]
            and prior["symmetry_inputs"]["source_sha"]["run_symmetry_slab.py"] == PINS[f"{SYM}/run_symmetry_slab.py"]
            and all(prior["inputs"]["prior_sha"][p] == PINS[p] for p in
                    (f"{FINITE}/receipt.json", f"{FINITE}/finite_gaps.py", f"{FINITE}/run_finite_gaps.py",
                     f"{TRANSVERSE}/model.py", f"{TRANSVERSE}/coupling.py",
                     f"{TRANSVERSE}/run_certificate.py", f"{TRANSVERSE}/crossing_check.py")),
            "inherited certificate did not use the pinned sources")
    xc = Q(prior["domain"]["center"])
    xl, xu = map(Q, prior["domain"]["x"]["rational"])
    a, b = map(Q, prior["inputs"]["root_bracket"])
    s0, s1 = map(Q, prior["inputs"]["recenter_shift_per_e2"])
    l0, u0 = map(Q, narrow["domain"]["x"]["rational"])
    require(xc == (a+b)/2+EPS**2*(s0+s1)/2 and xl == xc-Q("1e-6") and xu == xc+Q("1e-6")
            and l0 <= xc <= u0 and prior["domain"]["slabs"] == 1,
            "frozen center, slab or witness differs from the inherited domains")
    require(xl < xc-R < xc+R < xu and MLO < WINDOWS[0][0] < WINDOWS[0][1] <
            WINDOWS[1][0] < WINDOWS[1][1] < MHI, "frozen brackets misordered")
    report["inputs"] = dict(registration_commit=REGISTRATION, sources_sha=source_hashes, prior_sha=PINS,
                            controls_sha=sha256(controls_bytes).hexdigest(), epsilon=str(EPS), t=3,
                            sector=4, y="3/2", precision_bits=160, flint=flint_version,
                            numpy=np.__version__, sympy=sp.__version__)
    return prior, xc, xl, xu


def certify(controls_bytes, report):
    prior, xc, xl, xu = preflight(controls_bytes, report)
    sys.path.append(str(RESEARCH/SLAB))
    from coupling import block, exact_dyadic, interval, normalized_chart, require, verified_solve
    from crossing_check import half_turn
    from detuning_slab import centered_projection
    from finite_gaps import adj, certified_inertia, identity, joint_bases
    from model import X, assemble
    from run_certificate import bounds, enclose_matrix
    from run_finite_gaps import box_pair, check_reduction, exact_zero_mask

    ctx.prec = 160
    x0, x, h, e = arb(str(xc)), interval(xl, xu), interval(xl-xc, xu-xc), arb(str(EPS))
    report["domain"] = dict(x=box_pair(xl, xu, 20), center=str(xc), slabs=1,
                            relative_spectral_box=[str(MLO), str(MHI)], x_level_witnesses=1)
    bs, g, charges = assemble()
    n, m, gauge = g.rows, bs[0].rows, g.cols
    require((n, m, gauge) == (45, 60, 15), "pencil dimensions changed")
    d, s = sp.diag(*([1]*n+[0]*gauge)), half_turn()
    require(all((z-z.H).applyfunc(sp.expand).is_zero_matrix for z in (*bs, d)), "pencil is not Hermitian")
    check_reduction(bs, d, s, charges)
    u, cls, nf = joint_bases(s, charges, n)[0, 1]
    ell, pg = u.cols, u.cols-nf
    p = [(u.H*z*u).applyfunc(sp.expand) for z in (*bs, d)]
    require((ell, nf, pg) == (15, 12, 3) and p[-1] == sp.diag(*([1]*nf+[0]*pg)),
            "active half-turn block or field mass changed")
    exact_zero_mask(p, cls)
    ac = [i for i, q in enumerate(cls) if q % 4 == 0]
    rb = [i for i, q in enumerate(cls) if q % 4 == 2]
    cz = [i for i, q in enumerate(cls) if q == 0]
    twist = [i for i, q in enumerate(cls) if q == 4]
    require(len(twist) == 1 and twist[0] < nf and len(rb) == 8
            and all(p[0][i, twist[0]] == 0 for i in range(ell)), "twist or intermediate block changed")
    center = sp.Rational(xc.numerator, xc.denominator)
    co = [z.applyfunc(sp.expand) for z in
          (p[0].subs(X, center), p[0].diff(X).subs(X, center), p[0].diff(X, 2)/2)]
    require(not any(X in mat.free_symbols for mat in co)
            and (p[0]-co[0]-(X-center)*co[1]-(X-center)**2*co[2]).applyfunc(sp.expand).is_zero_matrix,
            "centered polynomial changed")
    mc = [enclose_matrix(z, arb(0)) for z in co]
    rval, piv, rcond = normalized_chart(block(mc[0], cz, cz), sum(i < nf for i in cz))
    archived = prior["blocks"]["charge_even_halfturn_plus"]
    require(cz[piv] == archived["charge_zero_chart"]["pivot"] and not rval[piv, 0].contains(0),
            "center chart pivot changed")
    skip, rows = {twist[0], cz[piv]}, list(range(ell))
    ra = [i for i in ac if i not in skip]
    z = acb_mat(ell, 2)
    z[twist[0], 0] = 1
    for i, j in enumerate(cz):
        z[j, 1] = rval[i, 0]
    dn = enclose_matrix(p[3], arb(0))
    for residual in (block(mc[0], ra+rb, rows)*z, adj(z)*dn*z-identity(2)):
        require(all(value.contains(0) for value in residual.entries()), "center chart equations or mass failed")

    b0, b1, b2 = [enclose_matrix(mat, x) for mat in p[:3]]
    gcols = list(range(nf, ell))
    gn = block(b0+b1*e+b2*e**2, list(range(nf)), gcols)
    _, gcond = verified_solve(adj(gn)*gn, identity(pg))
    kb, kcond = verified_solve(block(b0, rb, rb), identity(len(rb)))
    report["structure"] = dict(field_dimension=nf, gauge_rank=pg, active_dimension=2,
                               chart_pivot=cz[piv], chart_contraction=bounds(rcond, 20),
                               gauge_contraction=bounds(gcond, 20), inverse_contraction=bounds(kcond, 20))

    v = block(b1, rb, rows)*z*e
    proj, _ = centered_projection(mc, z, h, ra)
    model = proj+adj(z)*b2*z*e**2-adj(v)*kb*v
    pdet = (model[1, 1]-model[0, 0]).real
    inherited_det = interval(*prior["model"]["rival_minus_twist"]["dyadic"])
    inherited_k = interval(*prior["model"]["coupling_modulus"]["dyadic"])
    require(pdet.overlaps(inherited_det) and abs(model[0, 1]).overlaps(inherited_k),
            "full-slab model does not reproduce the inherited enclosures")
    ap = block(mc[1]+mc[2]*(2*h), rb, rb)
    vp = block(enclose_matrix(p[1].diff(X), x), rb, rows)*z*e
    direct_prime = adj(z)*mc[1]*z+(adj(z)*mc[2]*z)*(2*h)+adj(z)*enclose_matrix(p[2].diff(X), x)*z*e**2
    dp = derivative(direct_prime, ap, v, vp, kb)
    det_prime = (dp[1, 1]-dp[0, 0]).real
    k_rate_upper = abs(dp[0, 1]).abs_upper()

    b00, b10, b20 = [enclose_matrix(mat, x0) for mat in p[:3]]
    kb0, k0cond = verified_solve(block(b00, rb, rb), identity(len(rb)))
    v0 = block(b10, rb, rows)*z*e
    p0 = adj(z)*(mc[0]+b20*e**2)*z-adj(v0)*kb0*v0
    det0, k0 = (p0[1, 1]-p0[0, 0]).real, abs(p0[0, 1])
    report["derivatives"] = dict(center_detuning=bounds(det0, 20), center_coupling=bounds(k0, 20),
                                 detuning_prime=bounds(det_prime, 16), coupling_rate_upper=bounds(k_rate_upper, 20),
                                 center_inverse_contraction=bounds(k0cond, 20))
    require(det0.abs_upper() < arb("5e-9") and arb("-11.5") < det_prime < arb("-11.2")
            and k_rate_upper < arb("0.002"), "frozen derivative gate failed")

    even_center = b00+b10*e+b20*e**2
    counts, signs = [], []
    for endpoint in (*WINDOWS[0], *WINDOWS[1]):
        q = certified_inertia(even_center-dn*arb(str(endpoint)))
        require(q["negative"]+q["positive"] == ell, "center inertia has unresolved nullity")
        counts.append(q["negative"]-pg)
        signs.append(dict(mu=str(endpoint), bordered_negative=q["negative"], bordered_positive=q["positive"],
                          physical_negative=counts[-1], strict_margin=bounds(q["margin"], 20),
                          congruence_contraction=bounds(q["congruence"], 20)))
    report["center_levels"] = [box_pair(a, b, 20) for a, b in WINDOWS]
    report["center_inertia"] = signs
    center_lo, center_hi = witness_gap(WINDOWS, counts)
    report["center_even_gap"] = box_pair(center_lo, center_hi, 20)

    rho = Q(archived["remainder_norm_upper"]["dyadic"][1])
    pad = Q(prior["per_x_weyl_windows"]["padding"])
    require(0 < rho < Q("3.3e-9") and pad == Q("1e-15"), "inherited even error bound changed")
    error = arb(str(2*(rho+pad))).upper()
    global_k = arb(prior["model"]["coupling_modulus"]["dyadic"][0]).lower()
    fence = exterior_detuning((-det_prime).lower(), det0.abs_upper(), R)
    exterior = even_gap_lower(fence, global_k, error)
    report["exterior"] = dict(detuning_abs_lower=bounds(fence, 20), gap_lower=bounds(exterior, 20),
                              global_coupling_lower=bounds(global_k, 20), even_gap_model_error=bounds(error, 20))
    margin = require_separation(exterior, center_hi, Q("2e-9"))
    k_local = local_coupling_lower(k0.lower(), k_rate_upper, R, global_k)
    minimum_lo = exact_dyadic(even_gap_lower(arb(0), k_local, error))
    report["exterior"]["margin_over_center_upper"] = box_pair(margin, margin, 20)
    report["minimizers_x"] = box_pair(xc-R, xc+R, 20)
    report["minimizers_x_minus_center"] = box_pair(-R, R, 20)
    report["minimum_gap"] = box_pair(minimum_lo, center_hi, 20)
    report["coupling_on_minimizer_box_lower"] = bounds(k_local, 20)
    require(Q("8.35e-6") < minimum_lo <= center_hi < Q("8.363e-6")
            and center_hi-minimum_lo < Q("8e-9"), "minimum value gate failed")
    report.update(status="CERTIFIED", existence=True, all_minimizers_strictly_inside=True, uniqueness_claimed=False)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--controls", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    report = {}
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        try:
            certify(args.controls.read_bytes(), report)
        except (ArithmeticError, ValueError, np.linalg.LinAlgError) as exc:
            report.update(status="REFUSED", error=f"{type(exc).__name__}: {exc}")
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
    print(report["status"], report.get("error", ""), args.output.name)
    return int(report["status"] != "CERTIFIED")


if __name__ == "__main__":
    raise SystemExit(main())
