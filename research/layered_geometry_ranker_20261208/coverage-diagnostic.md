# Where the opened baseline errors have graph evidence

This is a descriptive audit of the already opened 1,280 development molecules. It uses frozen conventional baseline scores, the tensor census and true-candidate graph offsets. No model was fitted, no neural results were read, and the fresh holdout remains sealed.

All 1,280 molecules remain in the overall denominators, including empty candidate lists and absent answers. Error-cohort percentages below explicitly use the number of top-1 errors as their denominator.

| Frozen reference | MRR@25 | Top-1 correct | Top-1 errors | Errors with graphs | Errors with common assignments | Errors whose true candidate has nodes | Errors whose true candidate has relations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| archived_b0 | 0.855370717 | 994 | 286 | 194 / 286 (67.8%) | 177 / 286 (61.9%) | 185 / 286 (64.7%) | 173 / 286 (60.5%) |
| archived_common38 | 0.864901967 | 1017 | 263 | 171 / 263 (65.0%) | 157 / 263 (59.7%) | 162 / 263 (61.6%) | 150 / 263 (57.0%) |
| corrected_b0 | 0.847214260 | 977 | 303 | 207 / 303 (68.3%) | 190 / 303 (62.7%) | 198 / 303 (65.3%) | 186 / 303 (61.4%) |
| corrected_common38 | 0.854986319 | 993 | 287 | 191 / 287 (66.6%) | 177 / 287 (61.7%) | 182 / 287 (63.4%) | 170 / 287 (59.2%) |

## Strongest archived reference: the error breakdown

The archived common38 baseline is retained as the strongest conventional reference, alongside the matched condition-corrected baseline. The following rows partition its top-1 errors without excluding difficult or unmeasured cases.

| Error stratum | Queries |
| --- | ---: |
| empty candidate query | 5 |
| truth absent nonempty | 9 |
| truth present no graph | 84 |
| truth present graph no explanation | 3 |
| truth nodes no relations | 12 |
| truth relations assignment unknown | 14 |
| truth relations assignment known | 136 |

## Availability and correct versus incorrect cases

| Reference / cohort | Queries | Graph present | Common assignment present | True-candidate cross-spectrum relation present | Cohort MRR@25 |
| --- | ---: | ---: | ---: | ---: | ---: |
| archived_common38 / all | 1280 | 940 | 862 | 813 | 0.864901967 |
| archived_common38 / top1_correct | 1017 | 769 | 705 | 685 | 1.000000000 |
| archived_common38 / top1_error | 263 | 171 | 157 | 128 | 0.342488658 |
| archived_common38 / rr_at25_zero | 29 | 10 | 9 | 1 | 0.000000000 |
| corrected_common38 / all | 1280 | 940 | 862 | 813 | 0.854986319 |
| corrected_common38 / top1_correct | 993 | 749 | 685 | 669 | 1.000000000 |
| corrected_common38 / top1_error | 287 | 191 | 177 | 144 | 0.353249090 |
| corrected_common38 / rr_at25_zero | 29 | 11 | 10 | 1 | 0.000000000 |

## What this can and cannot explain

Graph availability means that the measured spectrum graph can enter the neural representation. Common assignment availability means that G, V and MILP share a known selection channel. When that channel is unknown, the full supplied graph remains available. They are different coverage limits.

True-candidate node and relation counts describe whether the correct candidate has supplied fragment explanations and factor links. They do not measure whether those explanations distinguish it from competitors. A no-node true candidate can still be ranked differently through unmatched-peak evidence or evidence against other candidates, so these counts are not strict recoverability bounds.

An association between baseline error and missing evidence cannot establish causation. Spectrum count, conditions and molecular difficulty may affect both. These tables help separate evidence coverage limits from an inert computation, but only the separate frozen ranking comparison measures improvement.

The reader checks every tensor/receipt against the census, but loads only candidate offsets and factor-type arrays for this analysis; it does not reload node features or relation incidence matrices. `coverage-diagnostic.json` includes all per-query counts and ranks, the exact input hashes and four baseline cohorts.

Reproduce with `python -B coverage_diagnostic.py` from this directory.
