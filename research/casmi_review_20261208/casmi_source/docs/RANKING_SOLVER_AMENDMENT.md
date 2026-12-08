# Numerical fitting amendment before restarting the development comparison

The first attempt completed fold 0, but folds 1 and 2 refused numerical fits.
No aggregate result was produced. Its complete source snapshots, successful
fold and refusal logs are preserved in `evidence/ranking-development/`.
The replacement attempt lives in `evidence/ranking-development-v2/`; all five
folds restart under the same amended fitting policy. No candidate, baseline,
cohort, fold, penalty, work budget, ordering or outcome-selection rule changes.

## Reproduced reasons

One two-coordinate support returned L-BFGS `ABNORMAL` at gradient norm 1.70e-8,
with a lambda-strong-convexity gap estimate 1.44e-16: it was already near
stationary despite the warning. A separate 40-coordinate dense support hit
500 iterations and required additional refinement. Both original input cases
were saved in the local opened-data cache and bound by SHA-256 in
`evidence/rank-solver/real-refusals.json`. The dense case reached the acceptance
criterion after one Newton step in the diagnostic replay.

## Same model, checked numerical solution

The new `rank_certified.RankProblem` preserves the original listwise objective,
regularization, coefficients and score family. It removes per-query common
shifts during evaluation and computes the Hessian as a weighted covariance
Gram matrix to reduce cancellation. Returned predictions retain the original
score convention. The original reference module remains unchanged.

After L-BFGS, independently recompute the gradient. Accept only finite results
with ||g||^2/(2 lambda) <= 1e-10, regardless of the optimizer status flag. This
bound follows from lambda-strong convexity in exact arithmetic; floating-point
evaluation is a numerical acceptance check, not an interval-arithmetic proof.
Check applies to the fitted support, not to unselected coordinates or a global
subset optimum. Zero-coordinate models have no free coefficients.

When the check fails, allow up to 64 damped Newton steps with actual-objective
backtracking. The same criterion must pass afterward; otherwise refuse with
the support and measured gap. Do not treat a warning as success, drop a failed
candidate, or silently substitute a baseline. Count Newton work and warning
statuses separately; the existing support-fit work budget remains unchanged.

The development catalog adapter is exactly the previous catalog pipeline with
only the imported problem class changed. Audit this textual relationship.
Greedy, swaps, V2 and dense all use this solver. Baseline fitting remains its
unchanged training-only eight-feature recipe.

## Required checks

Compare objectives/derivatives with the original implementation at common
points; verify finite differences and representable query-shift invariance.
Reject a falsely successful but nonstationary optimizer result. Recover a
planted failed optimizer through Newton. Accept a warned result only when the
independent stationarity check passes. Removing acceptance, Newton, covariance
coupling or common-shift handling must fail its intended assertion.

Run the original fourteen planted ranking contracts against this adapter too.
Replay both captured real-data refusals without changing their input data.
No fresh held-out outcomes are involved in the diagnosis or amended run.
