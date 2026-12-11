"""Build the private Kaggle notebook for the single AN1 probe (REGISTRATION-ANALOG-AN1.md, ANALOG-AN1-RESULTS.md).

B0's frozen notebook files byte-identical (same asset manifest and public datasets, the original casmi26-v2-pool), plus
an1_kaggle.py and the 265 np-fold keys. The run cell calls an1_kaggle.run_an1 instead of run_baseline.run; run_an1 uses
B0's own verification, encoder, evidence and submission contract, with the analog step per query.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B0 = Path.home() / "casmi26-data/workspace/gigi/research/casmi_submission_readiness_20261207/baseline-v1"
OUT = Path.home() / "casmi26-data/an1/an1-notebook"
sys.path.insert(0, str(B0))
import build_notebook as BN  # noqa: E402


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    files = {name: (B0 / name).read_bytes().decode("utf-8") for name in BN.CODE_FILES}
    files["submission_contract.py"] = (B0.parent / "submission_contract.py").read_bytes().decode("utf-8")
    files["asset-manifest.json"] = (B0 / "asset-manifest.json").read_bytes().decode("utf-8")
    files["baseline_heads.json"] = (B0 / "assets/baseline_heads.json").read_bytes().decode("utf-8")
    files["UPSTREAM_CODE_LICENSE.txt"] = (B0 / "UPSTREAM_CODE_LICENSE.txt").read_bytes().decode("utf-8")
    files["an1_kaggle.py"] = (HERE / "an1_kaggle.py").read_bytes().decode("utf-8")
    files["an1_np_fold_keys.json"] = (Path.home() / "casmi26-data/an1/an1_np_fold_keys.json").read_bytes().decode("utf-8")
    digests = {n: sha(c.encode("utf-8")) for n, c in files.items()}
    b0 = json.loads((B0 / "notebook-build.json").read_text())["files"]
    same = [n for n in b0 if digests.get(n) == b0[n]]
    assert set(same) == set(b0), f"B0 files differ: {set(b0) - set(same)}"
    intro = """# PRIVATE — CASMI B0 + one-step analog channel (AN1; one registered leaderboard probe)

B0's frozen inference, unchanged, plus per query: one-step analogs (7 fixed SMARTS operations) of the top-5 library
parents per operation ranked by the frozen encoder's predicted fingerprint logits; at most 50 analogs; B0's five-head
ensemble ranks the B0 list together with the analogs. Registered: REGISTRATION-ANALOG-AN1.md; decision rule passed in
ANALOG-AN1-RESULTS.md. Base pool and checkpoint retain their original terms. No fitting; no labels read.
"""
    write_sources = f'''import hashlib, json, os, sys
from pathlib import Path
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["NUMBA_NUM_THREADS"] = "4"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
PACKAGE = Path("/kaggle/working/baseline-package")
PACKAGE.mkdir(parents=True, exist_ok=True)
FILES = json.loads({json.dumps(json.dumps(files))})
EXPECTED = {digests!r}
for name, content in FILES.items():
    payload = content.encode("utf-8")
    assert hashlib.sha256(payload).hexdigest() == EXPECTED[name], name
    destination = PACKAGE / name
    destination.write_bytes(payload)
    assert hashlib.sha256(destination.read_bytes()).hexdigest() == EXPECTED[name]
sys.path.insert(0, str(PACKAGE))
print("Verified code/head package:", EXPECTED)
'''
    wheel = f'''# Offline scorer-compatible chemistry toolkit, installed before any chemistry import.
import importlib.metadata, subprocess
from runtime_assets import resolve_kaggle_root, sha256
WHEELS = {BN.WHEELS!r}
assert sys.version_info[:2] in WHEELS, "No reviewed RDKit wheel for this Python ABI"
wheel_name, wheel_sha = WHEELS[sys.version_info[:2]]
wheel_root = resolve_kaggle_root("/kaggle/input", {BN.WHEEL_DATASET!r})
wheel_path = wheel_root / wheel_name
assert sha256(wheel_path) == wheel_sha, "RDKit wheel bytes differ"
try:
    rdkit_version = importlib.metadata.version("rdkit")
except importlib.metadata.PackageNotFoundError:
    rdkit_version = None
if rdkit_version != "2026.3.3":
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--no-index", "--no-deps", str(wheel_path)])
import rdkit
assert rdkit.__version__ == "2026.03.3", rdkit.__version__
print("Official RDKit:", rdkit.__version__)
'''
    run = '''from an1_kaggle import run_an1
from runtime_assets import load_manifest
asset_manifest = PACKAGE / "asset-manifest.json"
head = PACKAGE / "baseline_heads.json"
manifest = load_manifest(asset_manifest, EXPECTED["asset-manifest.json"])
roots = {key: resolve_kaggle_root("/kaggle/input", dataset)
         for key, dataset in manifest["datasets"].items()}
competition = Path("/kaggle/input/enveda-CASMI26-molecule-id-mass-spectra")
if not competition.is_dir():
    competition = Path("/kaggle/input/competitions/enveda-CASMI26-molecule-id-mass-spectra")
input_path = competition / "test.parquet"
assert input_path.is_file(), "Official test.parquet mount is required"
audit = run_an1(input_path, asset_manifest, EXPECTED["asset-manifest.json"], head, EXPECTED["baseline_heads.json"],
                roots, Path("/kaggle/working"), PACKAGE / "an1_np_fold_keys.json", device="cuda")
assert audit["seconds"] < 8 * 3600, "Less than one hour of runtime margin remains"
print("Validated /kaggle/working/submission.csv; this run alone is not a scored submission")
'''
    nb = {"cells": [BN.cell("markdown", intro), BN.cell("code", write_sources), BN.cell("code", wheel), BN.cell("code", run)],
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python", "version": "3.13"}},
          "nbformat": 4, "nbformat_minor": 4}
    OUT.mkdir(parents=True, exist_ok=True)
    fn = "casmi-b0-an1-analogs.ipynb"
    (OUT / fn).write_text(json.dumps(nb, indent=2) + "\n", encoding="utf-8")
    manifest = json.loads(files["asset-manifest.json"])
    meta = {"id": "missgigi/casmi-b0-an1-analogs", "title": "CASMI B0 — AN1 analogs", "code_file": fn, "language": "python",
            "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_tpu": False, "enable_internet": False,
            "dataset_sources": list(manifest["datasets"].values()) + [BN.WHEEL_DATASET],
            "competition_sources": ["enveda-CASMI26-molecule-id-mass-spectra"], "kernel_sources": [], "model_sources": [],
            "docker_image": BN.DOCKER_IMAGE, "docker_image_pinning_type": "original"}
    (OUT / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    rec = dict(notebook_sha256=sha((OUT / fn).read_bytes()), kernel_metadata_sha256=sha((OUT / "kernel-metadata.json").read_bytes()),
               embedded_files=digests, b0_files_identical=sorted(same), added=["an1_kaggle.py", "an1_np_fold_keys.json"])
    (HERE / "an1-notebook-build.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
