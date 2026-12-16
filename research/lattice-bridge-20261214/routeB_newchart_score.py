"""Scoring of the replacement-chart certification (routeB_newchart.py) for the Wilson scheme and route-B variants (b)
and (c) on level 1 and V2w: the gates, the margins and chart bounds, every certified enclosure, and the route-B
comparisons recomputed from the new enclosures (M2's factor-of-three test and M3's same-side test for (b) against
Wilson; the same reports for (c)).
usage: python3.11 routeB_newchart_score.py
"""
import json
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEVELS, SCHEMES = ("1", "2w"), ("wilson", "b", "c")
R = {(lv, s): json.load(open(HERE / f"routeB_newchart_level{lv}_{s}.json")) for lv in LEVELS for s in SCHEMES}


def outward(lo, hi, places=6):
    """Print an enclosure rounded outward: the lower end down, the upper end up, so the printed interval contains it."""
    q = Decimal(1).scaleb(-places)
    return f"[{Decimal(lo).quantize(q, rounding=ROUND_FLOOR)}, {Decimal(hi).quantize(q, rounding=ROUND_CEILING)}]"

def up(x, sig=3):
    """An upper bound printed rounded up to sig significant figures."""
    e = Decimal(x).adjusted()
    return f"{Decimal(x).quantize(Decimal(1).scaleb(e - sig + 1), rounding=ROUND_CEILING):.{sig - 1}e}"


print("Replacement chart, verified bordered inertia (conditional on the exact group action on the mesh incidence)")
for lv in LEVELS:
    for s in SCHEMES:
        d = R[(lv, s)]; bl = d["blocks"]
        mm = min(r["min_margin"] for r in bl if "min_margin" in r)
        hw = sorted({e["half_width"] for r in bl for e in r["enclosures"]})
        dist = max(r["chart"]["deltaV"] + r["chart"]["epsV"] for r in bl)
        print(f"  {lv:>2} {s:>6}: counts equal the smooth counts in all {len(bl)} blocks, certified: {d['gate']}; every line "
              f"below 19.5 enclosed: {d['enclosures_certified']}; reduced mass positive definite in every block: "
              f"{all(r.get('mass_positive', True) for r in bl)}; smallest margin {int(mm)}x (rounded down); half-widths {hw}; "
              f"largest chart distance + lift evaluation {up(dist)}; operator bounds ||dH|| {up(d['operators']['dH'])}, ||dM|| "
              f"{up(d['operators']['dM'])} (bounds rounded up); weighted dimensions {d['weighted_dimensions']}")
print()

rows = {}
for lv in LEVELS:
    for s in SCHEMES:
        for r in R[(lv, s)]["blocks"]:
            sm = [x for x in r["smooth"] if x < 19.5]
            key = tuple(sorted(r["block"].split("x")))
            for k, v in enumerate(sm):
                e = r["enclosures"][k]
                rows.setdefault((v, key, k), {}).setdefault(lv, {}).setdefault(s, e)
print("The 14 lines, certified enclosures [lo, hi], printed rounded outward (mirror partners merged; their enclosures are identical)")
for (v, key, k), row in sorted(rows.items()):
    cells = []
    for lv in LEVELS:
        for s in SCHEMES:
            e = row[lv][s]
            cells.append(f"{s} {outward(e['lo'], e['hi'])}")
    print(f"  {'x'.join(key):>7} {v:5.1f} | L1: " + "  ".join(cells[:3]) + " | V2w: " + "  ".join(cells[3:]))
print()


def side(e, v):
    return 1 if e["lo"] > v else (-1 if e["hi"] < v else 0)


def err(e, v):
    lo, hi = e["lo"] - v, e["hi"] - v
    return (0.0 if lo <= 0 <= hi else min(abs(lo), abs(hi))), max(abs(lo), abs(hi))


for s in ("b", "c"):
    print(f"Variant ({s}) against Wilson, from the replacement-chart enclosures")
    for lv in LEVELS:
        f3, same, closer, n = 0, 0, 0, 0
        notes = []
        for (v, key, k), row in sorted(rows.items()):
            ew, es = row[lv]["wilson"], row[lv][s]
            wlo, whi = err(ew, v); slo, shi = err(es, v)
            n += 1
            ok3 = (slo >= whi / 3) and (shi <= 3 * wlo)
            f3 += ok3
            sw, ss = side(ew, v), side(es, v)
            verdict = "PASS" if sw and sw == ss else ("FAIL" if sw and ss and sw != ss else "UNDECIDED")
            same += verdict == "PASS"
            closer += shi < wlo
            notes.append(f"{v:g}:{verdict[0]}")
        print(f"  {lv:>2}: within a factor of 3 of Wilson (certified ends) on {f3} of {n}; same side of smooth (M3) "
              f"{same} of {n} [{' '.join(notes)}]; certifiably closer to smooth than Wilson on {closer} of {n}")
    print()

# chart-independence: the lines of the earlier (old-chart) runs must lie inside the new enclosures
bad, n = [], 0
for lv in LEVELS:
    old_b = {r["block"]: r for r in json.load(open(HERE / f"routeB_m2_cert_level{lv}.json"))["blocks"]}
    old_c = {r["block"]: r for r in json.load(open(HERE / f"routeB_m2c_blocks_level{lv}.json"))["blocks"]}
    for s, src, key in (("wilson", old_b, "w_enclosures"), ("b", old_b, "b_enclosures"), ("c", old_c, "c_lines")):
        for r in R[(lv, s)]["blocks"]:
            olds = [o["line"] if isinstance(o, dict) else o for o in src.get(r["block"], {}).get(key, [])]
            for e, o in zip(r["enclosures"], olds):
                n += 1
                if not (e["lo"] <= o <= e["hi"]):
                    bad.append((lv, s, r["block"], o))
print(f"Earlier lines (old chart and floating runs) inside the new enclosures: {n - len(bad)} of {n}; outside: {bad}")
