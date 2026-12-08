# Diagnose the frozen molecular study before another prediction experiment

This is an audit of the existing opened-cohort artifacts, not a new ranking
benchmark. No geometry, penalty, support budget, baseline or selection rule is
changed. No fresh holdout is opened. Do not score newly enumerated supports on
external molecules or select a new prediction model from this audit.

## Search question

For each of the five learned-geometry inner fits at penalties 0.1 and 1.0,
enumerate all empty, singleton and pair supports in the existing 16 coordinates:
1+16+120=137 supports. Also audit the selected nonzero outer-training fits.
Use the unchanged convex listwise objective, offsets, scales and solver. Record
every support objective and its stationarity gap bound. The minimum of the
per-support lower bounds bounds the best allowed training objective. Report the
saved incumbent's possible improvement, with floating-point—not interval-proof—
qualification. This says nothing about global MRR optimality or budgets above two.

A planted complementary-pair example must make the exhaustive diagnostic detect
a greedy miss. Removing enumeration must fail that assertion. Also test a known
greedy optimum so the diagnostic does not always report a miss.

## Representation question

For each available outer query, compare its true candidate with the highest
baseline-scored incorrect candidate. Separate baseline-correct queries from
baseline errors. Use existing outcomes only to describe these pairs, never to
fit a new head or ranker. Retain per-query records and exact denominators.

Measure raw fingerprint separation, sketch separation, the fraction of sketch
displacement in the learned eight-axis Euclidean span, signed-coordinate versus
squared-coordinate aliases, and changes in pairwise distance margins. Distinguish:

1. The conversion of logit evidence to Euclidean probability distances.
2. The lossy 10226-to-64 sketch.
3. Alignment and the learned eight-axis metric.
4. Squaring coordinates and retaining only per-axis view variance.

For binary fingerprints, the logit score margin is (f_true-f_false)^T mean(z).
The raw probability squared-distance margin is
(f_true-f_false)^T [2 mean(sigmoid(z))-1]. These are different confidence weights,
even without dimensional compression. A planted sign reversal must be detected.

Measure omitted-subspace pair margins under the completed, training-defined
regularized covariance metric. These are descriptive pair counterfactuals, not
new whole-catalog predictions or a proposed 64-axis model's validation score.
Euclidean energy retention and sign reversals are not proofs of lost generalizable
signal. Report both helpful and harmful reversals; retain raw fingerprint aliases.

Measure ordinary/contextual coordinate correlation and repeated-view off-diagonal
covariance. Within one query each contextual coordinate is just a positive scalar
multiple of its ordinary coordinate; it adds reliability context across queries,
not a new within-query molecular distinction. Quantify the share of head-training
negative-scatter energy contributed by already-correct baseline queries. Treat
this as a descriptive objective-alignment check, not a causal attribution.

Freeze diagnostic sources and original artifact hashes. Preserve the original
experiment and all data unchanged. Report the resulting limits before proposing
any new training or evaluation experiment.
