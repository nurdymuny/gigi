# Route B: status, 16 December (interim)

Bee Rosa Davis · 16 December 2026 · What has landed, what is running and what broke, since variant (c) was adopted as
the theorem's scheme ([registration](lattice-routeB-registration-2026-12-15.md), the adoption and amendment 3). This
is a status note. The results notes come when the runs finish.

> **Correction, 16 December (later): the level-1 certificate below is conditional.** A separate review of the
> reduced basis (`research/lattice-reduced-basis-20261216/` on `docs/lattice-bridge-paper`, registration `2b8f203d`,
> results `5c469506`) found that the sweep's basis-error bound is unjustified:
> - it treated the max-entry intertwining defect as preserved by left multiplication with an orthogonal fibre matrix,
>   which it is not;
> - its floating rank checks do not prove that the lifted columns span the exact block.
>
> Both route-B certification drivers use that bound, so these certificates stand only as conditional on it: the M2 gate and the line
> enclosures. Nothing indicates a wrong count, and the midpoint–radius operator bounds
> are separate and stand. The review's replacement chart closes the basis contribution on both meshes. The redo
> reassembles each pencil in that chart and rechecks every sign, at the count cutoffs and at the enclosure endpoints. The
> old margins are not reused.
>
> **Update, later on 16 December:** all three schemes (Wilson, (b), (c)) are now certified on both meshes in the
> replacement chart, with a stricter sign test. No old margin was reused, and every earlier line lies inside its new
> enclosure. See [the replacement-chart results](lattice-routeB-newchart-results-2026-12-16.md).

## In plain words

**Certifying variant (c).**
- **Level 1 is done, and it passes.** In all 41 symmetry blocks, the certified counts equal the smooth counts, and every
  line below 19.5 is enclosed.
- **V2w is running.**

**R1, the rate without symmetry.**
- **Level 1 is done.** Moving every vertex at random barely changes the errors.
- **V2w is not done.** The registered direct solve does not fit in memory with the standard ordering. I am testing an
  ordering that should fit.

**Two things broke, and the controls caught both.** No number from either was used.

## Variant (c), certified on level 1

Receipts: `routeB_m2c_cert.py` → `routeB_m2c_cert_level1.{json,log}`.

| item | level 1 |
|---|---|
| M2 gate: certified counts equal the smooth counts in all 41 blocks, at all nine σ | PASS, conditional on the old basis bound (smallest margin 948×) |
| every line below 19.5 enclosed, certified | yes; half-widths 10⁻⁶ to 10⁻⁴ |
| rigorous operator bounds ‖δM1W‖₂, ‖δH‖₂ (midpoint–radius through the quadrature) | 3.1·10⁻¹¹, 2.2·10⁻⁹ |
| midpoint build against the floating build | ≤ 1.1·10⁻¹⁴ |

**The enclosed lines** reproduce the floating values in the [variant (c) results](lattice-routeB-variant-c-results-2026-12-16.md):
- −1.943436 at −2;
- 1.033650 at 1;
- 5.998207 and 6.039630 at 6;
- 7.032311 at 7;
- 10.004088 at 10;
- 12.759981 and 12.802922 at 13;
- 13.797205 at 14;
- 16.710287 at 17.

**V2w:** stopped on 16 December, after the review; it would only have produced another conditional certificate. The redo in the replacement chart replaces it.

## R1 on level 1

Receipts: `routeB_R1.py` → `routeB_R1_level1_{unmoved,moved}.{json,log}`.

**The moved mesh.**
- Every vertex moved by up to 0.2 of its shortest link.
- Every tetrahedron kept its orientation.
- Volumes changed by factors between 0.258 and 2.005.

**Cluster means at s = ½, as errors against smooth.** These are the full-space solve's lowest 135 eigenvalues, grouped
by the smooth multiplicities. The spreads show how far each moved cluster split.

| smooth (multiplicity) | unmoved | moved | spread, moved |
|---|---|---|---|
| −2 (1) | +0.056564 | +0.063248 | (one level) |
| 1 (4) | +0.033650 | +0.037485 | 7.1·10⁻⁴ |
| 6 (18) | +0.018918 | +0.017566 | 0.054 |
| 7 (16) | +0.032311 | +0.035121 | 0.0054 |
| 10 (10) | +0.004088 | +0.003057 | 0.0058 |
| 13 (32) | −0.218548 | −0.261322 | 0.111 |
| 14 (30) | −0.202795 | −0.239721 | 0.056 |
| 17 (24) | −0.289713 | −0.339878 | 0.062 |

**The flat control (s = 0).**

| cluster | unmoved | moved |
|---|---|---|
| 4 | +0.018113 | +0.020338 |
| 9 | −0.058757 | −0.070005 |

**The unmoved control.** The unmoved full-space values match variant (c)'s block lines in every printed digit. The
registered check to 10⁻⁸ runs in the scorer with the V2w results.

**Scoring waits for V2w.** R1's predictions compare level 1 with V2w, so nothing in R1 is scored yet.

## What broke

1. **The first R1 solve passed M twice.** In the generalised shift-invert mode, the eigensolver already hands M·x to the
   inverse operator, and my operator multiplied by M again.
   - The unmoved control caught it: the lowest eigenvalue came out 9.33 instead of −1.94.
   - The output is kept as `routeB_R1_level1_firstrun_doubleM.log`.
   - It was fixed and both runs were redone.
2. **An iterative solver for V2w failed its validation.** This was LOBPCG on the projected pencil, with an incomplete-LU
   preconditioner.
   - On level 1 it stopped after 28 iterations, with residuals near 2.8 and eigenvalues off by up to 0.67.
   - It is kept as `routeB_R1_level1_unmoved_lobpcg.{json,log}`.
   - It is not used.

## V2w for R1: the plan

**Why the registered solve does not fit.**
- The registered bordered factorisation has 116 million nonzeros on level 1 with SuperLU's minimum-degree ordering.
  Extrapolated to V2w, that is far beyond this machine.
- The unbordered matrix alone already has 64 million on level 1.

**What I am testing.** A geometric nested-dissection ordering (`routeB_R1_nd.py`): recursive bisection of the unknowns by
their positions on the sphere, with vertex separators, handed to SuperLU as a fixed ordering. If it fits, V2w uses
exactly the registered method with only the ordering changed, and the change will be disclosed.

**If it does not fit.** V2w gets a reduced version, the lowest clusters only, by a method that passes the same level-1
validation first. It will be registered as an amendment before it runs.
