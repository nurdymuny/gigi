"""Refit archived kinetic-log samples; never rebuild the sector spectra."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np


HASHES = {
    "fast_blocks.py": "3168725d548f797c8ad2b44db01d347236f4fe77fcdc1d0a65f8dd9799547f39",
    "kinetic_log_test.py": "bdab8909f3bcc95a1f0ac97438872c0e00140ec477082651575befef949c43a3",
    "kinetic_log_test.json": "91a0ae94e5ff36c0059c056d0e24e45752c3b627717d052483545b75c7073515",
    # Portable copy; the original log SHA-256 is recorded in the refit receipt.
    "kinetic_log_test_log.txt": "b8ff45e59ef7a3b176d2e5554771a9fe991c1595c286bd68bd2521144d87deb5",
}
SOURCE_LOG_SHA = "369cd6ff3a32c6ca306b5813a13519557e902e4b72ab26eb8a6c30d5e68b13cb"


def require(condition, description):
    if not condition:
        raise ValueError(description)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        require(not args.out.exists(), "refuse to overwrite evidence")
    for name, expected in HASHES.items():
        require(hashlib.sha256((args.archive/name).read_bytes()).hexdigest() == expected, name+" changed")
    data = json.loads((args.archive/"kinetic_log_test.json").read_text(encoding="utf-8"))
    pair = -(2/3)/(16*math.pi**2)
    coulomb = -8/(16*math.pi**2)
    total = coulomb-pair
    require(np.allclose([data["predicted"][key] for key in ("pair", "coulomb", "total")],
                        [pair, coulomb, total], atol=1e-15, rtol=0), "wrong log normalization")
    saved = {}
    max_fit_diff = 0.
    for row in data["runs"]:
        key = (row["t"], row["direction"], row["jmax"])
        require(key not in saved, "duplicate cutoff row")
        eps = np.asarray(row["eps"])
        values = np.column_stack([row["pair_sum"], row["coulomb"]])
        require(len(eps) == 60 and np.all(np.diff(eps)>0) and np.all(np.isfinite(values)), "bad input samples")
        low, high = {1: (0.008, 0.06), 3: (0.025, 0.12)}[row["t"]]
        require(np.allclose(eps[[0, -1]], [low, high], rtol=0, atol=1e-16), "changed window")
        fits = {}
        for name, mask in (("wide", eps>0), ("inner", (eps>=1.25*low) & (eps<=high/1.2))):
            e = eps[mask]
            for order in (2, 3, 4):
                # Use unscaled powers and a column ordering distinct from the archival driver.
                basis = np.column_stack([e**k for k in range(order+1)] +
                                        [np.log(e)*e**k for k in range(order+1)])
                slopes = np.linalg.lstsq(basis, values[mask], rcond=None)[0][order+1]
                ratio = float((slopes[1]-slopes[0])/total)
                key_fit = f"{name}/order{order}"
                prior = row["fits"][key_fit]
                max_fit_diff = max(max_fit_diff, abs(ratio-prior["total_over_predicted"]))
                require(abs(ratio-prior["total_over_predicted"]) < 1e-8 and
                        np.allclose(slopes, [prior["pair"], prior["coulomb"]], atol=1e-9, rtol=0),
                        "refit disagrees with saved fit")
                fits[key_fit] = ratio
        saved[key] = (values, fits)
    expect = {(t, mode, cut) for t in (1, 3) for mode in ("Helike", "random") for cut in (50, 60)}
    require(saved.keys() == expect, "missing protocol rows")
    rows, raw_diff, cutoff_fit_diff = [], np.zeros(2), 0.
    for t in (1, 3):
        for mode in ("Helike", "random"):
            a, fit_a = saved[t, mode, 50]
            b, fit_b = saved[t, mode, 60]
            raw_diff = np.maximum(raw_diff, np.max(abs(a-b), axis=0))
            cutoff_fit_diff = max(cutoff_fit_diff, max(abs(fit_a[k]-v) for k, v in fit_b.items()))
            lim = [v for k, v in fit_b.items() if not k.endswith("order2")]
            require(max(abs(v-1) for v in lim)<0.001, "order 3/4 ratios exceed recorded tolerance")
            rows.append(dict(t=t, mode=mode, wide_order3=fit_b["wide/order3"], range_order3_4=[min(lim), max(lim)]))
    require(max(raw_diff) < 2e-12 and cutoff_fit_diff < 5e-7, "cutoff sensitivity outside archived range")
    result = {"status": "PASS_SAVED_FITS_ONLY", "input_sha256": HASHES,
              "source_log_sha256": SOURCE_LOG_SHA, "vacuum_slope_per_g2": total,
              "max_refit_ratio_difference": max_fit_diff, "max_raw_cutoff_difference": raw_diff.tolist(),
              "max_cutoff_ratio_difference_all_fits": cutoff_fit_diff, "rows": rows}
    output = json.dumps(result, indent=2)
    if args.out:
        with args.out.open("x", encoding="utf-8") as stream:
            stream.write(output+"\n")
    print(output)


if __name__ == "__main__":
    main()
