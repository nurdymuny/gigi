# Ranking-aware development comparison v1

Frozen before any fit in this comparison. All 1280 previously opened molecules
are development data. The 4096 fresh test and 2048 fresh validation identities
remain sealed; no measurements or outcomes for any reserved identity are loaded.

## Cohort and nesting

Reuse repeat 0 of the original five folds, exactly as recorded in
`evidence/fold-experiment/variance-0-{0..4}.json`: 1024 outer training and 256
outer test identities each. Reuse each fold's 205 inner-validation identities;
the other 819 identities fit inner candidates. Every molecule gets one outer
out-of-fold score per method/configuration. This is one partition, not repeated
cross-validation or fresh confirmation.

For inner and outer training separately, cross-fit the eight-feature baseline
with the existing three-fold recipe. Every baseline fit tunes penalties
[0.001,0.01,0.1,1] inside its own allowed training identities. Correction fits
receive only the resulting out-of-fold training offsets. Inner validation and
outer test receive the corresponding full-training baseline scores. Baseline
and bank are independently rebuilt for the inner and outer stages.

## Shared access and methods

Discover candidate contrast pairs across all 10226 bits using the implemented
training-only catalog. Compare raw standardized coordinates with folded shared/
contrast coordinates under identical pair grouping and access schedules. The
raw representation gets group proposals too; it is not denied complementary
pair access. The same measured scales are used in both representations.

Use two declared group orders: gradient priority from the shared catalog, and
fixed SHA-256 order seeded by `rank-shared-order:1:`. Hash ordering is independent
of gradient priority; grouping and scales still come from training data. Neither
order is claimed to represent all possible screens or to be universally neutral.

For each representation/order compare ranking-aware forward, forward+swaps,
Voracity V2 and a higher-capacity dense listwise reference. Sparse budget is
fixed at 2 coefficients. Each path visits the first FOUR blocks, with maximum
window width 12 and 10 new scheduled coordinates per block; about 40 coordinates
are exposed, not the full 10226. Incumbent coordinates carry forward. Both
members of discovered pairs stay together. Every unvisited coordinate remains
in the catalog and is reported as unvisited.

Allow at most 192 support fits per window. V2's complete scheduled greedy
reference is charged against that allowance and retained. The same upper
allowance is available to each sparse selector; actual work and completion
status are reported. No CPU-speed comparison is claimed. Dense fits all
coordinates in the union of those same four blocks, with explicitly greater
coefficient capacity. Raw-bit footprints and coefficient counts are separate.

## Model choice

For each method/representation/order, evaluate correction penalties [0.1,1.0]
on inner validation, plus an explicit zero-correction option. Select greatest
MRR@25; ties choose zero, then the stronger penalty. Refit the chosen nonzero
configuration on outer training, or return the unchanged stronger baseline.
The penalty grid and coefficient budget are not changed after viewing results.
Record boundary selections; do not infer that the grid contains an optimum.

In addition to forced raw/folded comparisons, an `if_possible` choice compares
their best inner-validation MRR for each method/order. Choose folded only for
a strict improvement; ties keep raw. No outer outcome selects representation,
penalty, support or bank. Keep all methods, including negative results.

## Evidence and interpretation

Bind source/protocol, input manifest, reservation and prior split manifests by
SHA-256 before fitting. Save baseline provenance/models, every inner candidate,
choices, catalog parameters, full support fits, work traces and per-molecule
out-of-fold scores. Completed folds may resume only under the same source and
input hashes. Never overwrite completed results.

Primary descriptive comparisons: folded V2 minus folded forward (search),
folded forward minus raw forward (representation), and if-possible V2 minus
the stronger baseline. Also report forward+swaps, dense references and both
orders. Use paired molecule bootstrap intervals, 2000 draws, seed 628431.
These intervals condition on the fitted models; they do not account for all
development, refitting or multiple-comparison uncertainty.

Do not attribute differences from earlier experiments solely to the new
objective: the baseline, screening and tuning also changed. An isolated
old-objective comparison is outside this run. No global-search, novelty,
speedup, competition leaderboard or fresh-test claim is supported here.

Verification must confirm split membership, no fresh overlap, baseline fitting
provenance, zero/tie selection, shared raw/folded access, actual-loss retention,
work limits, score aggregation and source hashes. Remove the relevant selection,
membership and ordering mechanisms in disposable copies and require their gates
to fail. Retain the existing 19 ranking mechanism-removal controls.
