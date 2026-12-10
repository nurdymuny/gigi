# Result: H3 confirmed on the sealed fresh test set

Bee Rosa Davis · 9 December 2026 · Scored once, against
[`REGISTRATION-HOLDOUT-CONFIRMATION.md`](REGISTRATION-HOLDOUT-CONFIRMATION.md) (c0a8c6c6), with the corrections and
safeguards of [`CORRECTION-2026-12-09.md`](CORRECTION-2026-12-09.md). Receipt:
`research/geometric_ranker_20261208/confirm-holdout-result.json`.

## Verdict

**H3-confirm: supported.** On the 4,096 fresh test molecules, weighting fragments by how likely they are to form
raises MRR@25 from **0.491 to 0.626**.
- The gain is **+0.135**, with a one-sided 97.5% bound of **+0.126** (paired query bootstrap, 10,000 resamples, seed
  20261209).
- **1,674 queries improved and 348 worsened**; 2,074 were tied.

| | queries | M0 (uniform) | M5 (likely fragments) |
| --- | ---: | ---: | ---: |
| all test queries (the registered test) | 4,096 | 0.491 | **0.626** |
| registered subset: at least one usable spectrum | 3,846 | 0.522 | 0.667 |
| stricter: a usable spectrum and the truth among the candidates | 3,824 | 0.525 | 0.670 |
| size-matched control (candidates within 10% of the truth's fragment count) | 4,096 | 0.612 | 0.717 |

- **Queries counted as 0 in every row above.** 250 queries have no usable spectrum, and 34 do not have the true
  molecule among their candidates.
- **The size-bias control holds.** Among candidates of the true molecule's size the gain is +0.106, so the weighting
  does not win by favouring big or small molecules.

## Against development

| | M0 | M5 | gain (97.5% bound) | improved / worsened |
| --- | ---: | ---: | ---: | --- |
| development, F3 inputs, √I (`lf-result-sqrtI.json`) | 0.369 | 0.470 | +0.101 (+0.085) | 409 / 134 |
| development, confirmation inputs (C3) | 0.476 | 0.604 | +0.128 (+0.111) | 508 / 123 |
| **fresh test (this result)** | **0.491** | **0.626** | **+0.135 (+0.126)** | **1,674 / 348** |

The test result is in line with development under the same inputs. The label-blind descriptives committed before
scoring (`holdout-descriptives.json`) had shown the two sets alike in spectra, adducts, precursors, weight profiles
and candidate counts.

## How the look was kept to one

- **Before the build.** A pre-flight check read no reserved data:
  - local and remote branch heads equal;
  - the model pin matched, and the gates passed;
  - γ = 0.5;
  - all 4,096 keys resolve through the identity map, and none overlaps development.
- **After the build.**
  - The inputs were hashed, committed and pushed (fdbb6736).
  - The label-blind descriptives ran (plan and script committed at 73fa343d, before the build output existed).
- **Scoring.** It ran once into a fresh directory, and refuses to run if any pinned hash has changed. The report ran
  once, straight after.
- **Hashes.** The receipt records the pins it was scored under (model `96ae807e…`, inputs `675e3099…`).

## What this does and does not show

- **It shows** that formation-weighted exact transport ranks the correct molecule higher on molecules no part of the
  method saw. Under the registered rule, that is a confirmed result.
- **It does not show** a competition score. This is MRR@25 within this project's candidate rule, on the training
  data's reserved identities, not the CASMI 2026 leaderboard.
- **Deviation.** The duplicate audit read the peaks of reserved rows before the gates passed (a deviation from C4).
  Its one effect on inputs is exclusion by exact-peak equality: 2 development rows, and here 381 test rows by the
  same rule. It is disclosed in the correction note.
- **Still open.** The 2,048 fresh validation molecules stay sealed. H2 and H1 still need their √I reruns.
