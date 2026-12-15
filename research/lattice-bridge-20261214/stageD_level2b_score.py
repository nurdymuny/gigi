"""Stage D, level 2b: score the registered gates from the receipts (reads JSON only; computes nothing).
Registration: docs/research/lattice-stageD-level2b-registration-2026-12-15.md.
usage: python3 research/lattice-bridge-20261214/stageD_level2b_score.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "stageD_level2b.json"))
V = json.load(open(HERE / "stageD_level2b_level1_validation_a2.json"))   # the scored run (3) ran under Amendment 2
C0 = json.load(open(HERE / "stageD_level2.json"))

v = V["validation"]
print(f"validation on level 1 (before the run): n = {v['n']}; root box {v['t_box'][0]} contains square 1b's t*: {v['contains_square1b_t']}; "
      f"relaxed enclosures intersect square 1b's: {v['enclosures_intersect_square1b']}")

g1 = R["gate1"]
L, S_ = g1["links"], g1["sites"]
print("gate 1, the count:")
print(f"    link orbits: {len(L['orbits'])}; Gamma-invariant link fields {L['dim_gamma']}; mirror trace on them {L['mirror_trace']:+.9f} "
      f"-> mirror-even n_link = {g1['n_link']}")
print("      per orbit (size, stabilizer, fixed vectors, mirror trace): "
      + "; ".join(f"{o['size']}/{o['stabilizer']}/{o['fixed']}/{o['mirror_trace']:+.3f}" for o in L["orbits"] if o["fixed"]))
print(f"    site orbits: {len(S_['orbits'])}; Gamma-invariant gauge fields {S_['dim_gamma']}; mirror trace {S_['mirror_trace']:+.9f} "
      f"-> mirror-even n_gauge = {g1['n_gauge']}")
print(f"    rank of the gauge map on them: {g1['rank']} (singular values {[round(x, 6) for x in g1.get('gauge_singular_values', [])]} "
      f"against radius {g1.get('rank_radius', 0):.1e}; certified {g1.get('rank_certified')})")
print(f"    directions that can move: n = {g1['n_link']} - {g1['rank']} = {g1['n']}")
pred = g1["n_link"] >= 2 and g1["n_gauge"] <= 4 and g1["rank"] == g1["n_gauge"] and 4 <= g1["n"] <= 22
print(f"    prediction (n_link >= 2, n_gauge <= 4, rank = n_gauge, 4 <= n <= 22): {'met' if pred else 'not met'}")

if "gate2" in R:
    g2 = R["gate2"]
    print("gate 2, one nearby stationary point:")
    print(f"    chart of {g2['n']} directions (dx {g2['dx']:.1e}); Newton {len(g2['newton'])} steps; |t*|_max ~ {max(abs(x) for x in g2['t_tilde']):.6e}")
    ev = g2["DF_eigs"]
    print(f"    DF eigenvalues in [{min(ev):.4f}, {max(ev):.4f}]; negative: {sum(1 for x in ev if x < 0)} (a saddle if any)")
    print(f"    certificate: |Y F| + errors {g2['a0']:.2e}; |I - Y DF| + errors {g2['b0']:.2e}; ||Y|| {g2['Y_norm']:.3e}; L3 {g2['L3']:.3e}")
    print(f"    -> one root in the box of radius {g2['r_root']:.2e}, unique up to {g2['r_unique']:.2e}: {g2['certified']}")
    if "coverage" in g2:
        print(f"    coverage: chart tangents + gauge directions, smallest singular value {g2['coverage_smin']:.3e} against radius "
              f"{g2['coverage_radius']:.1e}: {g2['coverage']} -> full stationarity by symmetric criticality")
    if "dev_U_relaxed" in g2:
        print(f"    background carried over the box: {g2['dev_U_relaxed']:.2e} per entry")

if "relaxed" in R:
    X = R["relaxed"]
    idf = X["identification"]; ct = X["controls"]
    print("gate 3, the same pair at the stationary point:")
    print(f"    reduction controls {'pass' if ct['pass'] else 'FAIL'} (residuals <= {max(ct[k] for k in ('H', 'M1', 'G', 'GtM1', 'mirror_links', 'mirror_sites')):.1e}; "
          f"constraints independent {ct['constraints_independent']})")
    n5, n7 = X["counts"][0], X["counts"][1]
    par = X["parities"]
    print(f"    N(5) = {n5['count']}, N(7) = {n7['count']} (certified {n5['certified'] and n7['certified']}); one line of each parity: "
          f"{par['one_of_each']} (lower: {par['lower']}); overlap sin <= {X['angle']['bound']:.6f}")
    print(f"    re-identified: {idf['all']}")
    print(f"    relaxed lines {X['lines'][0]:.10f}, {X['lines'][1]:.10f}; c in [{X['centre_error'][0]:.10f}, {X['centre_error'][1]:.10f}], "
          f"d in [{X['split'][0]:.10f}, {X['split'][1]:.10f}]")
    print(f"    control (saved level-2 midpoint): c in [{C0['centre_error'][0]:.10f}, {C0['centre_error'][1]:.10f}], d in "
          f"[{C0['split'][0]:.10f}, {C0['split'][1]:.10f}]")
    if "delta_centre" in R:
        dc, dd = R["delta_centre"], R["delta_split"]
        print(f"    delta c in [{dc[0]:+.4e}, {dc[1]:+.4e}] against 9.75e-4: {R['delta_centre_vs_threshold']}; "
              f"|delta c| / threshold <= {max(abs(dc[0]), abs(dc[1])) / 9.75e-4:.4f}")
        print(f"    delta d in [{dd[0]:+.4e}, {dd[1]:+.4e}] against 1.77e-4: {R['delta_split_vs_threshold']}; "
              f"|delta d| / threshold <= {max(abs(dd[0]), abs(dd[1])) / 1.77e-4:.4f}")
        rr = R["relaxed_to_relaxed_ratios"]
        print(f"    reported: relaxed-to-relaxed, level 1's relaxed lower bound / level 2's relaxed upper bound: |c| {rr['c']:.3f}, d {rr['d']:.3f}")
    o = X["offshell"]
    print(f"    reported: at the relaxed point, ||grad S|| {o['grad_norm']:.2e} (restricted: {C0['offshell']['grad_norm']:.4e}); coupling "
          f"{o['coupling']:.2e} (restricted: {C0['offshell']['coupling']:.4e})")
print(f"verdict: {R.get('verdict', R.get('stop', 'none'))}")
