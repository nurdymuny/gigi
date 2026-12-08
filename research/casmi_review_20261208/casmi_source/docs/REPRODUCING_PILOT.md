# Reproducing the fold-excluded CASMI pilot

These instructions describe the Windows/Python 3.12 setup actually used. The
experiment scripts expect `%LOCALAPPDATA%/DavisGeometric`; Linux support has not
been tested. Keep roughly 10 GB free for source data, public assets and caches,
in addition to a Rust build if needed. All benchmark results are local; nothing
is submitted to Kaggle or uploaded by these scripts.

## 1. Python and source data

From this repository in PowerShell:

```powershell
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe scripts/import_casmi_archive.py "$env:USERPROFILE/Downloads/enveda-CASMI26-molecule-id-mass-spectra.zip"
```

Obtain the competition ZIP from Kaggle using your own authorized account. The
importer checks complete member CRCs and hashes and refuses a conflicting cache.
The source Parquet files are not modified. The original source file hashes are
in `evidence/data-intake`.

The model additionally needs PyTorch. The measured environment used
`torch==2.11.0.dev20260108+cu128`, CUDA 12.8, and an NVIDIA RTX 5070 Laptop GPU.
The complete version record is `evidence/upstream-snapshot/environment.json`.
Use the matching published PyTorch wheel if available. Do not quietly label a
different PyTorch/CUDA build an exact reproduction. The model can also use CPU;
that is a separate numerical/runtime configuration. The scripts never install
an unpinned replacement automatically. RDKit **2026.03.3** is mandatory for the
scored identity rule; the code refuses other versions.

## 2. Download the public baseline assets

```powershell
./.venv/Scripts/kaggle.exe auth login
./.venv/Scripts/python.exe scripts/fetch_public_baseline.py
```

Complete the login in your browser. Never paste tokens into source files or
commit credentials. The fetch script uses the authenticated CLI and checks
every downloaded file against the pinned snapshot in
`evidence/upstream-snapshot/files.json`. It also saves the public notebooks for
inspection but **does not execute them**. A hash mismatch means the publisher
changed an asset; stop and create a separately versioned experiment rather than
silently updating the original baseline.

Assets live in `%LOCALAPPDATA%/DavisGeometric/voracity-casmi26/baseline`.
They include the fold-0 checkpoint, original FPNet source, candidate metadata,
packed fingerprints, fragment tables and exclusion split. Source rights and
attribution are documented in `THIRD_PARTY_NOTICES.md`.

## 3. Install the pinned GIGI/reference checkouts

Existing checkouts used in this session already occupy these paths. On a clean
computer, create them as follows; do not clone over existing directories:

```powershell
$casmiDeps = "$env:LOCALAPPDATA/DavisGeometric"
git clone https://github.com/nurdymuny/gigi.git "$casmiDeps/gigi-voracity-runtime/source"
git -C "$casmiDeps/gigi-voracity-runtime/source" checkout 6ba1fce45805144eddfbec6b0f40dea9351436b8
git clone https://github.com/nurdymuny/gigi-biochar.git "$casmiDeps/biochar-next-measurement/source"
git -C "$casmiDeps/biochar-next-measurement/source" checkout 4b74505d77870809b20cbfe7bdc77ce9ed2b77b4
cargo build --locked --release --bin gigi-stream --manifest-path "$casmiDeps/gigi-voracity-runtime/source/Cargo.toml" --target-dir "$casmiDeps/gigi-voracity-runtime/target"
```

The Python reference must match the recorded source hash. GIGI is run in a
fresh isolated process on a free `127.0.0.1` port. It uses its own data directory,
local test credentials and no production bundles. The wrapper stops only the
process it started. Native receipts record the actual executable hash, requests,
responses and elapsed time. No production deployment is needed for this pilot.

## 4. Verify gates before chemistry scores

```powershell
./.venv/Scripts/python.exe -m unittest discover -s tests -v
./.venv/Scripts/python.exe scripts/check_controls.py
./.venv/Scripts/python.exe scripts/check_ranking_controls.py
./.venv/Scripts/python.exe scripts/check_holdout_control.py
./.venv/Scripts/python.exe scripts/check_official_metric.py
./.venv/Scripts/python.exe scripts/check_native_ranking_controls.py
```

The full unittest command includes a planted end-to-end native ranking run and
an unchanged replay. It skips that integration test if the native binary is
absent; a skip does not verify GIGI. The two source-mutation scripts change only
disposable copies. Each mutation must fail by assertion, with intact and restored
versions passing. Native decision-path ablations exercise backward search,
swaps and forward retention through the HTTP endpoint. They are separate from
the previously archived Rust source-mutation suite.

## 5. Freeze the holdout and build measured evidence

```powershell
./.venv/Scripts/python.exe scripts/prepare_fold_holdout.py
./.venv/Scripts/python.exe scripts/build_rank_features.py
```

Read `FOLD_SAFE_PROTOCOL.md` first. Preparation recomputes all published training
structure identities, removes canonical aliases of pretrained molecules, and
writes the deterministic cohort before any inference results. Canonicalization
can take tens of minutes. The expensive identity cache is stored outside the
repository; a rerun validates its source structure alignment.

Feature construction scans the original measured spectra for exact peak-list
copies across identities, excludes conflicting query inputs, then runs the
published model. It generates candidates from measured precursor/adduct data,
never the answer's true mass, and computes shared evidence for every candidate.
It saves `pilot-v1/features.npz` and `groups.json` in the local cache. The latter
contains local cohort labels: do not feed it to an external pretrained model.

The feature report and audits go to `evidence/fold-holdout`. No molecule is
dropped from scoring because its answer is missing or its measurements are
unusable. The feature cache includes derived competition data and is not
redistributed.

## 6. Fit, select, freeze and score

The first execution in a new experiment directory uses:

```powershell
./.venv/Scripts/python.exe scripts/run_ranking_pilot.py
```

For a repository that already contains the archived final result, use:

```powershell
./.venv/Scripts/python.exe scripts/run_ranking_pilot.py --verify
```

The runner verifies feature checksums, fits only training molecules, picks all
hyperparameters/the strongest comparator on validation, writes the selection,
and only then calculates final test metrics. An ordinary run refuses to replace
a finished result. `--verify` checks the archived selection and score tables
without replacing the archived final report. A changed score is a failed
reproduction, not a reason to overwrite the old result.

Read `selection-before-test.json`, `results.json`, and
`per-molecule-scores.json` together. MRR is averaged over molecules, including
candidate-generation failures. The primary confidence interval resamples whole
molecules and compares Voracity with the comparator chosen on validation.
Real ablations may tie; the planted mutation gates establish sensitivity of the
tests, not a promise that every mechanism helps every dataset.

## What this does not reproduce

This pilot uses a published, fold-excluded FPNet component and a new controlled
evidence-ranking experiment. It is not the full Fox ensemble, whose many
components include all-training-data models and additional libraries/priors.
A fair full-ensemble unseen-molecule test needs independently excluded versions
of those components or genuinely independent labeled measurements. Neither the
downloadable placeholder test file nor a holdout already used in pretraining
provides that evidence. No leaderboard or novel-structure discovery claim follows.
