"""Route B, M2 and M3 scoring (registration and amendment 1). Reads the certified runs (routeB_m2_cert_level{1,2w}.json),
the floating runs (routeB_m2_blocks_level{1,2w}.json; variant (a) only there), the naming (routeB_m2_naming.json) and
the mesh sizes (routeB_m1.json). Prints the M2 gate, the 14 lines with certified enclosures for the Wilson scheme and
variant (b), the registered predictions, and M3.
usage: python3.11 routeB_m2_score.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEVELS = ("1", "2w")
ld = lambda n: json.load(open(HERE / n))                                         # noqa: E731
cert = {lv: ld(f"routeB_m2_cert_level{lv}.json") for lv in LEVELS}
flt = {lv: ld(f"routeB_m2_blocks_level{lv}.json") for lv in LEVELS}
nam = ld("routeB_m2_naming.json") if (HERE / "routeB_m2_naming.json").exists() else None
sup = ld("routeB_m2_cert_supplement.json")              # the Wilson pair at 13 on V2w, enclosed by three counts
assert sup["enclosures_certified"]
for r in cert[sup["level"]]["blocks"]:
    if r["block"] == sup["block"]:
        for k, e in enumerate(sup["enclosures"]):
            r["w_enclosures"][k] = dict(e, certified=True, half_width=max(e["line"] - e["lo"], e["hi"] - e["line"]),
                                        supplement=True)
h = {lv: ld("routeB_m1.json")[lv]["h"] for lv in LEVELS}

print("M2 gate (variant (b)): certified counts equal the smooth counts in every block")
for lv in LEVELS:
    c = cert[lv]
    bad = [r["block"] for r in c["blocks"] if not (r["b_match"] and r["b_certified"])]
    print(f"  {lv:>2}: {c['M2_gate']} (blocks failing: {bad}); operator bounds ||dM1W|| {c['operators']['dM1W']:.2e}, "
          f"||dHWb|| {c['operators']['dHWb']:.2e}; inputs points {c['inputs']['dev_P']:.1e}, U {c['inputs']['dev_U']:.1e}")
print()

# rows: one per distinct line, mirror partners merged (their lines must agree)
rows = {}
for lv in LEVELS:
    fb = {r["block"]: r for r in flt[lv]["blocks"]}
    for r in cert[lv]["blocks"]:
        sm = [s for s in r["smooth"] if s < 19.5]
        if not sm:
            continue
        a, b = r["block"].split("x")
        key = tuple(sorted((a, b)))
        for k, s in enumerate(sm):
            row = rows.setdefault((s, key, k), {})
            eb, ew = r["b_enclosures"][k], r["w_enclosures"][k]
            ea = fb[r["block"]]["a_lines"][k]
            entry = dict(b=eb, w=ew, a=ea, block=r["block"])
            if lv in row:                                         # mirror partner: identical lines
                assert abs(row[lv]["b"]["line"] - eb["line"]) < 1e-9 and abs(row[lv]["w"]["line"] - ew["line"]) < 1e-9, (key, lv)
                row[lv]["mirror"] = r["block"]
            else:
                row[lv] = entry


def err(e, s):
    """Certified error range of an enclosure against the smooth value: (lo, hi) of |line - s|, and the signed midpoint."""
    lo, hi = e["lo"] - s, e["hi"] - s
    amin = 0.0 if lo <= 0 <= hi else min(abs(lo), abs(hi))
    return amin, max(abs(lo), abs(hi)), e["line"] - s


print("The 14 lines (s = 1/2, below 19.5): certified enclosures as line (error against smooth); all certified: "
      f"{all(e['certified'] for lv in LEVELS for r in cert[lv]['blocks'] for k in ('b_enclosures', 'w_enclosures') for e in r.get(k, []))}; half-widths <= "
      f"{max(e['half_width'] for lv in LEVELS for r in cert[lv]['blocks'] for k in ('b_enclosures', 'w_enclosures') for e in r.get(k, [])):g}")
print(f"{'blocks':>14} {'smooth':>6} | {'Wilson L1':>19} {'Whitney(b) L1':>19} {'(a) L1':>9} | {'Wilson V2w':>19} {'Whitney(b) V2w':>19} {'(a) V2w':>9}")
pred_ratio, m3, ratios = [], [], []
for (s, key, k), row in sorted(rows.items()):
    if not all(lv in row for lv in LEVELS):
        continue
    blk = row["1"]["block"] + ((" " + row["1"]["mirror"]) if "mirror" in row["1"] else "")
    cells = []
    for lv in LEVELS:
        e = row[lv]
        cells += [f"{e['w']['line']:10.6f} ({e['w']['line'] - s:+.4f})", f"{e['b']['line']:10.6f} ({e['b']['line'] - s:+.4f})",
                  f"{e['a'] - s:+9.4f}"]
        wlo, whi, wm = err(e["w"], s); blo, bhi, bm = err(e["b"], s)
        # M2 prediction: Whitney errors within a factor of 3 of the Wilson errors (either sign)
        pred_ratio.append((lv, s, blk, bm / wm if wm else math.inf, (blo >= whi / 3) and (bhi <= 3 * wlo)))
        # M3: |Wilson - Whitney| < max(|e_W|, |e_b|). For real numbers this holds exactly when both errors are nonzero
        # and of the same sign; so, from certified enclosures: PASS if both lie strictly on the same side of the smooth
        # value, FAIL if strictly on opposite sides, otherwise undecided
        assert e["w"]["certified"] and e["b"]["certified"], (lv, s, blk)
        side = lambda en: 1 if en["lo"] > s else (-1 if en["hi"] < s else 0)            # noqa: E731
        sw, sb = side(e["w"]), side(e["b"])
        verdict = "PASS" if sw and sw == sb else ("FAIL" if sw and sb and sw != sb else "UNDECIDED")
        dlo = max(0.0, e["b"]["lo"] - e["w"]["hi"], e["w"]["lo"] - e["b"]["hi"])
        dhi = max(e["b"]["hi"] - e["w"]["lo"], e["w"]["hi"] - e["b"]["lo"])
        m3.append((lv, s, blk, dlo, dhi, max(wlo, blo), verdict, wm, bm))
    print(f"{blk:>14} {s:6.1f} | " + " ".join(cells[:3]) + " | " + " ".join(cells[3:]))
    e1w, e2w = row["1"]["w"]["line"] - s, row["2w"]["w"]["line"] - s
    e1b, e2b = row["1"]["b"]["line"] - s, row["2w"]["b"]["line"] - s
    d1, d2 = row["1"]["b"]["line"] - row["1"]["w"]["line"], row["2w"]["b"]["line"] - row["2w"]["w"]["line"]
    ratios.append((s, blk, e1w / e2w, e1b / e2b, d1 / d2))
print()
lh = math.log(h["1"] / h["2w"])
print(f"Level 1 -> V2w (h {h['1']:.5f} -> {h['2w']:.5f}): error ratios (and the implied order, one pair of meshes)")
for s, blk, rw, rb, rd in ratios:
    o = lambda r: f"{r:6.2f} (p {math.log(abs(r)) / lh:4.2f})" if r > 0 else f"{r:6.2f} (sign change)"     # noqa: E731
    print(f"  {blk:>14} {s:5.1f}: Wilson {o(rw)}, Whitney (b) {o(rb)}, Whitney - Wilson distance {o(rd)}")
print()
print("Registered M2 prediction: Whitney errors within a factor of 3 of the Wilson errors, either sign (certified ends)")
for lv in LEVELS:
    rs = [x for x in pred_ratio if x[0] == lv]
    ok = sum(1 for x in rs if x[4])
    print(f"  {lv:>2}: {ok} of {len(rs)} lines; outside: " + ", ".join(f"{x[1]:g} ({x[2]}: ratio {x[3]:+.2f})" for x in rs if not x[4]))
print()
print("Registered M3 prediction: on each line, |Wilson - Whitney| < the larger of their two errors against smooth")
print("  (exactly: both errors nonzero and of the same sign; verdicts from the sides of the certified enclosures)")
for lv in LEVELS:
    rs = [x for x in m3 if x[0] == lv]
    for x in rs:
        print(f"  {lv:>2} {x[1]:5.1f} {x[2]:>14}: distance in [{x[3]:.5f}, {x[4]:.5f}] vs larger error >= {x[5]:.5f} -> {x[6]} "
              f"(signed errors: Wilson {x[7]:+.5f}, Whitney {x[8]:+.5f})")
    print(f"  {lv:>2}: PASS {sum(1 for x in rs if x[6] == 'PASS')}, FAIL {sum(1 for x in rs if x[6] == 'FAIL')}, "
          f"UNDECIDED {sum(1 for x in rs if x[6] == 'UNDECIDED')} of {len(rs)}")
if nam:
    print()
    print("M2 naming (variant (b), floating): sin theta_max per block")
    for lv in LEVELS:
        rs = nam[lv]
        print(f"  {lv:>2}: all named {all(r['named'] for r in rs)}; worst {max(r['sin_max'] for r in rs):.4f}; "
              + ", ".join(f"{r['block']} {r['sin_max']:.4f}" for r in rs))

print()
print("Derived quantities quoted in the results note")
for lv in LEVELS:
    rs = [x for x in pred_ratio if x[0] == lv]
    print(f"  {lv:>2}: |Whitney error| / |Wilson error| per line: " + ", ".join(f"{x[1]:g}: {abs(x[3]):.2f}" for x in rs))
for lv in LEVELS:
    for k, name in (("w", "Wilson"), ("b", "Whitney (b)")):
        mx = max(max(abs(row[lv][k]["lo"] - s_), abs(row[lv][k]["hi"] - s_)) for (s_, key, kk), row in rows.items() if lv in row)
        print(f"  {lv:>2}: largest |error| over the certified enclosure ends, {name}: {mx:.5f}")
    print(f"  {lv:>2}: largest certified distance between the schemes: {max(x[4] for x in m3 if x[0] == lv):.5f}")
print("  2w: Whitney (b) error as a fraction of the smooth line (smooth != 0, -2 excluded as negative): " + ", ".join(
    f"{s_:g}: {100 * (row['2w']['b']['line'] - s_) / s_:+.2f}%" for (s_, key, kk), row in sorted(rows.items()) if s_ > 0))
fl = ld("routeB_flat_high.json")
for lv in LEVELS:
    for tag in ("whitney", "dec"):
        print(f"  flat {lv:>2} {tag}: error as a fraction of the cluster: " + ", ".join(
            f"{c['smooth']}: {100 * c['mean_error'] / c['smooth']:+.2f}%" for c in fl[lv][tag]))
for lv in LEVELS:
    fb = flt[lv]["blocks"]
    out = []
    for r in fb:
        if "b_lowest_parts" in r and r.get("smooth") and min(r["smooth"]) < 19.5:
            p = r["b_lowest_parts"]
            out.append(f"{r['block']} CW {p['CW']:+.5f} R {p['R']:+.5f} (ratio {p['CW'] / p['R']:.3f}, difference {p['CW'] - p['R']:+.5f})")
    print(f"  {lv:>2}: curvature couplings on variant (b)'s lowest mode per block: " + "; ".join(out))
