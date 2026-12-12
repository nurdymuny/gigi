# One timed replay of the archived Stage 1 alpha-to-theta path, t=3

Frozen locally 2026-12-11 before writing or running the new driver or tests.
The target is the Stage 1 path used in the earlier saved-point audit, not
the separate P0.4 action run (which started closer to alpha), the Floer
homotopy, or either beta band. Use exactly one solve at `t=3`.

## Replay

- Use radius 1, `g_t=diag(t,1,1)` in the archived left-invariant coframe,
  the same temporal gauge and orientation as [SPEC.md](SPEC.md), and
  `M=diag(a,b,b)`. The integration uses the Stage 1 two-component RHS
  `(-2 sqrt(t)(a-b*b), -(2/sqrt(t)) b (1-a))` and the original initial
  point `(1,1) - 1e-6*v`, with `v` the normalized vector
  `(1, 2/(sqrt(t)*(-sqrt(t)+sqrt(t+8))))`.
- Reproduce `stage1.py:path_points`: SciPy 1.16.3 DOP853, time interval
  `[0,500]`, `rtol=1e-12`, `atol=1e-14`, dense output enabled, and a
  terminal `max(abs(a),abs(b))-1e-6` event without a direction filter.
  Keep other solver settings at the original defaults. Require one
  terminal event, and reproduce all seven archived `kind=path,t=3`
  coordinate pairs to max component error `1e-10` using the original
  4001-time arc-length resampling, with no translation or re-fit.
- Save the 4001 uniform physical-time points as `timed-path.csv` with
  `(tau,a,b)` and the full dense piecewise polynomial as portable JSON.
  Store the physical `OdeSolution.ts` breakpoints plus each segment's
  original `t_old,h,y_old,F`; preserve the actual interval on which
  each segment is valid. The last event can clip a segment without
  changing its polynomial step size `h`. Do not renormalize that step.

## Residual audit

- Read back and differentiate the saved coefficients with the product
  rule in the DOP853 alternating `x`/`1-x` recurrence, where
  `x=(tau-t_old)/h`. Divide the derivative in `x` by `h`. Do not use RHS
  values in place of the interpolant derivative. Check evaluated values
  against SciPy's retained dense output at all 4001 uniform times to
  absolute `5e-15`. Read back the CSV as a separate numeric-parity check.
- Score the full time-dependent residual `R=dM/dtau-B(M)`, with
  `B=-star_Y F_A` computed via the earlier independent coframe/cross-product
  code. Norms use all nine orthonormal components (off-diagonal components
  vanish here). Record `||R||` and `||R||/||B||` (null at a zero field).
  This uses physical time directly, with no optimized speed.
- Score the uniform 4001-point grid, quarter/mid/three-quarter points
  of every valid segment, and both one-sided evaluations at interior
  knots plus valid endpoint sides. Save every score. Require absolute
  residual `<=1e-9` across all samples and relative residual `<=1e-6`
  where `||B||>=1e-5`; also report the ungated relative maximum and,
  at interior knots, the largest derivative jump. These are sampled
  diagnostics of a numerical interpolant, not interval bounds.
- Before the target, run the prior controls plus planted dense polynomial
  value/derivative, clipped-step normalization, and nonzero timed
  residual when only the speed is wrong. Use a synthetic mutation to
  confirm the clipped-step or derivative control fails.

Pinned inputs at `204e7b14`: `stage1.py`
`ba18cc6cda80af8befa831ebf9d743375bfe4e5a8449fde859f09dd6caf44bf8`,
`stage1_plane.json`
`23d167599945b6ad8b179eb173073925822630fdc7d93a4a52781b2c1cb2948f`.
Reuse the preceding locally verified `asd_residual.py` curvature code.
No other t, tolerance sweep, new tower computation, or publication.
