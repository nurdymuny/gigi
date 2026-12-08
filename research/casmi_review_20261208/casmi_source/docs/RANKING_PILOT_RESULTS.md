# Real-data CASMI ranking pilot

This local holdout does not establish an improvement from Voracity over the baseline selected on validation.

On 512 held-out molecules, Voracity MRR@25 was **0.832523**, compared with **0.839184** for `elastic_0.0001`. The paired difference was **-0.006661**, with a 95% molecule-bootstrap interval **[-0.015801, +0.001809]**.

MRR gives one point for a correct first choice, one-half for a correct second choice, and zero when the answer is absent from the first 25. Each molecule gets equal weight. Candidate-generation misses stay in the denominator.

## Scope

This is a controlled local experiment on real competition training spectra using a published fold-excluded FPNet encoder. FPNet supplies chemical predictions; GIGI selects and combines candidate evidence using Voracity. It is not the complete Fox ensemble or an official Kaggle/leaderboard result. The encoder excludes positive labeled spectra of these identities according to its published split; their catalog fingerprints may have been used as negative candidates. The split is molecule-disjoint, not scaffold-disjoint. Historical training execution was not independently reconstructed.

## Data and controls

- Re-keyed 275,810 published structures using the official scoring identity; 0 held-out alias rows crossed the pretraining boundary.
- Frozen molecule counts: 512 training, 256 validation, 512 final test.
- Audited 2,539,608 source spectra. Of 10,728 selected spectra, 50 exact cross-identity copies were excluded from inputs. No scored molecule was dropped.
- Candidate recall: 99.02%; median candidates per test molecule: 104.5. Test molecules with no remaining spectra: 0.
- Learned ranking used 3890 pairs from 503 training molecules, with 30 active shared evidence columns.
- Candidate windows use measured precursor/adduct data; no answer insertion or true-mass oracle.
- All learned methods use the same molecules, hard negatives and candidate features. The dense baselines and sparse selectors have different capacities, which is intentional and disclosed.
- Validation selected the comparator and hyperparameters before final test scoring. The frozen selection and per-molecule scores are archived.

## Every declared method

| Method/configuration | MRR@25 | Top 1 | Top 5 | Top 25 |
|---|---:|---:|---:|---:|
| `single_0` | 0.819516 | 71.88% | 94.53% | 98.05% |
| `single_1` | 0.703700 | 58.20% | 85.74% | 92.97% |
| `single_2` | 0.798843 | 69.14% | 93.16% | 97.66% |
| `single_3` | 0.821024 | 72.27% | 94.73% | 97.46% |
| `single_4` | 0.110516 | 5.08% | 14.45% | 43.95% |
| `single_5` | 0.198360 | 11.13% | 29.88% | 60.16% |
| `single_6` | 0.180236 | 8.98% | 27.15% | 60.74% |
| `single_7` | 0.640753 | 51.95% | 79.30% | 94.14% |
| `fpnet_mean` | 0.819516 | 71.88% | 94.53% | 98.05% |
| `fpnet_merged` | 0.821024 | 72.27% | 94.73% | 97.46% |
| `uniform_random` | 0.108982 | 5.86% | 14.65% | 38.67% |
| `rank_fusion` | 0.678941 | 50.98% | 91.99% | 97.85% |
| `forward` | 0.840053 | 75.20% | 94.73% | 97.66% |
| `forward_swap` | 0.832523 | 74.02% | 94.92% | 97.85% |
| `backward` | 0.842505 | 75.78% | 94.73% | 97.46% |
| `hybrid` | 0.840053 | 75.20% | 94.73% | 97.66% |
| `v2` | 0.832523 | 74.02% | 94.92% | 97.85% |
| `v2_no_context` | 0.838272 | 75.00% | 95.12% | 97.66% |
| `ridge_0.001` | 0.835783 | 74.61% | 95.12% | 98.05% |
| `ridge_0.1` | 0.838078 | 75.00% | 95.12% | 98.05% |
| `ridge_10.0` | 0.841761 | 75.59% | 95.31% | 97.85% |
| `elastic_0.0001` | 0.839184 | 75.20% | 94.92% | 97.85% |
| `elastic_0.001` | 0.843482 | 75.98% | 95.12% | 98.05% |
| `elastic_0.01` | 0.101823 | 5.08% | 14.26% | 39.06% |
| `lambdarank_7` | 0.816022 | 72.46% | 93.36% | 96.48% |
| `lambdarank_15` | 0.797251 | 69.34% | 91.99% | 96.68% |
| `lambdarank_31` | 0.789962 | 69.53% | 91.21% | 96.48% |
| `shuffled_labels_ridge` | 0.268687 | 17.38% | 38.67% | 63.09% |

## Native optimizer and ablations

Sparse methods use a four-feature budget. Lower pairwise least-squares training loss is not a guarantee of better held-out ranking.

| Method | Training loss | Backward status | Selected original feature indices |
|---|---:|---|---|
| `forward` | 149.006900031 | `not_requested` | [0, 3, 21, 31] |
| `forward_swap` | 148.244626847 | `not_requested` | [3, 28, 29, 31] |
| `backward` | 149.164895010 | `eligible_completed` | [0, 7, 21, 27] |
| `hybrid` | 149.006900031 | `eligible_completed` | [0, 3, 21, 31] |
| `v2` | 148.244626847 | `eligible_completed` | [3, 28, 29, 31] |

Selected Voracity features:

- `fp_merged`: coefficient +13.313946 in the training-normalized frame.
- `soft_tanimoto_multiple_spectra`: coefficient +1.31921275 in the training-normalized frame.
- `element_agreement_multiple_spectra`: coefficient -1.59008476 in the training-normalized frame.
- `fragment_coverage_multiple_spectra`: coefficient +7.3360626 in the training-normalized frame.

| Voracity minus ablation | MRR difference | 95% paired interval |
|---|---:|---|
| `forward` | -0.007530 | [-0.015206, -0.000070] |
| `forward_swap` | +0.000000 | [+0.000000, +0.000000] |
| `hybrid` | -0.007530 | [-0.015206, -0.000070] |
| `v2_no_context` | -0.005749 | [-0.011300, -0.001255] |

Planted live-engine tests fail when backward search, swaps or forward retention are disabled. Source-removal tests catch identity, weighting, context, measured-mass and scoring defects. A separate end-to-end mutation leaks test features into normalization; changing those test features then breaks the training-invariance assertion. These controls establish test sensitivity; they do not require a real-data ablation to lose.

In this run the backward route completed 26 QR deletions and was eligible. Its training loss was 149.164895 versus 149.006900 for forward search, so the fixed rule retained the forward solution. Two swaps lowered that loss to 148.244627, but test MRR fell from 0.840053 to 0.832523. The numerical optimizer did what it was specified to do; better training fit did not produce better held-out rankings. Backward alone scored 0.842505, but choosing it after seeing the test would change the registered method. It is retained as an ablation, not relabeled as the primary result.

The shuffled-reranker-label diagnostic scored 0.268687, above uniform ordering at 0.108982 and far below the trained comparator. It destroys the new reranker labels, not the chemical information already learned by the frozen FPNet encoder; the selected hard-negative candidate groups also remain informative. It is therefore not an end-to-end chance-level null or a certificate of no leakage. The audit checked training/validation/test membership, exact measured copies, absence of truth fields from numerical feature construction, and invariance of fitted parameters to test-feature perturbations. The stated limitations on historical pretraining remain.

## Reproduce and interpret

See [the frozen protocol](FOLD_SAFE_PROTOCOL.md), [complete reproduction instructions](REPRODUCING_PILOT.md), [source terms](../THIRD_PARTY_NOTICES.md), and the machine-readable files in `evidence/ranking-pilot-v1`.

Only the local cohort and this feature/model setup are tested. The catalog is known in advance; missing structures cannot be recovered. Neither closed-catalog identification nor an optimizer matching its reference establishes new chemistry or universal superiority over greedy search. The full public Fox ensemble remains a separate reproduction task requiring an appropriate independent evaluation set.
