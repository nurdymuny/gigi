# Stopped-run interim audit

The **14 completed method/fold results pass the independent artifact and metric
audit**. The user stopped the remaining fits after inspecting partial results.
This was a data-dependent early stop: **11 of the planned 25 method/fold results
are incomplete**, so these are descriptive interim findings, not a completed
five-fold result or a confirmatory test. No new fitting or model inference was
performed for this audit.

The completed comparison shows active changes in candidate scores and orders,
but **no observed Voracity advantage over greedy**. The strongest archived
common38 reference has the highest score on the same completed identities.

## Matched main comparison

Every row below uses exactly the same **768 external queries from folds 0, 1
and 2**, including all **97,365 candidate entries**. Missing answers remain in
the MRR denominator. No method is compared with a baseline evaluated on a
different cohort.

| Method | MRR@25 |
|---|---:|
| Greedy assignment + jointly trained graph/common head | 0.851144302 |
| Voracity assignment + jointly trained graph/common head | 0.851035795 |
| MILP assignment + jointly trained graph/common head | 0.851411952 |
| Corrected B0 | 0.842085236 |
| Corrected B0 + fixed common38 | 0.848512750 |
| Archived B0 | 0.845547439 |
| Strongest archived B0 + common38 | 0.858762035 |

Paired differences use individual query reciprocal ranks. The intervals below
are descriptive percentile intervals from 2,000 molecule resamples, seed 628431.
They are **not adjusted for the early stop or repeated development inspection**.

| Paired contrast | Mean difference | Descriptive 95% interval | Better / worse / tied RR |
|---|---:|---:|---:|
| Voracity − greedy | −0.000108507 | [−0.000325521, 0.000000000] | 0 / 1 / 767 |
| Voracity − MILP | −0.000376157 | [−0.002278827, 0.001576968] | 2 / 4 / 762 |
| Voracity − corrected common38 | 0.002523045 | [−0.001617051, 0.006993712] | 11 / 11 / 746 |
| Voracity − archived common38 | −0.007726240 | [−0.016448540, 0.000334542] | 28 / 43 / 697 |
| Greedy − corrected common38 | 0.002631552 | [−0.001520880, 0.007073555] | 12 / 11 / 745 |
| MILP − corrected common38 | 0.002899202 | [−0.000987039, 0.006774592] | 10 / 8 / 750 |

Voracity versus greedy changes scores on **571 queries**, complete candidate
orders on **409**, top-25 orders on **268**, and correct-candidate ranks on
**three**. Only one of those correct-rank changes affects MRR@25, and it worsens
from rank 3 to rank 4. Thus the computation is active; the changed ordering
usually does not improve the position of the correct molecule.

## Matched relationship control

Both rows here use exactly the same **512 external queries from folds 0 and 1**,
with **65,105 candidate entries**. Assignment channels are unknown in both
variants. The relation-free model removes the typed relationship path while
retaining the same measured-peak/alternative/layer inputs and the same jointly
trainable common38 head.

| Method | MRR@25 |
|---|---:|
| Selection-blind, with relationships | 0.855431195 |
| Unlinked, without relationships | 0.856188419 |

The paired relation contrast is **−0.000757223**,
interval **[−0.004338282, 0.002322049]**: four queries improve in reciprocal rank,
two worsen and 506 tie. Scores change on 379 queries, complete and top-25 orders
on 339, and correct ranks on eight. These completed folds do not establish a
benefit from the added relationship path.

A graph variant versus the fixed common38 comparator includes **joint training
of the graph model and the conventional common head**. It cannot attribute its
entire difference to the graph, its metric or Voracity. Selection-blind versus
unlinked is the matched explicit-relation contrast. Both still retain the same
common38 baseline, which itself contains older relationship-derived summaries.
The README explicitly discloses this distinction.

## What was verified

- All **35 frozen source/input bindings** remain unchanged.
- Every completed result has the correct method, fold, original external
  identities, candidate dimensions, finite external scores and score-file hash.
- Saved inner roles and selected epochs agree with the frozen checkpoint rule.
- Every completed result's full order, correct rank, reciprocal ranks and MRR
  independently replay exactly, within 1e-15 for scalar averaging.
- Logged completed training histories have maximum two-pass replay error zero.
- All original identities are covered by the original five-fold partition, but
  the stopped run does **not** provide complete five-fold method coverage.
- No completed result selected epoch zero. Its exact fallback is covered by the
  pre-run mechanism gates; this audit does not claim a completed real-data
  zero-epoch witness.
- The v1 failed forensic review and earlier v2 monitoring review files retain
  their previous hashes. This report is separate from both.

The nine completed G/V/M results on folds 0–2 support the main comparison. Four
completed selection-blind/unlinked results support the relation comparison.
Greedy fold 3 was also audited, but is excluded from paired main aggregates
because its corresponding Voracity/MILP results did not complete. Incomplete
fits and checkpoints are not counted as scored results.

## Independence and scope

The reviewer **does not import or call** `rank_experiment.metrics`, `interval`,
`movement`, or its evaluation helpers. `evaluation_review.py` independently
sorts candidates using Python, calculates correct ranks and MRR, and checks
artifact bindings. The interim audit independently calculates paired intervals
with a vectorized NumPy bootstrap and reuses only those independent review
functions. These are metric and artifact replays, not a second model fit.

Frozen run SHA-256:
`62a1371af9311153eca2d78401ab46da6c4c9a916ea3118fb7044f4e5b32a4cb`.
Full-precision results, query IDs, per-artifact hashes, unfinished method/folds
and prior-review hashes are in
[evaluation-interim-review-v2.json](evaluation-interim-review-v2.json).

The run used **local Python/PyTorch on the Windows GPU**, with
`live_gigi_engine=false`. These are repeatedly opened development data. Fresh
holdout measurements and answers remained sealed. Nothing here estimates a
Kaggle score, replaces the earlier 0.295 submission, or establishes deployment
through a live GIGI engine. Training and the read-only monitoring process have
been stopped.
