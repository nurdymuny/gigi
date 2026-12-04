"""Replay the sourced low-pair block at two prescribed fields (no force fit)."""

import argparse
from dataclasses import replace
import hashlib
import math
from pathlib import Path
import runpy
import unittest

import numpy as np

from check_lowest_note_equilibrium import (
    PLANE, S, T, neutral_tree, parallel_derivative, to_M, to_neutral, write_evidence,
)
from check_lowest_note_fast_blocks import SOURCES
from check_lowest_note_paper_coupling import (
    BASELINE_SHA, LABELS, paper_gamma, pinned, require, verify_mutants,
)
from lowest_note_kinetic_block import (
    PARITY_TOL, Pair, control_block, matrix_frequencies, matrix_modes,
    ordered_strength, symmetric_strength, verify_parity,
)


CONFIG = ((0.002, "0.002"), (0.004, "0.004"))
SHIFT_SHA = "925893519b4821ae1407356a67e67b8e908054e39568475c8697f79d02c233e6"
FORCE_SHA = "0ab1eec8e5f1df53a1bc3d8c1f6c789c6ea571ac9f053d3a131b335fefc4bf8e"
DRIVER_SHA = "5297a6da78f6cd14fef4ad06d519a9f644c1fa2bbba741266116eac1285505b9"
PAPER_SHA = "10c76da9b0fd1df4257f3390d03459138f8dbe57e6a5701e784ab3026158f162"


def freeze_vertices(local, centre):
    require(tuple(p.j for p in local.pairs) == tuple(p.j for p in centre.pairs),
            "cannot freeze different cluster identities")
    return replace(local, coulomb=centre.coulomb, pairs=tuple(
        replace(p, strength=q.strength) for p, q in zip(local.pairs, centre.pairs, strict=True)
    ))


def slow_data(f, M, archived_breathing):
    a, b = (1-S)*(T-2*S), (1-S)*((1-S)/T-S)
    H = f["hessian"](M, T, 0)-4*np.kron(np.diag([a, b, b]), np.eye(3))
    N = f["slice_basis"](M, T, 0)
    require(N.shape == (9, 6), "homogeneous slice rank changed")
    P = N@N.conj().T
    H = P@H@P

    plane = PLANE.reshape(2, 9)
    _, K = neutral_tree(to_neutral(M), T, S)
    require(np.linalg.norm(plane@H@plane.T-K) < 1e-10, "neutral tree Hessians differ")
    w2, V = np.linalg.eigh(K)
    uC = to_M(V[:, 0])
    if np.vdot(archived_breathing, uC) < 0:
        uC = -uC
    uH = np.zeros((3, 3))
    uH[1, 2] = uH[2, 1] = -1/math.sqrt(2)
    axis = f["EPS"][:, 0, :]
    dirs = (uH, (axis@uH-uH@axis)/2, uC)
    slow = []
    for u in dirs:
        v = u.ravel()
        lam = float(np.vdot(v, H@v).real)
        require(lam > 0 and np.linalg.norm(P@v-v) < 1e-10
                and np.linalg.norm(H@v-lam*v) < 1e-10, "wrong sourced slow polarization")
        slow.append(math.sqrt(lam))
    require(abs(slow[2]**2-w2[0]) < 1e-10 and abs(slow[0]-slow[1]) < 1e-10,
            "sourced slow frequencies disagree")
    return dirs, slow


def cluster_data(f, M, j, charges):
    mu, V = f["slice_modes"](M, T, j)
    keep = abs(mu-mu[0]) < 1e-8
    require(mu[0] > 0 and keep.sum() == len(charges) and mu[~keep][0]-mu[0] > 1e-6,
            "fast cluster is not positive and isolated")
    V = V[:, keep]
    d = j+1
    I, A = np.eye(3), f["EPS"][:, 0, :]
    Q = 1j*(np.kron(np.kron(A, I)+np.kron(I, A), np.eye(d))
            + np.kron(np.eye(9), -1j*f["spin"](j)[0]))
    weights, R = np.linalg.eigh(V.conj().T@Q@V)
    V = V@R
    G = f["gauge"](M, T, j)
    require(np.allclose(weights, charges, atol=1e-9, rtol=0)
            and np.linalg.norm(Q@V-V*weights) < 1e-9
            and np.linalg.norm(G.conj().T@V) < 1e-10
            and np.linalg.svd(G, compute_uv=False)[-1] > 1e-8, "fast slice or charge changed")
    return float(mu[0]), V, G, float(mu[~keep][0]-mu[0])


def field_data(f, M, archived_breathing, reference=None):
    dirs, slow = slow_data(f, M, archived_breathing)
    pairs, frames, diagnostics = {label: [] for label in LABELS}, {}, {}
    contact = np.zeros((3, 3), complex)
    movement_signal = 0.
    for j, charges in ((2, [-1, 1]), (4, [0])):
        mu, V, G, isolation = cluster_data(f, M, j, charges)
        frames[j] = V
        overlap = (1. if reference is None else
                   float(np.linalg.svd(reference[j].conj().T@V, compute_uv=False)[-1]**2))
        require(overlap > 0.98, "cluster identity not transported from the centre")
        d, omega = j+1, math.sqrt(mu)
        H = f["hessian"](M, T, j)
        R = G.conj().T@G

        def projected(field):
            N = f["slice_basis"](field, T, j)
            require(N.shape == (9*d, 6*d), "fast slice changed rank near a field")
            P = N@N.conj().T
            return P@f["hessian"](field, T, j)@P

        rho, modes = [], {}
        for label, u in zip(LABELS, dirs, strict=True):
            # Polarization is exact for a quadratic H and an affine G.
            dH = (f["hessian"](M+u, T, j)-f["hessian"](M-u, T, j))/2
            dG = f["gauge"](M+u, T, j)-G
            D = parallel_derivative(V, G, dG, H, dH)
            h = 2.5e-5
            oracle = V.conj().T@(projected(M+h*u)-projected(M-h*u))@V/(2*h)
            error = float(np.linalg.norm(D-oracle, "fro"))
            without_motion = float(np.linalg.norm(V.conj().T@dH@V-oracle, "fro"))
            movement_signal = max(movement_signal, without_motion)
            require(error < 2e-7 and np.linalg.norm(D-D.conj().T) < 1e-10,
                    "moving-slice derivative failed the independent gate")
            allowed = label == "C" or j == 2
            if label == "C":
                require(np.linalg.norm(D-np.diag(np.diag(D))) < 1e-9,
                        "forbidden neutral off-diagonal")
            else:
                require(np.linalg.norm(np.diag(D)) < 1e-9, "forbidden Helike diagonal")
            strength = ordered_strength(D, omega, d)
            require(abs(strength-symmetric_strength(np.diag(np.linalg.eigvalsh(D)), omega, d)) < 1e-10,
                    "incorrect symmetrized pair strength")
            require(strength > 1e-10 if allowed else strength < 1e-18, "wrong axial pair inventory")
            if allowed:
                pairs[label].append(Pair(j, 2*omega, strength))
            modes[label] = dict(strength=strength, derivative_abs=abs(D).tolist(),
                                derivative_error=error, deleted_frame_error=without_motion)
            rho.append(np.einsum("abc,kc,kbdn->adn", f["EPS"], u,
                                 V.reshape(3, 3, d, -1)).reshape(3*d, -1))
        solved = [np.linalg.solve(R, r) for r in rho]
        B = (3*d/(2*omega))*np.array([[np.vdot(a, b) for b in solved] for a in rho])
        contact += B
        diagnostics[str(j)] = dict(mu=mu, charges=charges, isolation=isolation,
                                   min_squared_transport_overlap=overlap, modes=modes,
                                   coulomb_by_mode=np.diag(B).real.tolist())
    require(np.linalg.norm(contact-contact.conj().T) < 1e-10
            and np.linalg.eigvalsh(contact)[0] >= 0
            and np.linalg.norm(contact-np.diag(np.diag(contact))) < 1e-9
            and abs(contact[0, 0]-contact[1, 1]) < 1e-9, "wrong Coulomb contact geometry")
    require(movement_signal > 2e-7, "deleting the moving-frame term escaped detection")
    return (dirs, slow, pairs, np.diag(contact).real, frames, diagnostics)


def blocks(field, g2):
    _, slow, pairs, C, _, _ = field
    return {label: control_block(label, w, paper_gamma(g2), float(c), tuple(pairs[label]))
            for label, w, c in zip(LABELS, slow, C, strict=True)}


def check_centre(field, original):
    _, slow, pairs, C, _, clusters = field
    saved = original["cluster"]
    require(all(abs(slow[i]-original["runs"][0]["modes"][k]["slow"]) < 2e-7
                for i, k in enumerate(LABELS)), "archived sourced centre frequencies changed")
    for j in (2, 4):
        old, rebuilt = saved[str(j)], clusters[str(j)]
        require(abs(rebuilt["mu"]-old["mu"]) < 1e-10
                and np.allclose(rebuilt["coulomb_by_mode"], old["coulomb_metric_by_slow_mode"],
                                atol=2e-7, rtol=0), "archived centre cluster/contact changed")
    for label in LABELS:
        for p in pairs[label]:
            require(abs(p.strength-saved[str(p.j)]["modes"][label]["strength"]) < 2e-7,
                    "archived centre pair changed")
    require(np.allclose(C, sum(np.asarray(saved[str(j)]["coulomb_metric_by_slow_mode"])
                              for j in (2, 4)), atol=2e-7, rtol=0), "archived total contact changed")


def roots_table(entries):
    modes = {}
    for label, block in entries.items():
        schur = verify_parity(block)
        direct, weights = matrix_modes(block)
        require(np.allclose(direct, schur, atol=PARITY_TOL, rtol=0)
                and np.allclose(weights.sum(axis=0), 1, atol=1e-13, rtol=0),
                "root weight normalization or parity failed")
        modes[label] = dict(slow=block.slow, contact=block.coulomb, kinetic_metric=block.metric,
                            ordered_pairs=[vars(p) for p in block.pairs],
                            direct=direct.tolist(), schur=schur.tolist(),
                            error=float(np.max(abs(direct-schur))),
                            lowest_weights=weights[:, 0].tolist())
    require(np.allclose(modes["H"]["direct"], modes["H_perp"]["direct"], atol=PARITY_TOL, rtol=0),
            "Helike doublet split")
    return modes, (modes["C"]["direct"][0]-modes["H"]["direct"][0])/2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("fast_blocks", "centre_force_driver", "force", "shift", "original", "paper"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    require(not args.out.exists(), "refuse to overwrite evidence")
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in (
        "test_lowest_note_kinetic_block", "test_lowest_note_paper_coupling",
        "test_lowest_note_displaced_block",
    ))
    tests = unittest.TextTestRunner(verbosity=1).run(suite)
    require(tests.wasSuccessful() and tests.testsRun == 11, "focused gates did not pass")
    sources = {args.fast_blocks: SOURCES["fast_blocks.py"], args.centre_force_driver: DRIVER_SHA,
               args.force: FORCE_SHA, args.shift: SHIFT_SHA, args.original: BASELINE_SHA,
               args.paper: PAPER_SHA}
    for path, sha in sources.items():
        require(hashlib.sha256(path.read_bytes()).hexdigest() == sha, f"unregistered input {path.name}")
    force, shift = pinned(args.force, FORCE_SHA), pinned(args.shift, SHIFT_SHA)
    original, paper = pinned(args.original, BASELINE_SHA), pinned(args.paper, PAPER_SHA)
    require(shift["sha256"]["input"] == FORCE_SHA and shift["sha256"]["centre_force.py"] == DRIVER_SHA
            and shift["sha256"]["fast_blocks.py"] == SOURCES["fast_blocks.py"],
            "centre force driver or receipt provenance changed")
    f = runpy.run_path(str(args.fast_blocks))
    M0 = np.asarray(force["M0"])
    require(np.array_equal(M0, original["setting"]["M"]), "not the archived sourced centre")
    u0 = np.asarray(force["uC"])
    centre = field_data(f, M0, u0)
    check_centre(centre, original)
    result = dict(status="PASS_DISPLACED_FIXED_FIELD_GAUSSIAN_ONLY", t=T, s=S,
                  scale_mu_R=1, equilibrium_status="HOLD_EQUILIBRIUM",
                  tests_passed=tests.testsRun, hashes=dict(
                      fast_blocks=SOURCES["fast_blocks.py"], force_driver=DRIVER_SHA, force=FORCE_SHA,
                      shift=SHIFT_SHA, original_low_block=BASELINE_SHA, paper_coupling=PAPER_SHA),
                  centre_clusters=centre[-1], cases=[])
    for (g2, key), prior in zip(CONFIG, paper["runs"], strict=True):
        M = np.diag(shift["couplings"][key]["Mstar_median"])
        require(np.max(abs(M-M0)) < 0.01 and M[1, 1] == M[2, 2], "wrong displaced input")
        local = field_data(f, M, u0, centre[-2])
        baseline, rebuilt = blocks(centre, g2), blocks(local, g2)
        frozen = {k: freeze_vertices(rebuilt[k], baseline[k]) for k in LABELS}
        c_modes, c_gap = roots_table(baseline)
        r_modes, r_gap = roots_table(rebuilt)
        f_modes, f_gap = roots_table(frozen)
        require(g2 == prior["paper_g2"] and abs(c_gap-prior["reduced_breathing_minus_helike"]) < 2e-7,
                "failed to reproduce corrected archive")
        for k in ("H", "C"):
            require(np.allclose(c_modes[k]["direct"], prior["modes"][k]["direct"], atol=2e-7, rtol=0),
                    "centre poles disagree with the paper-coupling record")
            with unittest.TestCase().assertRaisesRegex(ValueError, "frequency parity"):
                verify_parity(rebuilt[k], candidate=matrix_frequencies(frozen[k]))
        mutants = verify_mutants(rebuilt["C"], prior["legacy_gamma"])
        result["cases"].append(dict(paper_g2=g2, gamma=paper_gamma(g2), fixed_field=M.tolist(),
                                    clusters=local[-1], centre_modes=c_modes, rebuilt_modes=r_modes,
                                    frozen_modes=f_modes, centre_gap=c_gap, rebuilt_gap=r_gap,
                                    frozen_gap=f_gap, rejected_mutations=mutants+["frozen_vertices"]))
        print(f"g^2={g2}: centre {c_gap:+.9f}, frozen {f_gap:+.9f}, rebuilt {r_gap:+.9f}")
    write_evidence(args.out, result)


if __name__ == "__main__":
    main()
