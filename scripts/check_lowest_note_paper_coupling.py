"""Rerun the registered low-block parity gates in reduced paper coupling units."""

import argparse
from dataclasses import replace
import hashlib
import json
import math
from pathlib import Path
import unittest

import numpy as np

from lowest_note_kinetic_block import (
    Block, Pair, PARITY_TOL, bracket_roots, constant_mass, control_block,
    frequency_roots, matrix_modes, verify_parity,
)


LABELS = ("H", "H_perp", "C")
BASELINE_SHA = "6a29bab3b9d0547ef4d68eae8de6adf628db55673ebefcb3ab722a643badd207"
STATIC_SHA = "82d95222b466569ceb5e2e399f0aae7b8ba6b43b59263264f3baf1eb17970495"


def require(ok, description):
    if not ok:
        raise ValueError(description)


def paper_gamma(paper_g2):
    require(math.isfinite(paper_g2) and paper_g2 >= 0, "invalid paper coupling")
    return 8*paper_g2


def audit_scale(gamma, g2):
    # Substitute p_M = p_q/(2g) into H_YM/2.
    coefficient = gamma/(16*g2)
    require(abs(coefficient-0.5) < 1e-14, "incorrect reduced kinetic normalization")
    return coefficient


def pinned(path, expected):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected, f"unregistered source: {path.name}")
    return json.loads(data)


def verify_mutants(block, old_gamma):
    j2, j4 = block.pairs
    require((j2.j, j4.j) == (2, 4), "wrong neutral inventory for mutation gate")
    chi0 = sum(2*p.strength/p.delta for p in block.pairs)

    def forward_only(x):
        z = math.sqrt(x)
        chi = sum(p.strength*(1/(p.delta-z)-1/p.delta) for p in block.pairs)
        return block.slow**2-block.metric*x-block.gamma*chi

    mutants = {
        "wrong_scale": frequency_roots(replace(block, gamma=old_gamma)),
        "omit_static": frequency_roots(replace(block, slow=math.sqrt(block.slow**2-block.gamma*chi0))),
        "forward_only": bracket_roots([p.delta**2 for p in block.pairs], forward_only, pad=1e-12),
        "shift_pole": frequency_roots(replace(block, pairs=(replace(j2, delta=j2.delta+0.005), j4))),
        "drop_j2": frequency_roots(replace(block, pairs=(j4,))),
        "identical_pair_factor": frequency_roots(replace(block, pairs=(j2, replace(j4, strength=2*j4.strength)))),
    }
    for label, candidate in mutants.items():
        try:
            verify_parity(block, candidate=candidate)
        except ValueError as error:
            require("frequency parity" in str(error), f"unexpected error for {label}")
        else:
            raise ValueError(f"mutation escaped parity: {label}")
    return list(mutants)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prior_block_receipt", type=Path)
    parser.add_argument("static_potential_receipt", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        require(not args.out.exists(), "refuse to overwrite evidence")
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name) for name in
                               ("test_lowest_note_kinetic_block", "test_lowest_note_paper_coupling"))
    tested = unittest.TextTestRunner(verbosity=1).run(suite)
    require(tested.wasSuccessful() and tested.testsRun == 10, "method or scale tests failed")
    old = pinned(args.prior_block_receipt, BASELINE_SHA)
    static = pinned(args.static_potential_receipt, STATIC_SHA)
    require(old["status"] == "PASS_LOW_BLOCK_ONLY" and old["setting"]["t"] == 3
            and old["setting"]["s"] == 1.15, "wrong sourced receipt")
    volume = old["setting"]["volume"]
    reference = static["background"]["helike_mode"]
    omega, curvature, observed = [reference[key] for key in ("omega", "H_zeta", "dw_zeta_002")]
    from_gamma = paper_gamma(0.002)*curvature/(8*omega)
    from_paper = 0.002*curvature/omega
    require(max(abs(from_gamma-observed), abs(from_paper-observed)) < 5e-14,
            "unit map does not reproduce the saved static potential shift")
    cases = []
    for run, g2 in zip(old["runs"], (0.002, 0.004), strict=True):
        require(run["g2"] == g2, "wrong control sequence")
        modes = {}
        for i, mode in enumerate(LABELS):
            row = run["modes"][mode]
            clusters = old["cluster"]
            terms = tuple(Pair(j, 2*math.sqrt(clusters[str(j)]["mu"]), clusters[str(j)]["modes"][mode]["strength"])
                          for j in row["retained_pairs"])
            coulomb = sum(clusters[str(j)]["coulomb_metric_by_slow_mode"][i] for j in (2, 4))
            block = control_block(mode, row["slow"], paper_gamma(g2), coulomb, terms)
            # Recover the legacy calculation before changing its gamma.
            legacy = frequency_roots(replace(block, gamma=g2/volume))
            require(np.allclose(legacy, row["schur"], rtol=0, atol=PARITY_TOL),
                    "legacy control no longer reproduces")
            schur = verify_parity(block)
            direct, weights = matrix_modes(block)
            require(np.allclose(direct, schur, rtol=0, atol=PARITY_TOL), "root with weight differs")
            require(np.allclose(weights.sum(axis=0), 1, rtol=0, atol=1e-13),
                    "wrong mass-normalized weights")
            modes[mode] = dict(ordered_pairs=[p.j for p in terms], direct=direct.tolist(), schur=schur.tolist(),
                               max_error=float(np.max(abs(direct-schur))),
                               lowest_mass_normalized_weights=weights[:, 0].tolist(),
                               constant_mass_slow=constant_mass(block))
            if mode == "C":
                mutated = verify_mutants(block, g2/volume)
                j4 = terms[1]
                coupling = math.sqrt(2*block.gamma*j4.delta*j4.strength)
                detuning = j4.delta**2-block.slow**2
                require(coupling > detuning > 0, "registered near-resonant diagnostic did not reproduce")
        require(np.allclose(modes["H"]["direct"], modes["H_perp"]["direct"], rtol=0, atol=PARITY_TOL),
                "Helike polarizations disagree")
        gap = (modes["C"]["direct"][0]-modes["H"]["direct"][0])/2
        require(gap < 0, "no ordering reversal in the finite benchmark")
        cases.append(dict(paper_g2=g2, gamma=paper_gamma(g2), legacy_gamma=g2/volume,
                          reduced_kinetic_coefficient=audit_scale(paper_gamma(g2), g2),
                          reduced_breathing_minus_helike=gap, modes=modes,
                          j4_raw_coupling=coupling, j4_bare_squared_detuning=detuning,
                          rejected_mutations=mutated))
    harmonic = {label: old["runs"][0]["modes"][label]["slow"] for label in LABELS}
    result = {
        "status": "PASS_PAPER_COUPLING_GAUSSIAN_ONLY", "tests_passed": tested.testsRun,
        "inputs_sha256": {"prior_block_receipt": BASELINE_SHA, "static_potential_receipt": STATIC_SHA},
        "setting": old["setting"],
        "static_anchor": dict(omega=omega, curvature=curvature, archived_shift=observed,
                              calculated_shift_from_gamma=from_gamma, calculated_shift_from_paper=from_paper),
        "gamma_ratio_to_legacy": 8*volume, "runs": cases, "harmonic": harmonic,
        "harmonic_reduced_gap": (harmonic["C"]-harmonic["H"])/2,
        "unsourced": old["unsourced_frequencies_only"],
        "finite_kappa": {"status": "HELD", "missing": old["finite_kappa"]["missing"]},
    }
    output = json.dumps(result, indent=2)
    if args.out:
        with args.out.open("x", encoding="utf-8") as stream:
            stream.write(output+"\n")
    print(output)


if __name__ == "__main__":
    main()
