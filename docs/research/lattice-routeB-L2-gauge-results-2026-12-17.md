# Route B, L2: the gauge slice (results)

Bee Rosa Davis · 17 December 2026 · Results of the check registered in
[the L2 registration](lattice-routeB-L2-gauge-registration-2026-12-17.md) (`2e7a9fb8`).

**Receipts** (in `research/lattice-bridge-20261214/`):
- `routeB_L2_gauge.py` → `routeB_L2_gauge_{a,2w,2wm}.{json,log}`, from three parallel processes;
- the scoring, `routeB_L2_gauge_score.py` → `routeB_L2_gauge_score.txt`.

## In plain words

**The gauge constraint stays well conditioned on every tested mesh.** The lowest eigenvalue of the twisted gauge operator sits at
the smooth value 1 on every mesh: 1.009 on level 1, 1.0005 on V2w, and the same on the moved meshes. It approaches
1 from above as the mesh refines and never drifts towards zero. That supports the gauge-slice lemma on the tested
meshes. It does not replace mesh-uniform mass estimates and discrete compactness.

**Its low spectrum converges, quickly, with no extra levels.**
- The lowest four-fold cluster's error falls 17–19× per step.
- The next six levels, two mirror triplets around the smooth 2, close their gap at about second order.
- No mesh has more eigenvalues below any threshold than the smooth spectrum.

**The gauge map itself is exact.** The twisted de Rham map of D_Aξ equals −Gξ to rounding on every mesh (H0). So
the lemma's proof needs only the approximation of the masses, not of the gauge map.

**One registered prediction failed, as flagged before the scored runs.** I predicted that the counts below 7.5 would
equal the smooth 35 on every mesh. On level 1 and moved level 1, half of the 7-cluster (8 of 16) lies above 7.5, so
the count there is 27. The threshold sits only 0.5 above the smooth 7, closer than the coarse meshes resolve. On V2w
and moved V2w the count is 35. This is a level missing above the cutoff, not an extra one below it.

## Gates

| gate | measured | tolerance | verdict |
|---|---|---|---|
| H0, the twisted de Rham map of D_Aξ against −Gξ | 2.8·10⁻¹⁵ (rounded up) | 10⁻¹² | pass |
| H1, the scalar mass against 2π² | 3.3·10⁻¹⁰ (rounded up) | 10⁻⁸ | pass |
| H2, solver residuals at s = 1/2 | 4.1·10⁻¹³ (rounded up) | 10⁻⁸ | pass |
| H3, the s = 0 control on level 1 and V2w | 0 three times, then 3.00703 and 3.001648 | 10⁻¹⁰ and 10% | pass |

## The spectra at s = 1/2

The smooth values are 1 (four times), 2 (six times), 6 (nine times) and 7 (sixteen times).

| mesh | h | lowest four | next six | counts below 1.5, 2.5, 6.5, 7.5 |
|---|---|---|---|---|
| level 0 (not scored) | 0.6283 | 0.993588 ×4 | 1.772036 ×3, 2.45627 ×3 | 4, 10, 18, 27 |
| level 1 | 0.3881 | 1.009315 ×4 | 1.959632 ×3, 2.100748 ×3 | 4, 10, 19, 27 |
| V2w | 0.1842 | 1.000488 ×4 | 1.988868 ×3, 2.021452 ×3 | 4, 10, 19, 35 |
| moved level 1 | 0.4856 | 1.010743 to 1.011311 | 1.958911 to 1.959121, 2.108008 to 2.10851 | 4, 10, 19, 27 |
| moved V2w | 0.2347 | 1.000631 to 1.000655 | 1.988489 to 1.988504, 2.022779 to 2.022801 | 4, 10, 19, 35 |

On the symmetric meshes, the lowest cluster stays exactly four-fold (the irreducible 2⊠2 of 2I × 2I). On the moved
meshes it splits slightly.

| step (h ratio; second order) | error of the lowest-four mean falls by | error of the next-six mean falls by |
|---|---|---|
| level 1 → V2w (2.107; 4.44×) | 19.07 (order 3.96) | 5.85 (order 2.37) |
| moved level 1 → moved V2w (2.069; 4.28×) | 17.05 (order 3.9) | 5.96 (order 2.46) |

| registered | outcome |
|---|---|
| Q1, the lowest eigenvalue is at least 0.9 on every scored mesh | **met** (1.000488 at the least) |
| Q2, the counts are 4, 10, 19, 35 below 1.5, 2.5, 6.5, 7.5 on every scored mesh | **not met**: 27 below 7.5 on level 1 and moved level 1. The other counts match everywhere, and all four match on V2w and moved V2w |
| Q3, both cluster errors fall at least 3× on both steps | **met** (5.85× at the least) |

## What this means for the lemma

- **Stability on the tested meshes.** The discrete gauge operator stays well conditioned on all five meshes, with its
  lowest eigenvalue converging to the smooth 1 from above. That supports the slice lemma. It is not the mesh-uniform
  bound the lemma states, which needs the mass estimates and discrete compactness for a whole family of meshes.
- **What the proof rests on.** The gauge map is exact (H0), and the masses approximate the L² products. Writing out the
  mass estimates and the discrete compactness of the slice is what remains of L2. Compactness is supported, for
  the full Hessian on two meshes, by the certified counts with no extra modes.
- **Q2 stays in the record as missed.**
  - On the coarse meshes, some of the expected modes sit above the cutoff: 8 of the 16 near 7 lie above 7.5 on
    level 1, and level 0 does the same at 6.5.
  - That is different from finding spurious modes below the cutoff, and no mesh shows one.
- **Two caveats.**
  - These are floating eigenvalues with small residuals. This is numerical evidence for a lemma, not a certificate.
  - As in L1, level 1 and V2w are different constructions, so the orders are single-step readings.
