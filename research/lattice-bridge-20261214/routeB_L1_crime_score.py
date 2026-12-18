"""Scoring of step 2 (routeB_L1_crime.py) against its registration
(docs/research/lattice-routeB-L1-crime-registration-2026-12-17.md, a50a9ac0, Amendment 1 c417e805).
Prints every certified bound outward: upper bounds rounded up, lower bounds rounded down.
usage: python3.11 routeB_L1_crime_score.py
"""
import json
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "routeB_L1_crime.json"))
RUNS = R["runs"]
NAMES = {"0": "level 0", "1": "level 1", "2w": "V2w", "1m": "moved level 1", "2wm": "moved V2w"}


def up(x, sig=4):
    d = Decimal(repr(float(x)))
    if d == 0:
        return "0"
    q = Decimal(1).scaleb(d.adjusted() - sig + 1)
    return f"{d.quantize(q, rounding=ROUND_CEILING):.{sig - 1}E}" if abs(d) < Decimal("1e-3") else str(d.quantize(q, rounding=ROUND_CEILING))


def down(x, sig=4):
    d = Decimal(repr(float(x)))
    if d == 0:
        return "0"
    q = Decimal(1).scaleb(d.adjusted() - sig + 1)
    return f"{d.quantize(q, rounding=ROUND_FLOOR):.{sig - 1}E}" if abs(d) < Decimal("1e-3") else str(d.quantize(q, rounding=ROUND_FLOOR))


print("Worst local relative errors, certified [lower, upper], at s = 1/2")
for m in ("0", "1", "2w", "1m", "2wm"):
    r = RUNS[f"{m}_sh"]
    print(f"  {NAMES[m]:>13} ({r['tets']} cells, N = {r['N']}, h max {up(r['h_max'])}): energy [{down(r['eps_lower'])}, {up(r['eps_upper'])}], "
          f"mass [{down(r['mu_lower'])}, {up(r['mu_upper'])}]; unresolved {r['unresolved_E']} / {r['unresolved_M']}; "
          f"max eps_t/h_t {up(r['eps_over_h'])}, max mu_t/h_t {up(r['mu_over_h'])}")
    print(f"  {'':>13} quantiles (50, 90, 99, 99.9%) of eps_t {[up(q, 3) for q in r['eps_quantiles']]}, of mu_t {[up(q, 3) for q in r['mu_quantiles']]}")
print()
print("Untwisted control (W4), s = 0")
for m in ("0", "1"):
    r = RUNS[f"{m}_s0"]
    print(f"  {NAMES[m]:>13}: energy [{down(r['eps_lower'])}, {up(r['eps_upper'])}], mass [{down(r['mu_lower'])}, {up(r['mu_upper'])}]")
print()
print("Gates")
G = R["gate_values"]
print(f"  W0 (traces, relative): {max(v['rel'] for v in G['W0'].values()):.3g} over {sum(v['faces'] for v in G['W0'].values())} faces -> {R['gates']['W0']}")
for tag, r in RUNS.items():
    w = r["W0a"]
    print(f"  W0a {tag}: cone signs certified {w['cone_signs_certified']}, one oriented sign {w['same_oriented_sign']}, volume "
          f"[{down(w['volume'][0], 12)}, {up(w['volume'][1], 12)}] contains 2 pi^2 {w['contains_2pi2']}")
print(f"  W0a overall: {R['gates']['W0a']}")
print(f"  W1 (closed-form d_A w vs tiny loops): {up(G['W1'], 3)} -> {R['gates']['W1']}")
print(f"  W2 (largest radius / largest entry): " + ", ".join(f"{t} {up(max(r['W2']['A'], r['W2']['N'], r['W2']['L']), 3)}" for t, r in RUNS.items())
      + f" -> {R['gates']['W2']}")
print(f"  W3 (per-cell sums vs assembled): " + ", ".join(f"{t} {up(max(r['W3']['rel_S'], r['W3']['rel_M']), 3)}" for t, r in RUNS.items())
      + f" -> {R['gates']['W3']}")
print(f"  W4 (s = 0, energy and mass at most 1e-6 on levels 0 and 1): {R['gates']['W4']}")
print(f"  W5: " + ", ".join(f"{k} {up(v, 3)}" for k, v in G["W5"].items()) + f" -> {R['gates']['W5']}")
print()
sh = {m: RUNS[f"{m}_sh"] for m in ("0", "1", "2w", "1m", "2wm")}
P = R["predictions"]
print(f"R1 (W0, W0a, W5 pass; every cell resolved): {'met' if P['R1'] else 'not met'}")
print(f"R2 energy (1.6 x V2w upper <= level-1 lower): {'met' if P['R2_energy'] else 'not met'} "
      f"(1.6 x {up(sh['2w']['eps_upper'])} against {down(sh['1']['eps_lower'])})")
print(f"R2 mass: {'met' if P['R2_mass'] else 'not met'} (1.6 x {up(sh['2w']['mu_upper'])} against {down(sh['1']['mu_lower'])})")
for m, mv in (("1", "1m"), ("2w", "2wm")):
    for k, lab in (("eps", "energy"), ("mu", "mass")):
        ok = sh[mv][k + "_lower"] > sh[m][k + "_upper"]
        print(f"R3 {lab}, {NAMES[mv]} lower > {NAMES[m]} upper: {'met' if ok else 'not met'} ({down(sh[mv][k + '_lower'])} against {up(sh[m][k + '_upper'])})")
print(f"R3: {'met' if P['R3'] else 'not met'}")
print(f"target 1 (certified mass bound below 1): " + ", ".join(f"{NAMES[m]} {v}" for m, v in R["target1_mass_below_1"].items()))
