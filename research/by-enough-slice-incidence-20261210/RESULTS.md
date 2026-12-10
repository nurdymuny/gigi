# The Table 2 crossing is exact in the physical competitor block

10 December 2026. One slice of [By Enough v2](https://doi.org/10.5281/zenodo.25068826):
`t=3`, `y=3/2`, `-3 <= x <= 1`, sector 4, charge zero. The comparison is
against the same exact sector-4 Helike eigenvalue on both sides.

Table 2 of By Enough v2 reported the gauge-orthogonal edge `-0.351580` as
double precision and uncertified. In its reported competitor block
`B_(4,0)`, this is a simple algebraic root `x_S` of the bordered
determinant over `Q(sqrt(3))`. Its rational enclosure is
`(-1001332/2848089, -748955/2130253)`, of width `1.65e-13` (rounded).
It is the only floor loss in this block: the twist is at its floor for
`-3 <= x <= x_S` and is above a physical rival for every `x_S < x <= 1`.
The shift from the unit-penalty edge is `+0.020001419900`, the paper's
rounded `+0.020`. This certifies the reported competitor's crossing, not
on its own the minimum over all the physical blocks.

## What this extends in the paper

**Count, don't track.** A determinant zero says there is a tie. Exact
signed inertia says how many rivals are already below it, without following
an eigenvector. At the next unit-penalty tie `r_next = -0.008268340672...`,
the below count goes from one to two, not to zero. At the third tie it goes
from two to three. The complete unit-penalty root census therefore gives
at least one rival strictly below the twist throughout `(x_A,1]`,
including at both excited ties, with `x_A = -0.371581725150...`.

**Gauge-fixed statement, on the full window.** For `t=3, y=3/2`, on
`[-3,1]` the twist is a lowest eigenvalue of `H+GG*` in every sector
`j<=12` if and only if `x<=x_A`. The other (non-twist) blocks need only
be above the twist on the left: item 2 of the published theorem covers
`[-3,x_A+0.02]`, which contains `[-3,x_A]`. The `B_(4,0)` count
settles that block on the left, including equality at `x_A`, and one
undercutting block suffices on the entire right. This extends item 3 on
this slice beyond `r_next` up to and including `x=1`. It inherits the
published theorem's transcription qualification for the other blocks.
The `y=sqrt(3)` slice and sectors above 12 are not part of the extension.

**Physical statement, and how the remaining strip was closed.** For
`x_S < x <= 1` the twist is not the physical floor in sector 4, hence
not the floor in every sector `j<=12`. On the left, item 2 also applies
after compression to the gauge-orthogonal subspace: `GG*` has zero
quadratic form there, and a positive definite form stays positive when
restricted. Thus, together with the `B_(4,0)` result, it gives the
physical floor for `[-3,x_A+0.02]`. This replay left only
`(x_A+0.02,x_S]`, an interval of length about `1.4199e-6`.
A [separate, frozen strip certificate](../by-enough-physical-strip-20261210/RESULTS.md)
now covers all 116 other competing blocks there, including at `x_S`.
Together these give the physical floor in every sector `j<=12` if and
only if `x<=x_S` on this window. The sector-0 regain near `-4.6116`
is gauge-fixed and outside this window.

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

The [penalty continuation](../by-enough-penalty-continuation-20261210/RESULTS.md)
separately checks which roots actually connect between the two operators.
Neither calculation is a statement about a quantum spectrum.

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
