"""Route B, variant (c) scoring (registration amendment 2). Reads routeB_m2c_blocks_level{1,2w}.json (floating: Wilson
control and variant (c), with (c)'s naming), the certified enclosures of variant (b) and the Wilson scheme
(routeB_m2_cert_level{1,2w}.json, with routeB_m2_cert_supplement.json), and the mesh sizes (routeB_m1.json).
usage: python3.11 routeB_m2c_score.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEVELS = ("1", "2w")
ld = lambda n: json.load(open(HERE / n))                                         # noqa: E731
fc = {lv: ld(f"routeB_m2c_blocks_level{lv}.json") for lv in LEVELS}
cert = {lv: ld(f"routeB_m2_cert_level{lv}.json") for lv in LEVELS}
sup = ld("routeB_m2_cert_supplement.json")
for r in cert[sup["level"]]["blocks"]:
    if r["block"] == sup["block"]:
        for k, e in enumerate(sup["enclosures"]):
            r["w_enclosures"][k] = dict(e, certified=True)
h = {lv: ld("routeB_m1.json")[lv]["h"] for lv in LEVELS}

print("Control: the Wilson lines of this run reproduce the certified Wilson lines")
for lv in LEVELS:
    cb = {r["block"]: r for r in cert[lv]["blocks"]}
    dev = max(abs(x - e["line"]) for r in fc[lv]["blocks"] for x, e in zip(r.get("wilson_lines", []), cb[r["block"]].get("w_enclosures", [])))
    print(f"  {lv:>2}: largest difference {dev:.1e}; pulled-back volume {fc[lv]['volume']:.10f} (2 pi^2 = {2 * math.pi ** 2:.10f})")
print()
print("(c)1 floating counts equal the smooth counts in all 41 blocks")
for lv in LEVELS:
    bad = [r["block"] for r in fc[lv]["blocks"] if not r.get("c_match", True)]
    print(f"  {lv:>2}: {not bad} (blocks failing: {bad}); Wilson control: {all(r.get('wilson_match', True) for r in fc[lv]['blocks'])}")
print()
rows = {}
for lv in LEVELS:
    cb = {r["block"]: r for r in cert[lv]["blocks"]}
    for r in fc[lv]["blocks"]:
        sm = [s for s in r["smooth"] if s < 19.5]
        if not sm:
            continue
        key = tuple(sorted(r["block"].split("x")))
        for k, s in enumerate(sm):
            row = rows.setdefault((s, key, k), {})
            if lv in row:
                assert abs(row[lv]["c"] - r["c_lines"][k]) < 1e-9
                continue
            row[lv] = dict(block=r["block"], c=r["c_lines"][k], b=cb[r["block"]]["b_enclosures"][k]["line"],
                           w=cb[r["block"]]["w_enclosures"][k]["line"], w_enc=cb[r["block"]]["w_enclosures"][k])
print("The 14 lines: variant (c) (floating) against Wilson and variant (b) (certified enclosures' lines), errors against smooth")
print(f"{'block':>8} {'smooth':>6} | {'(c) L1':>10} {'(b) L1':>9} {'Wilson L1':>9} | {'(c) V2w':>10} {'(b) V2w':>9} {'Wilson V2w':>10}")
srt = sorted(rows.items())
for (s, key, k), row in srt:
    cells = []
    for lv in LEVELS:
        e = row[lv]
        cells.append(f"{e['c'] - s:+10.5f} {e['b'] - s:+9.5f} {e['w'] - s:+9.5f}")
    print(f"{row['1']['block']:>8} {s:6.1f} | {cells[0]} | {cells[1]}")
print()
v = [(s, row["2w"]) for (s, key, k), row in srt]
better = [abs(e["c"] - s) < abs(e["b"] - s) for s, e in v]
print(f"(c)2 on V2w, |error (c)| < |error (b)| on all 10 lines: {all(better)} ({sum(better)} of {len(better)}; not on: "
      f"{[s for (s, e), ok in zip(v, better) if not ok]})")
mx = max(abs(e["c"] - s) for s, e in v)
print(f"(c)3 on V2w, the largest |error (c)| over the 14 lines is below 0.03: {mx < 0.03} (largest {mx:.5f})")
l1 = [(s, row["1"]) for (s, key, k), row in srt if s in (13.0, 14.0, 17.0)]
neg = [e["c"] - s < 0 for s, e in l1]
print(f"(c)4 on level 1, the errors at 13, 13, 14 and 17 are negative: {all(neg)} ({[round(e['c'] - s, 5) for s, e in l1]})")
nm = {lv: [r["c_naming"] for r in fc[lv]["blocks"] if "c_naming" in r] for lv in LEVELS}
print("(c)5 naming: every line below 19.5 named by overlap: " + "; ".join(
    f"{lv}: {all(n['named'] for n in nm[lv])} (worst sin {max(n['sin_max'] for n in nm[lv]):.4f})" for lv in LEVELS))
print()
print("Reported without a prediction")
for lv in LEVELS:
    rs = [(s, row[lv]) for (s, key, k), row in srt]
    ratio = [abs(e["c"] - s) / abs(e["w"] - s) for s, e in rs]
    within = sum(1 for x in ratio if 1 / 3 <= x <= 3)
    side_w = lambda e, s: 1 if e["w_enc"]["lo"] > s else (-1 if e["w_enc"]["hi"] < s else 0)        # noqa: E731
    same = sum(1 for s, e in rs if side_w(e, s) != 0 and side_w(e, s) * (e["c"] - s) > 0)
    print(f"  {lv:>2}: |error (c)| / |error Wilson| per line: " + ", ".join(f"{s:g}: {x:.2f}" for (s, e), x in zip(rs, ratio))
          + f"; within a factor of 3 on {within} of {len(rs)}; same side of smooth on {same} of {len(rs)}")
    print(f"  {lv:>2}: (c) error as a fraction of the line: " + ", ".join(f"{s:g}: {100 * (e['c'] - s) / s:+.2f}%" for s, e in rs if s > 0))
print(f"  level 1 -> V2w (h {h['1']:.5f} -> {h['2w']:.5f}) error ratios, (c): " + ", ".join(
    f"{s:g}: {(row['1']['c'] - s) / (row['2w']['c'] - s):.2f}" for (s, key, k), row in srt))
for lv in LEVELS:
    rs = [(s, row[lv]) for (s, key, k), row in srt]
    closer = sum(1 for s, e in rs if abs(e["c"] - s) < abs(e["w"] - s))
    dmax = max(abs(e["c"] - e["w"]) for s, e in rs)
    print(f"  {lv:>2}: (c) closer to smooth than Wilson on {closer} of {len(rs)} lines; largest |(c) - Wilson| {dmax:.5f}; "
          f"largest |error|: (c) {max(abs(e['c'] - s) for s, e in rs):.5f}, Wilson {max(abs(e['w'] - s) for s, e in rs):.5f}, "
          f"(b) {max(abs(e['b'] - s) for s, e in rs):.5f}")
