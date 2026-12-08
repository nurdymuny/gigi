# Corrected condition offsets and common38 comparator

The condition correction executes and changes rankings. It does **not** improve
the eight-feature baseline on the opened development cohort. The full layered
ranker should therefore be compared with both its matched corrected baseline and
the archived stronger references, without calling a condition repair an accuracy
gain.

| Full five-fold development evaluation | MRR@25 |
| --- | ---: |
| Archived B0, same outer queries | 0.855370717 |
| Archived B0 plus common38, exact saved-head replay | 0.864901967 |
| Condition-aware B0 | 0.847214260 |
| Condition-aware B0 plus common38 | 0.854986319 |

These are results on the already opened 1,280 development molecules and 165,444
candidate entries. They are not Kaggle scores or a fresh-holdout evaluation.
The held-out reservation was checked by the audited admission reader; its
measurements and answers remain unopened.

The strongest archived common38 reference is **0.864901967**, not the earlier
approximately 0.8626 number. `archive_reference.py` reconstructs it without any
fitting, using the immutable original feature census, original B0 heads, original
common38 heads, and original five external folds. All five external score byte
hashes and reciprocal-rank dictionaries match the saved model records exactly.
`archived-reference.npz` provides full candidate-length `baseline` and `common38`
arrays together with `lengths`, `starts`, and `query_keys`; the accompanying JSON
binds every source and the output file. Its common38 full score digest is
`296e272782282c4e141dc3ca61e7a6ab194c61c8433e14e759a9114ffa524f69`.
The neural summary should retain this reference alongside the matched corrected
common38 comparator, so a gain over the weakened corrected baseline is not
mistaken for progress over the strongest archived result.

Compared with archived B0, corrected B0 changes reciprocal rank for 124 molecules:
53 improve and 71 worsen. Its paired mean change is -0.008156456, with a 95%
paired-molecule percentile interval [-0.014952732, -0.001528949]. Common38 improves
on corrected B0 by 0.007772059 [0.003679311, 0.011962323], with 42 molecules better
and 21 worse. Corrected B0 plus common38 is close to archived B0: -0.000384397
[-0.007005039, 0.006233649], 65 better and 65 worse. Intervals use 2,000 resamples,
seed 628431, and describe this opened cohort rather than a new discovery test.

## What was fitted

`strong_offsets.py` uses the existing `casmi.strong_baseline.crossfit_baseline`
on the condition agent's pinned eight-feature arrays. The method, its three
cross-fitting folds, and its internal penalty grid (.001, .01, .1, 1) are
unchanged. The corrected features and baseline vector replace the old arrays.
The original five outer folds and each original inner training/validation split
are preserved exactly. The smaller internal B0 folds are deterministically made
within their permitted stage training identities.

For every inner and outer stage, the training offset for a molecule comes from a
model that did not train on that molecule. External offsets use only stage
training identities. Calibration, feature scaling, and internal tuning stay
inside those fit roles. Availability is explicit: condition-unavailable queries
use the original frozen B0 from the **same nested stage**, not a model that saw
the inner validation queries. In this cohort the two condition-unavailable
queries (indices 171 and 294) both have zero candidates, so fallback writes zero
candidate rows. A planted nonempty unavailable query tests the real fallback.

Common38 retains its original 38-column representation and original measurement
availability mask. It is centered within each query, scaled using only stage
training queries, and fitted with the audited independent listwise softmax
objective plus L2 regularization. The inner comparison is B0 (zero correction)
versus penalties .1, 1, and 10; B0 wins exact MRR ties, then stronger penalty.
The chosen outer penalties are [1, .1, 1, .1, 1].

The common38 head is fitted on the B0 out-of-fold offsets. **Its own training
predictions would be in-sample.** They are not supplied or described as OOF
offsets. The neural trainer should use B0 offsets and the separate common38
matrix/head, fitting that head jointly if desired. This distinction prevents a
second-stage model from receiving optimistic training offsets disguised as OOF.

This is a local Python/SciPy reference calculation. No live GIGI engine was used
to fit these models.

## Integration contract

For fold `i`, load `offset-fold-i.npz` and `offset-fold-i.json`:

- `inner_baseline` and `outer_baseline` are full candidate-length arrays. They
  contain OOF scores on their stage's training queries, external scores on its
  external queries, and NaN outside those roles.
- JSON `stages.inner` and `stages.outer` contain ordered `training_ids`,
  `external_ids`, model coefficients/scales, internal fitting provenance, and
  fallback records.
- `inner_common_external` and `outer_common_external` contain common38 scores
  **only on the relevant external queries**, with NaN elsewhere.
- JSON `common38.inner_selected` and `common38.outer_model` contain separate
  38-element `coefficients` and `scale` arrays, the fit roles, and the penalty.
  The linear contribution is `(centered / scale) @ coefficients`.
- `offset-common38.npz` contains the aligned `centered` matrix, Boolean query
  `available` mask, and candidate `lengths`.
- `offset-external.npz` merges the five outer external partitions into one
  full-length `baseline` vector and one `common38` vector. These vectors are
  evaluation outputs, not substitutes for inner-stage training offsets.

All feature files, reused numerical sources, original fold files, array values,
and control receipts are bound in `offset-freeze.json`. Each fold binds its NPZ
and common38 array file. Checkpoint reuse refuses changed bindings.

## Tests and mechanism-removal evidence

The initial tests failed because `strong_offsets` did not exist; that failure is
saved in `offset-initial-red.txt`. The implemented suite has nine tests. The
source-removal runner executes the actual tests against isolated copies of the
source, without modifying the production file. All six mutants fail:

1. Remove training/external overlap refusal.
2. Remove feature-value/shape/dtype binding.
3. Replace condition features with zero.
4. Remove exact unavailable-query fallback.
5. Include external queries when fitting scales.
6. Remove the common38 correction from prediction.

The intact and restored suites pass. The correction fixture is planted to change
the top-ranked candidate; it does not merely check a nonzero intermediate.
The condition-input fixture checks the exact feature matrix passed to the
baseline, and a second fixture actually runs the original cross-fitting fitter.

`offset_verify.py` independently replays all 40 saved B0 models and all ten
inner/outer common38 heads. It verifies fit/prediction disjointness, training-only
scales, external scores and exact reciprocal ranks. Score comparisons allow
1e-13 floating-point tolerance; full ranks must agree exactly. This avoids
treating harmless BLAS rounding as a ranking defect. Verification and paired
intervals are in `offset-validation.json`.

## Reproduce

Run from this directory with the existing CASMI Python environment:

```powershell
& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe' -B -m unittest test_strong_offsets -v
& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe' -B offset_controls.py
& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe' -B strong_offsets.py --folds 0 1 2 3 4
& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe' -B offset_verify.py
```

Completed fold checkpoints are verified before reuse. To refit deliberately,
preserve the existing outputs and use a separate copy of this research directory;
do not overwrite the archived evidence or change the split after viewing results.

The condition feature file is pinned to
`a7ab2c8cb6cb27f507f52a260ddf9fde01620e502945470e499d7408feba7f47`;
its manifest is pinned to
`3528a700cc1f8e4da9b714dd64d9b51aec25c61d8bfefcf65fcbe2bf034c5214`.
