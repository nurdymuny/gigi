# Baseline deployment results — 7 December 2026

Bee Rosa Davis

The frozen B0 baseline now runs offline in Kaggle and produces the same public
demonstration predictions as the local CPU implementation. **Notebook version 5
was submitted to the competition as submission 59522055.** Kaggle accepted it;
its hidden evaluation was pending when this record was started. It subsequently
completed with **public score 0.295**, independently verified through the Kaggle
submission API after the owner reported the result. `submission-status.json`
preserves the status history. This score is separate from the public-demo
verification results below; matching local/demo outputs did not establish
hidden-data accuracy.

This is the unaugmented baseline: one fixed fold-0 FPNet encoder, the unchanged
candidate catalog and 10-ppm retrieval rule, eight evidence features, and an
equal-score average of five already-fitted B0 heads. No model was refitted, no
leaderboard feedback was used to choose it, and no Voracity contribution is
claimed for this baseline submission. All fresh local holdout measurements stay
sealed.

The submitted notebook is version 5 of
[`missgigi/voracity-casmi-spectrum-relationships`](https://www.kaggle.com/code/missgigi/voracity-casmi-spectrum-relationships).
The official submission timestamp is 7 December 2026, 6:25:24 p.m. Pacific
(8 December 2026, 02:25:24 UTC). Read its status without creating another run:

```powershell
kaggle competitions submissions enveda-CASMI26-molecule-id-mass-spectra --csv
```

`leaderboard-status.json` records the separately downloaded public leaderboard.
The first snapshot showed a leader at 0.578 and no row for `missgigi`; no rank
was inferred while submission 59522055 was pending. The unused version-3 GPU
synthetic preflight subsequently completed by itself. No cancellation was
needed; its separate receipt is `unused-preflight-status.json`.

## Local research-to-inference parity

The original 1,280-query development accounting is preserved. All 1,275 nonempty
queries reproduce their candidates, raw features, normalized features, offsets,
held-out scores and complete candidate rankings byte-for-byte. The remaining
five are retained as explicit empty cases: two have no measured spectrum rows;
three have no candidates. All 165,444 candidate scores match the saved model
equations. Original BF16 inference on the fixed first 64 views also matches
byte-for-byte.

The original held-out MRR@25 is 0.8553707165. That number is neither the Kaggle
score nor an evaluation of the five-head deployment ensemble on unseen data.
The ensemble is deliberately not scored on the partly seen development cohort.

## Independent public-demo execution

| Measurement | Local CPU | Kaggle version 5 CPU |
|---|---:|---:|
| Molecules / CSV rows | 400 | 400 |
| Input spectra | 1,213 | 1,213 |
| Single and merged encoder views | 1,710 | 1,710 |
| Candidate entries | 57,962 | 57,962 |
| Load, verify and prepare | 1.824 s | 24.544 s |
| Encoder | 70.652 s | 114.369 s |
| Candidate features, ranking and CSV | 495.239 s | 496.011 s |
| Total timed pipeline | 567.716 s | 634.924 s |
| Peak process host memory | not measured | 2,057,281,536 bytes |

The timed pipeline excludes earlier notebook interpreter startup and wheel
installation. Kaggle's run completed successfully within its notebook limit.
This demonstration timing is not a guarantee for every possible hidden input.

**All 400 complete ranked lists and first choices match exactly.** The CSVs are
byte-identical, with SHA-256:

```text
2796a700346b7988f16756e5b49c21560081b16e80591a843949ce9c901110b0
```

An independent verifier parsed all 9,611 guesses, required valid official
canonical identities, checked no repeated canonical identity within a row,
verified the exact 400 expected IDs, and enforced the 1–25 guess contract.
Observed rows contain 2–25 guesses. It also compared five emitted code files
and two JSON configuration assets with both the pinned local files and the
literal payload of the independently downloaded notebook version 5.

Candidate count aggregates match, but complete per-query candidate identifiers
were not logged by the remote run. Consequently the public-demo audit does not
claim an independent replay of every remote candidate identity or raw feature.
Its exact-output result and the full local feature replay are distinct evidence.

No answer labels were read during demonstration inference or this comparison.
Neither correct-answer recall nor MRR can be computed from these outputs alone.

## Runtime corrections and precision

Version 2's synthetic preflight refused because Kaggle uses Python 3.13 and the
initial installer allowed only a CPython 3.12 RDKit wheel. The reviewed 3.13 wheel
for the **same** RDKit 2026.3.3 version was already available in the attached
metric dataset. Its mounted checksum was verified. Version 3's corrected GPU
preflight queued; version 4's CPU synthetic preflight completed in 28.13 seconds.
The CPU fallback was selected for availability before official score feedback.

Kaggle uses Python 3.13.16, PyTorch 2.11.0+cu130, NumPy 2.1.3, SciPy 1.16.3,
pandas 2.3.3 and Numba 0.61.2. The local environment has Python 3.12.10,
PyTorch 2.11.0.dev20260108+cu128, NumPy 2.4.0, SciPy 1.16.3, pandas 3.0.1
and Numba 0.68.1. Both executed the deployment encoder in CPU FP32 with RDKit
2026.03.3.

The independent cross-platform synthetic comparison had maximum logit difference
9.06e-6 against a predeclared 1e-4 absolute/relative tolerance; toy ranking and
fragment features matched exactly. Exact prediction-list agreement on the full
demonstration does not imply exact cross-platform encoder tensors generally.
The separate BF16/FP16 diagnostic changed three of seven complete-query top-25
orders, so those precisions must not be described as interchangeable.

## Tests and records

The package's **44 unit tests passed**. Eighteen actual isolated source removals
were killed by their intended assertions: six head mechanisms, seven adapter
mechanisms, four runtime integrity checks, and one measured-column projection.
Restored implementations pass. A separate coverage diagnostic has four planted
cases and three killed source removals. These checks validate behavior; they do
not establish a molecule-ranking advantage.

Primary receipts:

- `head-export-audit.json`
- `development-parity/audit.json`
- `cpu-runtime-parity.json`
- `demo-runtime-parity.json`
- `notebook-build.json`
- `unit-tests.txt`
- ignored `notebook-readback/inference-v5/verification.json`
- ignored `kaggle-output/inference-v5/inference-audit.json`

The downloadable notebook remains private and offline. Public assets are mounted
from their original sources; no local spectra or fresh holdout data were uploaded.
No Git commit or push was made in this deployment task.
