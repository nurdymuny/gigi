"""Stage D, square 1b: score the registered gates and predictions from the receipts (reads JSON only; computes nothing).
Registration: docs/research/lattice-stageD-square1b-registration-2026-12-15.md (sections 2-6).
usage: python3 research/lattice-bridge-20261214/stageD_square1b_score.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "stageD_square1b_level1.json"))
sq1 = json.load(open(HERE / "stageD_square1_registered_level1.json"))
pilot = json.load(open(HERE / "stageB_measure.json"))["levels"]["1"]["per_s"]["0.50"]["contents"]["1x1"]["lines"]
g1 = R["gate1"]
dims = g1["dims"]

print("gate 1a: the fixed space (prediction: 6 Gamma-invariant, 1 K-invariant)")
for o in dims["orbits"]:
    print(f"    orbit of {o['orbit_size']} links: stabilizer {o['stabilizer']}, fixed vectors {o['fixed_dim']} (trace "
          f"{o['trace']:.12f}); mirror maps it to itself: {o.get('mirror_same_orbit')}, trace {o.get('mirror_trace', 0):+.12f}")
print(f"    Gamma-invariant {dims['dim_gamma']} (rounding <= {dims['err_gamma']:.1e}); mirror trace {dims['mirror_trace']:+.12f} -> "
      f"{dims['mirror_trace_int']} (rounding <= {dims['err_mirror']:.1e}); K-invariant {dims['dim_K']}")
p1a = dims["dim_gamma"] == 6 and dims["dim_K"] == 1
print(f"    verdict: {'as predicted' if p1a else 'NOT as predicted'}")

print("gate 1c: a unique root, bracketed (prediction: t* > 0, between 3.6e-5 and 2.7e-3)")
ok1 = g1.get("bracket_certified", False)
if ok1:
    tt, r = g1["t_tilde"], g1["r"]
    print(f"    f'(0) = {g1['newton'][0][1]:+.6e}, f''(0) = {g1['newton'][0][2]:.6f}; Newton steps {len(g1['newton'])}")
    print(f"    t* in [{tt - r:.15e}, {tt + r:.15e}] (t~ {tt:.15e}, r {r:.2e}); |f''| >= {g1['fsecond_low']:.6f} on J = "
          f"[{g1['J'][0]:+.3e}, {g1['J'][1]:+.3e}] (L3 {g1['L3']:.3e}); f'(t~) = {g1['fprime']:+.2e} +- {g1['fprime_err']:.1e}")
    near = min(pilot[1:], key=lambda v: abs(v - g1["newton"][0][2]))
    print(f"    f''(0) matches the pilot's invariant-block line {near:.6f} (difference {g1['newton'][0][2] - near:+.2e}); "
          f"first-order estimate 0.2218 / f''(0) = {0.2218 / g1['newton'][0][2]:.4e}")
    inside = 3.6e-5 <= tt - r and tt + r <= 2.7e-3
    print(f"    verdict: certified; prediction {'met' if inside else 'NOT met'}")
else:
    print(f"    NOT certified: {g1.get('stop', '')}")
print(f"    background error carried into gate 2: {g1.get('dev_U_relaxed', float('nan')):.2e} per entry (control {R['inputs']['U0']:.2e})")

if "control" in R:
    print("gate 2: the same doublet (prediction: parities +1 below and -1 above; counts 0, 18, 18; sin <= 0.02)")
    for key in ("control", "relaxed"):
        X = R[key]; ck = R[f"{key}_checks"]
        cts = "; ".join(f"{c['sigma']:.6f} -> {c['count']}{'' if c['certified'] else ' (not certified)'}" for c in X["counts"])
        par = X["parity"]; ev, od = par["sectors"]["even"], par["sectors"]["odd"]
        print(f"    {key}: lines {X['lines'][0]:.12f}, {X['lines'][1]:.12f}")
        print(f"      counts: {cts}")
        print(f"      parities: even part {ev['dim']} dims, counts below mid / 40 = {ev['count_mid']} / {ev['count_40']}; odd part "
              f"{od['dim']} dims: {od['count_mid']} / {od['count_40']} -> lower {par['lower']}, upper {par['upper']}")
        print(f"      overlap: sin <= {X['angle']['bound']:.6f} (computed {X['angle']['sin_direct']:.9f}; pair term {X['angle']['sin_pair']:.1e})")
        print(f"      enclosures: c in [{X['centre_error'][0]:.10f}, {X['centre_error'][1]:.10f}], d in [{X['split'][0]:.10f}, "
              f"{X['split'][1]:.10f}] (eta {X['enclosures'][0]['eta']:.2e}, {X['enclosures'][1]['eta']:.2e})")
        print(f"      checks: {ck}")
    c0, d0 = R["control"]["centre_error"], R["control"]["split"]
    s1c, s1d = sq1["centre_error"], sq1["split"]
    ov = c0[0] <= s1c[1] and s1c[0] <= c0[1] and d0[0] <= s1d[1] and s1d[0] <= d0[1]
    print(f"    control vs square 1: c [{s1c[0]:.10f}, {s1c[1]:.10f}], d [{s1d[0]:.10f}, {s1d[1]:.10f}] -> overlap {ov}")
    k = R["control"]
    print(f"    re-derived constants at the control: ||dH|| {k['dH']:.2e} (square 1's formula {k['square1_constants']['dH']:.2e}); "
          f"||dG|| {k['dG']:.2e} (square 1's {k['square1_constants']['dG']:.2e}); dP {k['dP3']:.2e} (square 1's {k['square1_constants']['dP']:.2e})")

if "delta_centre" in R:
    dc, dd = R["delta_centre"], R["delta_split"]
    print("gate 3: the changes against the thresholds (0.0055 centre, 0.00074 split)")
    print(f"    delta c in [{dc[0]:+.10f}, {dc[1]:+.10f}] ({R['delta_centre_vs_threshold']}); |delta c| / threshold <= "
          f"{max(abs(dc[0]), abs(dc[1])) / 0.0055:.4f}")
    print(f"    delta d in [{dd[0]:+.10f}, {dd[1]:+.10f}] ({R['delta_split_vs_threshold']}); |delta d| / threshold <= "
          f"{max(abs(dd[0]), abs(dd[1])) / 0.00074:.4f}")
    qc = [a / b for a in dc for b in c0]; qd = [a / b for a in dd for b in d0]
    print(f"    relative to the control's errors: delta c / c in [{min(qc):+.5f}, {max(qc):+.5f}]; delta d / d in "
          f"[{min(qd):+.5f}, {max(qd):+.5f}]")
print(f"verdict: {R['verdict']}")
