"""Check the coefficient rule and replay W^-12 on the three saved disk roots."""

import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path

import mpmath as mp
from sympy import Poly, symbols


HERE = Path(__file__).resolve().parent
SAVED_SHA = "64cd095f05c403a3cad647bdb7788bb993e970d8fba6cc2dfcc02cf7ce2ed20c"


def check_generator():
    u, p, a, b, c, d = symbols("u p a b c d")
    phase = Poly(p + a*u**3 + b*u**5 + c*u**7 + d*u**9, u)
    cutoff = Poly(u**11, u)
    term = Poly(1, u)
    expected = {
        2: p**2,
        5: 2*a*p**4,
        7: 2*b*p**6,
        8: 7*a*a*p**6,
        9: 2*c*p**8,
        10: 18*a*b*p**8,
        11: 30*a**3*p**8 + 2*d*p**10,
        12: (22*a*c + 11*b*b)*p**10,
    }
    for order in range(1, 13):
        term = (term * phase).rem(cutoff)
        if order >= 2:
            actual = 2 * term.nth(order - 2) / order
            if (actual - expected.get(order, 0)).expand() != 0:
                raise ValueError(f"coefficient mismatch at order {order}: {actual}")
    print("PASS: Lagrange coefficient rule through W^-12, including zero coefficients.")


def check_phase():
    k = mp.mpf("0.31")
    rel = mp.mpf("1e-26")
    for alpha in (mp.mpf(".5"), mp.mpf("1.5"), mp.mpf("3")):
        phase = mp.im(mp.loggamma(1+1j*k) - mp.loggamma(alpha+1j*k))
        stack = mp.nsum(lambda j: mp.atan(k/(j+alpha)) - mp.atan(k/(j+1)), [0, mp.inf])
        if abs(phase-stack) > rel:
            raise ValueError(f"arctangent stack mismatch for alpha={alpha}: {phase-stack}")
    print("PASS: paired arctangent phase matches Gamma phase in n=2,4,7.")


def replay_saved_roots():
    saved = (HERE.parent / "disk-w11" / "disk-w11-rows.csv").read_bytes().replace(b"\r\n", b"\n")
    if sha256(saved).hexdigest() != SAVED_SHA:
        raise ValueError("saved-root input differs from the pinned eleventh-order draft")
    source = list(csv.DictReader(StringIO(saved.decode("ascii"))))
    if [int(row["R"]) for row in source] != [40, 80, 160]:
        raise ValueError("expected the original three saved first-root checks")
    z3, z5, z7 = (mp.zeta(j) for j in (3, 5, 7))
    coefficient = (792*z3*z7 + 396*z5**2)*mp.pi**10
    with (HERE / "disk-w12-saved-root-check.csv").open("w", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("R", "S_saved", "S11", "S12", "S12_minus_S11", "E11", "E12", "abs_E11_over_E12"))
        for row in source:
            radius = int(row["R"])
            W = radius + 2*mp.log(2)
            S_saved, S11, E11 = (mp.mpf(row[k]) for k in ("S_saved", "S11", "E11"))
            if abs(S_saved-S11-E11) > mp.mpf("1e-20"):
                raise ValueError(f"stored eleventh-order residual differs at R={radius}")
            shift = coefficient / W**7
            E12 = E11 - shift
            ratio = abs(E11/E12)
            writer.writerow([radius, *(mp.nstr(x, 22) for x in (S_saved, S11, S11+shift, shift, E11, E12, ratio))])
            print(f"R={radius}: E11={mp.nstr(E11, 10)} E12={mp.nstr(E12, 10)} ratio={mp.nstr(ratio, 8)}")


if __name__ == "__main__":
    mp.mp.dps = 50
    check_generator()
    check_phase()
    replay_saved_roots()
