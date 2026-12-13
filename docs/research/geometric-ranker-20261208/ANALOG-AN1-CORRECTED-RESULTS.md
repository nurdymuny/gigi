# AN1 amendment 1: corrected registered gate passes

Bee Rosa Davis · 11 December 2026

The three [preflight findings](AN1-WINDOWS-PREFLIGHT.md) are corrected. The unchanged registered gate passes on all 250 already-open Tier 0 queries. This is a development proxy result, not a hidden-test score or proof of an advantage over B0 on Kaggle.

**Final public-probe outcome:** AN1 scored **0.282**, below B0's **0.295** by **0.013 MRR**. The registered final-selection rule fails, so **B0 remains the final pick**. Passing the development gate did not translate into a leaderboard improvement.

The [amendment](AN1-AMENDMENT-1.md) was committed and pushed as `3085d2f60423d6494434e050f998b222c6043439` before code changes. The shared generator, evaluator, notebook adapter, planted tests and mutation receipts were committed and pushed as `d7769cd336131dbc7a7990b8a5ab2e79fe2c5397` before real scoring. No operations, parent budget, cap, cohort or decision thresholds changed.

## Tests and replay

Six planted tests pass. Four source-removal mutants fail by assertion with zero execution errors: single views substituted for merged views, polarity rejection removed, unknown-polarity rejection removed, and a capped arm-(i) list reused for arm (ii). The 51-product fixture returns 50 eligible products in the truth-present arm. [Control receipt](../../../research/geometric_ranker_20261208/an1-amendment1-controls.json).

The development replay used the verified encoder cache `7043bd60a24ddb352e2eb50c69115e8782a1b08731ef428e2af2af0300a7dcd8`, unchanged B0 files, and the registered library of 248,439 structures. No encoder inference or fitting ran. Eight CPU workers completed the replay in 250.56 seconds before bootstrap/report serialization.

| Measurement | Corrected result | Fixed requirement |
|---|---:|---|
| C0 MRR@25 | 0.5550056171279701 | reproduces Tier 0 |
| C0 per-query full ranking | 250/250 exact | cached B0 parity |
| Generation recall | 25/250 = 10.0% | >= 5% |
| Arm (i), truth removed, MRR@25 | 0.0548457143 [0.0310057143, 0.0820553333] | >= 0.02 |
| Arm (ii), truth present, MRR@25 | 0.5202999153 | report dilution |
| Arm (ii) change from C0 | -0.0347057018 [-0.0527709738, -0.0181982507] | arm (i) > absolute cost |

All three decision conditions hold. Arm (i) places the truth in the top 25 for 24 queries. Arm (ii) improves reciprocal rank for 11 queries and worsens it for 50. There were 8,487 products in arm (i) and 8,476 in arm (ii), generated independently. No generation mass exclusions were needed on this cohort; the polarity controls remain necessary and are demonstrated synthetically.

Intervals retain the original 10,000 query-bootstrap resamples, seed 20261210 and sequential draw order. No parameter was selected from this replay. The corrected gate was executed once. Existing runs 1–3, their results, the original build receipt and the preflight remain unchanged.

[Complete corrected aggregate result](../../../research/geometric_ranker_20261208/an1-corrected-results.json). The full input/source hashes, ordered products, candidate evidence, scores, rankings and output freeze remain in the private `casmi-an1-20261211/corrected-run1` directory. Nothing private is published. The sealed holdout remains closed.

## Conditional next stages

At this record's creation, the gate permits the separate all-query notebook-module parity test. Exact product/candidate identities must precede feature/score comparisons at the predeclared `rtol=1e-10, atol=1e-10`, followed by exact rankings. A mismatch stops progression. Only successful parity permits the private end-to-end notebook run and one Kaggle probe. B0 at 0.295 remains the standing final unless that probe scores above 0.295.

## Subsequent parity and build

All 250 per-query comparisons passed under commit `b7f96eff7c71c5236746a0c7d8b7beed7ba9102b`: ordered products, final candidate identities and rankings are exact. Maximum absolute differences in raw features, standardized features, baseline offsets and scores are all **0.0**. The parity replay took 224.91 seconds. [Parity receipt](../../../research/geometric_ranker_20261208/an1-corrected-parity.json).

The corrected private notebook embeds the shared generator; all nine original B0 files remain byte-identical. The 265 excluded identities were obtained solely from the authenticated private package. Notebook SHA-256: `40b0e2087bf1af4638f1ae0a9e44bfda6aea1c2e6292ea7efb2d9d1946b847d9`. [Build receipt](../../../research/geometric_ranker_20261208/an1-corrected-notebook-build.json). The complete development output freeze SHA-256 is `d75280d995ba02ecf2a33ff690c76a48807e948c200c5f4404e851c56499fdf7`.

These receipts precede the authorized private end-to-end Kaggle run. Development parity uses the same cached inputs on CPU; it does not establish equality of fresh GPU inference with B0's original CPU float32 execution. The actual Kaggle dtype and output audit must be recorded with the probe.

## Private notebook completed; one probe submitted

At 6:08 PM Pacific on 11 December, private [notebook version 1](https://www.kaggle.com/code/missgigi/casmi-b0-an1-analogs) was submitted once as **59728044** after end-to-end execution and independent local output validation. The initial response was `PENDING`; this paragraph records the submission stage, not a score.

The notebook used a T4 GPU, internet off, and exactly B0's four datasets. Downloaded executable cell sources matched the local build byte-for-byte. Kaggle's notebook transport changed only the encoding of a dash in the Markdown heading. All nine embedded B0 files retained their original hashes.

The run processed 400 molecules and 1,710 views, generated 18,916 analogs (median 50), and took 790.116 seconds. The encoder used `torch.float16` on CUDA. The CSV passed exact molecule-ID coverage, one-to-25 guesses per query, official RDKit canonicalization and uniqueness checks, and matched its audit SHA-256: `2b62de91d56534bdcd14c2058c31bb2bc5c066008dab08cb4c08a88fb8cf5a0b`. The log contained the analog progress lines, audit JSON and `Validated /kaggle/working/submission.csv`.

- [Full inference audit JSON](../../../research/geometric_ranker_20261208/an1-kaggle-audit.json)
- [Output validation receipt](../../../research/geometric_ranker_20261208/an1-kaggle-validation.json)
- [One-probe submission receipt](../../../research/geometric_ranker_20261208/an1-kaggle-submission.json)

The submitted notebook SHA-256 is `40b0e2087bf1af4638f1ae0a9e44bfda6aea1c2e6292ea7efb2d9d1946b847d9`. No private identities, spectra, per-query evidence or CSV predictions were committed. The reserved holdout remained closed.

## Reproduction entry points

From `research/geometric_ranker_20261208`, use Python 3.12 with the existing verified baseline environment (including NumPy, SciPy, pandas, pyarrow, PyTorch, numba and RDKit 2026.03.3). The development replay uses no GPU or new encoder inference. Supply the already authenticated private Tier 0 package and original baseline asset roots. A private JSON config has `baseline` (the nine-file B0 package directory), `package` (the Tier 0 directory containing the pinned rows, lists, encoder export and B0 scores), and `roots` mapping `pool`, `models`, and `folds` to their existing asset directories.

```text
python -m unittest test_an1_corrected -v
python check_an1_mutations.py /private/new-controls.json
python an1_analogs.py gate --config /private/config.json --out /private/new-replay --workers 8
# Only after the recorded gate passes:
python an1_analogs.py parity --config /private/config.json --out /private/new-replay --workers 8
```

Each new replay requires a new output directory. The evaluator refuses dirty tracked source, incorrect input hashes, mismatched cache/view/candidate bindings, or C0 ranking differences. Parity additionally verifies the saved output freeze before comparison. These commands describe reproduction; the reported result above comes from the single corrected replay, not repeated attempts to obtain a favorable result.

The notebook builder takes `--original` (the authenticated original private AN1 notebook folder), `--keys` (its private exclusion file), `--gate` (the successful replay folder with parity receipt) and `--out` (a new private folder). It refuses to build without successful gate/parity receipts or if scoring source changed after the freeze. Do not commit that notebook or its private keys. Uploading and submission are separate actions, not side effects of the replay or builder.

## Completed public score and final decision

Kaggle reports submission **59728044**, private notebook version **1**, as `SubmissionStatus.COMPLETE` with public score **0.282**. The saved monitor result was independently confirmed through the competition submissions API. [Completed score receipt](../../../research/geometric_ranker_20261208/an1-kaggle-result.json).

The fixed rule requires a score strictly above **0.295**. AN1 is **0.013 MRR lower**, so it does not replace B0. This closes the one registered probe; no additional submission, parameter change or experiment was made to recover a favorable outcome. All earlier receipts remain unchanged, and the reserved holdout remains sealed.

This is a public leaderboard comparison, not a paired statistical significance test. The previously recorded GPU float16 versus original B0 CPU float32 difference also remains a limitation on attributing the score change solely to analog generation.

The [12 December postmortem](AN1-POSTMORTEM-20261212.md) audits only these saved results. It separates the gate's assumed missingness mixture from measured proxy dilution, provides a paired sensitivity interval, and accounts for rank changes without running another model or opening the reserved holdout.
