"""One outward-rounded certificate on the pinned rational root bracket."""

import argparse
from decimal import Decimal
from fractions import Fraction
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

from flint import acb, acb_mat, arb, ctx, __version__ as flint_version
import sympy as sp
from sympy.polys.matrices import DomainMatrix

from coupling import (block, coupling_entry, exact_dyadic, interval, normalized_chart,
                      pair_norm, require, verified_solve)
from model import S3, X, assemble
from verify_controls import ROOT, SPEC_SHA, hashes, sha


PIN = "bbfd5b927a54cf25d2f4173ec23c38b50bb9535c"
PRIOR_PATH = "research/by-enough-slice-incidence-20261210/slice.json"
PRIOR_SHA = "1da1db485cbcef70c989fbd531a6de3368aed6352fa6a0fd9b2bd0fe2c3ac75f"
FLOAT_SHA = "c0c65b70db23f657d511330b8c64c938fb383dcc475db8cefe628b3321864489"
LO, HI = "-1001332/2848089", "-748955/2130253"
BUILDER = "scripts/ricci_su3_test2_family.py"


def inputs(archive, control_path, report):
    control_bytes = control_path.read_bytes()
    controls = json.loads(control_bytes)
    current = hashes()
    require(current["SPEC.md"] == SPEC_SHA and current == controls["hashes"],
            "frozen spec or test evidence mismatch")
    require(controls["initial_green"] == 6 == controls["restored_green"]
            and set(controls["mutations"]) == {"virtual", "gauge_derivative"}
            and all(m["killed"] for m in controls["mutations"].values()), "TDD gates not cleared")
    data = subprocess.check_output(["git", "show", f"{PIN}:{PRIOR_PATH}"], cwd=ROOT)
    require(sha(data) == PRIOR_SHA, "pinned slice receipt changed")
    prior = json.loads(data)
    event = prior["slice"]["events"][0]
    require((event["lo"], event["hi"], event["kind"], event["at"]) ==
            (LO, HI, "floor_loss", [0, 1, 5]), "pinned root bracket differs")
    require(sha(archive.read_bytes()) == prior["archive_sha256"], "Code/Data archive changed")
    with ZipFile(archive) as z:
        require(sha(z.read(BUILDER)) == prior["members"][BUILDER], "published builder hash differs")
    float_bytes = (ROOT.parent/"by-enough-transverse-split-20261212"/"receipt.json").read_bytes()
    require(sha(float_bytes) == FLOAT_SHA, "previous float diagnostic changed")
    comparison = json.loads(float_bytes, parse_float=Decimal)
    require(comparison["status"] == "PASS", "previous float diagnostic did not pass")
    report["inputs"] = dict(pinned_commit=PIN, prior_sha256=PRIOR_SHA, bracket=[LO, HI],
                            spec_sha256=SPEC_SHA, controls_sha256=sha(control_bytes),
                            archive_sha256=prior["archive_sha256"], runner_sha256=sha(Path(__file__).read_bytes()),
                            float_comparison_sha256=FLOAT_SHA, flint=flint_version, sympy=sp.__version__,
                            precision_bits=ctx.prec, sector=4, t=3, y="3/2")
    return arb(str(comparison["second_order"]["mixing"]))


def constant(a):
    if a.is_Rational:
        return acb(arb(str(a)))
    if a == sp.I:
        return acb(0, 1)
    if a.is_Add:
        return sum((constant(t) for t in a.args), acb(0))
    if a.is_Mul:
        r = acb(1)
        for t in a.args:
            r *= constant(t)
        return r
    if a.is_Pow and a.base.is_Rational and a.base > 0 and a.exp in (sp.S.Half, -sp.S.Half):
        r = acb(arb(str(a.base)).sqrt())
        return r if a.exp > 0 else 1/r
    raise ValueError(f"unsupported exact coefficient {a}")


def enclose(value, x):
    r = acb(0)
    for c in sp.Poly(value, X).all_coeffs():
        r = r*x+constant(c)
    return r


def enclose_matrix(m, x):
    return acb_mat(m.rows, m.cols, [enclose(value, x) for value in m])


def decimal_text(n, places):
    sign = "-" if n < 0 else ""
    whole, frac = divmod(abs(n), 10**places)
    return f"{sign}{whole}.{frac:0{places}d}"


def bounds(a, places=12):
    lo, hi = exact_dyadic(a.lower()), exact_dyadic(a.upper())
    l, u = lo*10**places, hi*10**places
    return dict(dyadic=[str(lo), str(hi)],
                outward_decimal=[decimal_text(l.numerator//l.denominator, places),
                                 decimal_text(-(-u.numerator//u.denominator), places)])


def root_certificate(b0, lo, hi, x):
    # The normalized spin basis has sqrt(2) entries; the determinant
    # itself must still descend to Q(sqrt(3))[x].
    ring = sp.QQ.algebraic_field(sp.sqrt(2), S3).poly_ring(X)
    d = ring.to_sympy(DomainMatrix.from_Matrix(b0, extension=True).convert_to(ring).det())
    p = sp.Poly(d, X, extension=S3)
    require(p.degree() == 13, "q=0 bordered determinant degree differs from the pin")
    ends = [enclose(p.as_expr(), arb(e)) for e in (lo, hi)]
    dp = enclose(p.diff().as_expr(), x)
    require(all(z.imag.is_zero() for z in (*ends, dp)) and
            ends[0].real*ends[1].real < 0 and not dp.real.contains(0),
            "pinned bracket did not prove a unique simple charge-zero root")
    return dict(degree=p.degree(), coefficients_descending=[str(c) for c in p.all_coeffs()],
                endpoint_values=[bounds(z.real, 18) for z in ends],
                derivative=bounds(dp.real), unique_simple_root=True)


def certify(archive, control_path, report):
    comparison = inputs(archive, control_path, report)
    x = interval(LO, HI)
    require(exact_dyadic(x.lower()) <= Fraction(LO) < Fraction(HI) <= exact_dyadic(x.upper()),
            "outward interval lost a pinned bracket endpoint")
    b, g, charges = assemble()
    members = {q: [i for i, charge in enumerate(charges) if charge == q] for q in range(-4, 5)}
    zero = members[0]
    report["root"] = root_certificate(b[0].extract(zero, zero), LO, HI, x)
    b0, b1, b2 = (enclose_matrix(m, x) for m in b)
    gi = enclose_matrix(g, x)
    gauge_bound = verified_solve(gi.conjugate().transpose()*gi, acb_mat(g.cols, 1))[1]
    chart, pivot, minor_bound = normalized_chart(block(b0, zero, zero), sum(i < g.rows for i in zero))
    complement_bounds = {}
    for q in (-3, -2, -1, 1, 2, 3):
        i = members[q]
        _, contraction = verified_solve(block(b0, i, i), acb_mat(len(i), 1))
        complement_bounds[str(q)] = bounds(contraction, 16)
    report["cluster"] = dict(charges=[-4, 0, 4], exact_first_order_zero=True,
                             exact_twist_lines=True, gauge_rank=g.cols, charge_zero_pivot=pivot,
                             field_normalized=True, physical_dimension=g.rows-g.cols,
                             gauge_gram_contraction=bounds(gauge_bound, 16),
                             rival_minor_contraction=bounds(minor_bound, 16),
                             complement_contractions=complement_bounds)

    entries, report["couplings"] = [], []
    for q in (-4, 4):
        t, mid = members[q], members[q//2]
        z, contraction = coupling_entry(block(b2, t, zero), block(b1, t, mid), block(b0, mid, mid),
                                        block(b1, mid, zero), chart)
        entries.append(z)
        report["couplings"].append(dict(charge=q, intermediate_charge=q//2,
                                        real=bounds(z.real), imag=bounds(z.imag),
                                        modulus=bounds(abs(z)), contraction=bounds(contraction, 16)))
    combined = pair_norm(entries)
    report["pair_norm"] = bounds(combined)
    require(all(abs(z) > arb("1/20") for z in entries), "a twist-rival coupling modulus did not clear 1/20")
    require(combined > arb("1/10") and combined.upper()-combined.lower() <= arb("1/1000000"),
            "pair norm did not clear positivity/width gates")
    require(abs(combined-comparison) < arb("1/10000000"), "prior numerical diagnostic comparison failed")
    report.update(span_count=1, global_or_finite_e_claim=False, status="CERTIFIED")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--controls", type=Path, default=ROOT/"controls.json")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = {}
    with args.output.open("x", encoding="utf-8", newline="\n") as file:
        try:
            certify(args.archive, args.controls, report)
        except Exception as exc:
            report.update(status="REFUSED", error=f"{type(exc).__name__}: {exc}")
        json.dump(report, file, indent=2)
        file.write("\n")
    print(report["status"], report.get("error", ""), args.output.name)
    return int(report["status"] != "CERTIFIED")


if __name__ == "__main__":
    raise SystemExit(main())
