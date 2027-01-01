"""One centre for the Berger blocks. See the 1 January 2027 registration.

Run collect DIR, then score DIR SHA256, using a fresh directory for each run.
The digest supplied to score must come from the end of collection.
"""
import argparse
import csv
import hashlib
from fractions import Fraction as Q
from pathlib import Path

import numpy as np

import ricci_su2_charge_block_direct as direct


TIMES = tuple(map(Q, "9/4 12/5 49/20 249/100 5/2 251/100 8/3 3 7/2 4 9/2".split()))
PAIRS = [(p, j-p) for j in range(1, 33) for p in range(j+1)]
PAIRS += [(n, n) for n in (32, 64, 128, 256, 512, 1024)]
HEADER = "t p r xx xy xz yy yz zz direct_error".split()


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def side(t, p, r):
    """Return the upper triangle of 8tu M^{-1} before the link permutation."""
    if not p:
        return 0, 0, 0
    u, v = p*(r+1), (p-1)*(r+2)
    common = ((p-r)**2 - 16)/t
    f = 4*t
    if p >= 2:
        outer = 4*p*r + 6*p - 2*r + common
        require(outer > 0, ("outer pivot", t, p, r))
        f -= 8*t*v/outer
    a, c = 4*u + common + 4 + f, 4*u + common + 4*t + f
    det = a*c - f*f
    require(a > 0 and det > 0, ("side pivot", t, p, r))
    scale = 8*t*u/det
    return c*scale, -f*scale, a*scale


def core(t, p, r):
    """K(b) minus both costs. Only a scalar shift differs between tests."""
    # W swaps the two rows of T on the positive side, not the negative.
    c1, b1, a1 = side(t, p, r)
    a2, b2, c2 = side(t, r, p)
    a, b, c = 4*t-a1-a2, -b1-b2, 4*t-c1-c2
    # diag(4t,4,4t) + T* [[a,b],[b,c]] T, in upper triangular order.
    return (4*t+a, -a-b, b, 4+a+2*b+c, -b-c, 4*t+c)


def shift(m, z):
    a, b, c, d, e, f = m
    return a+z, b, c, d+z, e, f+z


def original(t, p, r):
    return 4*p*r + 2*(p+r) + ((p-r)**2-16)/t


def minors(m):
    a, b, c, d, e, f = m
    return (a, d, f, a*d-b*b, a*f-c*c, d*f-e*e,
            a*d*f + 2*b*c*e - a*e*e - d*c*c - f*b*b)


def sign(m):
    least = min(minors(m))
    return "negative" if least < 0 else "singular" if least == 0 else "positive"


def comparison_error(t, p, r, data, m):
    """Independent Weitzenbock assembly. Eliminate all noncentral rows at once."""
    states, h = direct.block(float(t), p+r, (p-r)/2, data)
    h -= float(16/t-2*t-4)*np.eye(len(states))
    centre = np.array([sum(data[3][k]) == 0 for _, k in states])
    require(centre.sum() == 3, ("centre", t, p, r))
    pivot = h[~centre][:, ~centre]
    np.linalg.cholesky(pivot)
    link = h[~centre][:, centre]
    reduced = h[centre][:, centre] - link.conj().T @ np.linalg.solve(pivot, link)
    a, b, c, d, e, f = map(float, shift(m, original(t, p, r)))
    ref = np.linalg.eigvalsh([[a,b,c], [b,d,e], [c,e,f]])
    return float(max(abs(np.linalg.eigvalsh(reduced) - ref)))


def collect(folder):
    folder.mkdir(parents=True, exist_ok=False)
    with (folder/"blocks.csv").open("x", newline="", encoding="ascii") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(HEADER)
        for t in TIMES:
            data = direct.frame_data(float(t))
            for p, r in PAIRS:
                m = core(t, p, r)
                err = comparison_error(t, p, r, data, m) if p+r <= 6 else ""
                writer.writerow([t, p, r, *m, err])
    print("blocks.csv", digest(folder))


def digest(folder):
    return hashlib.sha256((folder/"blocks.csv").read_bytes()).hexdigest()


def coverage(keys):
    wanted = {(t,p,r) for t in TIMES for p,r in PAIRS}
    return len(keys) == len(wanted) == 6226 and set(keys) == wanted


def load(folder, expected):
    require(digest(folder) == expected, "raw digest")
    with (folder/"blocks.csv").open(newline="", encoding="ascii") as source:
        reader = csv.reader(source)
        require(next(reader) == HEADER, "schema")
        records = list(reader)
    keys = [(Q(t),int(p),int(r)) for t,p,r,*_ in records]
    require(coverage(keys), "grid")
    require(not coverage(keys[:-1]) and not coverage(keys[:-1]+keys[:1]), "grid controls")
    require(sign((1,2,0,1,0,1)) == "negative", "mixed direction")
    require(sign((1,1,0,1,0,1)) == "singular", "zero direction")
    require(sign((1,0,0,1,0,1)) == "positive", "identity")
    blocks, errors = {}, []
    exact = hashlib.sha256()
    for key, row in zip(keys, records, strict=True):
        t, p, r = key
        require(len(row) == len(HEADER), key)
        m = tuple(map(Q, row[3:9]))
        exact.update((",".join(row[:9])+"\n").encode("ascii"))
        if p+r <= 6:
            error = float(row[-1])
            require(0 <= error <= 1e-8, ("direct", key, error))
            errors.append(error)
        else:
            require(not row[-1], key)
        require(sign(shift(m, original(t,p,r))) == "positive", ("original", key))
        two = 8 if p*r else 2+1/t
        require(sign(shift(m, two-16/t)) == "positive", ("two centres", key))
        blocks[key] = m
    require(len(errors) == 297, "direct comparison count")
    print("Exact rows without header or floating column, LF, SHA256:", exact.hexdigest())
    print("Original and two-centre controls:", len(blocks), "each; sign and grid controls OK")
    print("Direct comparisons:", len(errors), "maximum absolute error", max(errors))
    return blocks


def score(folder, expected):
    blocks = load(folder, expected)
    passed = dict(P1=True, P2=True, P3=True)
    print("t | common: negative singular | limit: negative singular | first sampled n and e entry")
    with (folder/"exceptions.csv").open("x", newline="", encoding="ascii") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("t p r centre sign x y z xy xz yz det".split())
        for t in TIMES:
            counts = [0, 0, 0, 0]
            first = None
            for p, r in PAIRS:
                m = blocks[t,p,r]
                common, limit = shift(m, 2-15/t), shift(m, -4)
                if p == r and common[3] < 0 and first is None:
                    first = (p, common[3])
                for i, mat in enumerate((common, limit)):
                    kind = sign(mat)
                    if kind != "positive":
                        counts[2*i + (kind == "singular")] += 1
                        writer.writerow([t,p,r,("common","limit")[i],kind,*minors(mat)])
            if t < Q(5,2):
                passed["P1"] &= first is not None
            else:
                passed["P2"] &= sum(counts[:2]) == 0
            passed["P3"] &= sum(counts[2:]) == 0
            witness = " ".join(map(str, first)) if first else "-"
            print(t, "|", *counts[:2], "|", *counts[2:], "|", witness)
    for label, ok in passed.items():
        print(label, "PASS" if ok else "FAIL")
    print("exceptions.csv SHA256:", hashlib.sha256((folder/"exceptions.csv").read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="action")
    commands.add_parser("collect").add_argument("folder", type=Path)
    scorer = commands.add_parser("score")
    scorer.add_argument("folder", type=Path)
    scorer.add_argument("sha256")
    args = parser.parse_args()
    if args.action == "collect":
        collect(args.folder)
    else:
        score(args.folder, args.sha256)
