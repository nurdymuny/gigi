# Buoyancy D0: the medium moves the ranking, but does not improve it

Bee Rosa Davis · 10 December 2026

I tried the other idea. Candidate priors and fingerprint interactions both change
the scores, and the full model changes the correct molecule's rank on 60 queries.
But the changes do not produce a reliable ranking improvement. Both registered
claim gates fail. I am keeping B0 unchanged; this result does not justify another
submission or a larger parameter search.

## What was actually tested

[The registration](REGISTRATION-BUOYANCY-D0.md) was committed at `99bb151f` before
descriptor computation or empirical scoring. Source and initial controls were
committed at `7ca7c2c7`. The completed run used `ff5dd161`, which fixes an empty-list
handling defect described below. The method and registration did not change.

I used the same 1,280 opened development queries and 165,444 candidate entries.
The five saved B0 ensembles were each trained outside their corresponding
256-query block. In each block, one fixed 128-query half selected the buoyancy
coefficients and the other evaluated them; then the roles reversed. The choices
therefore did not see evaluation labels, and neither half had been used to fit
the B0 heads that scored it. This still reuses development molecules studied
throughout this project, so it is exploratory evidence, not fresh confirmation.

I computed RDKit NP-likeness uniformly from all 124,426 distinct candidate
structures. I ignored the pool's incomplete NP field and did not use source IDs,
training identifiers or missing metadata. The NP model is an externally pretrained,
hash-pinned descriptor; its historical chemical training set is not proven
disjoint from these structures. No spectrum encoder was rerun or retrained.

The kernel is Tanimoto similarity on the existing 10,226 binary fingerprint bits,
including its diagonal. There is no candidate-count normalization that makes the
interaction vanish as lists grow. The equilibrium is

    p = softmax(s + beta*phi - lambda*Kp).

The score is the logit inside that expression. Temperature is 1; beta and lambda
come from the fixed registered 5-by-5 grid. Selection minimizes calibration-only
listwise NLL. NP-likeness is not asserted to be a calibrated log prior, and the
equilibrium probabilities are not asserted to be calibrated posteriors.

This is explicitly the parked note's B0-based buoyancy model. It is not a new
geometry-only distance ranker. The candidate prior alone is reported separately.
Organism-occurrence and documentation priors were unavailable locally and were
not tested. No additional catalog, Tier 0 proxy or fresh-holdout data was opened.

## Results

| Model | MRR@25 | Correct first choices | Mean listwise NLL |
|---|---:|---:|---:|
| B0 unchanged | **0.85531** | **994** | **0.67782** |
| NP-likeness alone | 0.06379 | 27 | 5.34938 |
| B0 + prior | 0.85450 | 992 | 0.68067 |
| B0 + fingerprint interactions | 0.85489 | 993 | 0.68021 |
| B0 + prior + interactions | 0.85412 | 992 | 0.68135 |
| B0 + prior + shuffled interactions | 0.85397 | 991 | 0.68348 |

MRR includes all 1,280 queries. Fourteen truths are absent from their lists,
including five empty lists; they contribute zero reciprocal rank. NLL uses the
1,266 queries with a listed truth. The B0 score exactly reproduces the previous
nested reference. These are development scores, not leaderboard estimates.

| Paired comparison | MRR difference | 95% query-bootstrap interval |
|---|---:|---:|
| Prior minus B0 | -0.00080 | [-0.00382, +0.00219] |
| Interactions minus B0 | -0.00042 | [-0.00137, +0.00024] |
| Full minus prior | -0.00038 | [-0.00207, +0.00120] |
| Full minus shuffled full | +0.00015 | [-0.00063, +0.00116] |
| Full minus B0 | -0.00119 | [-0.00447, +0.00209] |

The prior gate fails. The interaction gate also fails: full must beat both
prior-only and shuffled-full with the registered lower bounds above zero.
The intervals are conditional on these development scores and this experiment;
they do not erase the effect of earlier investigation of this cohort.

The descriptor's mean within-query truth-versus-decoy AUC is 0.4070 across 1,256
eligible queries. Higher NP-likeness is not generally a good standalone ordering
for this development cohort. That does not establish its usefulness on a
natural-product-only population, nor rule out conditional usefulness. Both
positive and negative prior coefficients were available before seeing scores.

## Was the mechanism doing anything?

Yes. Full buoyancy changes candidate order on 814 queries and the truth's rank
on 60. Its MRR contribution improves on 26 queries, worsens on 27, and ties on
1,227; some rank changes happen below the cutoff and do not change MRR@25.

Across queries, the full model's median prior-correction standard deviation is
0.280 score units and its median interaction-correction standard deviation is
0.0576, against 4.211 for the baseline. A common logit offset is removed when
measuring interaction size, because it cannot affect rank. Those are separate
medians, not a paired ratio or a causal explanation of the outcome.

Interactions alone change candidate order on 531 queries and truth rank on 17.
Calibration selects attraction in five halves and zero interactions in five;
it never selects repulsion for that arm. The full model selects attraction in
six halves and zero in four. These are descriptive choices, not a reason to
expand the grid after seeing the result.

The shuffled comparison keeps the same candidate set, prior, baseline scores,
kernel eigenvalues and parameter grid, but breaks which fingerprint belongs to
which candidate. The full model does not reliably beat it. There is no empirical
basis here for crediting candidate relationships with a ranking advantage.

## Checks, failure record and limits

- 13 tests pass, including independent constrained optimization, kernel set
  arithmetic, permutation equivariance, batched-versus-scalar parity, exact B0
  endpoint, and separate planted attraction/repulsion examples.
- Seven actual removal mutants fail targeted assertions: prior, off-diagonal
  relationships in each sign fixture, equilibrium iteration, split exclusion,
  candidate alignment, and empty-list handling.
- Every scored equilibrium converges: at most 57 iterations and maximum
  fixed-point residual 5.92e-12. The contraction proof and these residual checks
  apply to the registered |lambda|<2 regime, not arbitrary stronger interactions.
- 78,323 real kernel entries match direct bit intersection/union arithmetic.
  Two duplicate-fingerprint candidate entries are retained as distinct identities.
- The read-only audit reconstructs all 7,680 query/method ranks, verifies 1,280
  exact B0 endpoints and all 40 parameter selections, and checks source/input/output
  hashes. Sixteen real equilibria agree with an independent root solver to
  2.5e-13 score units.
- The first run hit a real implementation omission: empty lists reached a
  nonempty-kernel constructor. A regression test reproduced it before repair.
  The corrected run uses a new directory and recomputes all scores; no partial
  first-run scores or aggregate result were used to change the method.
- Corrected preflight, descriptor computation and scoring took 88.69 seconds on
  four CPU workers. Reporting and the independent audit are additional; this
  excludes the failed attempt. No GPU, new encoder or live GIGI instance was used.

The model is candidate-list dependent by construction. Adding distinct
look-alikes can move probability between families; a planted sensitivity test
demonstrates this rather than claiming invariance to arbitrary distractors.

This run says the registered NP prior and bounded Tanimoto interaction model
do not improve B0 reliably on the opened development cohort. It does not rule
out occurrence priors, other likelihoods or other representations. None of
those alternatives was tested here, and I am not treating them as demonstrated
next improvements.

## Artifacts

[Code and reproduction instructions](../../../research/buoyancy_20261210/README.md),
[aggregate results](../../../research/buoyancy_20261210/results.json),
[removal receipts](../../../research/buoyancy_20261210/controls.json), and
[independent audit](../../../research/buoyancy_20261210/verification.json).

Candidate-level structures, descriptors, kernels and scores remain private,
outside git. The fresh holdout stays sealed. No submission follows this result.
