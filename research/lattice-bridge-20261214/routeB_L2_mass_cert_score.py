"""Scoring of check 2 of the twisted-mass lemma (routeB_L2_mass_cert.py) against its registration
(docs/research/lattice-routeB-L2-mass-lemma-2026-12-17.md, "Check 2", 8e158e3c).
Predictions C1-C4 and the consistency check. Target 1 (a certified positive lower mass bound) needs only the lower
side rho- < 1, which is reported alongside the registered two-sided rho = max(rho+, rho-).
usage: python3.11 routeB_L2_mass_cert_score.py
"""
import json
from decimal import ROUND_CEILING, ROUND_FLOOR, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = {}
for part in ("a", "2w", "2wm"):
    M.update(json.load(open(HERE / f"routeB_L2_mass_cert_{part}.json"))["meshes"])


def up(x, p=4):
    return str(Decimal(x).quantize(Decimal(1).scaleb(-p), rounding=ROUND_CEILING))


def down(x, p=4):
    return str(Decimal(x).quantize(Decimal(1).scaleb(-p), rounding=ROUND_FLOOR))


print("Certified two-sided local bounds, (1 - rho-) M1 <= M1W <= (1 + rho+) M1 in every tetrahedron")
for m in ("0", "1", "2w", "1m", "2wm"):
    r = M[m]
    print(f"  mesh {m:>3} ({r['tets']} tets, h {r['h']:.4f}): all certified {r['all_certified']} (smallest margin {r['min_margin']:.3g}); "
          f"rho+ {up(r['rho_plus'])}, rho- {up(r['rho_minus'])}; certified equivalence constants "
          f"[{down(1 - r['rho_minus'])}, {up(1 + r['rho_plus'])}]; max rho_t/h_t {up(r['rho_over_h'])}; tets with rho_t >= 1: "
          f"{r['tets_rho_ge_1']}; Ritz delta {r['ritz_delta']:.4e}")
print()
c1 = all(M[m]["all_certified"] for m in M)
c2 = all(M[m]["rho"] < 1 for m in ("1", "2w"))
c3 = all(M[m]["rho"] >= 1 for m in ("1m", "2wm"))
c4 = M["2w"]["rho_over_h"] <= 1.2 * M["1"]["rho_over_h"]
cons = all(M[m]["rho"] >= M[m]["ritz_delta"] for m in M)
t1 = all(M[m]["rho_minus"] < 1 for m in M)
print(f"C1 (both sides certified in every tetrahedron of all five meshes): {'met' if c1 else 'not met'}")
print(f"C2 (rho < 1 on level 1 and V2w): {'met' if c2 else 'not met'} ({up(M['1']['rho'])}, {up(M['2w']['rho'])})")
print(f"C3 (rho >= 1 on the moved meshes): {'met' if c3 else 'not met'} ({up(M['1m']['rho'])}, {up(M['2wm']['rho'])})")
print(f"C4 (max rho_t/h_t on V2w at most 1.2x level 1's): {'met' if c4 else 'not met'} "
      f"({up(M['2w']['rho_over_h'])} against 1.2 x {up(M['1']['rho_over_h'])})")
print(f"consistency (certified rho >= the first check's Ritz deviation on every mesh): {'holds' if cons else 'FAILS'}")
print(f"target 1 (certified positive lower mass bound, rho- < 1) on every mesh: {'yes' if t1 else 'no'}")
