"""Compare Step 4 geometric charge floors with the five registered T8 ceilings."""

import argparse
from fractions import Fraction
from hashlib import sha256
from math import isqrt
import json
from pathlib import Path


RECEIPT = Path(__file__).resolve().parent.parent / "research/h8-step3-certified-20261128/receipt.json"
RECEIPT_SHA256_LF = "a2ed357f56db5ecdfa08cd043f872e7d2c967ed5f96b1963c6443d4cb2a9be2a"
SETTING = {"t": 3, "s": 1, "alpha": 1, "U": "274/(30 sqrt 3)"}
TARGETS = (
    ("0.002", "5.12221"), ("0.004", "5.12196"), ("0.03", "5.11796"),
    ("0.05", "5.11395"), ("0.07", "5.11399"),
)
DIGITS = 10
REGISTERED_CHARGES = (2, 3, 4, 5, 6)


def floor_squared(charge, t, sigma_squared):
    return sigma_squared + Fraction(charge * charge, t)


def split_floor_squared(charge, t):
    # sigma_A + sqrt(sigma_B^2 + m^2/t) = (3*t/2 + sqrt(9+m^2))/sqrt(t).
    transverse_squared = 9 + charge * charge
    transverse = isqrt(transverse_squared)
    if transverse * transverse != transverse_squared:
        raise ValueError("split floor requires a rational scaled transverse root in this verifier")
    return (Fraction(3 * t, 2) + transverse)**2 / t


def odd_split_terms_squared(charge, t):
    if charge % 2 == 0:
        raise ValueError("odd axial parity requires odd charge")
    # The axial cost is now 5 sqrt(t)/2; the transverse cost is unchanged.
    return Fraction(25*t, 4), Fraction(9 + charge*charge, t)


def paired_transverse_floor_squared(charge, t):
    # Axial zero point plus the least singlet transverse cost (3+|m|)/sqrt(t).
    return (Fraction(3*t, 2) + 3 + abs(charge))**2 / t


def sqrt_enclosure(value, digits):
    scale = 10**digits
    squared = value * scale**2
    n = isqrt(squared.numerator // squared.denominator)
    return Fraction(n, scale), Fraction(n + (n*n != squared), scale)


def sqrt_sum_enclosure(terms, digits):
    inner = [sqrt_enclosure(term, digits + 6) for term in terms]
    scale = 10**digits
    lo = scale * sum(a for a, _ in inner)
    hi = scale * sum(b for _, b in inner)
    return Fraction(lo // 1, scale), Fraction(-((-hi) // 1), scale)


def fixed_decimal(value, digits=DIGITS):
    scale = 10**digits
    units = value * scale
    if units.denominator != 1 or units < 0:
        raise ValueError("not a nonnegative decimal at the requested precision")
    whole, remainder = divmod(units.numerator, scale)
    return f"{whole}.{remainder:0{digits}d}"


def certify(receipt, charge=6):
    if charge not in REGISTERED_CHARGES:
        raise ValueError("only charge magnitudes 2 through 6 are registered for this comparison")
    if receipt.get("setting") != SETTING:
        raise ValueError("T8 setting changed")
    if receipt.get("all_certified") is not True:
        raise ValueError("T8 receipt is not certified")
    rows = receipt["couplings"]
    if len(rows) != len(TARGETS):
        raise ValueError("expected precisely five T8 rows")
    for (coupling, ceiling), row in zip(TARGETS, rows):
        if row.get("g2") != coupling:
            raise ValueError(f"coupling list mismatch at {coupling}")
        pencil = row["mu2_certified_upper"]
        if row.get("verdict") != "CERTIFIED: mu_2 < U" or pencil.get("K-mu*M_negative_definite") is not True:
            raise ValueError(f"T8 row at {coupling} is not certified")
        if Fraction(pencil["mu_star_exact"]) != Fraction(ceiling):
            raise ValueError(f"T8 ceiling changed at {coupling}")

    # sigma = 5 sqrt(3)/2, as in the published t = 3 proof.
    charges = (-charge, charge)
    t = SETTING["t"]
    if charge == 2:
        floors = {paired_transverse_floor_squared(m, t) for m in charges}
    elif charge == 3:
        floors = {odd_split_terms_squared(m, t) for m in charges}
    elif charge == 4:
        floors = {split_floor_squared(m, t) for m in charges}
    else:
        floors = {floor_squared(m, t, Fraction(75, 4)) for m in charges}
    if len(floors) != 1:
        raise ValueError("charge-sign floors disagree")
    floor = floors.pop()
    if charge == 3:
        lo, hi = sqrt_sum_enclosure(floor, DIGITS)
        exact_floor = {"floor_terms_squared": [str(term) for term in floor]}
    else:
        lo, hi = sqrt_enclosure(floor, DIGITS)
        exact_floor = {"floor_squared": str(floor)}
    checked = []
    for coupling, ceiling in TARGETS:
        margin = lo - Fraction(ceiling)
        if margin <= 0:
            raise ValueError(f"lower endpoint does not strictly clear T8 ceiling at g^2={coupling}")
        checked.append({"g2": coupling, "neutral_ceiling": ceiling, "margin_lower": fixed_decimal(margin)})
    result = {
        "status": "CERTIFIED",
        "kind": "form_lower_bound_not_eigenvalue",
        "setting": {"t": 3, "s": 1, "model": "reduced colour-singlet SU(2)"},
        "charges": list(charges),
        **exact_floor,
        "floor_enclosure": [fixed_decimal(lo), fixed_decimal(hi)],
        "couplings": checked,
    }
    if charge == 2:
        result["method"] = "paired_transverse_rotors"
    elif charge == 3:
        result["method"] = "odd_axial_parity_projection"
    elif charge == 4:
        result["method"] = "axial_transverse_projection"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--charge", type=int, choices=REGISTERED_CHARGES, default=6)
    parser.add_argument("--output", type=Path, help="optional JSON receipt path")
    args = parser.parse_args()
    if args.output and args.output.resolve() == RECEIPT:
        parser.error("refusing to overwrite the original T8 receipt")
    try:
        source = RECEIPT.read_bytes()
        digest = sha256(source.replace(b"\r\n", b"\n")).hexdigest()
        if digest != RECEIPT_SHA256_LF:
            raise ValueError("T8 receipt does not match the pinned source digest")
        result = certify(json.loads(source), charge=args.charge)
        result["t8_sha256_lf"] = digest
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        result = {"status": "REFUSED", "reason": str(error)}
    report = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8", newline="\n")
    print(report, end="")
    return 0 if result["status"] == "CERTIFIED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
