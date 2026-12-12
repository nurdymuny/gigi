# One independently seeded t=3 action minimization in physical time

Frozen locally 2026-12-11 before writing or running the new driver or
tests. This is one finite-dimensional variational solve. It is not an
integration of the ASD equation and it has no ASD trajectory in the seed.

## Objective and fixed discretization

- Work in the same radius-one Berger coframe, gauge and orientation as
  `TIMED-T3-TIGHT-SPEC.md`, with `t=3` and `M=diag(a,b,b)`. Minimize the
  Euclidean action, omitting only its common positive prefactor:

  `I = integral [ a_dot^2/t + 2 b_dot^2 + 4(a-b^2)^2 + (8/t)b^2(1-a)^2 ] d tau`.

  Assemble this kinetic-plus-magnetic action directly. No ASD RHS,
  first-order residual, or control samples enter the optimizer.
- Fix physical time `[-20,20]`, the exact wells `(a,b)=(1,1)` on the left
  and `(0,0)` on the right, and only `a(0)=1/2` as a phase condition to
  remove near-translation freedom. No fitted scale or extra constraint on
  `b(0)`. This finite interval differs from the tighter control's truncated
  trajectory; each is scored against the same physical equation and gates
  on its own interval. An exactly ASD orbit cannot hit an exact well in
  finite time; all endpoint defects still enter the absolute gate.
- Exactly forty unit-width elements, continuous values, degree 14
  polynomials through element Chebyshev-Lobatto nodes, 29-point
  Gauss-Legendre quadrature per element (exact for degree 56 integrands
  in exact arithmetic). Eliminate the five fixed nodal values. The
  starting curve sets `a=b=1-(6z^5-15z^4+10z^3)` with
  `z=clip((tau+4)/8,0,1)` before enforcing the fixed values. It is a
  generic smoothstep, not the round logistic profile or a saved ASD path.
- One Newton action minimization, at most 30 accepted steps, using the
  exact discrete gradient and sparse Hessian. If the Newton direction
  is nonfinite or is not descent, use the Gauss-Newton direction for the
  kinetic-plus-magnetic squares. Use Armijo `1e-4`, trying steps `2^-k`
  for `k=0..20`. When the predicted decrement is below `2e-14`, allow a
  step within `2e-14` objective roundoff only if it halves the gradient
  infinity norm. Require the free gradient infinity norm `<=5e-12`,
  fixed values intact and action lower than at the seed. If a gate misses,
  preserve the verdict and do not start another minimization or reconfigure.

## Audit after minimization

- Save portable piecewise Chebyshev coefficients in physical time, the
  4001 uniform `(tau,a,b)` samples, and all per-point residuals. Differentiate
  the exported polynomial coefficients, with each element's affine scaling.
  Retain both derivative sides of each knot and report the maximum jump.
- Reuse the prior independent Berger curvature and full timed residual
  kernel. Score the 4001 uniform physical times, quarter/mid/three-quarter
  points per element, and both one-sided knot evaluations (valid endpoint
  sides only). Use the same frozen thresholds: absolute `<=1e-9` on all
  samples and relative `<=1e-6` where the field norm is `>=1e-5`. Do not
  eliminate the endpoint tails or tune the gate in light of the results.
- Hash-pin and re-score the tighter ASD run from its saved coefficients,
  without integrating it. Compare its two residual maxima and the minimum
  action value as reported diagnostics. The action bound is not a residual
  gate. All timed residuals here are sampled, not interval certificates.
- Before the target, check polynomial differentiation and quadrature on
  planted data, exact action gradient and Hessian by separate directional
  finite differences, and endpoint/phase enforcement. A mutation omitting
  a derivative contribution in the action gradient must fail its test.

Pinned tighter control receipt `1a4b440ee2ee896712d371e0f27c1897e926fcc02173ca0eea6811aa1c6b2d9b`,
dense coefficients `cb2e7f5fc501bd291a9b9de5f9f3baa9e2ae4859af3b2204442659a9d4e16711`.
No new ASD solve, release action, parameter sweep, or publication.
