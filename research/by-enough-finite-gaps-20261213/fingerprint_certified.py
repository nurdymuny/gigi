"""Compare the exact certified outputs, not environment-specific proof margins."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


def endpoints(box, key):
    lo, hi = map(Fraction, box[key])
    if lo > hi:
        raise ValueError("reversed bounds")
    return [str(lo), str(hi)]


def project(record):
    if record["status"] != "CERTIFIED":
        raise ValueError("receipt is not CERTIFIED")
    src = record["inputs"]
    domain = record["domain"]
    blocks = record["blocks"]
    return {
        "schema": "gigi.by-enough.finite-gaps.certified-output.v1",
        "problem": {
            "spec_sha": src["spec_sha"],
            "model_sha": src["prior_sha"]["model.py"],
            "epsilon": str(Fraction(src["epsilon"])),
            **{k: [str(Fraction(v)) for v in src[k]]
               for k in ("root_bracket", "shift_per_e2", "relative_spectral_box")},
        },
        "domain": {
            "x": endpoints(domain["x"], "rational"),
            "x_minus_root": endpoints(domain["x_minus_root"], "rational"),
            "slabs": domain["slabs"],
        },
        "levels": [
            {"halfturn": v["halfturn"], "mu": endpoints(v["mu"], "rational"),
             "negative_physical_at_left_right": v["negative_physical_at_left_right"]}
            for v in record["levels"]
        ],
        "gaps": [endpoints(v, "rational") for v in record["gaps"]],
        "detuning": {k: endpoints(record["detuning"][k], "dyadic") for k in (
            "leading_diagonal_difference", "full_schur_diagonal_abs_upper")},
        "remainder_norm_upper": {
            parity: endpoints(blocks[f"charge_even_halfturn_{parity}"]["remainder_norm_upper"],
                              "dyadic")
            for parity in ("plus", "minus")
        },
        "gauge_rank": record["exact_structure"]["gauge_rank"],
        "complement_negative": {k: v["complement_inertia"]["negative"] for k, v in blocks.items()},
    }


def canonical(record):
    return (json.dumps(project(record), ensure_ascii=True, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipts", type=Path, nargs="+")
    parser.add_argument("--write-projection", type=Path, help="write the first receipt's exact hash input")
    args = parser.parse_args()
    try:
        projected = [canonical(json.loads(path.read_bytes())) for path in args.receipts]
        if args.write_projection:
            with args.write_projection.open("xb") as file:
                file.write(projected[0])
    except (OSError, KeyError, ValueError, TypeError) as exc:
        parser.exit(2, f"Cannot fingerprint receipt: {exc}\n")
    for path, data in zip(args.receipts, projected, strict=True):
        print(f"{sha256(data).hexdigest()}  {path}")
    if any(data != projected[0] for data in projected[1:]):
        print("Certified output projections differ.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
