"""B.18: exact arithmetic on the existing B.16 outward enclosures."""
from fractions import Fraction as Q
from pathlib import Path
import re


def check(test, message):
    if not test:
        raise ArithmeticError(message)


def boxes():
    data = Path(__file__).with_name("partial_sums.txt").read_text(encoding="ascii")
    rows = {}
    for line in data.splitlines():
        if not line.startswith("n ="):
            continue
        match = re.fullmatch(r"n = (\d+) c \[([-\d.]+), ([-\d.]+)\] C \[.*\]", line)
        check(match, "unrecognized coefficient row")
        n, lo, hi = match.groups()
        check(int(n) not in rows and Q(lo) <= Q(hi) < 0, "invalid coefficient")
        rows[int(n)] = Q(lo), Q(hi)
    check(set(rows) == set(range(1, 37)), "expected exactly 36 coefficients")
    return rows


if __name__ == "__main__":
    c = boxes()
    check(c[1][1] < Q("-.918"), "linear margin")
    error = Q(".09")
    for start, stop, limit in [(2, 2, "1.26"), (3, 3, ".147"),
                               (4, 8, "1.41"), (9, 36, "3.77")]:
        check(all(-c[n][0] <= Q(limit) for n in range(start, stop+1)), "group bound")
        error += Q(limit) / 3**(start-1) * (1 if start == stop else Q(3, 2))
    check(error < Q(".606") and Q("-.918")+error < Q("-.31"), "complex bound")
    check(c[1][1]+Q(".09") < Q("-.82"), "positive real bound")
    print("B.18: grouped bound including tail =", error)
