"""Run only the bounded physical-sector experiment declared in SPEC.md."""

import argparse
import ast
from fractions import Fraction
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

import numpy as np

from transverse import adj, center, norm, reduced_model, require, slice_jet
from verify_controls import ROOT, SPEC, sha, source_hashes

PIN = "bbfd5b927a54cf25d2f4173ec23c38b50bb9535c"
PRIOR = "research/by-enough-slice-incidence-20261210/slice.json"
PRIOR_SHA = "1da1db485cbcef70c989fbd531a6de3368aed6352fa6a0fd9b2bd0fe2c3ac75f"
ARCHIVE_SHA = "d860f8841cbd275c9ad5e961cdb994ade0362202d35592e28beb7d7a59da2bec"
MEMBER = "scripts/ricci_su3_test2_family.py"
LO, HI = "-1001332/2848089", "-748955/2130253"
Y = 1.5


def inputs(path, controls, receipt):
    current = source_hashes()
    require(current["SPEC.md"] == SPEC and controls["hashes"] == current,
            "specification or control code hash mismatch")
    require(controls["green_before"] == 6 == controls["green_after"]
            and set(controls["mutations"]) == {"slice_motion", "virtual_correction"}
            and all(m["killed"] for m in controls["mutations"].values()),
            "planted controls not cleared")
    prior_bytes = subprocess.check_output(["git", "show", f"{PIN}:{PRIOR}"], cwd=ROOT)
    require(sha(prior_bytes) == PRIOR_SHA, "prior slice receipt hash mismatch")
    prior = json.loads(prior_bytes)
    event = prior["slice"]["events"][0]
    require((event["lo"], event["hi"], event["kind"]) == (LO, HI, "floor_loss"),
            "pinned bracket differs")
    require(sha(path.read_bytes()) == ARCHIVE_SHA, "archive hash mismatch")
    with ZipFile(path) as archive:
        raw = archive.read(MEMBER)
    require(sha(raw) == prior["members"][MEMBER], "builder member hash mismatch")
    # Load the exact two published builder functions without running its research driver.
    funcs = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef)
             and n.name in {"adm", "hessian_and_gauge"}]
    require(len(funcs) == 2, "published builder functions missing")
    names = {"np": np}
    exec(compile(ast.Module(body=funcs, type_ignores=[]), MEMBER, "exec"), names)
    receipt["inputs"] = dict(pinned_commit=PIN, prior_sha256=PRIOR_SHA, archive_sha256=ARCHIVE_SHA,
                             builder_sha256=sha(raw), spec_sha256=SPEC,
                             controls_sha256=sha((ROOT / "controls.json").read_bytes()),
                             runner_sha256=sha(Path(__file__).read_bytes()), numpy=np.__version__,
                             bracket=[LO, HI], t=3, y=Y, sector=4, operator="gauge-orthogonal compression")
    return names["hessian_and_gauge"]


def assemble(builder):
    m = np.arange(2, -3, -1)
    jp = np.diag(np.sqrt((2-m[1:])*(3+m[1:])), 1)
    rho = [-2j*np.diag(m), -1j*(jp+jp.T), -(jp-jp.T)]
    f = np.zeros((3, 3, 3))
    for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        f[i, j, k], f[j, i, k] = 1, -1
        require(norm(rho[i] @ rho[j] - rho[j] @ rho[i] - 2*rho[k]) <= 1e-12,
                "spin generators do not match the published convention")
    axes = np.eye(3)
    u3 = np.array([[0, 1, 0], [1/np.sqrt(2), 0, 1/np.sqrt(2)],
                   [-1j/np.sqrt(2), 0, 1j/np.sqrt(2)]])
    u = np.kron(np.kron(u3, u3), np.eye(5))
    charges = np.array([cf+cl+mi for cf in (-1, 0, 1) for cl in (-1, 0, 1) for mi in m])

    def build(x, e):
        return builder(2*f, [3, 1, 1], f, [x*axes[0], (Y+e)*axes[1], (Y-e)*axes[2]], rho)

    return build, u, charges


def direct(h, g):
    u, s, _ = np.linalg.svd(g, full_matrices=True)
    require(h.shape == (45, 45) and g.shape == (45, 15) and min(s) > .1,
            "expected a full-rank gauge map with a 30D physical slice")
    n, j = u[:, 15:], u[:, :15]
    a = adj(n) @ h @ n
    return n, j, a, float(min(s))


def twist(x):
    return (x + 6/np.sqrt(3))**2 + 2*np.sqrt(3)*x - Y**2


def exact_chart(h, g, n, j):
    t = -np.linalg.solve(adj(g) @ j, adj(g) @ n)
    s, u = np.linalg.eigh(np.eye(t.shape[1]) + adj(t) @ t)
    w = (n+j @ t) @ ((u / np.sqrt(s)) @ adj(u))
    return adj(w) @ h @ w


def polynomial_jet(h, g, plus, minus):
    hp, gp = plus
    hm, gm = minus
    require(norm((gp+gm)/2-g) <= 1e-12, "input gauge map not affine")
    return (h, (hp-hm)/2, (hp+hm)/2-h), (g, (gp-gm)/2)


def masked_max(a, mask):
    return float(np.max(abs(a[mask])))


def matrix(a):
    return dict(real=a.real.tolist(), imag=a.imag.tolist())


def experiment(path, controls, result):
    build, u, q = assemble(inputs(path, controls, result))
    x = float((Fraction(LO)+Fraction(HI))/2)
    mu = twist(x)
    h, g = build(x, 0)
    n, j, a, gs = direct(h, g)
    p = n @ adj(n)
    q_l, q_r = q[:, None], q[None, :]
    off = q_l != q_r
    separation = max(masked_max(adj(u) @ h @ u, off), masked_max(adj(u) @ p @ u, off))
    require(separation <= 1e-9, "baseline charge separation failed")
    values = np.linalg.eigvalsh(a)
    require(max(abs(values[:3]-mu)) <= 1e-8 and values[3]-mu > 1e-3,
            "baseline three-mode ground cluster does not match the pinned tie")
    cols = []
    projections = {}
    for charge in (-4, 0, 4):
        uq = u[:, q == charge]
        if charge == 0:
            w, b = np.linalg.eigh(adj(uq) @ p @ uq)
            require(sum(w > .5) == 6, "wrong charge-zero physical dimension")
            basis = uq @ b[:, w > .5]
            _, vectors = np.linalg.eigh(adj(basis) @ h @ basis)
            v = (basis @ vectors[:, :1])[:, 0]
        else:
            require(uq.shape[1] == 1, "twist does not occupy a 1D charge line")
            v = uq[:, 0]
        projections[str(charge)] = norm(v - p @ v)
        cols.append(v)
    require(max(projections.values()) <= 1e-9, "charge-labeled modes not in physical slice")
    e = adj(n) @ np.column_stack(cols)
    witnesses = []
    for dx, count in ((-.0001, 0), (.0001, 1)):
        *_, a_side, _ = direct(*build(x+dx, 0))
        v = np.linalg.eigvalsh(a_side) - twist(x+dx)
        flags = [int(sum(v < -1e-8)), int(sum(abs(v) <= 1e-8))]
        require(flags == [count, 2], "baseline signed one-sided floor control failed")
        witnesses.append(dict(dx=dx, below_equal=flags, lowest=v[:4].tolist()))
    result["baseline"] = dict(x=x, lambda_twist=mu, lowest=values[:4].tolist(),
                              gauge_min_singular=gs, charge_separation=separation,
                              physical_projection_errors=projections, floor_controls=witnesses)

    jets = (polynomial_jet(h, g, build(x, 1), build(x, -1)),
            polynomial_jet(h, g, build(x+1, 0), build(x-1, 0)))
    heldout = []
    for direction, (hj, gj) in enumerate(jets):
        z = 1/80
        hv, gv = build(x+z if direction else x, 0 if direction else z)
        errors = [norm(hv - (hj[0]+z*hj[1]+z*z*hj[2])), norm(gv - (gj[0]+z*gj[1]))]
        require(max(errors) <= 1e-9, "held-out input jet mismatch")
        heldout.append(errors)
    a0, a1, a2 = slice_jet(*jets[0], n, j)
    _, ax, _ = slice_jet(*jets[1], n, j)
    chart_errors = [norm(exact_chart(*build(x, z), n, j) - (a0+z*a1+z*z*a2))
                    for z in (-1e-4, 1e-4)]
    require(max(chart_errors) <= 1e-8, "moving-slice Taylor jet failed its direct chart check")
    a1_charge = adj(u) @ n @ a1 @ adj(n) @ u
    charge_error = masked_max(a1_charge, abs(q_l-q_r) != 2)
    require(norm(a1) > 1e-3 and charge_error <= 1e-9, "first-order charge-selection check failed")
    model = reduced_model(a0, a1, a2, ax, e, mu)
    require(norm(model["first"]) <= 1e-9, "nonzero first-order cluster")
    result["first_order"] = dict(chart_errors=chart_errors, heldout_input_errors=heldout,
                                 full_slice_norm=norm(a1), forbidden_charge_max=charge_error,
                                 raw_cluster=matrix(adj(e) @ adj(n) @ jets[0][0][1] @ n @ e),
                                 transported_cluster=matrix(model["first"]),
                                 cluster_norm=norm(model["first"]))

    fit = center(model)
    result["second_order"] = {key: matrix(model[key]) for key in ("slope", "second", "direct", "virtual")}
    result["second_order"]["isolation"] = model["isolation"]
    result["second_order"]["mixing"] = norm(model["second"][[0, 2], 1])
    if fit is None:
        result["status"] = "NO_RESOLVED_SECOND_ORDER_OPENING"
        return
    s0 = fit["offset"]
    predicted = fit["gaps"]
    result["second_order"].update({key: fit[key] for key in ("offset", "relative_slope")})
    result["second_order"].update(shifted_coefficients=fit["eigenvalues"].tolist(),
                                  adjacent_gap_coefficients=predicted.tolist())
    require(abs(s0) <= 100, "recentered offset outside registered witness bound")
    result["bounded_witnesses"] = checks = []
    full_values = []
    for z in (.01, .005, -.005):
        xv = x+s0*z*z
        _, _, ah, gmin = direct(*build(xv, z))
        w = np.linalg.eigvalsh(ah)
        gaps = np.diff(w[:3])
        scaled = gaps/(z*z)
        errors = abs(scaled-predicted)/predicted
        checks.append(dict(e=z, x=xv, lambda_cluster=w[:3].tolist(),
                           isolation=float(w[3]-w[2]), gauge_min_singular=gmin,
                           gaps=gaps.tolist(), scaled_gaps=scaled.tolist(), relative_errors=errors.tolist()))
        require(w[3]-w[2] > 1e-3 and min(gaps) > 0 and max(errors) <= .02,
                "direct SVD witness did not reproduce both quadratic gaps")
        full_values.append(w[:3])
    sign_error = float(max(abs(full_values[1]-full_values[2])))
    result["sign_reversal_max_eigenvalue_error"] = sign_error
    require(sign_error <= 1e-9, "smaller-amplitude sign reversal did not preserve the spectrum")
    result["status"] = "PASS"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = {}
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        try:
            controls = json.loads((ROOT / "controls.json").read_bytes())
            experiment(args.archive, controls, result)
        except (ValueError, np.linalg.LinAlgError) as exc:
            result.update(status="REFUSED", error=str(exc))
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(result["status"], result.get("error", ""), args.output.name)
    return int(result["status"] == "REFUSED")


if __name__ == "__main__":
    raise SystemExit(main())
