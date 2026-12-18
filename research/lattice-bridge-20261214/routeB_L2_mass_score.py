"""Scoring of the twisted-mass lemma's check (routeB_L2_mass.py) against its registration
(docs/research/lattice-routeB-L2-mass-lemma-2026-12-17.md, 5fb75232): N1 (delta <= the lemma's bound), N2 (eps/h <= 4.1),
N3 (delta falls between 1.6x and 2.6x per step on level 1 -> V2w and moved level 1 -> moved V2w).
usage: python3.11 routeB_L2_mass_score.py
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = {}
for part in ("a", "2w", "2wm"):
    M.update(json.load(open(HERE / f"routeB_L2_mass_{part}.json"))["meshes"])
print("Per mesh (delta = max |mu| of (M1W - M1, M1); bound = max_t kappa_t eps_t)")
for m in ("0", "1", "2w", "1m", "2wm"):
    r = M[m]
    print(f"  mesh {m:>3} (h {r['h']:.4f}, {r['tets']} tets): delta {r['delta']:.4e} (mu {[f'{x:.4e}' for x in r['mu']]}, "
          f"residuals {max(r['residuals']):.1e}); bound {r['bound']:.4e}; kappa max {r['kappa_max']:.3f}; eps/h max "
          f"{r['eps_over_h']:.4f}; delta/h {r['delta'] / r['h']:.4f}; bound/h {r['bound'] / r['h']:.4f}")
print()
n3 = []
for a, b, label in (("1", "2w", "unmoved"), ("1m", "2wm", "moved")):
    hr = M[a]["h"] / M[b]["h"]
    f = M[a]["delta"] / M[b]["delta"]
    n3.append(1.6 <= f <= 2.6)
    print(f"{label}, {a} -> {b}: h ratio {hr:.3f}; delta falls by {f:.3f} (order {math.log(f) / math.log(hr):.2f})")
n1 = all(M[m]["delta"] <= M[m]["bound"] for m in M)
n2 = all(M[m]["eps_over_h"] <= 4.1 for m in M)
print()
print(f"N1 (delta <= max_t kappa_t eps_t on every mesh): {'met' if n1 else 'not met'}")
print(f"N2 (eps/h <= 4.1 on every mesh): {'met' if n2 else 'not met'} (largest {max(M[m]['eps_over_h'] for m in M):.4f})")
print(f"N3 (delta falls between 1.6x and 2.6x on both steps): {'met' if all(n3) else 'not met'}")
print(f"largest solver residual: {max(max(M[m]['residuals']) for m in M):.1e}")
