"""Arithmetic checks on the fixed 4e900c2a records only. Python >= 3.10, standard library."""
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import json

R = Path(__file__).resolve().parent / "records"
if not __debug__:
    raise RuntimeError("Use ordinary Python with assertions enabled")


def digest(name):
    return sha256((R / name).read_bytes()).hexdigest()


def rows(name):
    with (R / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def failures(record, x):
    return [j for j, clause in enumerate(record["clauses"], 1)
            if not any(bool(x & (1 << (abs(lit) - 1))) == (lit > 0) for lit in clause)]


def check_path(rec):
    w = rec["proofs"]["B"]
    path = w["path"]
    assert (path[0], path[-1]) == (rec["start"], rec["goal"])
    assert all((p ^ q).bit_count() == 1 for p, q in zip(path, path[1:]))
    assert max(len(failures(rec, x)) for x in path) == w["peak"]


assert digest("evidence.json") == "06656c797430fb32bb53a20d8bc0e88b20f99ead5bd3753e095f1efdf91230c2"
assert digest("receipt.json") == "3c7f48988179830f1b968f602a49e6f3805eea87d96dedc4fc41e2bece4eb4ef"
outputs = json.loads((R / "receipt.json").read_bytes())["outputs"]
for filename in ("sizes.csv", "census.csv"):
    assert digest(filename) == outputs[filename]

records = {str(r["name"]): r for r in json.loads((R / "evidence.json").read_bytes())}
census = {(x["seed"], int(x["h"])): x for x in rows("census.csv")}
anchors = defaultdict(set)
for x in rows("sizes.csv"):
    anchors[x["seed"]].add(int(x["anchor"]))

# A counting certificate: the distinct saved anchors are all solutions and
# exhaust the two archived counts. No search for unrecorded answers.
print("seed | solutions | zero groups | four-sets | unequal pairs of prices")
total = nplane = active = compared = 0
for seed in map(str, range(631700, 631712)):
    r, S = records[seed], sorted(anchors[seed])
    assert r["n"] == 12 and len(r["clauses"]) == 50
    assert len(S) == r["solutions"] == int(census[seed, 0]["solutions"])
    assert all(0 <= p < 4096 and not failures(r, p) for p in S)
    total += len(S)
    mask = {"631701": 32, "631704": 2, "631711": 192}.get(seed, 0)
    label = {p: p & mask for p in S}
    assert len(set(label.values())) == int(census[seed, 0]["components"])
    # No recorded single-bit edge crosses the proposed partition. Equality
    # of the number of classes with the census then suffices. Check internal
    # connectedness as well, using only the listed masks.
    groups = []
    for p in S:
        hit = [g for g in groups if any((p ^ q).bit_count() == 1 for q in g)]
        for g in hit:
            groups.remove(g)
        groups.append({p}.union(*hit))
    assert len(groups) == len(set(label.values()))
    assert all(len({label[p] for p in g}) == 1 for g in groups)
    if len(S) > 1:
        check_path(r)
    if len(groups) == 2:
        assert r["proofs"]["B"]["peak"] == 1
        assert label[r["start"]] != label[r["goal"]]
    if len(groups) > 2:
        assert int(census[seed, 1]["components"]) == 1

    # Each four-set occurs once, independently of the three possible pairings.
    count = mismatch = 0
    for p, q, u, v in combinations(S, 4):
        if p ^ q ^ u ^ v:
            continue
        count += 1
        for b, c, d in ((q, u, v), (u, q, v), (v, q, u)):
            first, second = label[p] != label[b], label[c] != label[d]
            mismatch += first != second
            compared += 1
            active += first and second
    assert not mismatch
    nplane += count
    print(seed, len(S), sorted(map(len, groups), reverse=True), count, mismatch, sep=" | ")
assert (total, nplane, compared, active) == (66, 901, 2703, 60)
print("Distinct solutions counted by instance:", total)
print("Four-sets, pair comparisons, both prices positive:", nplane, compared, active)

r = records["631711"]
for start, expected in ((65, {6, 9}), (355, {2, 5, 10, 12})):
    neighbors = {j for j in range(1, 13) if not failures(r, start ^ (1 << (j-1)))}
    assert neighbors == expected
    print("First steps from", start, sorted(neighbors))
assert r["clauses"][9] == [-2, 6, 12] and r["clauses"][32] == [6, 9, -12]
for route, expected in [([65, 97, 2145], []), ([355, 2403, 2371], []),
                        ([355, 323, 2371], [10]), ([65, 2113, 2145], [33])]:
    assert [failures(r, x) for x in route] == [[], expected, []]
    print("Route", route, "flips", [(x ^ y).bit_length() for x, y in zip(route, route[1:])],
          "middle failures", expected)
assert 65 ^ 355 == 2145 ^ 2371 == 97 ^ 323 == 2113 ^ 2403 == 290

# Read the fixed clauses, archived walk and cut bitsets, not a new instance.
for name, m, offsets, flip in (("A", 0x3333, (1, 3), -1),
                              ("C0", 0x5555, (4, 9), 1),
                              ("C4", 0x5555, (-4, 5), 1),
                              ("C9", 0x0f0f, (-9, -5), 1)):
    r = records[name]
    assert r["n"] == 16
    check_path(r)
    assert r["proofs"]["B"]["peak"] == 1
    clauses = {tuple(sorted(x * flip for x in c)) for c in r["clauses"]}
    template = {tuple(sorted((-(i+1), *((i+j) % 16 + 1 for j in offsets)))) for i in range(16)}
    assert clauses == template and len(clauses) == len(r["clauses"])
    for i in range(16):
        assert len({(m >> ((i+j) % 16)) & 1 for j in offsets}) == 2
    assert all(not failures(r, x) for x in (0, m, 65535 ^ m, 65535))
    cut = bytes.fromhex(r["proofs"]["B"]["cut"])
    size = sum(b.bit_count() for b in cut)
    assert size == (1 if flip < 0 else r["solutions"] - 1)
    print(name, "solutions", r["solutions"], "saved cut size", size, "mask", hex(m))
print("PASS: fixed-record consistency. The general arguments are proofs, not tests.")
