# One nine-coordinate action minimization at t=3

Frozen locally 2026-12-11 before writing or running the follow-up driver
or tests. The [two-coordinate action run](T3-ACTION-RESULTS.md) is a saved
control only. Do not re-minimize it or use its solution as a seed.

## Action, boundary, and the one nudge

- Same radius-one Berger metric, temporal gauge and orientation at `t=3`.
  Let all nine entries of `M(tau)` move, subject only to `M(-20)=I`,
  `M(20)=0`, and `M_00(0)=1/2`, with zero-based matrix indices. There is no
  projection onto a diagonal or transverse subspace during minimization.
  Carry the same 40 unit-width, degree-14 elements and 29-point Gaussian
  quadrature into the nine-coordinate problem (5,030 free values).
- Assemble the kinetic-plus-magnetic action directly, with
  `g=diag(t,1,1)` and cyclic `(k,i,j)`:
  `I = integral [ sum_k ||Mdot_k||^2/g_kk +`
  `sum_(k,i,j) 4||M_i cross M_j - M_k||^2/(g_ii*g_jj) ] d tau`.
  Retain the previous damped Newton / Gauss-Newton fallback, line search,
  30 accepted-step cap and `5e-12` free-gradient infinity norm gate.
  Require intact fixed values and action lower than at the seed.
- Start from the same scalar smoothstep times `I`, plus exactly one
  perturbation `1e-3 * max(0,1-(tau/4)^2)^3 * N`, with
  `N = diag(3,1,1) S / sqrt(24)` and
  `S = [[0,1,-2],[1,1,1],[-2,1,-1]]`. Its norm is one in the row-weighted
  kinetic metric. It is perpendicular to the two-coordinate plane and to
  infinitesimal constant color rotations of the scalar seed (where that
  seed is nonzero), since `diag(1/3,1,1) N` is symmetric. No other seed,
  nudge, discretization, or gauge alignment is tried.

## Verification and comparison

- Before the target, test that restriction to the two-coordinate plane
  reproduces the planar action and projected gradient, and yields no
  normal gradient there. Check the nine-coordinate gradient and Hessian
  by directional finite differences at non-diagonal fields. Verify the
  nudge norm, perpendicularity and fixed values; dropping one curvature
  contribution must fail its control.
- Hash-pin the planar control, rescore its exported coefficients, and
  require agreement with its recorded maxima before the new solve.
  Afterward compare the sampled curves at the same physical times and
  in the archived frame, without shift, gauge fit, or speed fit. Report
  final action minus planar action, maximum field difference, and maximum
  distance from `diag(a,b,b)` in the kinetic norm. The plane-distance
  minimization is a pointwise diagnostic only; it is not a gauge-invariant
  distance. No directional pass is required of these diagnostic numbers.
- Save nine coordinates against physical time, piecewise Chebyshev
  coefficients, and all per-point scores. Use the same full timed ASD
  equation and gate constants as before. Differentiate the read-back
  coefficients. Score 4001 uniform physical times, three interior
  evaluations per element, and both knot sides (valid endpoint sides).
  Report absolute `<=1e-9` on all samples, relative `<=1e-6` where
  `||B||>=1e-5`, and the maximum derivative jump. Do not change the field
  floor or discard endpoint defects. A pass is sampled evidence for one
  run, not a claim of uniqueness, non-homogeneous stability, or a global
  minimum.

Previous driver SHA-256
`ed29c50755dfdfc838ab99382b1bd06b33b6dc18001ad97a3936620c71c39d1c`,
planar coefficients `f5707e62ae26c1bb06e8cc9c4691506d58521671ae3de154f7a62f78ceaab6aa`,
control receipt `9b833c9be7fd806b6e2436cc94b087da2fea0ca5180bc103b063bd85f74aa140`.
One minimization at t=3, no ASD integration, sweep, or publishing.
