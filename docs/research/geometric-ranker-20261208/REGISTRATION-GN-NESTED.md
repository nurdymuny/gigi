# Nested calibration of the actual five-head ensemble

Bee Rosa Davis · 10 December 2026

This amendment is written before fitting or scoring this evaluation. It follows
the [calibration audit](GN-FUSION-AUDIT.md). M5 submission 59666035 has now scored
0.186, versus B0's 0.295. The previously registered ratio therefore fixes the
fusion weight at `0.186 / (0.186 + 0.295)`, approximately 0.386694. No weight grid
will be selected from this evaluation. This is an opened-development diagnostic,
not an untouched confirmation or a prediction of leaderboard gain.

## Roles, fixed without looking at labels

Use only the existing, hash-pinned 1,280-query development cache (`base8.npz`,
`layout.npz`, `groups.json`). These are the already computed features from the
frozen encoder. Do not run the encoder, read raw training parquet, or open any
remaining holdout. Keep candidate lists and the eight features unchanged.

Keep the five original 256-query held-out blocks. Within each block sort by
SHA-256 of `gn-nested-cal-v1:<identity>` and assign alternating entries to halves
A and B. For each of the ten evaluation halves:

- Evaluation: its 128 queries.
- Calibration: the other 128 queries in that same original block.
- Model training: the 1,024 queries outside the entire original block.

These are ten outer evaluation folds with an inner calibration split in the
remaining data. A query appears once in evaluation. Swapping halves does not
refit the score model; it recalibrates using the other half. Calibration labels
are never used to train the models that score them. Evaluation labels enter
only after models, temperatures, and the fusion weight have been fixed.

## Actual neural ensemble

For each 1,024-query model-training pool, form five deterministic inner blocks
by sorting SHA-256 of `gn-nested-head-v1:<identity>` and taking every fifth entry.
Head j trains on the other four blocks. There are 25 trained heads in total.
Every head and every hyperparameter trial excludes the entire 256-query block.

Use the existing B0 training procedure: eight-feature listwise correction,
training-only scaling and offset calibration, penalty candidates
`(.001, .01, .1, 1.)`, and the existing training-only 20% tuning split. Do not
change its objective, optimizers or tie policy. Call the actual portable
`baseline_head.score_ensemble` with five heads and arithmetic score averaging.
Use those same averaged scores both for temperature fitting and evaluation.
Do not substitute a single head or average probabilities instead of scores.

This evaluates the deployment **procedure** on smaller independent training
pools. It cannot honestly evaluate the existing five frozen numerical heads on
the 1,280 molecules they were trained on. No Kaggle model is replaced here.

## Geometry reuse and calibration

The existing G model for an original block was trained outside that whole
block, so its saved scores can be used for both halves. Require a development
cache package binding query/candidate order, score-file hashes, model-file hash
and the original fold files. Do not substitute confirmation-model scores or
silently use a different fold's geometry. If these saved scores are unavailable,
finish and report N calibration separately; mark full G+N evaluation blocked
on that artifact, rather than report an N-only result as a fusion result.

Fit one positive temperature per available channel on the calibration half,
using the existing bounded log-temperature NLL objective. Missing answers are
excluded from NLL fitting but remain zero in the MRR denominator; no candidates
also remains zero. Fit G only where available. Use the same G fallback and exact
component endpoints as policy `gn-logmix-decimal10-exact-endpoints-v2`.
Report boundary/convergence failures; do not choose temperature one after seeing
evaluation results. Keep T=1 as a fixed comparison.

## Reporting and safeguards

Report per-half and pooled NLL (with eligible counts), N-only and G-only MRR@25,
registered-weight fusion MRR@25, rescue/harm counts, and availability. Store each
query's evaluated reciprocal rank and calibration split assignment. A paired
query bootstrap is a descriptive fixed-prediction interval; it does not account
for model retraining or the dependence between calibration/evaluation halves.

Tests must fail if: training/calibration/evaluation overlap is permitted; a
wrong development cache hash is accepted; a single head substitutes for the
ensemble; calibration uses evaluation labels; or an incorrect geometry model
binding is accepted. Tests must also demonstrate complete, disjoint evaluation
coverage and unchanged temperatures when only evaluation labels change.

Save source hashes, file hashes, head training/tuning identities, model
parameters, convergence diagnostics, temperatures and score hashes. Commit
aggregate receipts and code; keep bulky cached arrays in the local work area.
Do not submit or deploy this evaluation automatically.
