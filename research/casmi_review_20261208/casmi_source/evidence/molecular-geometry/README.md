# Shared frozen-encoder geometry evidence

`input-manifest.json` binds the unchanged FPNet cache, fingerprint catalog and
label-independent projected inputs. `freeze.json` binds the protocol, numerical
sources and previous baseline/fold files before development fitting.

Each `fold-N.json` contains training-only alignment, positive and negative
scatters, repeated-view covariance, generalized eigenvalues, metric heads,
feature scales, actual selector-input hashes, ranking coefficients, work counts,
inner-validation choices and all outer reciprocal ranks. Zero-correction models
are explicit. Unmeasured queries remain in the cohort.

`results.json` and `per-molecule.json` aggregate all five folds. `audit.json`
records head/scaling reconstruction, independent feature-formula checks,
coefficient/score replay, source hashes and the sealed-holdout boundary.
`diagnostics.json` distinguishes geometric construction from search behavior.
`environment.json` and `logs/` provide environment and execution receipts.

No raw spectra, candidate fingerprints or encoder arrays are stored here. Those
remain in the local AppData cache. This is development evidence from the opened
cohort; no fresh held-out queries or labels are accessed and no encoder inference
or native GIGI deployment is performed. See the protocol, results and reproduction
documents under `docs/MOLECULAR_GEOMETRY_*.md` in the repository root.
