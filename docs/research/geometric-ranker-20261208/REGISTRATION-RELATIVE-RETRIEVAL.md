# R1: blind retrieval of natural-product relatives

Bee Rosa Davis · 10 December 2026 · Frozen before encoder inference or retrieval evaluation.

This is a retrieval feasibility test, not an NP-prior ranking test, a new geometry claim, a Voracity comparison or a Kaggle submission. The NP-prior experiment remains deferred until after 14 December. No fitting or tuning is permitted. The fresh reserved holdout remains sealed.

## Inputs and separation

Use the same 250 Tier 0 Enveda queries, exclusively from the measured `np_rows.parquet` export (SHA-256 `01a352f64dbfad1ae2d5bfe7e3c45b332cf2c82f41d23b1dcb43ca88c012874e`). Encoder input is restricted to measured columns and source row IDs. Query identity is opaque. Use the deployed B0 adapter, view policy and frozen fold-0 FPNet checkpoint; the NP fold was excluded from its training. Reuse the pinned asset manifest `e4f4624f3938ccd254bccab2f476f3fc136e2e942996097ac0392603074a0035`. No head is fitted or used.

Persist the per-view logits, element outputs, query/view binding, source/model hashes and device. Verify that binding before retrieval. Retrieval has no argument for query labels and refuses access to `np_lists.json`, raw `train.parquet`, reservation or holdout files. Evaluation runs separately, only after all retrieval outputs have been frozen and their hashes committed. It may then read the already-open Tier 0 labels, never the reserved holdout or raw train data.

Library: `src == 1` pool rows excluding all 265 identities in the fold-safe NP fold, exactly as E2-i (expected 248,439 rows). Use existing packed fingerprints and masses. Keep catalog PID as the retrieval unit to match E2-i; explicitly report any duplicate library keys and note that PID budgets need not equal distinct canonical-product budgets. Query labels do not determine exclusions. The split hash is `dd62549f81b9540890e0da17a06d0dcd216a2781b2c31687bd333445fe57d45e`.

## Common candidate pool and budgets

Use E2-i's twelve formula transformations in both signs, with one or two steps, deduplicating net formula vectors and excluding the zero vector. Use its elemental masses. For each retained measured row, convert precursor m/z using the pinned adduct table, including charge and molecule multiplicity. Unknown adducts, unknown polarity, contradictory adduct/polarity or invalid mass supply no mass hypothesis; record the reason. Do not repair using the known formula.

For every valid neutral mass hypothesis m and transformation mass delta, select library masses within inclusive 10 ppm of m-delta (tolerance scaled by m). Take the union, with no truth-based pruning. A query with no admissible mass or no pool stays in the 250-query denominator and is a miss. All methods rank exactly the same pool. Ties use ascending catalog PID. Return at most 100 PIDs; evaluate K = 1, 5, 25, 100, with **25 primary**.

## Fixed methods

1. **Predicted logit:** binary library fingerprint dotted with the mean merged-view fingerprint logits, matching B0's `fp_merged` algebra. Primary method.
2. **Soft Tanimoto:** library bits versus sigmoid of mean single-view logits, as in B0. Strong similarity baseline; no calibration.
3. **Mass only:** ascending minimum absolute ppm residual over admissible measured-mass/shift matches.
4. **Random:** 32 independent seeded permutations per query within that same pool (seeds 20261210 through 20261241, query index mixed into the seed). Average the query-level hits across repetitions. Also report the exact random hit probability given pool size and relevant count.
5. **Mismatched prediction control:** cyclically shift the complete query prediction vectors by one query in opaque sorted order, leaving each query's mass pool unchanged. Diagnostic, not a baseline trained to succeed.

The soft-Tanimoto result is reported even if it beats the primary method. No post-result method switching, K selection or new feature form in this run. “Greedy” and “Voracity” are not relevant labels for sorting these fixed independent candidate scores.

## Independent evaluator

After the freeze, read Tier 0 `np_lists.json` (hash `d6bbb34ce974f23d14523572e7dfa226c1809ce91f3159b92b8d35b6e38b5d10`). Map each truth to its verified catalog PID, check the official identity, and reconstruct formula and fingerprint from that pool structure using the pinned chemistry helpers. Never use these outputs in retrieval.

Define relevant parents as E2-i did: CHNOS-compatible query formula, nonzero allowed net formula displacement, and fingerprint Tanimoto at least 0.7. Recompute relevant sets across the full allowed library, not merely the measured mass pool. Require reproduction of E2-i's 235 usable queries and 85 queries with at least one relative; otherwise stop with a provenance mismatch, without changing thresholds or producing a verdict. This checks the proposed truth-pool reconstruction against the earlier original-SMILES census; if it fails, the original oracle artifact is needed.

Report (a) pool recall: how many oracle-feasible queries have a relevant parent in the measured pool, (b) hit@K: at least one relevant parent among the returned PIDs, over all 250 and separately the 85 oracle-feasible queries, and (c) fraction of relevant parents retrieved, query-averaged on the 85. “Hit” is not proof of chemical reachability; the oracle only checks formula displacement and structural similarity. Report candidate-pool sizes, availability, runtime and duplicate-key counts.

Primary comparisons: predicted-logit hit@25 minus mass-only and minus mean random hit@25. Use 10,000 paired query-bootstrap resamples, seed 20261210, and two-sided 97.5% percentile intervals for each difference (Bonferroni across the two comparisons). A positive retrieval gate requires both lower bounds above zero. Otherwise report “not established,” not “no information.” Report 95% intervals for individual method hit rates and descriptive differences versus soft Tanimoto and mismatched predictions. No inference about Kaggle MRR or unseen-population lift.

## Controls and stop conditions

Write tests first. Require assertion failures when removing answer-field rejection, view binding, hash checks, NP-fold exclusion, mass shifts, predicted-logit use, adduct charge/multiplicity handling, common-pool/budget validation or frozen-result verification. Plant a relative with measured evidence, distractors and a forbidden query-self entry. Compare mass pools against a brute-force interval calculation, and scores against hand calculations. Empty pools remain misses. Include tie and order-permutation checks. Exercise the actual retrieval/evaluation path on a synthetic fixture before real inference.

Source and registration are committed before the measured run. Private logits, spectra, identities and rankings remain outside git; only aggregate results, input/output hashes, timings and control receipts are published. Preserve failed-run logs and refuse input mismatches rather than patching results into agreement.
