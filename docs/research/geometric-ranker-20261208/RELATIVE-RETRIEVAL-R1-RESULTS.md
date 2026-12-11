# R1: measured relative retrieval passes the registered gate

Bee Rosa Davis · 11 December 2026

The original-source Mac oracle resolves the evaluation blocker. With the same frozen measured-spectrum retrievals, the primary predicted-logit method retrieves a qualifying relative in its top 25 for **63 of 250 queries**, compared with 17 for mass only and 7.1875 on average across the 32 frozen random rankings. Both registered primary contrasts have positive lower interval bounds.

This is a positive **relative-retrieval** result. It is not molecule identification, a Kaggle MRR result, a Voracity advantage, or proof that a chemical transformation is realizable. The calculation uses the frozen FPNet predictions and independent candidate scores, not a live GIGI endpoint or a new geometric search algorithm.

## Primary result, unchanged K = 25

| Method | Queries hit (out of 250) | Hit rate | 95% paired-query bootstrap interval | Rate among 85 oracle-feasible queries |
|---|---:|---:|---:|---:|
| Predicted logit, primary | 63 | 25.20% | 20.00–30.40% | 74.12% |
| Soft Tanimoto | 20 | 8.00% | 4.80–11.60% | 23.53% |
| Mass only | 17 | 6.80% | 4.00–10.00% | 20.00% |
| Random, mean of 32 frozen draws | 7.1875 | 2.875% | 1.650–4.288% | 8.46% |
| Exact random probability | 7.4257 expected | 2.970% | 1.778–4.368% | 8.74% |
| Mismatched query predictions | 6 | 2.40% | 0.80–4.40% | 7.06% |

The two registered primary differences, in percentage points, use **97.5%** two-sided percentile intervals:

- Predicted minus mass only: **+18.40**, interval **[12.80, 24.40]**.
- Predicted minus mean random: **+22.325**, interval **[16.8625, 27.975]**.

Both lower bounds exceed zero, so the registered gate passes. The descriptive predicted-minus-soft-Tanimoto difference is +17.2 points [12.0, 22.4]; predicted-minus-mismatched is +22.8 [17.6, 28.0], with 95% intervals. No method, K, seed, threshold or interval rule was changed after seeing results.

The common measured pools contained at least one oracle-relative for **85/85** feasible queries. Predicted-logit top-25 mean parent recall, averaged over those 85 queries, was **64.74%**. The remaining 165 queries stay in the all-query denominator; none was discarded for lacking an oracle-relative. Results at all registered K values (1, 5, 25, 100) are in the complete aggregate JSON below.

## Provenance and controls

The [separate evaluator adapter](RELATIVE-RETRIEVAL-ORACLE-ADAPTER.md) was committed and pushed as `bf02a361a35079bbbf31cfbc10f9c814dda7f730` **before scoring**. The earlier [83-versus-85 failure](RELATIVE-RETRIEVAL-R1-STATUS.md) and its reconstruction evaluator remain intact.

- Oracle SHA-256: `87fd19f4bcdb5fc3dd312b2637596d9b4fe83786141b75ce60785d66b378501c`.
- Freeze SHA-256: `b5547465a08b883a2c476018f022ba1af831dd83f0f313958488949ac8cc5176`.
- Frozen retrieval SHA-256: `d3609202eded2fdca25cabf4c1ac52e99686fb83bae4e975cad4689a5a358c00`.
- Result SHA-256: `2644a5ba6fba00de7fda730b2adf4cdf9b5232df756487bf1c1153907cdca68a`.

All 250 official identities match the pinned Tier 0 mapping and canonicalized truth catalog structures. All source identities belong to the excluded NP fold; 16 source keys differ from their official tautomer-canonical keys, without an official-identity mismatch. Every relevant PID belongs to the permitted 248,439-row library. The artifact records 235 eligible queries and independently recounts 85 nonempty relevant sets. Its five asset hashes and the exact exporter/lattice Git blobs match. Its raw-source hash agrees with the existing December 7 download receipt; the raw training table was not reopened and the Mac oracle was not recomputed on Windows.

All **26 research tests passed**, and **13 source-removal controls failed by assertion**, including identity and provenance checks, parent exclusion, commit-before-score enforcement, frozen-directory protection, random averaging and interval adjustment. The old retrieval safeguards and export-selector tests also pass in this suite. This is the focused Python research suite, not a claim about the full Rust engine test suite.

Evaluation took **20.56 seconds** on Windows CPU. There was no new inference, fitting, retrieval, tuning or Kaggle action. The reserved holdout stayed sealed. A complete before/after file-hash inventory confirms the entire frozen run directory is unchanged. Per-query oracle sets and evaluation details remain private.

## Receipts

- [Complete aggregate results](../../../research/relative_retrieval_20261210/mac-oracle-results.json)
- [Evaluation receipt](../../../research/relative_retrieval_20261210/mac-oracle-evaluation-receipt.json)
- [Pre-score verification](../../../research/relative_retrieval_20261210/oracle-adapter-verification.json)
- [Synthetic control receipts](../../../research/relative_retrieval_20261210/oracle-adapter-controls.json)

The defensible finding is that measured spectra, through frozen encoder predictions, can retrieve structurally similar library parents under this registered oracle substantially better than mass alone or chance. Turning a useful parent into the correct molecule is a separate, untested step.
