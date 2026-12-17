"""Check the pinned replacement-chart count receipts and the doublet replay against an exact midpoint reference,
without a solve."""

from collections import Counter
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
RESEARCH = ROOT / "research/lattice-bridge-20261214"
VERIFIER = ROOT / "research/lattice-reduced-basis-20261216/basis_budget.py"
NAMES = ("1", "2", "2'", "3", "3'", "4", "4s", "5", "6")
SPINORIAL = {"2", "2'", "4s", "6"}
DIM = dict(zip(NAMES, (1, 2, 2, 3, 3, 4, 4, 5, 6), strict=True))
RESTRICT = ("1", "2", "3", "4s", "5", "6")
THRESHOLDS = tuple(map(Fraction, ("-3", "-1/2", "7/2", "13/2", "17/2", "23/2", "27/2", "31/2", "39/2")))
DATA = {  # link and site dimensions, receipt hash, the smallest margin the draft states
    "1": (36720, 4320, "306df811eb7b1780817924b4ad1b7b047d816d416d44de356774a7dba4a9eae4", 16128),
    "2w": (293040, 41040, "4ed70f068c31222e6244d42be873fff7b5f1547b0636669a5dd3295937d9a0f8", 583),
}
DOUBLET = ("stageD_level2w_rigorous.json", "9c45539a32fb96e07ff66bfa184a7d988a4127ff25936d2f2def971cf87c8f69")
PRINTED = dict(centre=("0.0148306139", "0.0148369386"), split=("0.0014149919", "0.0014276411"), sin="0.003207")
BLOCKS = {a + "x" + b: DIM[a] * DIM[b] for a in NAMES for b in NAMES
          if (a in SPINORIAL) == (b in SPINORIAL)}


def require(test, label):
    if not test:
        raise ValueError(label)


def canonical(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def exact(x):
    """The exact value of a stored binary float."""
    return Fraction(float(x))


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
    for b in expected:
        expected[b].sort()
    require(len(BLOCKS) == 41 and sum(bool(v) for v in expected.values()) == 12, "reference coverage")
    require(sum(len(v) for v in expected.values()) == 14, "reduced reference count")
    require(sum(BLOCKS[b] * len(v) for b, v in expected.items()) == 135, "full reference count")
    return expected


def check(level, reference_values, verifier_hash):
    links, sites, wanted, stated = DATA[level]
    raw = canonical(RESEARCH / f"routeB_newchart_level{level}_wilson.json")
    require(sha256(raw).hexdigest() == wanted, f"{level}: pinned receipt hash")
    data = json.loads(raw)
    require(data["level"] == level and data["scheme"] == "wilson", f"{level}: receipt identity")
    require(tuple(map(exact, data["sigma"])) == THRESHOLDS, f"{level}: thresholds")
    require(data["verifier_sha256"] == verifier_hash, f"{level}: made with the pinned basis verifier")
    require("exact group action" in data["scope"], f"{level}: stated condition")
    require(data["gate"] is True and data["enclosures_certified"] is True, f"{level}: receipt verdicts")
    require(data["weighted_dimensions"] == {"link": links, "site": sites}, f"{level}: recorded dimensions")
    blocks = data["blocks"]
    require(len(blocks) == 41 and {b["block"] for b in blocks} == set(BLOCKS), f"{level}: block coverage")
    require(sum(BLOCKS[b["block"]] * b["copies"] for b in blocks) == links, f"{level}: link dimension")
    require(sum(BLOCKS[b["block"]] * b["gauge_copies"] for b in blocks) == sites, f"{level}: site dimension")
    reduced = [0] * len(THRESHOLDS)
    full = reduced.copy()
    margins, enclosures = [], {}
    for b in blocks:
        name, values = b["block"], reference_values[b["block"]]
        require(b["copies"] > 0, f"{level}: {name} is nonempty, so every count is sign-tested")
        require(b["certified"] is True and b["mass_positive"] is True, f"{level}: {name} signs and reduced mass")
        require([exact(v) for v in b["smooth"] if exact(v) < THRESHOLDS[-1]] == values,
                f"{level}: {name} archived smooth values below the cutoff")
        counts = [sum(v < t for v in values) for t in THRESHOLDS]
        require(b["counts"] == counts and b["predicted_counts"] == counts and b["match"] is True, f"{level}: {name} counts")
        require(b["min_margin"] > 1, f"{level}: {name} sign margin")
        margins.append(b["min_margin"])
        low = [v for v in values if v < THRESHOLDS[-1]]
        require(len(b["enclosures"]) == len(low), f"{level}: {name} enclosure count")
        for k, (e, s) in enumerate(zip(b["enclosures"], low)):
            lo, hi = exact(e["lo"]), exact(e["hi"])
            require(e["certified"] is True and lo < hi and e["counts"][0] <= k < e["counts"][1],
                    f"{level}: {name} line {k} enclosure")
            enclosures[(name, k)] = (lo, hi, s)
        for i, count in enumerate(counts):
            reduced[i] += count
            full[i] += count * BLOCKS[name]
    require(reduced[-1] == 14 and full[-1] == 135 and reduced[0] == 0, f"{level}: total count")
    require(min(margins) > stated, f"{level}: smallest margin exceeds {stated}")
    print(f"Level {level}: 41 x 9 counts match and are certified, field dimensions {links}/{sites}.")
    print(f"  Reduced cumulative {reduced}; with representation multiplicity {full}.")
    print(f"  Smallest sign-margin ratio {min(margins):.6f} (stated: exceeds {stated}); 14 lines enclosed.")
    return enclosures


def error_range(lo, hi, s):
    """The smallest and largest distance from s allowed by the enclosure [lo, hi]."""
    far = max(abs(lo - s), abs(hi - s))
    return (Fraction(0) if lo <= s <= hi else min(abs(lo - s), abs(hi - s))), far


def compare(coarse, fine):
    require(set(coarse) == set(fine) and len(coarse) == 14, "the same 14 lines on both meshes")
    for key in sorted(coarse):
        best_coarse, _ = error_range(*coarse[key])
        _, worst_fine = error_range(*fine[key])
        require(worst_fine < best_coarse, f"{key}: V2w enclosure not closer to smooth than level 1")
    print("All 14 lines: the largest error V2w allows is below the smallest error level 1 allows.")


def doublet():
    name, wanted = DOUBLET
    raw = canonical(RESEARCH / name)
    require(sha256(raw).hexdigest() == wanted, "doublet: pinned receipt hash")
    d = json.loads(raw)
    require(d["level"] == "2w" and d["replay"]["sign_test"] == "routeB_newchart.verified_inertia"
            and d["replay"]["basis"] == "rigorous residual route", "doublet: the rigorous replay")
    require(all(d["identification"].values()), "doublet: identification")
    require([c["count"] for c in d["counts"]] == [0, 2, 0, 2, 2, 1] and all(c["certified"] for c in d["counts"]),
            "doublet: counts")
    require(d["parities"]["one_of_each"] is True and d["parities"]["lower"] == "even", "doublet: parities")
    require(all(m["positive_definite"] for m in d["replay"]["mass_checks"]), "doublet: reduced masses")
    for key in ("centre", "split"):
        lo, hi = map(Fraction, PRINTED[key])
        r_lo, r_hi = map(exact, d["centre_error" if key == "centre" else "split"])
        require(0 < lo <= r_lo < r_hi <= hi, f"doublet: printed {key} interval contains the receipt's")
    require(exact(d["angle"]["bound"]) <= Fraction(PRINTED["sin"]), "doublet: printed overlap bound")
    print(f"Doublet on V2w: printed centre error [{PRINTED['centre'][0]}, {PRINTED['centre'][1]}], split "
          f"[{PRINTED['split'][0]}, {PRINTED['split'][1]}] and sin(theta_max) <= {PRINTED['sin']} contain the replay's "
          f"bounds; parities one of each, even lower.")


if __name__ == "__main__":
    values = reference()
    verifier = sha256(canonical(VERIFIER)).hexdigest()
    lines = {mesh: check(mesh, values, verifier) for mesh in DATA}
    compare(lines["1"], lines["2w"])
    doublet()
    print("PASS: pinned receipt/analytic count audit; no eigensolve or interval reassembly.")
