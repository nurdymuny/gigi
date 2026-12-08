# Frozen baseline deployment

Bee Rosa Davis — 7 December 2026

This package ports the existing CASMI B0 pipeline into an offline Kaggle
notebook. It preserves the encoder, candidate pool, 10-ppm retrieval rule and
eight evidence features. Five existing ranking heads are averaged with equal
score weights. No model is refitted here, and this first deployment contains no
Voracity or fragment-relationship augmentation.

The [private notebook](https://www.kaggle.com/code/missgigi/voracity-casmi-spectrum-relationships)
is the execution target. **Version 5 completed the offline public-demo run and
was submitted as 59522055, scoring 0.295 publicly.** Its 400 ranked lists are byte-identical to the local
CPU run. See [execution results](EXECUTION_RESULTS.md) and `submission-status.json`
for the official scoring status. A completed public-demo run is not itself a
leaderboard score.

## What has been verified

- The five saved B0 heads reproduce all **165,444** candidate scores from an
  independent replay of the saved equations and all **1,280** archived held-out
  reciprocal ranks. The original OOF MRR@25 is **0.8553707165**. It is not the
  accuracy of the partially seen deployment ensemble and is not a Kaggle score.
- All **1,275 nonempty development queries** reproduce candidate identities,
  raw eight features, contextual32 diagnostics, normalized eight features,
  baseline offsets, held-out scores and full candidate rankings **byte-for-byte**.
  The five empty cases remain explicit: two have no opened measurement rows and
  three have no candidates. The full measurement-to-feature replay took 777.65 s.
- Fresh original BF16 inference on the predetermined first 64 development views
  is byte-identical to the archived cache. All seven complete-query rankings
  within that subset match.
- The 6,144 reserved local validation/test molecules remain sealed. Only their
  existing reservation hash/disjointness is checked; no fresh measurements are
  loaded or uploaded.
- Synthetic unit tests and actual source-removal controls cover identity
  deduplication, source-order/view selection, merged evidence, baseline offset,
  scaling, ensemble participation, deterministic ties, label-column boundaries
  and file integrity. Receipts remain beside the corresponding check scripts.

See [head audit](head-export-audit.json), [full adapter audit](development-parity/audit.json),
[head protocol](HEAD_PROTOCOL.md) and [run plan](RUN_PLAN.md).

## Numerical portability

The exact replay statement concerns the original local cache and BF16 encoder
execution. It is not a claim of identical predictions on all processors.
The fixed FP16 diagnostic changed three of seven top-25 lists, though none of
their first choices. No answer accuracy was used to choose a precision.
CPU FP32 also differs numerically from BF16 on the fabricated canary.

The GPU runtime check encountered a Python ABI mismatch before reading data;
the same official RDKit version has verified CPython 3.12 and 3.13 wheels. The
corrected GPU check queued, so a CPU synthetic check was prepared after a local
timing probe. See [wheel correction](CP313_WHEEL_AMENDMENT.md),
[CPU amendment](CPU_RUNTIME_AMENDMENT.md), [FP16 diagnostic](encoder-fp16-diagnostic/audit.json)
and [CPU timing](cpu-canary-timing.json). Local encoder-only extrapolations do
not prove Kaggle's whole-pipeline runtime or hidden-input capacity.

## Coverage findings

[The bounded development diagnosis](COVERAGE_DIAGNOSIS.md) found that all fourteen
missing answers already exist in the catalog. Twelve lie outside the measured
10-ppm mass windows; two have no opened measurements. A fixed 30-ppm retry only
on empty lists recovers no additional correct answers. It is diagnostic only;
the deployment retrieval rule has not been changed.

The downloadable competition example has **400 molecules and 1,213 spectrum
rows**. Metadata-only inspection finds nonempty raw 10-ppm candidate lists for
all 400, with 57,962 candidate entries before canonical deduplication. This is
an input-feasibility check, not correct-answer recall or a hidden-test estimate.
See [its receipt](demo-input-feasibility.json). Full inference and the independent
CSV verifier subsequently passed for all 400 rows; see
[runtime parity](demo-runtime-parity.json). Empty candidate sets still cause an
explicit refusal; the code never fills them from a sample submission.

## Reproduce the local checks

The reference interpreter used here is
`C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe`.
The environment and input hashes are recorded in each receipt. From this folder:

```powershell
python -B -m unittest discover -s . -p "test_*.py" -v
python -B check_adapter_controls.py
python -B check_baseline_controls.py
python -B check_runtime_controls.py
python -B freeze_baseline.py
python -B verify_development.py --workers 4
python -B verify_encoder_fp16.py
python -B diagnose_coverage.py
python -B check_demo_input_feasibility.py
```

The checks require the existing opened development cache and pinned public
assets, not the reserved holdout. Local evidence scripts contain explicit
workstation paths; the production adapter does not. Keep the original frozen
receipts when rerunning: reruns can have different timings/log paths. Do not
silently replace a receipt bound by another artifact. Read each script's output
path before execution. The standalone inference head is in
`assets/baseline_heads.json`; its provenance contains hashes, not raw identities,
labels or spectra.

## Build and run the private notebook

```powershell
# Safe default: fabricated inputs only; no competition-spectrum read or CSV.
python -B build_notebook.py --preflight --device cpu
kaggle kernels push -p notebook --timeout 1800

# Requires a completed, unchanged local development parity gate.
python -B build_notebook.py --inference --device cpu
kaggle kernels push -p notebook --timeout 32400
```

`kernels push` **executes** a new version. Add `--no-run` only when saving a draft.
Keep private visibility and internet off. The notebook attaches the four existing
public datasets listed in [the asset audit](ASSET_AUDIT.md); no local data cache is
uploaded. It verifies their exact file digests, loads only the declared checkpoint
with tensor-only deserialization, and reads only measured columns from the mounted
`test.parquet`. It writes `/kaggle/working/submission.csv` and an inference audit.

Download the exact saved version with `kaggle kernels pull .../<version> --metadata`,
then use `verify_remote_notebook.py --remote <folder> --version <version>` to compare
source, privacy and input mounts with the pushed package. A successful full run
must additionally supply the expected output files and audited runtime. An official
score requires a separate competition submission of that completed notebook version;
the local CSV is not uploaded as a substitute for the required code competition run.

The first inference version must retain the frozen policy, with no selection from
leaderboard outcomes. A later augmentation must use the same deployed encoder
precision, candidate universe and baseline so its incremental contribution is
measurable.

## Licenses and data boundaries

No GIGI engine source is part of this baseline. The original imported chemistry
and FPNet code is MIT; [its notice](UPSTREAM_CODE_LICENSE.txt) is embedded. Candidate
data, pretrained weights and RDKit retain their own source terms. The private
preparation grants no new license to owned code or the whole GIGI repository.
Public release or an MIT winner package requires a decision for the exact owned
files; see the source-specific findings and host clarification in the asset audit.

`local-work/`, downloaded Kaggle outputs and notebook readbacks are ignored.
Never add the local spectra, checkpoint cache or candidate matrices to a public
repository with a blanket `git add`.
