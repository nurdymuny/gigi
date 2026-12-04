"""Bounded neutral-plane force and detuning audit; no new high-sector spectra."""

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import runpy
import unittest

import numpy as np
from scipy.optimize import root

from check_lowest_note_fast_blocks import SOURCES
from lowest_note_kinetic_block import neutral_direction


T, S = 3., 1.15
T3 = "zp_t3.0_j200_61233664.json.gz"
PLANE = np.array([np.diag([1., 0., 0.]), np.diag([0., 1., 1.])/math.sqrt(2)])


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def neutral_tree(m, t, s):
    x, y = m
    c1, c2 = 2*math.sqrt(t), 2/math.sqrt(t)
    a, b = (1-s)*(t-2*s), (1-s)*((1-s)/t-s)
    magnetic = np.array([y*y/2-c1*x, (x-c2)*y])
    J = np.array([[-c1, y], [y, x-c2]])
    source = 4*np.diag([a, b])
    hess = J.T@J+np.array([[0, magnetic[1]], [magnetic[1], magnetic[0]]])-source
    return J.T@magnetic-source@m, hess


def parallel_derivative(V, G, dG, H, dH):
    dV = -G@np.linalg.solve(G.conj().T@G, dG.conj().T@V)
    product = V.conj().T@H@dV
    return V.conj().T@dH@V+product+product.conj().T


def richardson(small, large):
    return (4*small-large)/3


def to_M(m):
    return np.einsum("i,ijk->jk", m, PLANE)


def to_neutral(M):
    return np.einsum("ijk,jk->i", PLANE, M)


def block_data(f, M, j):
    mu, V = f["slice_modes"](M, T, j)
    require(mu[0] > 0, "nonpositive fast block")
    H, G = f["hessian"](M, T, j), f["gauge"](M, T, j)
    return mu, V, H, G


def eigen_derivative(f, block, M, j, U, *, moving=True):
    mu, V, H, G = block
    dH = (f["hessian"](M+U, T, j)-f["hessian"](M-U, T, j))/2
    dG = f["gauge"](M+U, T, j)-G
    D = parallel_derivative(V, G, dG if moving else 0*dG, H, dH)
    return np.diag(D).real


def archived_stencils(points, center):
    rows = {}
    for i, name, h in [(1,"H",.05),(3,"H",.1),(5,"C",.05),(7,"C",.1)]:
        p, m = points[i:i+2]
        A, B = np.array(p["field"]), np.array(m["field"])
        require(np.linalg.norm((A+B)/2-center) < 1e-12, "unmatched archived center")
        rows[name, h] = ((A-B)/(2*h), p, m)
    return rows


def force_check(f, M, stencils):
    raw, p05, m05 = stencils["C", .05]
    other, p10, m10 = stencils["C", .1]
    require(np.linalg.norm(raw-other) < 1e-12, "two archived steps use different directions")
    totals = np.zeros(2)
    j4 = None
    for j in range(1, 13):
        data = block_data(f, M, j)
        mu = data[0]
        for i, moving in enumerate((True, False)):
            d = eigen_derivative(f, data, M, j, raw, moving=moving)
            totals[i] += (j+1)*np.sum(d/np.sqrt(mu))/4
        if j == 4:
            j4 = float(eigen_derivative(f, data, M, 4, raw)[0])
    require(abs(j4-2.67261038) < 1e-6, "j=4 derivative does not replay")

    def total(p):
        return sum((row["j"]+1)*np.sqrt(row["slice"]).sum()/2
                   for row in p["sectors"] if 1 <= row["j"] <= 12)

    def branch(p):
        return float(p["sectors"][4]["slice"][0])

    raw_fd = [(total(p05)-total(m05))/.1, (total(p10)-total(m10))/.2]
    j4_fd = [(branch(p05)-branch(m05))/.1, (branch(p10)-branch(m10))/.2]
    combined = richardson(*raw_fd)
    tolerance = max(1e-6, 2e-3*abs(combined))
    require(abs(totals[0]-combined) < tolerance, "saved j<=12 force replay failed")
    require(abs(totals[1]-combined) >= tolerance, "fixed-slice mutation escaped the force gate")
    require(abs(j4-richardson(*j4_fd)) < 2e-3*abs(j4), "saved j=4 derivative replay failed")
    return dict(jmax=12, finite_differences=raw_fd, richardson=combined, parallel=float(totals[0]),
                fixed_slice_mutation=float(totals[1]), fixed_slice_mutation_fails=bool(abs(totals[1]-combined)>=tolerance),
                j4_fd=j4_fd, j4_exact_derivative=j4)


def cluster(f, m):
    M = to_M(m)
    data = block_data(f, M, 4)
    mu, V = data[:2]
    require(mu[1]-mu[0] > 1e-6, "j=4 lowest mode is not isolated")
    d = np.asarray([eigen_derivative(f, data, M, 4, U)[0] for U in PLANE])
    return mu[0], V[:, 0], (5/(4*math.sqrt(mu[0])))*d, d


def one_cluster(f, m0, breathing):
    grad, H0 = neutral_tree(m0, T, S)
    require(np.linalg.norm(grad) < 1e-10, "not the sourced classical minimum")
    wc2, basis = np.linalg.eigh(H0)
    c = to_neutral(breathing)
    require(abs(basis[:, 0]@c) > 1-1e-10 and wc2[0] > 0, "wrong breathing direction")
    mu0, V0, force0, dmu = cluster(f, m0)
    Hdiff = (neutral_tree(m0+c, T, S)[1]-neutral_tree(m0-c, T, S)[1])/2
    slow_slope = float(c@Hdiff@c)

    def detuning(m):
        mu, *_ = cluster(f, m)
        w2 = np.linalg.eigvalsh(neutral_tree(m, T, S)[1])[0]
        return {"pair_squared": float(4*mu), "bare_slow_squared": float(w2),
                "bare_detuning": float(4*mu-w2)}

    cases = []
    for g2 in (.002, .004):
        gamma = 8*g2
        lead = -gamma*np.linalg.solve(H0, force0)

        def grad(m):
            return neutral_tree(m, T, S)[0]+gamma*cluster(f, m)[2]

        r = root(grad, m0+lead, tol=1e-10)
        m = r.x
        change = m-m0
        residual = float(np.linalg.norm(grad(m)))
        require(residual < 1e-8 and np.linalg.norm(change) < .1, "restricted stationary root failed")
        fd = np.column_stack([(grad(m+1e-5*e)-grad(m-1e-5*e))/(2e-5) for e in np.eye(2)])
        require(np.linalg.norm(fd-fd.T) < 1e-6 and np.linalg.eigvalsh(fd)[0] > 0,
                "restricted stationary point is not a neutral minimum")
        overlaps = [float(abs(np.vdot(V0, cluster(f, m0+h*change)[1]))**2) for h in np.linspace(0, 1, 5)]
        require(min(overlaps) > .98, "j=4 branch identity not retained")
        one_d = float(-gamma*(force0@c)/wc2[0])
        cases.append(dict(g2=g2, gamma=gamma, delta_m=change.tolist(),
                          along_breathing=float(change@c), hand_breathing_shift=one_d,
                          linear_displacement=lead.tolist(), restricted_residual=residual,
                          min_j4_branch_overlap=min(overlaps), detuning=detuning(m)))
    return dict(center=detuning(m0), force_M_coordinates=force0.tolist(),
                force_along_breathing=float(force0@c), pair_squared_slope=float(4*dmu@c),
                slow_squared_slope=slow_slope, total_detuning_slope=float(4*dmu@c)-slow_slope, cases=cases)


def archived_finite_projection(points, stencils):
    import helike_m3_zeta as z
    # Same first window and basis as the deposited background_deep analysis.
    z.POWERS = [0., .5, 1., 1.5, 2., 2.5, 3.]
    windows = []
    for low, high in ((.003, .02), (.004, .03)):
        z.TAU_FIT = np.geomspace(low, high, 48)
        rows = []
        for h in (.05, .1):
            _, plus, minus = stencils["C", h]
            ep = z.zeta_fast(points[0], plus, tau0=high)
            em = z.zeta_fast(points[0], minus, tau0=high)
            rows.append(dict(h=h, slope=(ep["dE0_fast"]-em["dE0_fast"])/(2*h),
                             log_slope=(ep["dC"]-em["dC"])/(2*h)))
        windows.append(dict(window=[low, high], rows=rows, richardson=richardson(*(x["slope"] for x in rows))))
    neutral_directions = sum(int(np.linalg.norm(U-to_M(to_neutral(U)))<1e-7)
                             for (name,h), (U,_,_) in stencils.items() if h == .05)
    require(neutral_directions == 1, "archive direction inventory changed")
    return dict(scheme="zeta muR=1; archived windows and first basis; one projection only",
                recorded_neutral_directions=neutral_directions, required_independent_directions=2,
                windows=windows,
                status="HOLD_FULL_EQUILIBRIUM")


def write_evidence(out, evidence):
    payload = json.dumps(evidence, indent=2, allow_nan=False)
    with out.open("x", encoding="utf-8") as stream:
        stream.write(payload+"\n")
    return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("builder", type=Path)
    parser.add_argument("spectra", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    require(not args.out.exists(), "refuse to overwrite evidence")
    method = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromName("test_lowest_note_equilibrium"))
    require(method.wasSuccessful() and method.testsRun == 4, "method tests failed")
    for path, name in [(args.builder, "fast_blocks.py"), (args.spectra/T3, T3),
                       (args.spectra/"deep_meta.json", "deep_meta.json")]:
        require(hashlib.sha256(path.read_bytes()).hexdigest() == SOURCES[name], name+" changed")
    f = runpy.run_path(str(args.builder))
    with gzip.open(args.spectra/T3, "rt", encoding="utf-8") as stream:
        points = json.load(stream)["results"]["points"]
    M = np.asarray(points[0]["field"])
    m0 = to_neutral(M)
    require(np.linalg.norm(M-to_M(m0)) < 1e-14, "background is not neutral")
    stencils = archived_stencils(points, M)
    force = force_check(f, M, stencils)
    C, removed = neutral_direction(stencils["C", .05][0], f["EPS"][:,0,:])
    toy = one_cluster(f, m0, C)
    mc = to_M([2/math.sqrt(T), 2*math.sqrt(2)])
    endpoint = {}
    for j in (2, 4):
        mu, V = f["slice_modes"](mc, T, j)
        endpoint[str(j)] = dict(floor=float(mu[0]), matched_4_over_t=int(np.count_nonzero(abs(mu-4/T)<1e-9)))
    projected = archived_finite_projection(points, stencils)
    evidence = dict(status="PASS_RESTRICTED_CONTROL_FULL_EQUILIBRIUM_HELD",
                    method_tests=method.testsRun, inputs_sha256={n:SOURCES[n] for n in
                    ("fast_blocks.py",T3,"deep_meta.json")}, removed_nonneutral_component=removed,
                    force_oracle=force, j4_only=toy, flat_endpoint=endpoint, finite_projection=projected)
    print(write_evidence(args.out, evidence))


if __name__ == "__main__":
    main()
