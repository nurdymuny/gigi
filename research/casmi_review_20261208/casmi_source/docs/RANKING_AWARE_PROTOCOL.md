# Ranking-aware Voracity reference v1

This extends the CASMI reference harness. It does not replace or deploy GIGI's
native least-squares Voracity endpoint. The new nonlinear method is identified
separately; prior native LS recovery results are not inherited automatically.
No fresh validation/test measurements or outcomes are authorized here.

## One objective

For each candidate query, s = frozen_baseline + X theta. Every support fit and
accepted move uses mean(logsumexp(s) - s_correct) + lambda ||theta||^2 / 2.
Gradient and Hessian are computed from candidate probabilities. Regularization
is strictly positive. Tests compare derivatives with finite differences.

Forward greedy evaluates single additions by exact listwise refits. Swaps and
deletions use the same objective. The backward route fits the full current
working window, uses coefficient^2 / diagonal(Hessian inverse) to propose two
deletions, and chooses by refitted loss. Curvature conditioning above 1e12 refuses
that route while retaining other candidates. This is a local quadratic deletion
proposal, not the exact least-squares dual deletion identity.

Group moves rank supplied groups by a regularized quadratic gain, conditioning
on the greedy support through a Schur complement. Up to eight groups seed new
forward completions and swap passes. Only actual objective improvement is
accepted; neither the quadratic score nor a caller-provided loss is trusted.
V2 retains its greedy candidate. This safeguards training loss within completed
work, not unseen MRR. Work exhaustion is explicit and returns a feasible evaluated
incumbent; an interrupted greedy run has no completed-greedy comparison guarantee.

## Stronger baseline without self-prediction leakage

Use the existing eight-evidence-feature listwise model recipe plus the merged
FPNet offset. Within each baseline fit, tune penalties [0.001, 0.01, 0.1, 1]
on a deterministic internal 20% validation subset, then refit its allowed training
identities. Three-fold cross-fitting supplies correction-training offsets.
Separate full-training baseline predictions supply external development scores.

Every OOF prediction records disjoint fit/prediction identity sets. Tuning IDs
are confined to that fit's training set. Zero correction reproduces the stronger
baseline scores exactly, with no new beta fitted to the correction targets.
Queries with absent answers remain in external scoring but cannot supply a
positive-label training correction. This uses the stronger model family; a small
integration check is not a reproduction of its archived 0.85622 full-CV score.

## Contrast discovery before bounded working windows

The catalog contains every source feature. It is learned only from the allowed
training queries and their cross-fitted offsets. A deterministic sample of at
most 64 training queries supplies probability-weighted feature covariance and
scales. A 32-dimensional random projection proposes global near-parallel or
anti-parallel pairs across all source columns before any 64-column window exists.
A fixed cap of max(16, 4 * max_pairs) proposed pairs gets exact covariance checks
on that sample and both of its alternating query halves. Require |correlation|
>=0.5 with a common sign. A disjoint matching retains at most 128 pairs.

Each accepted pair becomes shared AND contrast coordinates. The global map is
reversible; unpaired columns survive too. A training loss-gradient magnitude
orders groups, and blocks keep both members together. All original coordinates
appear in the block schedule. The original feature identities and raw-bit
footprints remain available. Both greedy and Voracity receive the same catalog,
block order, losses, penalties and maximum work allowances.

This is approximate pair DISCOVERY followed by an exact invertible transform.
It is not a proof that every useful pair was discovered or that any correlation
is chemically useful. Unlike the previous early 64-bit cutoff, it does not
delete undiscovered/unvisited coordinates. A bounded run reports unvisited
blocks explicitly. Exact preservation of all arbitrary distinctions within one
64-dimensional window is not claimed.

Sequential windows reserve space for the incumbent support, permitting later
blocks to replace earlier choices. This is a heuristic; it does not enumerate
every cross-block combination or promise a global optimum. Dense references
have separate capacity accounting. The nonlinear loss is never treated as
exactly represented by the old static augmented QR.

## Engineering check frozen before first run

The check uses the first 128 training identities and first 32 external identities
from the existing variance-0-0 development split. Only the old opened cohort is
loaded, with cache hashes and fresh-reservation disjointness checked first.
Record exact chosen IDs and code/protocol hashes before fitting.

Use all 10226 bits to build the catalog; visit only the first two scheduled
blocks, with a 12-coordinate maximum window, sparse budget 2, lambda=0.1,
and at most 192 support fits per window per selector. Compare forward,
forward+swaps and V2. Fit a separate higher-capacity dense listwise reference
on the union of the same two scheduled blocks. All share the same baseline.
Report loss, work, visited coverage, coefficients, provenance and engineering
MRR, with no winner/accuracy claim. No tuning changes are permitted based on
this check. Source-freeze mismatch refuses an interrupted rerun.

Before completion, require intact tests, source-removal failures, restored tests,
zero-change baseline equality, exact original-versus-catalog reconstruction on
the visited raw footprint, finite scores, disjoint roles, and a matching direct
objective computation. Full cross-validation is a separate future experiment.
