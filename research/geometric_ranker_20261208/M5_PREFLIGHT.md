# M5 submission preflight — Windows, 10 December 2026

The starting revision is `af41b1df`, following the one-look confirmation of M5.
The intended submission variant is **`m5`**, fixed before public-demonstration
inference. No new fit or accuracy evaluation is part of this preflight.

## Notebook correction

The original builder passed `voracity-m5-bundle` to `resolve_kaggle_root`.
That verified B0 helper requires an `owner/slug` reference and unpacks it into
two strings. The notebook therefore failed before loading M5. The builder now
passes `missgigi/voracity-m5-bundle`. It also asserts the loaded POT version after
the installation branch, not just before deciding whether installation is needed.

The regression tests were run before the fix: the dataset-reference and loaded
version checks failed, while the unchanged-B0-cell check passed. All three pass
with the fix. The mount failure was separately reproduced using the actual B0
helper, then checked with the corrected reference.

```sh
python -m unittest discover -s research/geometric_ranker_20261208 -p test_m5_notebook.py -v
python research/geometric_ranker_20261208/build_m5_notebook.py \
  B0_NOTEBOOK.ipynb research/geometric_ranker_20261208/m5-bundle-manifest.json \
  m5 casmi-m5.ipynb
```

Use the downloaded, submitted B0 notebook as `B0_NOTEBOOK.ipynb`. Its setup cells
remain byte-for-byte identical in the generated notebook. The notebook expects
the 15 flat files named and hashed in `m5-bundle-manifest.json` in the private
`missgigi/voracity-m5-bundle` dataset, in addition to B0's existing mounts.

## Checks and boundaries

- All 15 M5 assets matched the pushed manifest, including the Linux CPython 3.13
  POT wheel and the confirmed model. The nine embedded B0 payload files matched
  their embedded hashes. Windows staging used Git blob bytes to avoid line-ending
  conversion breaking the pins.
- The shared Windows environment had drifted to RDKit 2026.03.5. Preflight refused
  it. The isolated environment uses RDKit 2026.03.3, POT 0.9.6, Numba 0.68.1 and
  llvmlite 0.50.0. The shared environment was not downgraded.
- Five local controls passed: dataset mounting, distance ranking and fallback,
  supported-adduct peak preprocessing, refusal to open training/reserved
  measurements, and a planted weighting effect. Replacing the class weights with
  uniform weights makes the planted weighting assertion fail.
- Four existing asset-validation tests passed, covering changed bytes of the
  same size, changed manifests, path escape and ambiguous dataset mounts.
- The first end-to-end attempt stopped before inference because the isolated
  environment lacked Numba. Its failure receipt was retained; Numba was installed
  before the second attempt.

The end-to-end check uses only the previously downloaded **public demonstration**:
400 molecules, 1,213 spectra, input SHA-256
`2fa29c4aa06e93b48e0cd6619fd2de3f4e956f0019d242141678b7287f2b43e0`.
The B0 comparison target is the prior notebook's CSV SHA-256
`2796a700346b7988f16756e5b49c21560081b16e80591a843949ce9c901110b0`.
The run must also pass the existing CSV contract, and `submission.csv` must equal
`submission-m5.csv`. The separate 2,048-molecule validation set is not used.

## Export integration failure and correction

The full public-demonstration attempt completed M5 scoring for all 400 molecules,
then failed after 1,639 seconds while exporting the first audit CSV:
`ContractError('Kaggle output filename must be submission.csv')`.
`run_m5.py` had passed `submission-b0.csv` to the existing strict writer. The
earlier controls did not exercise that integration boundary. This was an export
defect, not an interrupted fragment-scoring run.

`test_m5_export.py` now drives the runner through export using the actual frozen
B0 CSV writer and synthetic inference outputs. Before the fix it reproduced the
same exception. After the fix it checks all three ranked CSVs and the selected
M5 output. Invalid canonical guesses still prevent publishing `submission.csv`.

```sh
CASMI_BASELINE_PACKAGE=/path/to/verified-b0-payload \
  python -m unittest discover -s research/geometric_ranker_20261208 -p 'test_m5_*.py' -v
```

All five notebook/export tests pass. Each variant is written to
`audit/<variant>/submission.csv` through the unchanged strict writer. The
convenient `submission-<variant>.csv` files are copies of those validated bytes.
The selected output remains the root `submission.csv`.

All 400 completed M5 NPZs were copied out of temporary storage and SHA-256 hashed.
Export recovery rebuilds B0, whose full scores were only held in memory, and
reuses the M5 arrays. It verifies input/source pins, the exact query set, array
dimensions, spectrum counts and score validity. The original NPZs lack explicit
candidate-ID bindings; those are reconstructed from the unchanged pinned input
and B0 pipeline, and saved during recovery. This is a disclosed recovery step,
not a claim of an uninterrupted successful run.

## Status

**Local recovered preflight passed.** The aggregate receipt is
[`m5-windows-preflight.json`](m5-windows-preflight.json).

- All 400 molecules exported, covering 57,962 candidate entries.
- B0 is byte-identical to the prior submitted notebook's demonstration CSV.
- All variant CSVs passed the strict writer; the selected root CSV is exactly M5.
- M5 changes 387 complete ranked lists and 200 first choices relative to B0.
  Nine molecules use the declared B0 fallback. These are ranking-change counts,
  not accuracy measurements.
- Recovery took 601 seconds, reused all 400 M5 score files, and performed zero
  M5 rescores. Both the inference process and watchdog exited after completion.
- The remaining 2,048-molecule validation set was not opened.

The recovery receipt's stage named `m5` includes B0 candidate-feature work and
cached-score loading. It is not a measurement of M5 inference time. The original
attempt took 1,639 seconds through scoring and the failed export; recovery time
must not replace that as an end-to-end inference timing claim.

The first complete private Kaggle run passed execution and the CSV contract,
but failed exact M5/fusion byte parity. Eight M5 lists reordered numerically tied
lower guesses; all first guesses and candidate sets matched. No submission was
made. See [the numerical tie policy](M5_NUMERICAL_TIES.md) for the frozen correction,
mechanism-removal control and second-run verification requirements. Original
failure receipts are retained. Rebuild the notebook from the current bundle
manifest; older preflight ZIPs retain earlier deployment code.

**Second private Kaggle run passed.** Version 2 reproduces all three Windows CSVs
byte-for-byte after the tie correction. Candidate bindings match exactly and
raw transport distances agree within 7.994e-15. The receipt is
[`m5-kaggle-v2-verification.json`](m5-kaggle-v2-verification.json). This is a
runtime/reproducibility pass on the public demonstration, not a new accuracy
result or competition submission.
