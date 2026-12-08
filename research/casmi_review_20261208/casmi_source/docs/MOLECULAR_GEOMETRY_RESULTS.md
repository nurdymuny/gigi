# Herald/Prism-inspired molecular geometry: development results

**Headline: the shared geometry is implemented and passes its mechanism controls; this development run establishes no Voracity advantage over greedy.** Read the paired intervals below for the representation comparison.

A learned alignment and low-rank metric now sit above the unchanged FPNet output cache. Greedy and actual ranking Voracity receive exactly the same representation within each comparison. All 1280 opened molecules are scored once across five folds; the fresh holdout remains sealed.

The unchanged stronger baseline scores **0.85537072 MRR@25**. The representation contrast is learned forward versus fixed forward; the search contrast is learned Voracity versus learned forward. These are different questions.

| Method | Fixed representation | Learned representation | Inner-selected representation |
|---|---:|---:|---:|
| Forward | 0.85540722 | 0.85486277 | 0.85486277 |
| Forward + swaps | 0.85540722 | 0.85486277 | 0.85486277 |
| Voracity V2 | 0.85540722 | 0.85486277 | 0.85486277 |
| Dense listwise reference | 0.85455097 | 0.85628239 | 0.85598640 |

| Paired contrast | MRR difference | Descriptive 95% interval |
|---|---:|---:|
| learned_forward minus fixed_forward | -0.00054445 | [-0.00415056, +0.00278168] |
| learned_v2 minus learned_forward | +0.00000000 | [+0.00000000, +0.00000000] |
| learned_v2 minus learned_forward_swap | +0.00000000 | [+0.00000000, +0.00000000] |
| if_possible_v2 minus strong_baseline | -0.00050795 | [-0.00412960, +0.00300933] |
| if_possible_v2 minus if_possible_forward | +0.00000000 | [+0.00000000, +0.00000000] |
| learned_v2 minus learned_dense | -0.00141962 | [-0.00495795, +0.00214321] |

The learned dense reference has a descriptive difference of +0.00091167 versus the stronger baseline, with interval [-0.00232376, +0.00412790]. This additional contrast was computed after the frozen run to interpret its table entry; it is not a newly declared primary endpoint or a reason to select that model.

| Method | Fixed zero corrections / 5 | Learned zero corrections / 5 | Learned chosen / 5 |
|---|---:|---:|---:|
| forward | 2 | 1 | 4 |
| forward_swap | 2 | 1 | 4 |
| v2 | 2 | 1 | 4 |
| dense | 2 | 1 | 2 |

## What was built

The input builder accounts for 8074 individual spectral views and all 9798 cached outputs, including polarity-specific merged views. It makes no new encoder calls. A fixed, label-independent sparse signed sketch maps every source bit into 64 coordinates. This compression is lossy.

Training matches learn a query-to-candidate alignment. Positive residual covariance and repeated-view covariance define the regularized denominator of a generalized eigenproblem; hard-negative residual scatter defines its numerator. Eight learned axes give a low-rank positive-semidefinite distance. This is a concrete metric-learning construction, not a claim that the implementation establishes a full Riemannian manifold.

Eight ordinary distance-energy coordinates and eight reliability-adjusted coordinates remain separate. The control uses the first eight fixed sketch axes, zero alignment, and the same two blocks. Both representations are centered per query and scaled using allowed training molecules. All 16 coordinates are searched; no selector-specific screen is used.

The trained ranker can assign signed weights to these coordinates. Its final score is therefore not itself constrained to be a metric distance. The repeated-view term treats variation as a regularizer while retaining both evidence blocks; it does not prove that every view difference is nuisance.

## Search diagnostics

- Fixed V2 lowered training loss relative to forward in 0/10 inner candidates; validation MRR was higher in 0 and lower in 0.
- Fixed V2 executed 140 backward steps, 80 group trials and 79 accepted swap iterations across those candidates. It selected 7 ordinary and 13 contextual coefficients in total.
- Learned V2 lowered training loss relative to forward in 0/10 inner candidates; validation MRR was higher in 0 and lower in 0.
- Learned V2 executed 140 backward steps, 80 group trials and 85 accepted swap iterations across those candidates. It selected 7 ordinary and 13 contextual coefficients in total.

Swap counts include improvements within trial paths started from different supports; they are not counts of improvements over the final greedy answer. The training-loss comparisons above measure that separate question.

## Evaluation boundaries

Geometry, alignment, scales and hard negatives are learned separately inside each inner-fit and outer-training stage. The stronger baseline reuses unchanged, provenance-checked cross-fitted models. Correction penalties are 0.1/1.0 plus zero. Ties prefer zero, then stronger regularization. Representation selection uses inner validation only; ties prefer fixed.

Sparse methods have two coefficients and at most 256 support fits. Dense has 16 coefficients and is a higher-capacity reference. The study evaluates this one frozen geometry configuration and projection seed, not all metric learners or all 10226-bit directions. A representation gain belongs to the representation; an additional Voracity gain must be measured against greedy using the same geometry.

The fixed control takes eight sketch axes; the learned head can combine all 64 sketch coordinates into eight axes. The representation contrast therefore includes subspace construction, alignment and metric scaling together. It does not isolate a curvature effect or establish superiority over other learned representations.

Two queries have no usable encoder views and no candidates. They stay in the scored cohort, contribute zero reciprocal rank and receive no geometric correction. Single-view queries have no measured repeated-view variation; an empirical variance of zero is not evidence of certainty.

The 2000-draw paired intervals condition on these fitted development models. They do not include all refitting, adaptive-development or multiple-comparison uncertainty. No fresh-test, leaderboard, novelty, causal or speed claim is made. The implementation is a Python reference; no native GIGI deployment occurs.

## Verification

- All 86 repository tests pass. Nine geometry-removal controls fail their intended assertions, with intact/restored passes. Earlier ranking and solver controls remain tied to unchanged sources.
- Rebuilt 10 learned heads and replayed 108 nonzero ranking fits without optimizing new ranking coefficients.
- Verified 108 actual selector-input hashes. Maximum objective discrepancy: 2.22e-16; maximum discrepancy from an independent distance-block formula: 3.55e-14.
- Reproduced all scores, choices and paired intervals. Checked the original encoder-cache hash and fresh-reservation boundary.

## Reproduction

Read [the frozen protocol](MOLECULAR_GEOMETRY_PROTOCOL.md) and [complete reproduction instructions](MOLECULAR_GEOMETRY_REPRODUCTION.md). Exact heads, scatters, scales, coefficients, choices, scores and hashes are under `evidence/molecular-geometry/`. Raw arrays remain in the local AppData cache.
