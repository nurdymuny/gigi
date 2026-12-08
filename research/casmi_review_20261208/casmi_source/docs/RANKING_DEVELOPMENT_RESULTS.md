# Ranking-aware Voracity: five-fold development results

**Headline: no ranking advantage over greedy in this frozen development run.** Selected folded Voracity and folded forward have identical per-molecule reciprocal ranks within each access order.

All 1280 previously opened molecules receive one out-of-fold prediction per method. This is development evidence. The fresh 4096-test and 2048-validation reservation remains sealed.

The current cross-fitted eight-feature baseline has outer MRR@25 **0.85537072**. Every correction starts from the same stronger baseline in its fold.

Gradient-priority V2 selects zero correction in 5/5 folds; fixed hash-order V2 does so in 3/5. These are validation choices. A tie caused by selecting the baseline is not evidence that the nonzero algorithms are equivalent.

## Frozen comparison

Five outer folds, the existing 205-query inner validation split per fold, correction penalties 0.1/1.0 plus zero correction, sparse budget 2, four scheduled blocks and a maximum 12-coordinate working window. Each path has at most 192 support fits per window; V2 pays for and retains its scheduled greedy reference. The dense model uses the union of the same four blocks at greater coefficient capacity.

Raw and folded methods share measured scales, grouped feature access and block order. Folded coefficients can cover two original bits; raw-bit footprints are recorded separately. Each model visits about 40 coordinates of the 10226-coordinate catalog. Retaining the rest in a catalog does not mean this run searched them.

Models are selected only by inner-validation MRR. Ties prefer zero correction, then stronger regularization. The additional if-possible rule selects folded only for a strict inner-validation improvement over raw. Outer results never choose a model.

## Gradient block order

| Method | Raw MRR | Folded MRR | If-possible MRR |
|---|---:|---:|---:|
| Ranking forward | 0.85537072 | 0.85537072 | 0.85537072 |
| Forward + swaps | 0.85537072 | 0.85537072 | 0.85537072 |
| Ranking Voracity | 0.85537072 | 0.85537072 | 0.85537072 |
| Dense listwise reference | 0.85349712 | 0.85349712 | 0.85349712 |

| Paired contrast | Difference | Descriptive 95% interval |
|---|---:|---:|
| gradient_folded_v2 minus gradient_folded_forward | +0.00000000 | [+0.00000000, +0.00000000] |
| gradient_folded_forward minus gradient_raw_forward | +0.00000000 | [+0.00000000, +0.00000000] |
| gradient_folded_v2 minus gradient_folded_forward_swap | +0.00000000 | [+0.00000000, +0.00000000] |
| gradient_if_possible_v2 minus gradient_if_possible_forward | +0.00000000 | [+0.00000000, +0.00000000] |
| gradient_if_possible_v2 minus strong_baseline | +0.00000000 | [+0.00000000, +0.00000000] |
| gradient_folded_v2 minus gradient_folded_dense | +0.00187360 | [-0.00126634, +0.00506471] |

| Method | Raw zero corrections / 5 | Folded zero corrections / 5 | Fold chosen / 5 |
|---|---:|---:|---:|
| forward | 5 | 5 | 0 |
| forward_swap | 5 | 5 | 0 |
| v2 | 5 | 5 | 0 |
| dense | 2 | 2 | 0 |

Raw V2: 10 nonzero inner candidate runs; the final candidate retained the scheduled greedy result in 10. Visited-coordinate range 39–40. Selected outer penalties/zero: {'None': 5}.

At the same penalty, V2 lowers training loss relative to forward in 0/10 inner candidates; validation MRR is higher in 0 and lower in 0.

Folded V2: 10 nonzero inner candidate runs; the final candidate retained the scheduled greedy result in 10. Visited-coordinate range 39–40. Selected outer penalties/zero: {'None': 5}.

At the same penalty, V2 lowers training loss relative to forward in 0/10 inner candidates; validation MRR is higher in 0 and lower in 0.

The visited blocks expose 1–2 explicit contrast coordinates per inner candidate. Across the ten inner candidate fits, V2 selects 0 contrast coefficients in total; across selected nonzero outer fits, it selects 0. A shared pair coordinate is not counted as a contrast.

## Hash block order

| Method | Raw MRR | Folded MRR | If-possible MRR |
|---|---:|---:|---:|
| Ranking forward | 0.85514192 | 0.85514192 | 0.85514192 |
| Forward + swaps | 0.85514192 | 0.85514192 | 0.85514192 |
| Ranking Voracity | 0.85514192 | 0.85514192 | 0.85514192 |
| Dense listwise reference | 0.85245421 | 0.85245421 | 0.85245421 |

| Paired contrast | Difference | Descriptive 95% interval |
|---|---:|---:|
| hash_folded_v2 minus hash_folded_forward | +0.00000000 | [+0.00000000, +0.00000000] |
| hash_folded_forward minus hash_raw_forward | +0.00000000 | [+0.00000000, +0.00000000] |
| hash_folded_v2 minus hash_folded_forward_swap | +0.00000000 | [+0.00000000, +0.00000000] |
| hash_if_possible_v2 minus hash_if_possible_forward | +0.00000000 | [+0.00000000, +0.00000000] |
| hash_if_possible_v2 minus strong_baseline | -0.00022879 | [-0.00128906, +0.00075893] |
| hash_folded_v2 minus hash_folded_dense | +0.00268771 | [-0.00090733, +0.00659710] |

| Method | Raw zero corrections / 5 | Folded zero corrections / 5 | Fold chosen / 5 |
|---|---:|---:|---:|
| forward | 3 | 3 | 0 |
| forward_swap | 3 | 3 | 0 |
| v2 | 3 | 3 | 0 |
| dense | 1 | 1 | 0 |

Raw V2: 10 nonzero inner candidate runs; the final candidate retained the scheduled greedy result in 9. Visited-coordinate range 40–40. Selected outer penalties/zero: {'None': 3, '1.0': 2}.

At the same penalty, V2 lowers training loss relative to forward in 1/10 inner candidates; validation MRR is higher in 1 and lower in 0.

Folded V2: 10 nonzero inner candidate runs; the final candidate retained the scheduled greedy result in 9. Visited-coordinate range 40–40. Selected outer penalties/zero: {'None': 3, '1.0': 2}.

At the same penalty, V2 lowers training loss relative to forward in 1/10 inner candidates; validation MRR is higher in 1 and lower in 0.

The visited blocks expose 0–2 explicit contrast coordinates per inner candidate. Across the ten inner candidate fits, V2 selects 0 contrast coefficients in total; across selected nonzero outer fits, it selects 0. A shared pair coordinate is not counted as a contrast.

## What this does and does not establish

Folded Voracity minus folded forward isolates the search comparison within the same representation, baseline and access policy. Folded forward minus raw forward measures the representation change under the fixed coefficient budget. The if-possible comparisons include inner model selection. The dense reference has greater capacity.

The gradient order is informed by training gradients; the fixed hash order changes that access preference while retaining training-learned groups. Agreement across orders is useful sensitivity evidence, not proof of neutrality. Different orders may expose different portions of the catalog. This run does not evaluate all 10226 features jointly or every cross-block combination.

A penalty at 0.1 or 1.0 is at a boundary of this deliberately small grid. Zero correction is offered explicitly. A rejection of nonzero corrections is a model-selection result, not a broken mechanism. The greedy safeguard is for a fixed training objective and policy, not an unseen-MRR guarantee.

The baseline, access policy and model selection differ from older least-squares experiments. Differences from those archived numbers cannot be attributed solely to the new objective. The original engineering table with only 32 external queries is not the accuracy comparator.

Intervals resample molecules 2000 times (seed 628431), conditioning on these fitted models. They omit full refitting uncertainty, repeated-partition variation, adaptive development and multiplicity adjustment. No fresh-test, leaderboard, novelty or speed claim follows.

## Audit and controls

- Replayed 186 nonzero models and all zero corrections without fitting new coefficients.
- Rebuilt 10 catalogs from their allowed training data and replayed 40 baseline provenance records.
- Maximum absolute saved-objective discrepancy: 2.22e-16. All saved molecule scores and paired intervals reproduced.
- Verified 44 V2 reference retentions, shared access, work limits, model choices and complete out-of-fold coverage.
- Verified 20 raw/folded dense fits describe the same model within their numerical stationarity bounds; complete paired coordinates and L2 regularization make this an orthogonal change of basis.
- All 76 repository tests pass. Seven study-source and five numerical-solver removal checks fail and pass after restoration; the 19 prior ranking checks remain tied to unchanged verified implementation hashes.
- The first attempt stopped on numerical refusals. All five folds restarted under the documented solver amendment: the same objective, independently checked stationarity and Newton refinement when needed. Original sources, the completed first fold and refusal logs are retained; results are not mixed across attempts.
- Fresh identities have zero overlap with the development cohort and remain unopened.

## Reproduction

Read [the frozen protocol](RANKING_DEVELOPMENT_PROTOCOL.md), [numerical amendment](RANKING_SOLVER_AMENDMENT.md) and [reproduction guide](RANKING_DEVELOPMENT_REPRODUCTION.md). Complete evidence, exact choices, source hashes and molecule-level scores are in `evidence/ranking-development-v2/`. The incomplete initial attempt is in `evidence/ranking-development/`. The implementation remains the Python reference; this study does not deploy a native engine change.
