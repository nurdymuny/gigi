# An independently seeded t=3 action path passed the timed ASD gates

2026-12-11. One action minimization on the same two-coordinate plane,
with exact flat wells at physical times -20 and 20 and `a(0)=1/2` fixing
the clock origin. The initial path was a polynomial smoothstep, straight
in configuration space (`a=b`). No saved ASD coordinates, slopes, or
first-order ASD equations entered the minimizer. The only solver was
sparse Newton on the discretized kinetic-plus-magnetic action.

The 40-element, degree-14 calculation had 1,117 free coefficients.
It took seven accepted steps (six Newton, one Gauss-Newton fallback),
reducing the normalized action from `1.481992809392` to
`1.154700538379251`. The free gradient infinity norm was `8.51e-14`
against `5e-12`, and all five fixed nodal values were unchanged. At the
phase point the optimized `b` was `0.614195082902`, not the seed's `0.5`.
The final action agrees to rounding with the infinite-time bound
`2/sqrt(3)`, which is a diagnostic, not a proof of a global discrete
minimum. The tighter ASD control is truncated before either exact
well, so its action is not a lower-bound check for our boundary problem.

| Maximum sampled residual | Tighter ASD control | Variational path | Frozen limit |
| --- | ---: | ---: | ---: |
| Absolute | 7.339857e-11 | 2.908896e-10 | 1e-9 |
| Relative, where field norm is at least 1e-5 | 3.366256e-7 | 3.105823e-9 | 1e-6 |

Both rates in the variational path came from differentiating the exported
Chebyshev pieces in physical time. There was no fit of speed or time
scale. All 4,201 absolute scores and all 1,886 eligible relative scores
passed. The absolute maximum was at the fixed flat `theta` endpoint
(`tau=20`): the field norm there is zero analytically, but the finite-time
interpolant still has a nonzero inward-side derivative. That point was not
excluded from the absolute gate. Its floating-point relative ratio is
not meaningful, and the predeclared field-norm floor excludes it from
the relative gate. The largest gated relative score was at `tau=-7`.
The largest one-sided derivative jump was `6.32e-12` at `tau=0`.

The tighter control reproduced its two archived maxima exactly when
scored from its saved dense coefficients. The two paths have different
end truncations, so compare them against the common gates, not as a
claim that one full trajectory is uniformly more accurate. This is an
independent construction on one finite interval in the homogeneous
plane; the sampled residuals are not bounds between evaluation points
or a result in an enlarged field space.

The [spec](T3-ACTION-SPEC.md) was frozen first. All 11 tests passed, and
omitting the kinetic `a` contribution to the action gradient failed the
designated finite-difference test. One minimization, no sweep or publish.

[Timed coordinates](action-t3/timed-path.csv) ·
[Chebyshev coefficients](action-t3/action-path.json) ·
[Per-point scores](action-t3/residuals.csv) · [Receipt](action-t3/receipt.json)

Receipt SHA-256:
`9b833c9be7fd806b6e2436cc94b087da2fea0ca5180bc103b063bd85f74aa140`.
