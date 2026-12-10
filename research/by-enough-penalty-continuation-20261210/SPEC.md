# Sector 4: follow the ties from unit penalty to the slice

Frozen on 2026-12-10 before any new model assembly, tests, or scoring.
One real slice only: j=4, charge 0, t=3, y=3/2, x in [-3,1]. No engine or
large run, no change to the paper or deposit, and no push in this round.

## Inputs and the exact parameter

Use the published By Enough v2 archive and prior checked charge/gauge
conventions. The unit-penalty control is `stage2.json` in the incidence
folder (SHA-256 `21cb4fa53e242b6823e7be8102a1356a289d30e23b69c34eb732e97b1bf4f043`).
The slice controls are `preflight.json` and `slice.json` in the slice folder
(SHA-256 `aafe3ae0fd79d2190a71ca8ac5683d4bddb686f1ece1920a23e9b73d2641b94a`,
`1da1db485cbcef70c989fbd531a6de3368aed6352fa6a0fd9b2bd0fe2c3ac75f`).
The expected endpoints are three unit-penalty ties and two slice ties.

Take z=1/alpha, from 1 to 0. Let M=B(1)-lambda_4 I and let R be the real
phase of the gauge map of rank 3. The exact candidate polynomial is

```
F(x,z) = det [[M, (1-z) R], [R^T, -z I_3]].
```

For z>0 it equals `(-z)^3 det(M + (1/z-1) R R^T)`. At z=0 it is the
physical bordered determinant from the preceding experiment. The bottom
rows are not to be dropped at z=0. The degree in z is at most three since
only the last three columns depend on it. Recover the cubic exactly at
z=0,1/3,2/3,1, with an independent direct bordered determinant gate at z=1/2.
Use exact arithmetic over Q(sqrt(3)) for the determinant and root decisions.

## Gates in order

1. **Strict red/green and mutation tests.** Plant a rank-one penalty exit,
   a polynomial with an interior fold (must refuse a no-fold certificate),
   and a root outside the window. Kill the mutant that treats an isolated
   boundary zero as ancestry without a no-interior-collision check, and
   the mutant that omits the factor (1-z) in the border. Restore both
   before touching the archive's matrices.
2. **Control parity.** Rebuild the exact same M and R with the pinned source
   modules. Verify all input hashes, archive determinant, uniform gauge rank,
   and both endpoint root brackets (overlap with the previous exact brackets)
   and before/at/after inertia, in the same operator and charge block.
3. **Boundary and no-collision gate.** Isolate all real zeros of F(-3,z) and
   F(1,z) on z in [0,1], by the squarefree rational norm and true-embedding
   filter; require simple actual boundary roots. For each, score both
   rational sides by the exact fixed-x inertia (and one-sided count at the
   root by continuity and simple nullity). Check the whole closed rectangle
   for absence of a common zero of F and F_x using exact tensor Bernstein
   coefficients: a box is discharged if all F coefficients have the same
   strict sign, or all x-direction forward differences of its coefficients
   have the same strict sign. Otherwise split at the midpoint, alternating
   x and z, up to 4095 visited boxes or depth 24, whichever is hit first.
   An actual or unresolved collision means **no global ancestry claim**;
   report the unapportioned boxes, boundary events, and station results only.
4. **Track and score.** Fixed stations are alpha=1,5/4,3/2,2,3,5,10,infinity.
   No parameter grid beyond those eight. Isolate all true determinant roots
   on the same x-window, score below/at/above exactly via inertia on root-free
   intervals, and label sorted rival rank (number already below, plus 1).
   Reject nonsimple actual roots at stations. If a station coincides with
   a boundary crossing, report the boundary event rather than treating it
   as an ordinary interior station. Trace the ordered branches only after
   the no-collision gate passes: F_x nonzero prevents births, deaths, and
   swaps of roots in the interior, and the rank at a simple tie cannot
   change on a connected branch. Only a verified boundary event may remove
   a branch. Cross-check boundary net root change against adjacent stations
   and endpoints. If rank three exits, give x, an isolating interval in
   alpha, and the inertia change. Never claim what happens outside [-3,1].

Record exact brackets, test/mutation outcomes and source hashes, along with
the bounded certificate statistics. No wider slice, new sectors, GPU,
publication, or claims about a quantum gap. No interpolation of station
roots may be used as evidence of global ancestry.
