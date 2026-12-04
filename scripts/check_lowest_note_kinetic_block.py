"""Replay the registered sourced low-pair Gaussian benchmark, not finite kappa."""

import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import runpy
import unittest

import numpy as np

from check_lowest_note_fast_blocks import SOURCES
from lowest_note_kinetic_block import (
    Block, Pair, PARITY_TOL, constant_mass, control_block, matrix_frequencies,
    neutral_direction, ordered_strength, symmetric_strength, verify_parity,
)


T3 = "zp_t3.0_j200_61233664.json.gz"
PRIOR_SHA = "5e664c90bcfe5b7f1d128414e691a31b438299c8cecfc5be66e116f3a7ff1886"
STEPS = (1e-4, 5e-5, 2.5e-5)
LABELS = ("H", "H_perp", "C")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def check_input(path, expected):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == expected,
            f"unregistered input: {path.name}")


def extract(builder, archive, prior):
    points = json.load(gzip.open(archive/T3, "rt", encoding="utf-8"))["results"]["points"]
    catalog = json.loads((archive/"deep_meta.json").read_text(encoding="utf-8"))
    M = np.asarray(points[0]["field"])
    u_H, u_C = [(np.asarray(points[i]["field"])-np.asarray(points[i+1]["field"]))/0.1
                for i in (1, 5)]
    axis = builder["EPS"][:, 0, :]
    u_C, removed = neutral_direction(u_C, axis)
    directions = (u_H, (axis@u_H-u_H@axis)/2, u_C)
    slow = 2*np.asarray(catalog["omega"])[[3, 4, 5]]
    require(np.allclose(M, prior["M"], atol=0, rtol=0), "center differs from prior receipt")
    require(np.allclose(slow[[0, 2]], prior["sourced_slow_frequencies_YM_units"], rtol=0, atol=1e-14),
            "sourced frequencies differ from prior receipt")
    require(abs(slow[0]-slow[1]) < 2e-8, "sourced Helike doublet split exceeds archived tolerance")
    flat = np.stack([u.ravel() for u in directions])
    require(np.allclose(flat@flat.T, np.eye(3), rtol=0, atol=1e-10), "slow directions not orthonormal")
    G0 = builder["gauge"](M, 3, 0)
    require(np.linalg.norm(G0.conj().T@flat.T) < 1e-10, "slow lift not horizontal")
    return M, directions, [float(slow[0]), float(slow[0]), float(slow[2])], removed


def vertices(builder, M, directions, prior_rows):
    results, pairs, C = {}, {label: [] for label in LABELS}, np.zeros((3, 3), complex)
    for j, charges in ((2, [-1, 1]), (4, [0])):
        mu, V = builder["slice_modes"](M, 3, j)
        cluster = V[:, abs(mu-mu[0]) < 1e-8]
        require(cluster.shape[1] == len(charges), "wrong cluster dimension")
        require(abs(mu[0]-prior_rows[j]["mu"]) < 1e-10, "unregistered pole")
        omega = math.sqrt(mu[0])
        d = j+1
        S = builder["EPS"][:, 0, :]
        charge_op = 1j*(np.kron(np.kron(S, np.eye(3)), np.eye(d))
                     + np.kron(np.kron(np.eye(3), S), np.eye(d))
                     + np.kron(np.eye(9), -1j*builder["spin"](j)[0]))
        actual_charge, U = np.linalg.eigh(cluster.conj().T@charge_op@cluster)
        require(np.allclose(actual_charge, charges, atol=1e-9, rtol=0), "wrong axial weights")
        cluster = cluster@U
        require(np.linalg.norm(charge_op@cluster-cluster*actual_charge) < 1e-9, "charge not invariant")
        G = builder["gauge"](M, 3, j)
        require(np.linalg.norm(G.conj().T@cluster) < 1e-10, "cluster not transverse")
        require(np.linalg.svd(G, compute_uv=False)[-1] > 1e-8, "scalar rank deficient")
        R_inv = G.conj().T@G

        def compressed(field):
            N = builder["slice_basis"](field, 3, j)
            require(N.shape == V.shape, "moving slice rank changed")
            P = N@N.conj().T
            return P@builder["hessian"](field, 3, j)@P

        rho = []
        row = {"mu": float(mu[0]), "charge": actual_charge.tolist(), "modes": {}}
        for label, u in zip(LABELS, directions):
            D = [cluster.conj().T@(compressed(M+h*u)-compressed(M-h*u))@cluster/(2*h)
                 for h in STEPS]
            require(max(np.linalg.norm(x-D[-1], "fro") for x in D) < 1e-6,
                    "moving-slice derivative unstable at registered steps")
            last = D[-1]
            require(np.linalg.norm(last-last.conj().T) < 1e-8, "non-Hermitian magnetic derivative")
            if label.startswith("H"):
                require(np.max(abs(np.diag(last))) < 1e-7, "forbidden Helike diagonal")
                if j == 2:
                    require(abs(abs(last[0, 1])-0.41571694) < 1e-6, "missing j=2 Helike vertex")
            elif j == 2:
                require(abs(last[0, 1]) < 1e-7 and
                        np.allclose(abs(np.diag(last)), [0.0453053]*2, rtol=0, atol=1e-6),
                        "missing opposite-charge pair or forbidden breathing off-diagonal")
            else:
                require(abs(last[0, 0]-2.67261038) < 1e-6, "missing j=4 breathing vertex")
            strength = ordered_strength(last, omega, d)
            # A real symmetric derivative can be evaluated in its real eigenbasis for this norm.
            explicit = symmetric_strength(np.diag(np.linalg.eigvalsh(last)), omega, d)
            require(abs(strength-explicit) < 1e-10, "ordered/symmetric count disagrees")
            allowed = j == 2 or label == "C"
            if allowed:
                pairs[label].append(Pair(j, 2*omega, strength))
            row["modes"][label] = {
                "pair_retained": allowed, "strength": strength if allowed else 0.,
                "derivative_abs_by_step": [abs(x).tolist() for x in D],
            }
            rho.append(np.einsum("abc,kc,kbdn->adn", builder["EPS"], u,
                                 cluster.reshape(3, 3, d, -1)).reshape(3*d, -1))
        terms = [np.linalg.solve(R_inv, r) for r in rho]
        gram = (3*d/(2*omega))*np.asarray([[np.vdot(a, b) for b in terms] for a in rho])
        C += gram
        row["coulomb_metric_by_slow_mode"] = np.diag(gram).real.tolist()
        results[str(j)] = row
    require(np.linalg.norm(C-C.conj().T) < 1e-10 and np.min(np.linalg.eigvalsh(C)) >= 0,
            "Coulomb metric not positive Hermitian")
    require(np.max(abs(C-np.diag(np.diag(C)))) < 1e-9, "Coulomb contact mixes slow charges")
    require(abs(C[0, 0]-C[1, 1]) < 1e-9, "Coulomb contact splits the Helike doublet")
    return results, pairs, np.diag(C).real


def unsourced_control(builder, M, directions, pairs):
    mu, V = builder["slice_modes"](M, 3, 0)
    result = {}
    for label, direction in zip(LABELS, directions):
        weights = abs(V.conj().T@direction.ravel())**2
        center = mu[np.argmax(weights)]
        overlap = float(weights[abs(mu-center) < 1e-8].sum())
        require(center > 0 and overlap > 0.99, "unsourced slow cluster not identified")
        w = math.sqrt(center)
        shifted = {str(p.j): p.delta-w for p in pairs[label]}
        require(max(shifted.values()) < 0, "unsourced detuning sign did not flip")
        result[label] = {"omega": w, "squared_cluster_overlap": overlap, "pair_minus_slow": shifted}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("builder", type=Path)
    parser.add_argument("spectra", type=Path)
    parser.add_argument("prior", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        require(not args.out.exists(), "refuse to overwrite evidence; choose a new receipt")
    suite = unittest.defaultTestLoader.loadTestsFromName("test_lowest_note_kinetic_block")
    tests = unittest.TextTestRunner(verbosity=1).run(suite)
    require(tests.wasSuccessful() and tests.testsRun == 7, "method and mutation gates did not pass")
    for path, sha in ((args.builder, SOURCES["fast_blocks.py"]), (args.spectra/T3, SOURCES[T3]),
                      (args.spectra/"deep_meta.json", SOURCES["deep_meta.json"]), (args.prior, PRIOR_SHA)):
        check_input(path, sha)
    archived = json.loads(args.prior.read_text(encoding="utf-8"))
    require(archived["status"] == "PASS", "prior block audit not passed")
    arb = archived["control"]
    builder = runpy.run_path(str(args.builder))
    M, directions, slow, removed = extract(builder, args.spectra, arb)
    cluster, pairs, C = vertices(builder, M, directions, {row["j"]: row for row in arb["pairs"]})
    vol = 2*math.pi**2*math.sqrt(3)
    runs = []
    for g2 in (0.002, 0.004):
        cases = {}
        for label, w, c in zip(LABELS, slow, C):
            block = control_block(label, w, g2/vol, float(c), tuple(pairs[label]))
            require(min(p.delta for p in block.pairs) > w, "not the sourced positive detunings")
            schur = verify_parity(block)
            direct = matrix_frequencies(block)
            cases[label] = {
                "slow": w, "retained_pairs": [p.j for p in block.pairs],
                "direct": direct.tolist(), "schur": schur.tolist(),
                "max_absolute_error": float(np.max(abs(direct-schur))),
                "constant_mass_slow": constant_mass(block),
                "slow_pole_shift_YM_units": float(schur[0]-w),
            }
        require(np.allclose(cases["H"]["schur"], cases["H_perp"]["schur"], atol=PARITY_TOL, rtol=0),
                "Helike polarizations disagree")
        runs.append({"g2": g2, "modes": cases})

    planted = Block(2, 0.002, 0, (Pair(2, 2.001, 0.5),))
    planted_roots = verify_parity(planted)
    miss = abs(planted_roots[0]-constant_mass(planted))
    require(miss > 0.002, "constant mass was not falsified")
    result = {
        "status": "PASS_LOW_BLOCK_ONLY", "setting": {"t": 3, "s": 1.15, "M": M.tolist(), "volume": vol},
        "breathing_nonneutral_component_removed": removed,
        "input_hashes": {name: SOURCES[name] for name in ("fast_blocks.py", T3, "deep_meta.json")}
                        | {"prior_receipt.json": PRIOR_SHA},
        "cluster": cluster, "runs": runs,
        "method_and_mutation_tests_passed": tests.testsRun,
        "unsourced_frequencies_only": unsourced_control(builder, M, directions, pairs),
        "planted_resonance": {"roots": planted_roots.tolist(), "constant_mass": constant_mass(planted),
                              "absolute_lowest_error": float(miss)},
        "finite_kappa": {"status": "HELD", "missing": [
            "complete Gauss-completed and sourced finite vertices",
            "finite electric matching condition in the same scheme as the static potential",
            "remaining fast channels and a cutoff-stable remainder",
        ]},
    }
    output = json.dumps(result, indent=2)
    if args.out:
        with args.out.open("x", encoding="utf-8") as stream:
            stream.write(output + "\n")
    print(output)


if __name__ == "__main__":
    main()
