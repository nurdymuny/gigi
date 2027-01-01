"""Check the middle-coordinate registration. Coefficients are in ascending order."""
import argparse
import csv
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

import sympy as sp


ROWS = {
    "inner": (F(9, 4), F(4), 1),
    "outer": (F(9, 4), F(4, 3), 2),
    "joint": (F(5, 2), F(4, 3), 1),
}
FIRST_RUN = "b4135df81bf1a8f368b14c6a7f7642b8c2b9ef8a29ba353750260ba30ce5f58c"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expand(left, c, m):
    z = sp.Symbol("z")
    t = z + sp.Rational(left)
    g = 2 + 2*t - 16/t
    a = g + 2*sp.Rational(c)*t
    b = g + 8*m*(t-1)/(5*t-2)
    det = a*b - 4*(1-t)**2
    polynomials = (t*a, t**2*(5*t-2)*det)
    return [[str(x) for x in reversed(sp.Poly(sp.cancel(f), z, domain=sp.QQ).all_coeffs())]
            for f in polynomials]


def collect(path):
    rows = [[name, *expand(*data)] for name, data in ROWS.items()]
    with path.open("x", encoding="ascii", newline="\n") as out:
        json.dump(rows, out)
        out.write("\n")
    print("Coefficient SHA256:", digest(path))


def rebuild(t, c, m):
    """Invert Q in the original basis, without using the expanded formulas."""
    h = 2*(t-1)/3
    q, s = 2*t + h, -h
    require(q > 0 and q*q > s*s, "budget pivot")
    scale = 8*t*m/(q*q-s*s)
    # Original side pivot after dropping the square and setting u=m, B1=ct.
    a = 4*m - 16/t + 4 + c*t - scale*q
    b = c*t + scale*s
    d = 4*m - 16/t + 4*t + c*t - scale*q
    first, other, cross = (a+2*b+d)/2, (a-2*b+d)/2, (a-d)/2
    require(cross == 2*(1-t) and first*other-cross**2 == a*d-b*b, "change of basis")
    return t*first, t*t*(5*t-2)*(a*d-b*b)


def positive(coef):
    return coef[0] > 0 and min(coef) >= 0


def complete(labels):
    return len(labels) == len(ROWS) and set(labels) == set(ROWS)


def replay(path):
    """The old rows contain the upper triangle of K(b) minus the total cost."""
    require(digest(path) == FIRST_RUN, "first-run digest")
    seen, failed = set(), []
    with path.open(encoding="ascii", newline="") as source:
        for row in csv.DictReader(source):
            key = (F(row["t"]), int(row["p"]), int(row["r"]))
            require(key not in seen, ("duplicate", key))
            seen.add(key)
            reserve = 4*(key[0]-1)/3
            a, b, c, d, e, f = (F(row[k]) for k in ("xx","xy","xz","yy","yz","zz"))
            a, d, f = a-4-reserve, d-4, f-4-reserve
            det = a*(d*f-e*e) - b*(b*f-c*e) + c*(b*e-d*c)
            if min(a, d, f, a*d-b*b, a*f-c*c, d*f-e*e, det) <= 0:
                failed.append(tuple(map(str, key)))
    require(len(seen) == 6226, "first-run coverage")
    print("M1 replay:", len(seen), "blocks; nonpositive cases:", failed)
    return not failed


def score(path, expected, blocks):
    require(digest(path) == expected, "coefficient digest")
    rows = json.loads(path.read_text(encoding="ascii"))
    labels = [row[0] for row in rows]
    require(complete(labels), "row inventory")
    require(not complete(labels[:-1]) and not complete(labels[:-1]+labels[:1]), "inventory controls")
    require(positive([1,0,1]) and not positive([0,1]) and not positive([1,-1,1]), "sign controls")
    t = F(9,4)
    bad = rebuild(t, F(4,3), 1)[1]/(t*t*(5*t-2))
    require(bad < 0, "artificial determinant")
    print("Inventory and sign controls OK; artificial determinant at 9/4:", bad)
    outcomes = {}
    for name, first, det in rows:
        left, c, m = ROWS[name]
        polys = [list(map(F, coeff)) for coeff in (first, det)]
        require(0 < len(first) <= 3 and 0 < len(det) <= 6, "degree bounds")
        for z in range(6):
            values = tuple(sum(a*z**i for i,a in enumerate(poly)) for poly in polys)
            require(values == rebuild(left+z,c,m), ("identity",name,z))
        outcomes[name] = all(positive(poly) for poly in polys)
        print(name, "start", str(left), "PASS" if outcomes[name] else "FAIL")
        print("  first:", *first)
        print("  det:  ", *det)
    print("Both routes agree at all six nodes per row.")
    old = replay(blocks)
    print("M1 coefficient test:", "PASS" if outcomes["inner"] and outcomes["outer"] else "FAIL")
    print("M2 coefficient test:", "PASS" if outcomes["joint"] else "FAIL")
    require(old or not all(outcomes.values()), "replay contradicts the certificate")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="action")
    commands.add_parser("collect").add_argument("path", type=Path)
    check = commands.add_parser("score")
    check.add_argument("path", type=Path)
    check.add_argument("sha256")
    check.add_argument("blocks", type=Path)
    args = parser.parse_args()
    if args.action == "collect":
        collect(args.path)
    else:
        score(args.path, args.sha256, args.blocks)
