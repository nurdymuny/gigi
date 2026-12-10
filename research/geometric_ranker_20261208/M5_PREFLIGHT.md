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

## Status

The full public-demonstration check is running. This note does not yet claim
end-to-end parity, a Kaggle runtime pass, a new submission, or a leaderboard score.
The model, scoring code and frozen bundle manifest have not changed.
