# R1: retrieval frozen; evaluation stopped on a changed oracle

Bee Rosa Davis · 10 December 2026

**11 December update:** this is the preserved failure record. The original-source Mac oracle was subsequently authenticated and evaluated through a separately committed adapter, without changing the frozen retrievals or this reconstruction evaluator. The registered gate passed; see the [result and receipts](RELATIVE-RETRIEVAL-R1-RESULTS.md). The chronology below describes the original stop.

**The measured retrieval ran. The registered performance comparison is not yet available.** The evaluator correctly stopped when its catalog-based reconstruction found 83 oracle-feasible queries instead of the original 85. I have not relaxed that check or computed a ranking verdict on the changed target set.

## Completed

- [Registration](REGISTRATION-RELATIVE-RETRIEVAL.md): `0ee0b65f`, before inference or evaluation.
- Tested implementation: `913c1ac5`, before the measured run. Fourteen tests pass and eleven deliberately broken safeguards fail by assertion; [receipts](../../../research/relative_retrieval_20261210/controls.json).
- Frozen fold-0 FPNet inference: 250 queries, 1,556 views, CPU, 89.16 seconds. No fitting. Predictions and view provenance are cached privately.
- Blind retrieval: all 250 queries, 248,439 allowed library structures, all 265 NP-fold identities excluded, no duplicate library keys, 274 distinct allowed mass shifts. Pools range from 2 to 11,080 PIDs, median 2,785.5; none is empty. Runtime 77.96 seconds.
- Predicted-logit, soft-Tanimoto, mass-only, 32 random rankings and the mismatched-query control share each query's exact pool and top-100 budget. Primary evaluation remains top 25.
- Frozen hashes pushed in `44b4b774` **before the evaluator read Tier 0 answers**. [Freeze receipt](../../../research/relative_retrieval_20261210/frozen-retrieval.json). Private freeze SHA-256: `b5547465a08b883a2c476018f022ba1af831dd83f0f313958488949ac8cc5176`.

The fresh reserved holdout remains sealed. No raw training table was opened in this run, no empirical weight was fitted, and no Kaggle action was taken. This is the Python reference gate, not a live GIGI endpoint run.

## Where evaluation stopped

| Oracle check | Original E2-i | Catalog-based replay |
| --- | ---: | ---: |
| Formula-eligible queries | 235 | 235 |
| Queries with at least one relevant relative | 85 | **83** |

The [replay receipt](../../../research/relative_retrieval_20261210/oracle-replay.json) is a failure receipt, not a retrieval result. The comparison uses a fixed definition of a relative: an allowed formula displacement and fingerprint Tanimoto at least 0.7.

The original E2-i script computes query fingerprints from the original `normalized_smiles` for each NP query. The Windows evaluator tried reconstructing them from a catalog structure with the same official canonical identity. That substitution did not reproduce the original aggregate. Canonical-identity agreement does not imply fingerprint equality. A tautomer or another representation difference could explain the mismatch, but the precise cause has not been established. The discrepancy is **not** evidence that two queries were lost during measured retrieval.

I must not replace the denominator with 83, lower the similarity threshold, or choose a query representation because it makes a favorable score. The retrieval outputs are already frozen; the missing piece is the original oracle, not another encoder run.

## Exact next artifact

On the Mac with the original E2-i inputs, use [the export helper](../../../research/relative_retrieval_20261210/export_oracle_on_mac.py). It reproduces the original query-SMILES rule and returns per-query relevant parent PIDs. It accepts no retrieval scores, does not train or rank, and requires the original 235/85 census. Its input selector was tested on a synthetic parquet, including mutations that remove the NP filter or replace the first source row. **The full helper has not been run on the Mac.**

From a checkout of `feat/blind-relative-retrieval`, repository root:

```bash
python research/relative_retrieval_20261210/export_oracle_on_mac.py \
  --home "$HOME/casmi26-data" \
  --out "$HOME/casmi26-data/np-relative-oracle.json"
```

Keep `np-relative-oracle.json` private. It contains query identities and library PIDs, not spectra. Transfer it privately to the Windows machine and report the printed SHA-256. The helper uses a dataset predicate to return only `enveda-np-examples` rows; the full training table is not materialized. Hashing the source file records provenance, without evaluating other query populations.

Before resuming, verify its identities against the Tier 0 mapping, its library and chemistry hashes, and its original-source provenance. Add a separately recorded evaluator adapter for that authoritative artifact; do not edit the frozen retrieval or pretend the original evaluator succeeded. The present `run.py evaluate` intentionally still refuses the mismatched reconstruction. Then score the **same frozen lists** against the original targets and apply the registered baselines, K values and intervals unchanged.

No conclusion about ranking quality follows yet. The useful result so far is that the measured-only pipeline is ready and that the target-consistency check caught a real discrepancy before it could become a misleading score.
