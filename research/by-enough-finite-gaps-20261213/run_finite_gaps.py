"""Certify the lowest three physical sector-four levels on one slab at e=1/200."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path

from flint import acb_mat, arb, ctx, __version__ as flint_version
import numpy as np
import sympy as sp

from finite_gaps import (PRIOR, adj, certified_inertia, identity, isolate_three,
                         joint_bases, row_bound, structured_remainder)
from verify_controls import SPEC_SHA, hashes


INPUTS = {
    "model.py": "64b722f83ead7c378096d70fe8e190d9cedb234ce1edf58264194c7f9cda4372",
    "coupling.py": "df3ee00771e5dffb92ee7aca6191e1d355acf78f3bbca73495c55b6a46e60765",
    "run_certificate.py": "db5f1d1909d6a2ba9eba95bec81fa944e2070f1190b55f11cb8c7e0be6a20da8",
    "crossing_check.py": "49d145215c1dc2140c0ac8b61d4a58ee7ac9e1596d6d6ce119c6061de5489e33",
    "crossing-receipt.json": "035ae65f578013b9e8acae077da8ae24b8a9a69c0559ddb5d96f2f5e4638f674",
    "certificate-final.json": "2c965a547ef303087747a07cfbb6df8daa41c9f2868f68a433b153ce039a6475",
}
ROOT_BRACKET = ("-1001332/2848089", "-748955/2130253")
SHIFT = ("0.132669753756", "0.132669753760")
EPS, MLO, MHI = Q(1, 200), Q(-1, 100000), Q(1, 50000)


def decimal(a):
    return arb(str(a))


def gate_inputs(controls, report):
    current = hashes()
    if not (current["SPEC.md"] == SPEC_SHA and controls["hashes"] == current and
            controls["initial_green"] == controls["restored_green"] == 6 and
            set(controls["mutations"]) == {"cross_response", "lower_mode_exclusion"} and
            all(m["killed"] for m in controls["mutations"].values())):
        raise ValueError("frozen specification or controls did not clear")
    for file, expected in INPUTS.items():
        if sha256((PRIOR/file).read_bytes()).hexdigest() != expected:
            raise ValueError(f"prior source identity failed: {file}")
    pinned = json.loads((PRIOR/"certificate-final.json").read_bytes())
    cross = json.loads((PRIOR/"crossing-receipt.json").read_bytes())
    if not (pinned["status"] == "CERTIFIED" and tuple(pinned["inputs"]["bracket"]) == ROOT_BRACKET
            and cross["verdict"] == "pass" and cross["Q2"]["sigma"] == 1 and
            tuple(cross["Q3"]["shift_coefficient_dx_per_e2"]["outward_decimal"]) == SHIFT):
        raise ValueError("root, parity or shift pin changed")
    report["inputs"] = dict(spec_sha=SPEC_SHA, controls_hashes=current,
                            runner_sha=sha256(Path(__file__).read_bytes()).hexdigest(), prior_sha=INPUTS,
                            epsilon=str(EPS), root_bracket=ROOT_BRACKET, shift_per_e2=SHIFT,
                            relative_spectral_box=[str(MLO), str(MHI)],
                            flint=flint_version, sympy=sp.__version__, numpy=np.__version__,
                            precision_bits=160)


def check_reduction(b, d, s, charges):
    from coupling import require

    j = sp.diag(*[-1 if q % 2 else 1 for q in charges])
    for u in (s, j):
        require((u*u-sp.eye(u.rows)).applyfunc(sp.expand).is_zero_matrix and
                (u.H*u-sp.eye(u.rows)).applyfunc(sp.expand).is_zero_matrix,
                "nonunitary or noninvolutory symmetry")
        for a in (*b, d):
            require((u*a-a*u).applyfunc(sp.expand).is_zero_matrix, "pencil does not reduce exactly")
    require((s*j-j*s).applyfunc(sp.expand).is_zero_matrix, "involutions do not commute")


def exact_zero_mask(matrices, cls):
    from coupling import require

    for k, a in enumerate(matrices):
        require(all(a[i, j] == 0 for i, qi in enumerate(cls) for j, qj in enumerate(cls)
                    if (qi % 4 == qj % 4) == (k == 1)), "exact charge-class mask failed")


def gap_model(a):
    if a.nrows() == 1:
        return [a[0, 0].real]
    d, r, k = a[0, 0].real, a[1, 1].real, a[0, 1]
    mean = (d+r)/2
    delta = (((d-r)/2)**2+abs(k)**2).sqrt()
    return [mean-delta, mean+delta]


def box_pair(a, b, places=15):
    from run_certificate import decimal_text

    lo, hi = a*10**places, b*10**places
    return dict(rational=[str(a), str(b)], outward_decimal=[
        decimal_text(lo.numerator//lo.denominator, places),
        decimal_text(-(-hi.numerator//hi.denominator), places)])


def certify(controls, report):
    gate_inputs(controls, report)
    from coupling import block, exact_dyadic, interval, normalized_chart, require, verified_solve
    from crossing_check import half_turn
    from model import assemble
    from run_certificate import bounds, enclose_matrix

    ctx.prec = 160
    e, mu = decimal(EPS), interval(MLO, MHI)
    a, b = map(Q, ROOT_BRACKET)
    slo, shi = map(Q, SHIFT)
    xl, xu = a+EPS**2*slo, b+EPS**2*shi
    x = interval(xl, xu)
    require(exact_dyadic(x.lower()) <= xl <= xu <= exact_dyadic(x.upper()),
            "outward rounding lost the x slab endpoints")
    report["domain"] = dict(x=box_pair(xl, xu, 18),
                            x_minus_root=box_pair(xl-b, xu-a, 18), slabs=1)
    bs, g, charges = assemble()
    n, m = g.rows, bs[0].rows
    d = sp.diag(*([1]*n+[0]*(m-n)))
    s = half_turn()
    check_reduction(bs, d, s, charges)
    frames = joint_bases(s, charges, n)
    bnum = [enclose_matrix(z, x) for z in bs]
    pfull = bnum[0]+bnum[1]*e+bnum[2]*(e*e)
    gn = block(pfull, list(range(n)), list(range(n, m)))
    _, gc = verified_solve(adj(gn)*gn, identity(m-n))
    report["exact_structure"] = dict(physical_dimension=n-(m-n), gauge_rank=m-n,
                                     gram_contraction=bounds(gc, 20),
                                     verified_both_symmetries=True, complete_basis=True)

    models, rhos = {}, {}
    neg = 0
    report["blocks"] = results = {}
    for (qp, sign), (u, cls, nf) in frames.items():
        ell = u.cols
        pg = ell-nf
        key = f"charge_{'odd' if qp else 'even'}_halfturn_{'plus' if sign == 1 else 'minus'}"
        p = [(u.H*z*u).applyfunc(sp.expand) for z in (*bs, d)]
        pn = [enclose_matrix(z, x) for z in p]
        bn0, bn1, bn2, dn = pn
        require(p[-1] == sp.diag(*([1]*nf+[0]*pg)), "joint basis changed physical mass")
        bmu = bn0+bn1*e+bn2*(e*e)-dn*mu
        info = results[key] = dict(ambient_dimension=ell, gauge_dimension=pg)
        if qp:
            inertia = certified_inertia(bmu)
        else:
            exact_zero_mask(p, cls)
            ac = [i for i, q in enumerate(cls) if q % 4 == 0]
            bc = [i for i, q in enumerate(cls) if q % 4 == 2]
            twist = [i for i, q in enumerate(cls) if q == 4]
            require(len(twist) == 1 and twist[0] < nf and
                    all(p[0][i, twist[0]] == 0 for i in range(ell)), "isolated twist line not exact")
            ti = twist[0]
            nc = 2 if sign == 1 else 1
            z = acb_mat(ell, nc)
            z[ti, 0] = 1
            skip = {ti}
            if sign == 1:
                cz = [i for i, q in enumerate(cls) if q == 0]
                rival, piv, minor = normalized_chart(block(bn0, cz, cz), sum(i < nf for i in cz))
                skip.add(cz[piv])
                for i, idx in enumerate(cz):
                    z[idx, 1] = rival[i, 0]
                info["charge_zero_chart"] = dict(pivot=cz[piv], contraction=bounds(minor, 20))
            ra = [i for i in ac if i not in skip]
            rb = bc
            rc = ra+rb
            aa, ll, cc = (block(bmu, ra, ra), block(bmu, rb, rb), block(bn1, ra, rb)*e)
            zero_b = block(bn0, rb, rb)
            kb, kb_cond = verified_solve(zero_b, identity(len(rb)))
            rows = list(range(ell))
            v = block(bn1, rb, rows)*z*e
            w = (block(bn2, ra, rows)*(e*e)-block(dn, ra, rows)*mu)*z
            delta_l = block(bn2, rb, rb)*(e*e)-block(dn, rb, rb)*mu
            rem, rem_cond = structured_remainder(aa, ll, cc, w, v, kb, delta_l)
            rho = row_bound(rem)
            model = adj(z)*(bn0+bn2*(e*e))*z-adj(v)*kb*v
            if sign == 1:
                detuning = (model[1, 1]-model[0, 0]).real
                report["detuning"] = dict(leading_diagonal_difference=bounds(detuning, 16),
                                           full_schur_diagonal_abs_upper=bounds(
                                               (abs(detuning).abs_upper()+2*rho).upper(), 16))
                require(abs(detuning) < arb("1e-8"), "recentered detuning gate failed")
            info.update(active_dimension=nc, remainder_norm_upper=bounds(rho, 16),
                        baseline_B_inverse_contraction=bounds(kb_cond, 20),
                        remainder_solve_contraction=bounds(rem_cond, 20))
            require(rho < arb("2e-7"), "uniform Schur remainder gate failed")
            models[sign], rhos[sign] = gap_model(model), exact_dyadic(rho)
            info["model_eigenvalues"] = [bounds(w, 16) for w in models[sign]]
            inertia = certified_inertia(block(bmu, rc, rc))
        neg += inertia["negative"]
        info["complement_inertia"] = dict(negative=inertia["negative"], positive=inertia["positive"],
                                          strict_margin=bounds(inertia["margin"], 16),
                                          congruence_contraction=bounds(inertia["congruence"], 20))

    report["total_complement_negative"] = neg
    level = isolate_three(models[1], models[-1][0], rhos[1], rhos[-1], neg, m-n, MLO, MHI)
    report["levels"] = [dict(halfturn=sign, mu=box_pair(l, h, 16),
                             negative_physical_at_left_right=[i, i+1])
                        for i, (sign, (l, h)) in enumerate(zip([1, -1, 1], level["levels"], strict=True))]
    report["gaps"] = [box_pair(l, h, 16) for l, h in level["gaps"]]
    require(all(l > Q("3.5e-6") and h-l < Q("9e-7") for l, h in level["gaps"]),
            "positivity or gap width gate failed")
    report["status"] = "CERTIFIED"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--controls", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    report = {}
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        try:
            certify(json.loads(args.controls.read_bytes()), report)
        except (ArithmeticError, ValueError, np.linalg.LinAlgError) as exc:
            report.update(status="REFUSED", error=f"{type(exc).__name__}: {exc}")
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
    print(report["status"], report.get("error", ""), args.output.name)
    return int(report["status"] != "CERTIFIED")


if __name__ == "__main__":
    raise SystemExit(main())
