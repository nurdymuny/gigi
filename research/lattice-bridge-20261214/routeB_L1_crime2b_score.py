"""Scoring of step 2b (routeB_L1_crime.py part2b / combine2b) against its registration
(docs/research/lattice-routeB-L1-crime2b-registration-2026-12-17.md, f4a4a290).
Prints every certified bound outward: upper bounds rounded up, lower bounds rounded down.
usage: python3.11 routeB_L1_crime2b_score.py
"""
import json
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "routeB_L1_crime2b.json"))
RUNS = R["runs"]
NAMES = {"0": "level 0", "1": "level 1", "2w": "V2w", "1m": "moved level 1", "2wm": "moved V2w"}


def fmt(x, sig, rounding):
    d = Decimal(repr(float(x)))
    if d == 0:
        return "0"
    q = Decimal(1).scaleb(d.adjusted() - sig + 1)
    v = d.quantize(q, rounding=rounding)
    return f"{v:.{sig - 1}E}" if abs(d) < Decimal("1e-3") else str(v)


def up(x, sig=4):
    return fmt(x, sig, ROUND_CEILING)


def down(x, sig=4):
    return fmt(x, sig, ROUND_FLOOR)


print("Worst local relative errors, certified [lower, upper], s = 1/2, both lifts in the same run")
for m in ("0", "1", "2w", "1m", "2wm"):
    r = RUNS[m]
    p, q = r["pin"], r["mid"]
    print(f"  {NAMES[m]:>13} ({r['tets']} cells, N = {r['N']}, h max {up(r['h_max'])}):")
    print(f"  {'':>13}   pinned   energy [{down(p['eps_lower'])}, {up(p['eps_upper'])}], mass [{down(p['mu_lower'])}, {up(p['mu_upper'])}]; "
          f"unresolved {p['unresolved_E']} / {p['unresolved_M']}")
    print(f"  {'':>13}   midpoint energy [{down(q['eps_lower'])}, {up(q['eps_upper'])}], mass [{down(q['mu_lower'])}, {up(q['mu_upper'])}]; "
          f"unresolved {q['unresolved_E']} / {q['unresolved_M']}; max eps_t/h_t {up(q['eps_over_h'])}, max mu_t/h_t {up(q['mu_over_h'])}")
    print(f"  {'':>13}   midpoint quantiles (50, 90, 99, 99.9%) of eps_t {[up(x, 3) for x in q['eps_quantiles']]}, of mu_t {[up(x, 3) for x in q['mu_quantiles']]}")
print()
print("Lift gates and kept gates")
G = R["gate_values"]
for m in ("0", "1", "2w", "1m", "2wm"):
    print(f"  {NAMES[m]:>13}: L1 {up(G['L1'][m], 3)}, L2 {up(G['L2'][m], 3)}, L3 {up(G['L3'][m]['rel'], 3)} over {G['L3'][m]['faces']} faces "
          f"(transform tie {up(G['L3'][m]['transform_tie'], 2)}); L4 {all(v['equal_12'] for v in RUNS[m]['L4'].values())}; "
          f"W2 midpoint {up(max(RUNS[m]['mid']['W2'].values()), 3)}; W3 {up(max(RUNS[m]['W3'].values()), 3)}; W0a {RUNS[m]['W0a']['contains_2pi2']}")
print(f"  gates: {R['gates']}")
print()
print("D1, the interpolant defect (diagnostic, not scored): max |I_h(w(X))_e - X_e| / |X_e| over the sampled edges")
for m in ("0", "1", "2w", "1m", "2wm"):
    d = G["D1"][m]
    print(f"  {NAMES[m]:>13} (h max {d['h_max']:.4f}): pinned max {d['pinned']['max']:.4g} (max/h {d['pinned']['max_over_h']:.4g}); "
          f"midpoint max {d['midpoint']['max']:.4g} (max/h^2 {d['midpoint']['max_over_h2']:.4g})")
print()
T = R["tests"]
for m in ("0", "1", "2w", "1m", "2wm"):
    a = RUNS[m]["A"]
    print(f"A, {NAMES[m]}: midpoint upper {up(a['midpoint_upper'])} <= half the pinned lower {down(a['half_pinned_lower'])}: "
          f"{'met' if a['met'] else 'not met'} (midpoint upper / pinned lower <= {up(a['ratio_upper_to_pinned_lower'], 3)})")
print(f"A (every mesh): {'met' if T['A'] else 'not met'}")
print(f"B energy (1.6 x V2w midpoint upper <= level-1 midpoint lower): {'met' if T['B_energy'] else 'not met'} "
      f"(1.6 x {up(RUNS['2w']['mid']['eps_upper'])} against {down(RUNS['1']['mid']['eps_lower'])})")
print(f"B mass: {'met' if T['B_mass'] else 'not met'} (1.6 x {up(RUNS['2w']['mid']['mu_upper'])} against {down(RUNS['1']['mid']['mu_lower'])})")
print(f"C (every cell resolved, both lifts, all five meshes): {'met' if T['C'] else 'not met'}")
rep = R["reported"]
print(f"reported, not scored: certified reduction factors (coarse lower / fine upper), midpoint lift: symmetric energy >= "
      f"{down(rep['symmetric_refinement_energy']['ratio'], 3)}, mass >= {down(rep['symmetric_refinement_mass']['ratio'], 3)}; "
      f"moved energy >= {down(rep['moved_refinement_energy']['ratio'], 3)}, mass >= {down(rep['moved_refinement_mass']['ratio'], 3)}")
