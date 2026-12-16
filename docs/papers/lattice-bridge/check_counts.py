"""Check pinned count receipts against an exact midpoint reference, without a solve."""

from collections import Counter
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


RESEARCH = Path(__file__).resolve().parents[3] / "research/lattice-bridge-20261214"
NAMES = ("1", "2", "2'", "3", "3'", "4", "4s", "5", "6")
SPINORIAL = {"2", "2'", "4s", "6"}
DIM = dict(zip(NAMES, (1, 2, 2, 3, 3, 4, 4, 5, 6), strict=True))
RESTRICT = ("1", "2", "3", "4s", "5", "6")
THRESHOLDS = tuple(map(Decimal, ("-3", "-0.5", "3.5", "6.5", "8.5", "11.5", "13.5", "15.5", "19.5")))
DATA = {
    "1": (36720, 4320, "dfddc03d6c6504ba54e2c0205279eea43083ca74b22697d9fdb3a96ee9cc605e"),
    "2w": (293040, 41040, "9458de11d0e6275a53ce6d63c1fb993631581cda8eade8d017c2fa7dc51b5d55"),
}
BLOCKS = {a + "x" + b: DIM[a] * DIM[b] for a in NAMES for b in NAMES
          if (a in SPINORIAL) == (b in SPINORIAL)}


def require(test, label):
    if not test:
        raise ValueError(label)


def tensor(a, b):
    """Tensor-product weights, with spins written as twice their values."""
    return range(abs(a - b), a + b + 1, 2)


def reference():
    expected = {b: [] for b in BLOCKS}
    for left in range(6):
        scalar = Counter(tensor(left, 2))
        vector = Counter(right for middle in tensor(left, 2) for right in tensor(middle, 2))
        for right, n in vector.items():
            multiplicity = n - scalar[right]
            value = Fraction(left * (left + 2) + right * (right + 2), 2) - 2
            if value < Fraction(39, 2) and multiplicity:
                require(right < len(RESTRICT) and multiplicity > 0, "reference tail or multiplicity")
                b = RESTRICT[left] + "x" + RESTRICT[right]
                expected[b].extend([value] * multiplicity)
    require(len(BLOCKS) == 41 and sum(bool(v) for v in expected.values()) == 12, "reference coverage")
    require(sum(len(v) for v in expected.values()) == 14, "reduced reference count")
    require(sum(BLOCKS[b] * len(v) for b, v in expected.items()) == 135, "full reference count")
    return expected


def check(level, reference_values):
    links, sites, wanted = DATA[level]
    raw = (RESEARCH / f"stageD_sweep_level{level}.json").read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == wanted, f"{level}: pinned receipt hash")
    data = json.loads(raw, parse_float=Decimal)
    blocks = data["blocks"]
    require(len(blocks) == 41 and {b["block"] for b in blocks} == set(BLOCKS), f"{level}: block coverage")
    require(data["level"] == level and tuple(data["sigma"]) == THRESHOLDS and data["S1"], f"{level}: summary")
    require(sum(BLOCKS[b["block"]] * b["link_copies"] for b in blocks) == links, f"{level}: link dimension")
    require(sum(BLOCKS[b["block"]] * b["gauge_copies"] for b in blocks) == sites, f"{level}: site dimension")
    reduced = [0] * len(THRESHOLDS)
    full = reduced.copy()
    ratios = []
    for b in blocks:
        name = b["block"]
        require(tuple(r["sigma"] for r in b["counts"]) == THRESHOLDS, f"{level}: {name} thresholds")
        if b["link_copies"]:
            require(b["constraints_independent"], f"{level}: {name} gauge rank")
        else:
            require(b["gauge_copies"] == 0, f"{level}: {name} site-only block")
        for i, r in enumerate(b["counts"]):
            count = sum(value < Fraction(r["sigma"]) for value in reference_values[name])
            require(r["certified"] and r["count"] == count, f"{level}: {name} at {r['sigma']}")
            if b["link_copies"]:
                require(r["predicted"] == count, f"{level}: {name} archived smooth reference")
                require(0 < r["radius"] < r["min_abs_eig"], f"{level}: {name} sign margin")
                ratios.append(r["min_abs_eig"] / r["radius"])
            reduced[i] += count
            full[i] += count * BLOCKS[name]
    require(reduced[-1] == 14 and full[-1] == 135 and reduced[0] == 0, f"{level}: total count")
    print(f"Level {level}: 41 x 9 counts match, field dimensions {links}/{sites}.")
    print(f"  Reduced cumulative {reduced}; with representation multiplicity {full}.")
    print(f"  Smallest recorded sign-margin ratio: {min(ratios):.6f}.")


if __name__ == "__main__":
    values = reference()
    for mesh in DATA:
        check(mesh, values)
    print("PASS: pinned receipt/analytic count audit; no eigensolve or interval reassembly.")
