# Reproduce the bit-level development experiment

This extends the completed CASMI pilot; it does not replace or rescore its
archived final result. Use the original `REPRODUCING_PILOT.md` to obtain the
authorized archive, pinned public assets, old measured features and GIGI binary.
Read `BIT_LEVEL_PROTOCOL.md` and `BIT_WORKING_SET_PROTOCOL.md` before fitting.

## Environment and input locations

Use the repository Python 3.12 environment and pinned `requirements.txt`.
Bit-level development reuses cached encoder logits and requires no new GPU
inference. Numerical work uses NumPy/SciPy and scikit-learn. The native methods
use the same pinned GIGI executable and Python reference as the original pilot.
No Rust production source is modified and no deployment occurs.

The raw numerical caches are outside OneDrive under
`%LOCALAPPDATA%/DavisGeometric/voracity-casmi26`:

- `pilot-v1/fpnet-predictions.npz`: fingerprint logits and element outputs, plus
  the source-spectrum hash. View ordering is reconstructed from the original
  sorted query identities, source-row order and same-polarity merge convention.
- `baseline/assets/casmi26-v2-pool/pool_fp.npy`: packed candidate fingerprints,
  big-endian bit order, first 10226 bits only.
- `pilot-v1/groups.json`: query identities and ordered catalog row IDs.
- `pilot-v1/features.npz`: original merged score and standardized evidence.
- `pilot-v1/spectra.parquet`: original retained measurements and alignment.

The bit builder checks all 1280 query-level reconstructed dot products against
the archived original merged scores. It checks that no reserved fresh identity
appears. It writes sparse CSR matrices, row lengths, baseline scores and view
alignment under `bits-v1/development`. The bit matrix has 165444 candidate rows,
10226 columns and 158252734 nonzeros. Memory requirements are substantial:
the dense gate can use over 13 GB while constructing training subsets. This was
run on a 64 GB machine. The concurrent scripts have independent output folders;
run them sequentially on a machine with less available RAM.

## Commands

From the repository in PowerShell:

```powershell
./.venv/Scripts/python.exe scripts/reserve_bit_holdout.py
./.venv/Scripts/python.exe -m unittest discover -s tests -v
./.venv/Scripts/python.exe scripts/check_bit_controls.py
./.venv/Scripts/python.exe scripts/check_bit_native_controls.py
./.venv/Scripts/python.exe scripts/build_bit_development.py
./.venv/Scripts/python.exe scripts/run_bit_dense_gate.py
./.venv/Scripts/python.exe scripts/run_bit_working_sets.py
```

The holdout reservation can be rerun unchanged; changes are refused. The input
builder refuses an existing completed input manifest. Both model runners freeze
source/protocol/input hashes and save completed folds. An interrupted run can
resume unfinished folds only with the same frozen sources and inputs. Completed
result files are not overwritten. For an independent replay use a separate
checkout/output directory; never delete the archived original result to retune.

The production Rust source-removal suite runs in an isolated minimal crate:

```powershell
$bitRuntime = "$env:LOCALAPPDATA/DavisGeometric/gigi-voracity-runtime/source"
./.venv/Scripts/python.exe "$bitRuntime/scripts/voracity_mutations.py" --output evidence/bit-rust-controls
```

Its output directory must be new. The suite copies original production source,
compiles each mutant and requires an assertion failure, then restores the
original and reruns. It does not edit the running production service.

## What is actually compared

The dense gate uses four repetitions of five-fold cross-validation over only
the old opened 1280 molecules. Each outer fold has an inner validation split
for regularization. Models see the same candidate lists; missing candidates
stay in the MRR denominator. Baseline temperature and column scaling are fitted
only to that model's training partition.

The working-set run uses exactly these folds. Each rule gives all selectors
the same up-to-64 bits. Sparse methods have the same budgets 1,2,4 and listwise
penalties. All native Voracity calls include the actual eligible backward route,
not a stand-in that assumes forward+swaps is equivalent. Exact supports, losses,
coefficients and refusal statuses are checked against the pinned reference.

Native geometry uses all eligible training pairs, compressed by augmented QR.
The last coordinate retains the residual energy. The source and compact Gram,
cross-product and target norm are checked. The live controls use over 4096
original rows and verify direct full-data least-squares losses. Pairwise elastic
net rescales compact rows to retain the original mean-loss regularization.

Native support generation optimizes a least-squares residual-margin surrogate.
After selecting support, every sparse method refits coefficients under the
same listwise loss. This is disclosed as a proposal/refit pipeline; the dual
deletion identity and greedy-retention guarantee do not become ranking-loss
guarantees. Dense working-set listwise, ridge and elastic-net references use the
same working-set columns. The full-bit dense model has a larger representation.

## Evidence layout

- `evidence/bit-holdout/`: immutable reservation of 4096 fresh test, 2048 fresh
  validation and 47357 eligible training identities, excluding all opened ones.
- `evidence/bit-development/`: cache/source hashes and bit alignment receipt.
- `evidence/bit-dense-gate/`: frozen method, all fold selections and out-of-fold
  reciprocal ranks, summary and paired descriptive intervals.
- `evidence/bit-working-sets/`: exact working-set bit IDs, native status/support
  for every budget, nested selections, coefficients, all out-of-fold scores.
- `evidence/bit-controls/`: nine Python source-removal tests, intact/restored logs.
- `evidence/bit-native-controls/`: three planted live route ablations through
  the QR adapter, exact requests/responses and direct-refit checks.
- `evidence/bit-rust-controls/`: production source-removal results, including
  dual normalization, backward search, swaps and both forward-retention guards.

Full real-data native requests, which include compact numerical problems, remain
in the ignored cache under `bits-v1/development/native`. Hashes of these receipts
are in each fold report. Dense coefficients are cached under `.../models` with
their hashes. These are local research inputs; do not upload source datasets,
credentials or third-party model weights to Git.

## Interpretation and the sealed test

Repeated-fold intervals average each molecule's four out-of-fold scores before
resampling molecules. They are descriptive development intervals conditional
on fitted models; overlapping training sets do not create 5120 independent
molecules. Nothing here is a new competition leaderboard result.

A negative dense gate is evidence against spending on this particular approach,
not proof of a representational ceiling. A positive development result would
still need a locked model and a single fresh test after new-data overlap audits.
The scripts above never extract or score the reserved fresh measurements.
