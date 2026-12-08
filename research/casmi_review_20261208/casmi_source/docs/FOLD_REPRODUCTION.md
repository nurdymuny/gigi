# Reproduce fold-if-possible v1

This is a development-only extension of the bit experiment. Keep the existing
fresh holdout sealed. Source inputs and environment are described in
`BIT_LEVEL_REPRODUCTION.md`; no encoder inference or additional measurements are
needed. Use Python 3.12, the pinned requirements, the existing bit caches, and
the pinned GIGI binary/reference. No production GIGI source or service is changed.

## Read these two specifications together

- `FOLD_PROTOCOL.md`: reversible shared/contrast coordinates and fair nested CV.
- `FOLD_QUERY_CERTIFICATE_AMENDMENT.md`: the user's notebook clarification and
  the exact, observable-preserving quotient added before real-data fitting.

The inspiration is Bee's
[Good Will Hunting graph fold](https://www.davisgeometric.com/notebook/good-will-hunting-graph-fold).
Its AP=PB certificate and compatible measurement are distinct from empirical
correlation. This implementation keeps those claims separate:

1. **Coordinate preparation:** stable correlated pairs become a shared and a
   contrast direction. Both are retained. Orthogonality/reconstruction certify
   information preservation, not dimensional reduction or unchanged fitted scores.
2. **Computational quotient:** exactly equal feature rows with exactly equal
   baseline offsets share a representative within a query. Multiplicity,
   individual-answer numerator and inverse score lift preserve the specified
   listwise objective and final candidate ranking for every fixed model.
3. **Predictive acceptance:** inner validation decides whether to use the
   folded or raw model. This is empirical selection, not a theorem about fresh
   accuracy. The same rule applies to greedy, forward+swaps, V2 and dense models.

The reversible map changes which raw patterns one sparse coefficient can express.
A folded coefficient can involve two original bits. The report includes both
fitted coefficient counts and original-bit coverage. Training-normalized L2
penalties also depend on the coordinates, so any dense-model difference is not
evidence that information was created or removed. No step identifies merely
similar candidate identities or calls an answer-containing group a correct
individual answer.

## Commands

Run from the CASMI repository in PowerShell:

```powershell
./.venv/Scripts/python.exe -m unittest discover -s tests -v
./.venv/Scripts/python.exe scripts/check_fold_controls.py
./.venv/Scripts/python.exe scripts/check_observable_fold_controls.py
./.venv/Scripts/python.exe scripts/check_fold_native.py
./.venv/Scripts/python.exe scripts/run_fold_experiment.py
./.venv/Scripts/python.exe scripts/audit_fold_results.py
./.venv/Scripts/python.exe scripts/write_fold_report.py
```

The runner hashes both protocols, implementation sources, original bit manifest,
reservation, all 40 source fold manifests, engine binary and Python reference
before the first fit. Interrupted runs resume completed folds only with the
same hashes. Completed results are never overwritten. The input row/feature
hashes are verified by the existing bit loader. Inner/full training sets and
working columns must match their prior training-only provenance.

Raw and folded methods are both rerun with the same penalty grid and explicit
zero-correction candidate. Do not compare a new folded score with an older raw
score selected under different settings. There are 40 outer reports: four
repetitions, five folds, two screening rules. Every original development molecule
has four out-of-fold predictions per method/rule. Fresh reserved identities are
excluded before loading these numerical inputs.

## Evidence and source map

- `casmi/folding.py`: covariance, stability gate, reversible map, footprint,
  feature-order binding and raw/folded validation acceptance.
- `casmi/observable_fold.py`: exact row quotient, weighted loss/gradient,
  calibration/refitting, inverse lift, and the integer graph-query certificate.
- `scripts/run_fold_experiment.py`: native supports, common grids, nested tuning,
  all predictions and paired descriptive summaries.
- `evidence/fold-controls/`: eight removal/refusal checks, including two gates
  for the same contrast-erasure mutation (recovery and reconstruction).
- `evidence/observable-fold-controls/`: seven source removals for multiplicity,
  numerator, exact equality, inverse lift, scaling and graph certificates.
- `evidence/fold-native-controls/`: live learned-contrast recovery, plus native
  geometry ablations after a specified reversible test map.
- `evidence/fold-experiment/`: frozen sources, exact transforms, stable pair
  correlations, all validation trials, selected coefficients, bit footprints,
  native branches, all out-of-fold reciprocal ranks and summaries.

The earlier `evidence/bit-rust-controls` contains isolated production source
mutations for backward search, dual normalization, swaps and both forward
retention guards. The new audit verifies those sources still match the pinned
implementation. The backward-only API ablation changes multiple paths and is
not substituted for that isolated source test.

Real numerical native receipts are stored under
`%LOCALAPPDATA%/DavisGeometric/voracity-casmi26/fold-v1/native` and bound by each
fold report's hash. Data and full caches remain outside Git. No remote upload,
new data licensing or competition submission is performed by these commands.

## Interpretation

The graph fixture certifies an exact quotient for its stated walk measurement.
The planted contrast fixture shows that coordinate preparation can expose a
one-coefficient explanation; it helps both greedy and Voracity there. Neither
fixture establishes a chemical ranking advantage. The empirical comparisons
separate representation value (folded versus raw greedy) from search value
(folded V2 versus folded greedy).

The exact row quotient may save repeated calculations, but construction and
certificate costs count too. Row reduction alone is not a speed claim. Likewise,
the reversible map keeps the full input dimension; it is not a learned 32-state
quotient of all 10226 fingerprint bits. The certified score-family quotient is
query-local and retains identity/multiplicity metadata needed for the output.

Development intervals average four scores per molecule before resampling
molecules. They condition on fitted models and do not account for all refitting,
model-development or multiple-comparison uncertainty. The fresh reservation is
still available for a separately frozen confirmatory experiment; this protocol
does not open it even if a development result looks favorable.
