# One tighter replay of the t=3 timed ASD path

Frozen locally 2026-12-11 before writing or running the follow-up driver
or tests. Keep the original `timed-t3/` run and its two misses unchanged.

## One change to the integration

- Run exactly one new DOP853 integration at `t=3`, with `rtol=3e-14` and
  `atol=3e-16`. This is one preselected tightening, above the binary64
  relative-tolerance floor. Use SciPy 1.16.3 and refuse a tolerance-clamp
  warning. Do not try another tolerance, step cap, or metric.
- Keep the previous initial coefficients, two-component RHS, radius,
  temporal gauge, time span, and terminal event unchanged. Replay the
  original Stage 1 arc-length sampling and require the seven archived
  pairs to match within `1e-10`, with no fitting or translation.
- Write the same 4001 physical-time `(tau,a,b)` samples, portable dense
  coefficients, per-sample residuals, and receipt under `timed-t3-tight/`.
  Differentiate the read-back interpolant with the previous product rule
  and valid segment conventions. Require dense values within `5e-15` of
  SciPy and an exact numerical round trip for the time series CSV.

## Original control and unchanged gates

- Hash-pin the original receipt, dense coefficients, time series, and
  residuals. Re-score the original dense coefficients, without integrating
  the control again, and require its scored sample counts and three maxima
  (absolute, gated relative, ungated relative) to reproduce the receipt.
- Use 4001 uniform times over each run's own valid interval, plus three
  interior samples per dense segment and both one-sided evaluations at
  internal knots, as before. Score `R=dM/dtau-B(M)` in the same Berger
  norm, with no fitted speed. Absolute gate `<=1e-9` at every point;
  relative gate `<=1e-6` where `||B||>=1e-5`. Report both gates, raw
  ungated relative maximum, knot jump, and improvement factors even if
  one misses. These are sampled diagnostics, not interval bounds.
- Also report the max path difference and both runs' residual maxima on
  4001 matched physical times from zero through the earlier stop time.
  This is a comparison on common support, not a replacement gate or time
  alignment. Do not use it to change the verdict.
- Run the earlier planted controls and a new test of the one-call solver
  configuration and terminal event before the target. The new configuration
  check must fail when the original tolerances are substituted.

Control SHA-256: driver
`a532e1277ba3dd6146144b831e0b789eaebfdb48e70a852f7f83c916c6c5cb9f`, receipt
`379f0667e526c7a86d7889e1921fa5dad23ca44ab3161e898d18b57bae0a8a9c`, dense coefficients
`5a28ea13e6beb64d885593d0f4708e7fded6937e5027f138e42d4e750247b8b5`,
time series `fadfd3b164e514bddc74f03c5b61fa2fbb67d70ad9e0eda42ec80b945e791aa7`,
residuals `62afa26d477cd9e488f1cdeaf9441f72febac97f8952d95b7dddfd178e638b9d`.

Do not alter the original files, sweep, retune after scoring, or publish.
