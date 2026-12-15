"""Stage D, level 2: score the registered gates from the receipts (reads JSON only; computes nothing).
Registration: docs/research/lattice-stageD-level2-registration-2026-12-15.md (approved with Amendments 1 and 2).
usage: python3 research/lattice-bridge-20261214/stageD_level2_score.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "stageD_level2.json"))
V1 = json.load(open(HERE / "stageD_level2_level1_validation.json"))
C_LO, D_LO = 0.0550898353, 0.0073873836          # square 1's certified lower bounds (level 1)
C_TARGET, D_TARGET = 0.0275, 0.0037

v = V1["validation"]
print(f"validation on level 1 (before the run): counts {v['counts']} (expected [0, 2, 0, 2, 2, 1]); enclosures intersect square 1's: "
      f"{v['enclosures_overlap_square1']}; lower line even: {v['lower_even']}; overlap bound {v['angle_bound']:.6f}")

ct = R["controls"]
print("reduction controls on level 2 (Amendment 1c):")
print(f"    weighted maps carry the weight subspaces into themselves: residuals H {ct['H']:.1e}, M1 {ct['M1']:.1e}, G {ct['G']:.1e}, "
      f"G^T M1 {ct['GtM1']:.1e}")
print(f"    the mirror preserves them: links {ct['mirror_links']:.1e}, sites {ct['mirror_sites']:.1e}; |M G - G M_site| {ct['mirror_intertwines_G']:.1e}")
print(f"    gauge constraints: {ct['constraint_rank']} rows, smallest singular value {ct['constraint_smin']:.3e} against 10 x radius "
      f"{10 * ct['constraint_radius']:.1e}: independent {ct['constraints_independent']}")
lb = R["link_basis"]; gb = R["gauge_basis"]
print(f"    weight bases: links sigma_m {lb['sigma_m']:.3e}, next {lb['sigma_m1']:.1e}, dV {lb['dV']:.1e}; gauge next {gb['sigma_m1']:.1e}, dW {gb['dV']:.1e}")
print(f"    verdict: {'PASS' if ct['pass'] else 'FAIL'}")

idf = R["identification"]
print("identification, before scoring:")
a = R["angle"]
print(f"    I1 overlap: sin <= {a['bound']:.6f} (computed {a['sin_direct']:.9f}; pair term {a['sin_pair']:.1e}, basis/slice {a['sin_basis_slice']:.1e}) "
      f"-> {'pass' if idf['I1_overlap'] else 'FAIL'}")
par = R["parities"]
ev, od = par["sectors"]["even"], par["sectors"]["odd"]
print(f"    I2 parities in [5, 7]: even N(5), N(7) = {ev['N5']}, {ev['N7']}; odd {od['N5']}, {od['N7']}; lower line {par['lower']} -> "
      f"{'pass' if idf['I2_parities'] else 'FAIL'}")
n5, n7 = R["counts"][0], R["counts"][1]
print(f"    I3 counts: N(5) = {n5['count']} ({'certified' if n5['certified'] else 'NOT certified'}), N(7) = {n7['count']} "
      f"({'certified' if n7['certified'] else 'NOT certified'}) -> {'pass' if idf['I3_counts'] else 'FAIL'}")
print("    supporting counts: " + "; ".join(f"N({c['sigma']:.6f}) = {c['count']}" for c in R["counts"][2:]))
print(f"    identification (with the controls): {'PASS' if idf['all'] else 'FAIL'}")

if idf["all"]:
    c, ac, d = R["centre_error"], R["abs_centre_error"], R["split"]
    print(f"lines: {R['lines'][0]:.10f}, {R['lines'][1]:.10f} ({'joint' if R['joint'] else 'per-line'} enclosures, eta "
          f"{[e['eta'] for e in R['enclosures']]})")
    print(f"scoring (level-2 certified upper bound against level 1's certified lower bound):")
    print(f"    |c|: c in [{c[0]:.10f}, {c[1]:.10f}], |c| <= {ac[1]:.10f}; gate < {C_LO}: {'PASS' if ac[1] < C_LO else 'MISS'}; "
          f"stronger target < {C_TARGET}: {'met' if ac[1] < C_TARGET else 'not met'}; level-1 lower / level-2 upper = {C_LO / ac[1]:.3f}")
    print(f"    d:   d in [{d[0]:.10f}, {d[1]:.10f}]; gate < {D_LO}: {'PASS' if d[1] < D_LO else 'MISS'}; stronger target < {D_TARGET}: "
          f"{'met' if d[1] < D_TARGET else 'not met'}; level-1 lower / level-2 upper = {D_LO / d[1]:.3f}")
else:
    print("not scored: identification or a reduction control failed")

o, o1 = R["offshell"], V1["offshell"]
print("reported, not scored (restricted background, unrelaxed):")
print(f"    ||grad S||: level 2 {o['grad_norm']:.4e} (level 1 {o1['grad_norm']:.4e}); share in 1x1 {o['grad_share_1x1']:.6f}, mirror-odd part "
      f"{o['grad_mirror_odd']:.1e}, dS/ds {o['dS_ds']:.1e}")
print(f"    doublet-gauge coupling: level 2 {o['coupling']:.4e} (level 1 {o1['coupling']:.4e}); ratio to the split: level 2 "
      f"{o['coupling_over_split']:.4f} (level 1 {o1['coupling_over_split']:.4f})")
print(f"budget: eA {R['eA']:.2e} (" + ", ".join(f"{k} {x:.1e}" for k, x in R["eA_terms"].items()) + f"); eB {R['eB']:.1e}; eC {R['eC']:.1e}")
