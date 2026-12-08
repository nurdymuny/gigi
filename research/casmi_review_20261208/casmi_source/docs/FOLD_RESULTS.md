# Fold-if-possible: development results

**Headline: this v1 passed its mechanism checks but did not improve molecular ranking.** On variance-selected bits, folded greedy scored 0.82912956 MRR and folded Voracity 0.82908701, versus 0.82988436 for unchanged FPNet. Voracity with validation-controlled folding scored 0.82907154. The hash screen found no stable pairs and correctly retained raw coordinates. These are development results, not fresh-test results.

This study separates coordinate preparation from search. Both greedy and actual native Voracity receive the same transformed columns, coefficient budgets, training pairs, validation rules and listwise refit. Nothing here opens the fresh holdout.

## What was frozen

Four repetitions of five molecule folds on the already-opened 1280-molecule development cohort; two shared working-set rules (variance and hash), at most 64 bits, sparse budgets 1/2/4, and a zero-correction option. Penalties are 0.001, 0.01, 0.1, 1, 10 and 100. All choices use inner validation. Raw methods were rerun under these same settings. Both protocols and source hashes were recorded before fitting.

The coordinate map retains both shared and contrast directions. Stable pairs must agree across two training halves. The exact candidate-row quotient separately preserves multiplicities, the individual-answer numerator and the inverse map to all original identities. The notebook-inspired graph certificate requires AP=PB and an observable constant within each cell.

## Ranking results

MRR@25, averaged across four out-of-fold predictions per molecule. Higher is better. “If possible” chooses folded only when its inner-validation MRR is strictly better; ties keep raw.

### Variance working set

| Method | Raw | Folded | If possible | Fold chosen / 20 |
|---|---:|---:|---:|---:|
| Greedy OLS | 0.82944652 | 0.82912956 | 0.82910906 | 6 |
| OLS + swaps | 0.82944652 | 0.82908701 | 0.82907154 | 7 |
| Native Voracity V2 | 0.82945156 | 0.82908701 | 0.82907154 | 7 |
| Dense correction | 0.82688963 | 0.82679664 | 0.82612783 | 10 |

Unchanged merged FPNet: **0.82988436**.

| Paired contrast | Difference | Descriptive 95% interval |
|---|---:|---:|
| folded_v2 minus folded_forward | -0.00004256 | [-0.00012505, -0.00000039] |
| folded_forward minus raw_forward | -0.00031696 | [-0.00100328, +0.00031242] |
| if_possible_v2 minus if_possible_forward | -0.00003752 | [-0.00011108, +0.00000000] |
| folded_v2 minus raw_v2 | -0.00036455 | [-0.00103518, +0.00026738] |
| if_possible_v2 minus fpnet_merged | -0.00081282 | [-0.00181086, +0.00006469] |
| folded_dense minus raw_dense | -0.00009299 | [-0.00143888, +0.00126554] |
| raw_forward minus fpnet_merged | -0.00043784 | [-0.00118921, +0.00016171] |
| raw_v2 minus fpnet_merged | -0.00043280 | [-0.00118739, +0.00016636] |
| folded_forward minus fpnet_merged | -0.00075480 | [-0.00158115, -0.00001251] |
| folded_v2 minus fpnet_merged | -0.00079735 | [-0.00161881, -0.00004942] |
| if_possible_forward minus fpnet_merged | -0.00077530 | [-0.00175188, +0.00009635] |

Stable paired directions: 4–13 pairs per full training fit; 0/20 fits used the unfurled identity map.

| Representation | V2 budget counts | Backward status, nonzero selected models | Selected branch | Accepted swaps |
|---|---|---|---|---:|
| raw | {0: 9, 1: 1, 2: 6, 4: 4} | {'eligible_completed': 11} | {'forward': 11} | 0 |
| folded | {0: 7, 2: 5, 4: 8} | {'eligible_completed': 13} | {'forward': 13} | 0 |

V2 support size and original-bit footprint for each full fit are retained in `diagnostics.json`; one folded coefficient may cover two raw bits. Zero-budget models deliberately use unchanged FPNet and do not use a selected native proposal.

Raw: greedy and V2 chose different budget/penalty settings in 1/20 fits; their full-training supports differed in 2/60 matched-budget proposals. Inner selection can therefore change final rankings even when the selected full-training V2 branch is forward.

Raw selected-model row savings range: 0.000750%–0.003081%. V2 covers more raw bits than fitted coefficients in 0/20 full fits. These figures describe representation and computational sharing, not measured runtime.

Folded: greedy and V2 chose different budget/penalty settings in 1/20 fits; their full-training supports differed in 1/60 matched-budget proposals. Inner selection can therefore change final rankings even when the selected full-training V2 branch is forward.

Folded selected-model row savings range: 0.000750%–0.003081%. V2 covers more raw bits than fitted coefficients in 11/20 full fits. These figures describe representation and computational sharing, not measured runtime.

### Hash working set

| Method | Raw | Folded | If possible | Fold chosen / 20 |
|---|---:|---:|---:|---:|
| Greedy OLS | 0.82937101 | 0.82937101 | 0.82937101 | 0 |
| OLS + swaps | 0.82935404 | 0.82935404 | 0.82935404 | 0 |
| Native Voracity V2 | 0.82935404 | 0.82935404 | 0.82935404 | 0 |
| Dense correction | 0.82891383 | 0.82891383 | 0.82891383 | 0 |

Unchanged merged FPNet: **0.82988436**.

| Paired contrast | Difference | Descriptive 95% interval |
|---|---:|---:|
| folded_v2 minus folded_forward | -0.00001697 | [-0.00041682, +0.00037009] |
| folded_forward minus raw_forward | +0.00000000 | [+0.00000000, +0.00000000] |
| if_possible_v2 minus if_possible_forward | -0.00001697 | [-0.00041682, +0.00037009] |
| folded_v2 minus raw_v2 | +0.00000000 | [+0.00000000, +0.00000000] |
| if_possible_v2 minus fpnet_merged | -0.00053032 | [-0.00175218, +0.00078537] |
| folded_dense minus raw_dense | +0.00000000 | [+0.00000000, +0.00000000] |
| raw_forward minus fpnet_merged | -0.00051335 | [-0.00160169, +0.00063950] |
| raw_v2 minus fpnet_merged | -0.00053032 | [-0.00175218, +0.00078537] |
| folded_forward minus fpnet_merged | -0.00051335 | [-0.00160169, +0.00063950] |
| folded_v2 minus fpnet_merged | -0.00053032 | [-0.00175218, +0.00078537] |
| if_possible_forward minus fpnet_merged | -0.00051335 | [-0.00160169, +0.00063950] |

Stable paired directions: 0–0 pairs per full training fit; 20/20 fits used the unfurled identity map.

| Representation | V2 budget counts | Backward status, nonzero selected models | Selected branch | Accepted swaps |
|---|---|---|---|---:|
| raw | {0: 3, 1: 6, 2: 3, 4: 8} | {'eligible_completed': 17} | {'forward': 17} | 0 |
| folded | {0: 3, 1: 6, 2: 3, 4: 8} | {'eligible_completed': 17} | {'forward': 17} | 0 |

V2 support size and original-bit footprint for each full fit are retained in `diagnostics.json`; one folded coefficient may cover two raw bits. Zero-budget models deliberately use unchanged FPNet and do not use a selected native proposal.

Raw: greedy and V2 chose different budget/penalty settings in 1/20 fits; their full-training supports differed in 0/60 matched-budget proposals. Inner selection can therefore change final rankings even when the selected full-training V2 branch is forward.

Raw selected-model row savings range: 0.000750%–0.003053%. V2 covers more raw bits than fitted coefficients in 0/20 full fits. These figures describe representation and computational sharing, not measured runtime.

Folded: greedy and V2 chose different budget/penalty settings in 1/20 fits; their full-training supports differed in 0/60 matched-budget proposals. Inner selection can therefore change final rankings even when the selected full-training V2 branch is forward.

Folded selected-model row savings range: 0.000750%–0.003053%. V2 covers more raw bits than fitted coefficients in 0/20 full fits. These figures describe representation and computational sharing, not measured runtime.

## Interpretation and limits

The comparison that isolates search is folded Voracity versus folded greedy. Folded versus raw greedy isolates representation preparation within this pipeline. A lower sparse least-squares training loss does not guarantee a better molecule rank: selection uses squared margins, then listwise coefficients are refitted. The method retains the greedy training-loss candidate; it has no theorem guaranteeing validation or test MRR dominance.

This is a bounded working-set experiment, not a joint search over all 10226 bits. The variance rule favors variable bits; the hash rule is a second declared sensitivity check. They do not establish performance under every screening rule. Sparse budgets match fitted coefficients, not raw-bit coverage. Rotation and per-coordinate regularization can change fitted models even though the transform preserves information.

The earlier eight-feature listwise reference scored 0.85621864 on these development folds. It is context, not a newly tuned comparator. The current results must also be judged against that stronger archived model, not only against unchanged FPNet. No fresh ranking benefit, novelty or speed advantage follows from passing the mechanism checks.

Intervals resample molecules after averaging their four predictions. They condition on fitted models and do not include all refitting, development or multiple-comparison uncertainty. The old test molecules are development data now. The fresh 4096-test and 2048-validation reservation is unchanged and unopened.

The exact row quotient groups only identical feature rows with identical baseline offsets. Selected-model row counts are in `diagnostics.json`; construction and certificate costs would need inclusion in any future speed comparison. Row savings alone are not a speed benchmark.

## Mechanism checks and audit

- All 39 repository tests pass. The initial missing-module red runs and final intact run are archived.
- Eight coordinate-removal/refusal checks fail their intended assertions, then pass after restoration. Two are distinct assertions against the same contrast-erasure mutation.
- Seven quotient/certificate source mutations fail: multiplicity, individual numerator, exact equality, inverse lift, weighted scaling, observable compatibility and equitability.
- On a learned contrast fixture, the live GIGI engine lowers one-coordinate residual loss from 0.9987767064 to 5.84e-31 for BOTH greedy and V2. Removing folding or its contrast breaks recovery. This is a planted numerical result, not a chemical accuracy result.
- Native backward, swap and retention-route ablations also break their planted gates. The backward-only route changes more than one path; isolated retention source tests remain in the prior 14 Rust controls, whose source hashes were rechecked here.
- The notebook graph test preserves the four-step walk count of 14, and refuses a query that distinguishes merged nodes.
- The completed audit verifies 40 outer reports, 240 native retention comparisons, 160 inner acceptance decisions, all receipt hashes, and zero overlap with fresh reserved identities.
- Real-input full-versus-quotient loss, gradient and inverse-lift parity is checked independently for both working-set rules. See `audit.json` for measured numerical errors.

## Reproduction and provenance

See [reproduction instructions](FOLD_REPRODUCTION.md), [frozen coordinate protocol](FOLD_PROTOCOL.md), and [query-certificate amendment](FOLD_QUERY_CERTIFICATE_AMENDMENT.md). Evidence is in `evidence/fold-experiment/`. The exact native requests/responses remain in the local cache, hash-bound by each report. No production engine code or service was changed.

The conceptual clarification came from [Bee’s graph-fold notebook](https://www.davisgeometric.com/notebook/good-will-hunting-graph-fold): preserve the requested observable, rather than assuming correlation alone makes a safe quotient.
