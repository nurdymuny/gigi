# Gauge-orthogonal replay: two ties, one floor loss

10 December 2026. One slice of [By Enough v2](https://doi.org/10.5281/zenodo.25068826):
`t=3`, `y=3/2`, `-3 <= x <= 1`, sector 4, charge zero. The comparison is
against the same exact sector-4 Helike eigenvalue on both sides.

## Ordered gates

1. [Specification](SPEC.md) frozen before new tests or scoring, SHA-256
   `5e9419656b2afa0c0d47c8c24d954aeb7875a120ab0ca9e62fb540a54e79274a`.
   Initial tests failed on the missing module. Treating the unconstrained
   inertia as the physical inertia failed the gauge-only-zero fixture.
   After restoring the constraint, omitting the nullspace Gram matrix alone
   flipped the planted count from `(1,0,0)` to `(0,0,1)` and failed its
   designated test. Both mechanisms restored; all seven focused tests pass.
2. [Preflight](preflight.json) was saved before the physical root isolation.
   The exact determinant and the entire gauge-fixed sign record reproduced
   the [pinned control](../by-enough-incidence-20261210/stage2.json).
   The gauge map intertwines the charge decomposition, and the derivative
   Gram bound proves rank three throughout the window, leaving six physical
   dimensions. At the four registered points the archive's direct builder
   agreed with the 9D `H+GG*` block to `7.11e-15` max entry error and the
   gauge map to `8.89e-16`. Its SVD compression of the direct Hessian agreed
   with the exact inertia at all four points. These four probes check the
   convention, not the root enclosures.
3. [Exact receipt](slice.json): the bordered determinant gives two simple
   physical roots and rejects five conjugate-only roots. Exact bordered
   inertia and an independently constructed nullspace compression agree
   at all sign witnesses. On the nullspace the `GG*` term is identically
   zero; there is no need to assume the original Hessian preserves that
   subspace. The two exact determinants have a constant gcd over
   `Q(sqrt(3))`, so no gauge-fixed root persists at exactly the same `x`.

## Compare by ordered rival rank

| Rank in the 0-charge rival block | Gauge-fixed tie x | Gauge-orthogonal tie x | Result |
| ---: | ---: | ---: | --- |
| 1 | -0.371581725150 | -0.351580305250 | Floor loss moves later by about 0.020001419900 |
| 2 | -0.008268340672 | +0.075786873624 | Excited tie moves later by about 0.084055214296; still not at the floor |
| 3 | +0.125968298610 | none on [-3,1] | No rank-three physical tie in the window |

Before, at, and after the two physical ties the numbers of rivals strictly
below Helike are `0/0/1` and `1/1/2`, respectively. At the roots the exact
slice inertias `(below, equal, above)` are `(0,1,5)` and `(1,1,4)`. The slice
has the same count on both sides of every gauge-fixed root bracket, namely
0, 1 and 2 respectively. This matches the exact root isolation: all three
gauge-fixed coordinates cease to be incidences of the gauge-orthogonal
problem. The term "moves" compares the same **ordered rank**, not tracked
eigenvectors through a gauge-penalty homotopy.

One additional check agrees with the published rounded slice edge:
the charge-zero floor loss rounds to `-0.351580`. The present result is
for this block only; it does not certify the competition with other charge
blocks, other sectors, or a quantum spectrum.

## Rerun

Use Python with the dependencies of the published Code/Data ZIP, including
SymPy 1.14.0. Run here with fresh output names; neither driver overwrites
an existing receipt. Set `$z` to the Code/Data ZIP downloaded from the v2
record linked above.

```powershell
$z = 'path/to/by-enough-v2-code-and-data.zip'
python -B -m unittest -v
python -B run_slice.py --archive $z --preflight preflight-replay.json --output slice-replay.json
```

Preflight SHA-256: `aafe3ae0fd79d2190a71ca8ac5683d4bddb686f1ece1920a23e9b73d2641b94a`.
Exact result SHA-256: `1da1db485cbcef70c989fbd531a6de3368aed6352fa6a0fd9b2bd0fe2c3ac75f`.
One real-data run at the frozen scope; no parameter grid, penalty sweep,
large sector, engine change, publication, or change to the deposit.
