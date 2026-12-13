"""Replay the frozen wider slab with a proved same-x twist cancellation."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path

from flint import acb_mat, arb, ctx
import numpy as np
import sympy as sp

from symmetry_offset import BASE, prove_offset
from detuning_slab import PAD, adjacent_gaps, centered_projection, cluster_hull, count_and_box
from verify_symmetry_controls import BASE_PINS, SPEC_SHA, check_base_pins, hashes

from run_detuning_slab import EPS, MHI, MLO, RADIUS, ROOT_BRACKET, SHIFT
from run_detuning_slab import check_inputs as check_base_inputs


def check_inputs(controls_bytes, report):
    controls, current = json.loads(controls_bytes), hashes()
    check_base_pins()
    base_controls = (BASE/"controls.json").read_bytes()
    inherited = json.loads(base_controls)
    if not (current["SPEC.md"] == SPEC_SHA and controls["hashes"] == current
            and controls["base_pins"] == BASE_PINS
            and controls["initial_green"] == controls["restored_green"] == 5
            and set(controls["mutations"]) == {"signed_virtual_support", "virtual_equivariance"}
            and all(m["killed"] for m in controls["mutations"].values())
            and controls["inherited"] == inherited):
        raise ValueError("frozen specification or planted controls did not clear")
    check_base_inputs(base_controls, report)
    report["symmetry_inputs"] = dict(source_sha=current, controls_sha=sha256(controls_bytes).hexdigest(),
                                     inherited_sha=BASE_PINS)
    refused = json.loads((BASE/"receipt.json").read_bytes())
    if not (refused["status"] == "REFUSED" and refused["error"] == "ValueError: even/odd offset gate failed"
            and "gaps" not in refused):
        raise ValueError("base stop no longer matches the frozen follow-up")
    return refused


def certify(controls_bytes, report):
    refused = check_inputs(controls_bytes, report)
    from coupling import block, exact_dyadic, interval, normalized_chart, require, verified_solve
    from crossing_check import half_turn
    from finite_gaps import adj, certified_inertia, identity, joint_bases, row_bound, structured_remainder
    from model import X, assemble
    from run_certificate import bounds, enclose_matrix
    from run_finite_gaps import box_pair, check_reduction, exact_zero_mask

    ctx.prec = 160
    e, mu = arb(str(EPS)), interval(MLO, MHI)
    a, b = map(Q, ROOT_BRACKET)
    s0, s1 = map(Q, SHIFT)
    xc = (a+b)/2+EPS**2*(s0+s1)/2
    xl, xu = xc-RADIUS, xc+RADIUS
    h, x = interval(-RADIUS, RADIUS), interval(xl, xu)
    for ball, lo, hi in ((mu, MLO, MHI), (h, -RADIUS, RADIUS), (x, xl, xu)):
        require(exact_dyadic(ball.lower()) <= lo < hi <= exact_dyadic(ball.upper()),
                "outward domain enclosure failed")
    require(xu-xl == 2*RADIUS, "frozen slab width not preserved")
    report["domain"] = dict(x=box_pair(xl, xu, 18), center=str(xc), width=str(xu-xl),
                            x_minus_center=box_pair(-RADIUS, RADIUS, 18),
                            x_minus_unsplit_root=box_pair(xl-b, xu-a, 18), slabs=1)
    require(report["domain"] == refused["domain"]
            and report["inputs"]["relative_spectral_box"] == refused["inputs"]["relative_spectral_box"]
            and report["inputs"]["epsilon"] == refused["inputs"]["epsilon"],
            "retry does not use the identical frozen domain")

    bs, g, charges = assemble()
    n, m, gauge = g.rows, bs[0].rows, g.cols
    require((n, m, gauge) == (45, 60, 15), "unexpected model dimensions")
    d, s = sp.diag(*([1]*n+[0]*gauge)), half_turn()
    require(all((z-z.H).applyfunc(sp.expand).is_zero_matrix for z in (*bs, d)),
            "the bordered pencil is not exactly Hermitian")
    check_reduction(bs, d, s, charges)
    frames = joint_bases(s, charges, n)
    proof = report["offset_symmetry"] = prove_offset(bs, s, charges, n, frames)
    verified_bath = set()
    bnum = [enclose_matrix(z, x) for z in bs]
    pfull = bnum[0]+bnum[1]*e+bnum[2]*e**2
    gn = block(pfull, list(range(n)), list(range(n, m)))
    _, gc = verified_solve(adj(gn)*gn, identity(gauge))
    report["exact_structure"] = dict(field_dimension=n, physical_dimension=n-gauge,
                                     gauge_rank=gauge, gram_contraction=bounds(gc, 20),
                                     hermitian=True, both_symmetries=True, complete_basis=True)

    models, rhos = {}, {}
    neg = 0
    report["blocks"] = results = {}
    center = sp.Rational(xc.numerator, xc.denominator)
    for (qp, sign), (u, cls, nf) in frames.items():
        ell, pg = u.cols, u.cols-nf
        key = f"charge_{'odd' if qp else 'even'}_halfturn_{'plus' if sign == 1 else 'minus'}"
        p = [(u.H*z*u).applyfunc(sp.expand) for z in (*bs, d)]
        bn0, bn1, bn2, dn = [enclose_matrix(z, x) for z in p]
        require(ell == 15 and p[-1] == sp.diag(*([1]*nf+[0]*pg)), "joint basis or mass changed")
        bmu = bn0+bn1*e+bn2*e**2-dn*mu
        info = results[key] = dict(ambient_dimension=ell, gauge_dimension=pg)
        if qp:
            inertia = certified_inertia(bmu)
        else:
            exact_zero_mask(p, cls)
            coeffs = [z.applyfunc(sp.expand) for z in
                      (p[0].subs(X, center), p[0].diff(X).subs(X, center), p[0].diff(X, 2)/2)]
            reconstructed = coeffs[0]+(X-center)*coeffs[1]+(X-center)**2*coeffs[2]
            require(not any(X in z.free_symbols for z in coeffs)
                    and (p[0]-reconstructed).applyfunc(sp.expand).is_zero_matrix,
                    "exact centered polynomial reconstruction failed")
            mc = [enclose_matrix(z, arb(0)) for z in coeffs]
            ac = [i for i, q in enumerate(cls) if q % 4 == 0]
            rb = [i for i, q in enumerate(cls) if q % 4 == 2]
            twist = [i for i, q in enumerate(cls) if q == 4]
            require(len(twist) == 1 and twist[0] < nf
                    and all(p[0][i, twist[0]] == 0 for i in range(ell)), "twist line changed")
            ti, nc = twist[0], (2 if sign == 1 else 1)
            z, skip = acb_mat(ell, nc), {ti}
            z[ti, 0] = 1
            if sign == 1:
                cz = [i for i, q in enumerate(cls) if q == 0]
                rival, piv, minor = normalized_chart(block(mc[0], cz, cz), sum(i < nf for i in cz))
                require(not rival[piv, 0].contains(0), "center chart pivot not separated from zero")
                skip.add(cz[piv])
                for i, idx in enumerate(cz):
                    z[idx, 1] = rival[i, 0]
                info["charge_zero_chart"] = dict(pivot=cz[piv], contraction=bounds(minor, 20))
            ra = [i for i in ac if i not in skip]
            rc, rows = ra+rb, list(range(ell))
            residual = block(mc[0], rc, rows)*z
            gram = adj(z)*dn*z-identity(nc)
            for matrix in (residual, gram):
                require(all(value.contains(0) for value in matrix.entries()),
                        "center chart does not enclose its exact equations or mass normalization")
            info.update(centered_polynomial_exact=True, center_residual_consistent=True,
                        field_gram_consistent=True)

            aa, ll = block(bmu, ra, ra), block(bmu, rb, rb)
            cc = block(bn1, ra, rb)*e
            kb, kb_cond = verified_solve(block(bn0, rb, rb), identity(len(rb)))
            require(len(rb) == proof["bath_halfturn_dimensions"]["plus" if sign == 1 else "minus"],
                    "verified inverse differs from the symmetry complement")
            verified_bath.add(sign)
            v = block(bn1, rb, rows)*z*e
            p0, response = centered_projection(mc, z, h, ra)
            w = response+(block(bn2, ra, rows)*e**2-block(dn, ra, rows)*mu)*z
            delta_l = block(bn2, rb, rb)*e**2-block(dn, rb, rb)*mu
            rem, rem_cond = structured_remainder(aa, ll, cc, w, v, kb, delta_l)
            rho = row_bound(rem)
            models[sign], rhos[sign] = p0+(adj(z)*bn2*z)*e**2-adj(v)*kb*v, rho
            info.update(active_dimension=nc, remainder_norm_upper=bounds(rho, 18),
                        off_center_response_row_norm_upper=bounds(row_bound(response), 18),
                        baseline_B_inverse_contraction=bounds(kb_cond, 20),
                        remainder_solve_contraction=bounds(rem_cond, 20))
            require(rho < arb("1e-7"), "uniform Schur remainder gate failed")
            inertia = certified_inertia(block(bmu, rc, rc))
        neg += inertia["negative"]
        info["complement_inertia"] = dict(negative=inertia["negative"], positive=inertia["positive"],
                                          strict_margin=bounds(inertia["margin"], 18),
                                          congruence_contraction=bounds(inertia["congruence"], 20))

    report["total_complement_negative"] = neg
    plus, minus = models[1], models[-1]
    t, r, o = plus[0, 0].real, plus[1, 1].real, minus[0, 0].real
    require(verified_bath == {-1, 1}, "both signed-charge complement inverses not proved")
    proof["inverse_verified_in_halfturn_blocks"] = sorted(verified_bath)
    raw_offset = t-o
    require(raw_offset.contains(0), "ball offset contradicts exact cancellation")
    proof["independent_hull_subtraction_diagnostic"] = bounds(raw_offset, 18)
    offset = arb(proof["model_offset_when_invertible"])
    detuning, k = (plus[1, 1]-plus[0, 0]).real, abs(plus[0, 1])
    report["model"] = dict(rival_minus_twist=bounds(detuning, 18), even_minus_odd_twist=bounds(offset, 18),
                           coupling_modulus=bounds(k, 18), even_twist=bounds(t, 18),
                           even_rival=bounds(r, 18), odd_twist=bounds(o, 18),
                           full_even_schur_diagonal_difference_abs_upper=bounds(
                               (detuning.abs_upper()+2*rhos[1]).upper(), 18))
    require(detuning.abs_upper() < arb("1.2e-5"), "signed detuning gate failed")
    require(offset.abs_upper() < arb("5e-9"), "even/odd offset gate failed")
    require(arb("4e-6") < k < arb("4.4e-6"), "coupling modulus gate failed")
    gaps = adjacent_gaps(detuning, offset, k, rhos[1], rhos[-1])
    report["gaps"] = [box_pair(lo, hi, 18) for lo, hi in gaps]
    require(all(Q("1e-6") < lo <= hi < Q("1.4e-5") for lo, hi in gaps),
            "adjacent gap size gate failed")
    hull = cluster_hull(t, r, o, detuning, k, rhos[1], rhos[-1])
    report["coarse_cluster_hull"] = box_pair(*hull, 18)
    count_and_box(hull, neg, gauge, MLO, MHI)
    report["per_x_weyl_windows"] = dict(padding=str(PAD), disjoint=True, inside_spectral_box=True,
                                       halfturn_parities=[1, -1, 1],
                                       physical_negative_counts_at_edges=[[0, 1], [1, 2], [2, 3]])
    report["status"] = "CERTIFIED"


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
