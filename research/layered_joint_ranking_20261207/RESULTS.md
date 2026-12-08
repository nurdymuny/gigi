# Full layered fingerprint ranking: executed results

7 December 2026. These are five-fold results on the same 1,280 previously opened development molecules, not a fresh holdout or Kaggle submission.

| Pipeline | MRR@25 | Top-1 molecules |
|---|---:|---:|
| Frozen B0 | 0.855370717 | 994 / 1280 |
| Common rich baseline | 0.864901967 | 1017 / 1280 |
| Joint greedy | 0.864069563 | 1015 / 1280 |
| Joint Voracity | 0.864069563 | 1015 / 1280 |
| Joint MILP | 0.865774362 | 1018 / 1280 |
| Separable control | 0.865383737 | 1017 / 1280 |
| All relationships removed | 0.865318633 | 1017 / 1280 |

## Predeclared comparisons

| Voracity compared with | Mean MRR difference | Paired descriptive 95% interval |
|---|---:|---:|
| Common rich baseline (primary) | -0.000832403 | [-0.002148438, +0.000130208] |
| Joint greedy | +0.000000000 | [+0.000000000, +0.000000000] |
| Joint MILP | -0.001704799 | [-0.004557385, +0.000802014] |
| Separable control | -0.001314174 | [-0.003906552, +0.001042178] |
| All relationships removed | -0.001249070 | [-0.003898391, +0.001172387] |

![Paired Voracity comparisons](ranking-comparisons.png)

- Representation gate: **not passed**.
- Relationship attribution gate: **not passed**.
- Voracity search advantage gate: **not passed**.

The intervals use 2,000 paired molecule bootstrap samples with the frozen seed. They are conditional on fitted models and do not undo repeated use of this development cohort.

## What reached ranking

All 451,872 cached spectrum-candidate graph cells and all 165,444 candidate entries were retained and checked. 819 queries had compatible measured spectrum pairs; 741 had every candidate certified and therefore an active added joint score.

There were 92,971 attempted candidate problems, 92,893 certified, and 78 unresolved. Of the unresolved cases, 9 were explicit numerical refusals. After the first unresolved candidate, remaining new solves in that query were skipped, but its candidates and original graph checks were retained.

The added scalar is zero for every candidate and method in an unavailable query. Common rich features remain; their coefficients are refitted, so this is not an exact common-prediction fallback. The 340 queries without original graph evidence retain exact B0.

## Search versus ranking

Across certified attempted candidate problems, Voracity improved the joint objective over greedy in 23,453 / 92,893. Within the queries whose added score actually reached ranking, it improved 21,456 / 87,779 candidate assignments, spread across 671 queries.

In that ranking-available subset, greedy matched the numerical MILP optimum in 61,640 candidate problems; Voracity did so in 77,038. Agreement uses the declared 1e-8 objective tolerance. Better assignment objectives are not automatically better molecule ranks.

The cross-spectrum relationships enter the full node decision problem before scalar readout. The new channel never uses the old 14 summaries. It nevertheless remains one fixed joint-energy feature appended to the common 38 features, rather than a learned tensor representation.

## Verification and limits

The combined suite passed 88 tests. All 57 isolated source mutations were caught, including removal of relationships, pair moves, shared masking, rank input, and certificate safeguards. These controls prove the mechanisms are exercised; they do not prove a real-data benefit.

The independent joint auditor scanned every saved candidate receipt and replayed 96 assignments on the unchanged label-blind sample. Maximum score discrepancy was 5.55e-17. The ranking auditor replayed 120 score vectors, verified 30 inner choices and recomputed 15 paired comparisons. The common rich baseline's choices and reciprocal ranks matched all five archived folds exactly.

Byte-exact ranking replay requires the declared two-thread BLAS setup before NumPy initialization. The original auditor loaded NumPy first and used 16 threads, producing differences up to 3.55e-15 with no reciprocal-rank changes. Corrected startup restores exact replay without refitting or relaxing a tolerance. The preserved old auditor still fails; see [the replay regression receipt](evidence/audit-replay-regression.json).

The fixed persistence/energy couplings are modeling assumptions, not measured ion trajectories. Collision energy is not time. The same evidence and objective are supplied to all searches. Greedy and Voracity share a 100,000-trial cap; MILP uses a separate 2-second cooperative solve budget and 100,000-node cap. These are not equal CPU budgets or a speed benchmark.

Pre-ranking certificate contradictions, the analytic tie correction and their controls are documented in [CERTIFICATION_INCIDENT.md](CERTIFICATION_INCIDENT.md). No acceptance tolerance was relaxed. Numerical certificates are not exact-arithmetic proofs.

The fresh holdout remains sealed. No Kaggle notebook or submission was changed. See [README.md](README.md) for the method and exact replay commands, and [evidence/manifest.json](evidence/manifest.json) for aggregate receipts and hashes.
