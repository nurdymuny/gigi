"""Stage D, square 1: score the registered predictions from the receipts (reads JSON only; computes nothing new).
Registration: docs/research/lattice-stageD-square1-registration-2026-12-15.md (section 4).
usage: python3 research/lattice-bridge-20261214/stageD_square1_score.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
first = json.load(open(HERE / "stageD_square1_level1.json"))                  # counts, parities, first angle
reg = json.load(open(HERE / "stageD_square1_registered_level1.json"))         # enclosures by the registered method
sup = json.load(open(HERE / "stageD_square1_supplement_level1.json"))         # budget, angle recomputed, criticality
pilot = json.load(open(HERE / "stageB_measure.json"))["levels"]["1"]["per_s"]["0.50"]["contents"]["3x3"]["lines"]

print("(a) parities: opposite, one +1 and one -1")
pa = first["parities"]
for k, p in enumerate(pa):
    print(f"    line {k + 1} (at {first['enclosures'][k]['rho']:.6f}): trace/3 = {p['trace_over_3']:+.9f}, error <= {p['error_bound']:.3f}, "
          f"parity {p['parity']:+d}, certified {p['certified']}")
a_pass = all(p["certified"] for p in pa) and sorted(p["parity"] for p in pa) == [-1, 1]
print(f"    verdict: {'PASS' if a_pass else 'MISS'}")

print("(b) counts: count(6.0) = 0, count(40) = 18, count(79) = 18")
want = {6.0: 0, 40.0: 18, 79.0: 18}
b_pass = True
for c in first["counts"]:
    tag = f"registered {want[c['sigma']]}" if c["sigma"] in want else "between the lines (supporting)"
    print(f"    count({c['sigma']:.6f}) = {c['count']}  certified {c['certified']}  (min |eig K| {c['min_abs_eig']:.2e} vs radius "
          f"{c['radius']:.2e}; {tag})")
    if c["sigma"] in want:
        b_pass &= c["certified"] and c["count"] == want[c["sigma"]]
print(f"    verdict: {'PASS' if b_pass else 'MISS'}")

print("(c) angle: sin(theta_max) <= 0.02")
ang = sup["angle"]
print(f"    first script: bound {first['angle']['bound']:.6f}; supplement (every term computed): sin {ang['sin_direct']:.9f} "
      f"+- {ang['eps_direct']:.1e}, bound {ang['bound']:.6f}")
print(f"    terms: pair vs exact pair {ang['sin_pair']:.2e}; image {ang['sin_image_projected']:.2e}; block/slice "
      f"{ang['sin_block_slice']:.2e}; metric {ang['sin_metric']:.1e}")
print(f"    the first script's fixed allowances (1e-12 each) vs computed: image {ang['sin_image_projected']:.1e}, "
      f"angle rounding {ang['eps_direct']:.1e}")
c_pass = max(first["angle"]["bound"], ang["bound"]) <= 0.02
print(f"    verdict: {'PASS' if c_pass else 'MISS'}")

print("(d) enclosures: width <= 1e-8, containing 0.05509 and 0.007387; c > 0 and d > 0")
cen, spl = reg["centre_error"], reg["split"]
c_pil = 0.5 * (pilot[0] + pilot[1]) - 6.0
d_pil = pilot[1] - pilot[0]
for name, iv, reg_val, pil_val in (("c", cen, 0.05509, c_pil), ("d", spl, 0.007387, d_pil)):
    w = iv[1] - iv[0]
    print(f"    {name} in [{iv[0]:.10f}, {iv[1]:.10f}]: width {w:.2e} ({w / 1e-8:.1f} x the registered 1e-8); positive: {iv[0] > 0}")
    print(f"      pilot value unrounded {pil_val:.12f} (to 4 significant figures {pil_val:.4g}); inside: {iv[0] <= pil_val <= iv[1]}; "
          f"the literal decimal {reg_val} inside: {iv[0] <= reg_val <= iv[1]}")
d_signs = cen[0] > 0 and spl[0] > 0
d_width = (cen[1] - cen[0]) <= 1e-8 and (spl[1] - spl[0]) <= 1e-8
d_contain_pilot = cen[0] <= c_pil <= cen[1] and spl[0] <= d_pil <= spl[1]
print(f"    verdict: signs {'PASS' if d_signs else 'MISS'}; widths {'PASS' if d_width else 'MISS'}; contains the pilot's values "
      f"{'yes' if d_contain_pilot else 'no'}")
print(f"    widths far below c and d: c / width {c_pil / (cen[1] - cen[0]):.2e}, d / width {d_pil / (spl[1] - spl[0]):.2e}")

print("budget of the enclosures (supplement, the registered pipeline):")
for k, row in enumerate(sup["enclosure_budget"]):
    t = row["endpoints"][1]["terms"]
    print(f"    line {k + 1}: half-width {row['eta']:.2e}; radius {row['endpoints'][1]['radius']:.2e} = solver {t['solver']:.2e} + eA "
          f"{t['eA']:.2e} + sigma eB {t['sigma_eB']:.1e} + 2 eC {t['two_eC']:.1e}; slope {row['slope']:.4f}; radius/slope "
          f"{row['eta_predicted']:.2e}")
print("    eA terms: " + ", ".join(f"{k} {v:.2e}" for k, v in sup["eA_terms"].items()))
terms = dict(sup["eA_terms"]); terms["bordered eigensolve (solver)"] = sup["enclosure_budget"][0]["endpoints"][1]["terms"]["solver"]
big = max(terms, key=terms.get)
print(f"    largest single term: {big} ({terms[big]:.2e})")

cr = sup["criticality"]
print("criticality of the background at s = 1/2 (supplement, unregistered):")
print(f"    ||grad S|| = {cr['grad_norm']:.3e} (level 1) vs {json.load(open(HERE / 'stageD_square1_supplement_level0_dev.json'))['criticality']['grad_norm']:.1e} "
      f"(level 0); at s = 0.35: {cr['grad_norm_s035']:.3e}; ratio {cr['ratio_to_s035']:.3e}")
print(f"    invariant block {cr['invariant_block_dim']} dims (mirror-even {cr['mirror_even']}); gradient share in 1x1 {cr['frac_in_1x1']:.6f}, "
      f"mirror-odd part {cr['frac_mirror_odd']:.1e}; dS/ds {cr['dS_ds']:.1e}")
print(f"    doublet-gauge coupling {cr['coupling']:.3e} = {cr['coupling'] / d_pil:.4f} of the split, {cr['coupling'] / c_pil:.4f} of the centre error")
