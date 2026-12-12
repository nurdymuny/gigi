# The saved t=3 instanton has no negative homogeneous transverse Ritz mode

11 December 2026 · Local research result · [Frozen spec](T3-TRANSVERSE-SPEC.md)

I linearized the action about the [saved nine-coordinate curve](action-t3-full/action-path.json).
I did not put that curve back in the plane, re-minimize the action, or
integrate the instanton again. The question was whether a small physical
perturbation could lower the action, not whether one chosen seed comes back
to the path.

| Ritz problem | Lowest three eigenvalues of the normalized action Hessian |
| --- | --- |
| Four physical transverse directions | 2.719516703, 2.719516703, 2.877341155 |
| Six physical directions, clock released | about 0 (−8.2e−13), 2.705948625, 2.719516703 |
| Six physical directions, time tangent removed | 2.705948625, 2.719516703, 2.719516703 |

These are kinetic-L2 Ritz values for the Hessian of the normalized action
`I`, not eigenvalues of the spatial Yang–Mills Hessian or quantum energies.
The lowest non-clock mode is longitudinal in this calculation: its measured
transverse mass fraction is below 1e-20. The two lowest transverse values
are numerically indistinguishable; this is not an exact multiplicity claim.

## Gauge and clock

Infinitesimal color rotations were excluded in the horizontal frame at
each interior quadrature node. I also eliminated the time component of
the gauge field from the quadratic action; simply constraining the trial
vectors would have missed that Schur correction. The smallest normalized
singular value in the gauge/frame guards was 0.7071, and the maximum
orthogonality defect was 2.22e-16. The gauge solve did not use the flat
theta endpoint, where that projection is singular.

With the clock pin removed, the small negative-looking value is within
the declared numerical zero threshold, and its normalized eigenvector
has overlap 1.0 to displayed precision with the projected horizontal
time derivative. The tangent's Rayleigh quotient is 2.01e-12 and its
mass-whitened residual is 4.05e-7, within the separate clock gate.
Projecting out that one direction leaves a positive lowest value.

## Verification and scope

- All 18 focused tests passed. On the planted moving field, dropping the
  gauge Schur correction missed the finite-difference Hessian by 7.35
  against a tolerance of 7.07e-5.
- The saved action reproduced to 4.44e-16 and the largest mass-whitened
  residual of the reported Ritz pairs was 1.33e-11. All target gates passed.
- One saved curve, one finite interval with fixed endpoint fields, and one
  quadrature discretization. The calculation finds no negative direction
  in that homogeneous discrete Hessian after gauge and clock handling.
  It does not bound the continuum error, establish stability to
  spatially varying perturbations, or compute a tunnelling prefactor.

[Receipt](t3-transverse-receipt.json) · [Driver](asd_transverse_t3.py) ·
[Tests](test_asd_transverse_t3.py) · [Timed path](action-t3-full/timed-path.csv)
