"""Build an intentionally non-runnable Kaggle notebook; opens no data."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def cell(kind, source):
    result = {"cell_type": kind, "metadata": {}, "source": source.splitlines(keepends=True)}
    if kind == "code":
        result.update(execution_count=None, outputs=[])
    return result


def build():
    cells = [
        cell("markdown", """# CASMI inference packaging draft — incomplete

This is a local scaffold, not a submission or a demonstrated Kaggle run.
It deliberately stops before reading any competition spectra. The missing
inference adapter and frozen model must be implemented, independently reviewed,
licensed appropriately and tested offline before `ready` can be enabled.

Competition contract checked in the browser on 2026-12-07: CPU/GPU notebook,
maximum nine hours, internet disabled, output `/kaggle/working/submission.csv`.
One row per inference molecule; columns `molecule_id,smiles`; up to 25 SMILES,
best first, separated by semicolons. The current open metric notebook is a
scoring reference, not a contestant inference implementation.

No competition data, checkpoint or third-party source is embedded here. The
local sealed validation/test reservation must never be attached as an input.
This file grants no new license to GIGI or upstream components.
"""),
        cell("code", (ROOT / "submission_contract.py").read_text(encoding="utf-8")),
        cell("code", """# Deliberately fail closed before importing a model or opening spectra.
CONFIG = {
    "ready": False,
    "adapter_module": "",
    "model_manifest_sha256": "",
}
require_ready(CONFIG)
"""),
        cell("markdown", """## Required adapter contract

`load_frozen_model(manifest_path, expected_sha256)` verifies all model/code/asset
digests and the exact feature order, preprocessing, scalers, kappa and solver
budget. It must load a frozen model, not refit or tune on notebook inputs.
`predict(spectra, model)` returns `molecule_id,smiles` rows for every molecule,
with finite deterministic rankings and the verified baseline fallback where
fragment relationships are unavailable. It consumes measured columns only;
no official identities, truth, candidate hit flags or research fold files.
`canonical_identity(smiles)` implements the verified RDKit 2026.03.3 metric
canonicalization. The candidate catalog provides structures, not query labels.

The adapter is not supplied by this scaffold. Neither an empty answer nor a
sample-submission guess is an acceptable replacement for it.
"""),
        cell("code", """# Fill explicit mounted paths only after dependency/license/offline review.
from pathlib import Path
import hashlib
import importlib
import pandas as pd

COMPETITION = Path("/kaggle/input/enveda-CASMI26-molecule-id-mass-spectra")
MODEL_MANIFEST = Path("/kaggle/input/REPLACE_WITH_REVIEWED_ASSET/model-manifest.json")
TEST_PATH = COMPETITION / "test.parquet"
assert TEST_PATH.name == "test.parquet"
assert hashlib.sha256(MODEL_MANIFEST.read_bytes()).hexdigest() == CONFIG["model_manifest_sha256"]
adapter = importlib.import_module(CONFIG["adapter_module"])
model = adapter.load_frozen_model(MODEL_MANIFEST, CONFIG["model_manifest_sha256"])
# Explicit measured-column allowlist; no train archive or structure labels.
columns = ["molecule_id", "precursor_mz", "adduct", "ionization_mode",
           "collision_energy_ev", "ms2_mzs", "ms2_normalized_intensities"]
spectra = pd.read_parquet(TEST_PATH, columns=columns)
if spectra["molecule_id"].isna().any():
    raise ContractError("missing inference molecule_id")
spectra["molecule_id"] = spectra["molecule_id"].astype(str)
expected_ids = list(dict.fromkeys(spectra["molecule_id"]))
predictions = adapter.predict(spectra, model)
write_submission("/kaggle/working/submission.csv", predictions,
                 expected_ids, adapter.canonical_identity)
print(f"Validated predictions for {len(expected_ids)} molecules")
"""),
    ]
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12"},
        },
        "nbformat": 4,
        "nbformat_minor": 4,
    }


if __name__ == "__main__":
    (ROOT / "casmi_inference_scaffold.ipynb").write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
