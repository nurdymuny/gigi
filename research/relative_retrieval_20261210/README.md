# R1: measured-spectrum relative retrieval

Read the [frozen registration](../../docs/research/geometric-ranker-20261208/REGISTRATION-RELATIVE-RETRIEVAL.md). This is a parent-retrieval gate on the already-open Tier 0 proxy. It is not a Kaggle submission, a molecule-ranker evaluation, a new geometric metric or a trained model. No reserved holdout is used.

**Run status (11 December):** the separately committed [original-source oracle adapter](../../docs/research/geometric-ranker-20261208/RELATIVE-RETRIEVAL-ORACLE-ADAPTER.md) verified the 235/85 census and scored the unchanged frozen retrievals. The registered gate passed: primary hit@25 is 63/250, versus 17/250 mass-only and 7.1875/250 mean random. See [results and receipts](../../docs/research/geometric-ranker-20261208/RELATIVE-RETRIEVAL-R1-RESULTS.md). The [83-versus-85 reconstruction failure](../../docs/research/geometric-ranker-20261208/RELATIVE-RETRIEVAL-R1-STATUS.md) and original `run.py evaluate` remain unchanged; use the separate adapter for the authenticated Mac artifact.

## Tests first

**Next gate, specification only:** [R2: relative-assisted candidate ranking](../../docs/research/geometric-ranker-20261208/REGISTRATION-RELATIVE-RANKING-R2.md). It keeps the original candidate lists and frozen top-25 relatives, tests relationship-only ranking and fixed fusion against B0 and ordinary neighbor baselines, and requires mechanism-removal controls. R2 has not been implemented or scored; the fresh holdout remains sealed.

Python 3.12, NumPy, SciPy, pandas and threadpoolctl:

```powershell
python research/relative_retrieval_20261210/controls.py
```

The suite includes a planted end-to-end retrieval fixture. Eleven source mutations must fail by assertion, not import errors. This writes `controls.json`; temporary paths and timings vary across runs. Tests were initially red before `core.py` existed. Production code is unchanged by mutation tests.

## Private dependencies

Use the restored, verified B0 baseline package (`inference_adapter.py`, `runtime_assets.py`, `asset-manifest.json`), original pool/model/fold-safe asset roots and Tier 0 export. Their hashes are pinned in `run.py` and the B0 manifest. Other runtime dependencies are PyTorch, RDKit 2026.03.3, numba and pyarrow. No automatic downloads or training occur. Source transformation arithmetic is pinned to the E2-i script in this repository.

Create a private config outside git:

```json
{
  "baseline_package": "C:/private/baseline-package",
  "tier0_package": "C:/private/tier0-package",
  "roots": {
    "pool": "C:/private/casmi26-v2-pool",
    "models": "C:/private/casmi26-v3-models",
    "folds": "C:/private/fold-safe"
  },
  "device": "cpu"
}
```

The Tier 0 package supplies `np_rows.parquet`; only the evaluator can open `np_lists.json`. The library and exclusion split are fixed, not reconstructed from query truth. The global static catalog is an allowed asset; no reserved query measurements or labels are loaded. No GIGI server is used: this is the Python reference retrieval gate stored in the GIGI research repository.

## Separate stages

Commit the registration and implementation first. Use a new private output folder:

```powershell
python research/relative_retrieval_20261210/run.py encode --config C:/private/config.json --out C:/private/r1-run
python research/relative_retrieval_20261210/run.py retrieve --config C:/private/config.json --out C:/private/r1-run
```

`encode` stores all per-view fingerprint and element predictions, view owners, source-row binding and provenance. `retrieve` independently rebuilds the measured view plan, verifies the cache hashes and alignment, saves all common pools and ranked lists, and writes `FREEZE.json`. CPU is the reference execution device in the Windows run; it uses the pinned frozen model, not a new encoder fit.

Before evaluation, publish a receipt containing the freeze hash and implementation commit. Keep spectra, logits, identities, PIDs and per-query rankings private. Then:

```powershell
python research/relative_retrieval_20261210/run.py evaluate --config C:/private/config.json --out C:/private/r1-run
```

Evaluation rechecks frozen file hashes and source, opens only the Tier 0 answers, reconstructs oracle relatives, and requires the earlier 235-usable/85-feasible census to reproduce before producing a verdict. A disagreement is a stop, not permission to adjust the target. If an output exists, use a new folder for a genuinely new run; never overwrite scores to hide a failed run.

Public artifacts may include `results.json`, `retrieval-receipt.json`, `oracle-replay.json`, `controls.json`, and the freeze hash/file-hash mapping. `views.npz`, `plan.json`, `retrieval.json` and `evaluation-private.json` remain private. Data access hooks reject raw train, holdout and reservation filenames, and reject the Tier 0 answer file before evaluation. This complements fixed paths, schema checks, provenance and process separation; it is not an operating-system sandbox against hostile code.

## Interpretation

Hit@25 means at least one library structure has the registered formula displacement and true-fingerprint similarity to the query. It is not proof of a chemically realizable transformation. All methods share measured mass pools and PID budgets. The random reference averages 32 draws and has an exact chance calculation alongside it. Soft Tanimoto is a strong reference and must be reported even if it outperforms the primary logit score. A positive gate supports investigating measured retrieval before product generation; it says nothing quantitative about Kaggle MRR.
