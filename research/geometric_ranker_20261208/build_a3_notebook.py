"""Tier A, A3: build the private Kaggle notebook for the single leaderboard probe (REGISTRATION-TIER-A-CANDIDATES.md).

It is B0's frozen inference notebook (baseline-v1/build_notebook.py) with exactly two changes:
  1. the candidate pool dataset is the merged Tier A pool (private dataset missgigi/casmi26-tier-a-pool), pinned by
     a new asset manifest whose pool entries carry MANIFEST-A's hashes and sizes;
  2. inference_adapter.mass_candidates is replaced by tier_a_rule.make_rule(src) (cap 150, base src 1-3 unchanged),
     after the pool_meta hash is verified.
Everything else (encoder, heads, features, ensemble, submission contract, RDKit wheel) is byte-identical to B0.
Also stages the dataset folder (hard links + dataset-metadata.json) for Bee's upload. Writes nothing to git.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
B0 = Path.home() / "casmi26-data/workspace/gigi/research/casmi_submission_readiness_20261207/baseline-v1"
TA = Path.home() / "casmi26-data/tierA"
OUT = TA / "a3-notebook"
DS = TA / "kaggle-dataset-casmi26-tier-a-pool"
POOL_DATASET = "missgigi/casmi26-tier-a-pool"
sys.path.insert(0, str(B0))
import build_notebook as BN  # noqa: E402


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fsha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    man_a = json.loads((TA / "MANIFEST-A.json").read_text())
    for f, h in man_a["files"].items():
        assert fsha(TA / "pool-A" / f) == h, f"pool-A {f} differs from MANIFEST-A"
    base = json.loads((B0 / "asset-manifest.json").read_text())
    new = json.loads(json.dumps(base))
    new["datasets"]["pool"] = POOL_DATASET
    fmap = {"pool_meta": "pool_meta.parquet", "pool_fp": "pool_fp.npy", "pool_frag_mass": "pool_frag_mass.npy",
            "pool_frag_off": "pool_frag_off.npy", "pool_bits": "fp_bits.npy"}
    for key, fn in fmap.items():
        new["assets"][key]["sha256"] = man_a["files"][fn]
        new["assets"][key]["size"] = (TA / "pool-A" / fn).stat().st_size
    assert man_a["files"]["fp_bits.npy"] == base["assets"]["pool_bits"]["sha256"], "fp_bits must be unchanged"
    new["candidate_policy"]["tier_a"] = dict(rule="tier_a_rule.py", cap=150, base_sources=[1, 2, 3],
                                             pool_manifest_sha256=fsha(TA / "MANIFEST-A.json"),
                                             registration="docs/research/geometric-ranker-20261208/REGISTRATION-TIER-A-CANDIDATES.md")
    files = {name: (B0 / name).read_bytes().decode("utf-8") for name in BN.CODE_FILES}
    files["submission_contract.py"] = (B0.parent / "submission_contract.py").read_bytes().decode("utf-8")
    files["asset-manifest.json"] = json.dumps(new, indent=2) + "\n"
    files["baseline_heads.json"] = (B0 / "assets/baseline_heads.json").read_bytes().decode("utf-8")
    files["UPSTREAM_CODE_LICENSE.txt"] = (B0 / "UPSTREAM_CODE_LICENSE.txt").read_bytes().decode("utf-8")
    files["tier_a_rule.py"] = (HERE / "tier_a_rule.py").read_bytes().decode("utf-8")
    digests = {n: sha(c.encode("utf-8")) for n, c in files.items()}
    intro = """# PRIVATE — CASMI B0 with Tier A candidates (one registered leaderboard probe)

B0's frozen inference, unchanged, except: (1) the candidate pool is the merged Tier A pool (casmi26-v2-pool plus
LOTUS, PubChemLite, ChEBI and LIPID MAPS structures, featurised identically; hash-pinned), and (2) each candidate list
keeps every base candidate and adds at most 150 new-source candidates by smallest |ppm| (`tier_a_rule.py`).
Registered before scoring: REGISTRATION-TIER-A-CANDIDATES.md (+ Amendments 1-3); A1 development gate passed.
New-source structures: LOTUS (CC BY 4.0), PubChemLite for Exposomics (CC BY 4.0), ChEBI (CC BY 4.0), LIPID MAPS
(CC0). Base pool and checkpoint retain their original terms. No fitting; no labels read.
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
    run = '''from run_baseline import run
from runtime_assets import load_manifest
import pandas as pd
import inference_adapter, tier_a_rule
asset_manifest = PACKAGE / "asset-manifest.json"
head = PACKAGE / "baseline_heads.json"
manifest = load_manifest(asset_manifest, EXPECTED["asset-manifest.json"])
roots = {key: resolve_kaggle_root("/kaggle/input", dataset)
         for key, dataset in manifest["datasets"].items()}
# Tier A: verify the merged pool's metadata, then replace the candidate rule (the only behavioural change from B0).
meta_path = roots["pool"] / manifest["assets"]["pool_meta"]["path"]
assert sha256(meta_path) == manifest["assets"]["pool_meta"]["sha256"], "Tier A pool_meta differs from the manifest"
src = pd.read_parquet(meta_path, columns=["src"]).src.to_numpy()
assert len(src) == 1143000 and set(src.tolist()) == {1, 2, 3, 4, 5, 6, 7}, "unexpected Tier A pool sources"
inference_adapter.mass_candidates = tier_a_rule.make_rule(src, cap=150)
print("Tier A candidate rule active: base sources 1-3 unchanged, at most 150 new-source candidates per query")
competition = Path("/kaggle/input/enveda-CASMI26-molecule-id-mass-spectra")
if not competition.is_dir():
    competition = Path("/kaggle/input/competitions/enveda-CASMI26-molecule-id-mass-spectra")
input_path = competition / "test.parquet"
assert input_path.is_file(), "Official test.parquet mount is required"
audit = run(input_path, asset_manifest, EXPECTED["asset-manifest.json"],
            head, EXPECTED["baseline_heads.json"], roots,
            Path("/kaggle/working"), device="cuda")
assert audit["seconds"]["total"] < 8 * 3600, "Less than one hour of runtime margin remains"
print("Validated /kaggle/working/submission.csv; this run alone is not a scored submission")
'''
    nb = {"cells": [BN.cell("markdown", intro), BN.cell("code", write_sources), BN.cell("code", wheel), BN.cell("code", run)],
          "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                       "language_info": {"name": "python", "version": "3.13"}},
          "nbformat": 4, "nbformat_minor": 4}
    OUT.mkdir(parents=True, exist_ok=True)
    fn = "casmi-b0-tier-a-candidates.ipynb"
    (OUT / fn).write_text(json.dumps(nb, indent=2) + "\n", encoding="utf-8")
    meta = {"id": "missgigi/casmi-b0-tier-a-candidates", "title": "CASMI B0 — Tier A candidates", "code_file": fn,
            "language": "python", "kernel_type": "notebook", "is_private": True, "enable_gpu": True, "enable_tpu": False,
            "enable_internet": False, "dataset_sources": list(new["datasets"].values()) + [BN.WHEEL_DATASET],
            "competition_sources": ["enveda-CASMI26-molecule-id-mass-spectra"], "kernel_sources": [], "model_sources": [],
            "docker_image": BN.DOCKER_IMAGE, "docker_image_pinning_type": "original"}
    (OUT / "kernel-metadata.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    # dataset folder for Bee's upload (hard links; no copy)
    DS.mkdir(parents=True, exist_ok=True)
    for fn_ in fmap.values():
        dst = DS / fn_
        if dst.exists():
            dst.unlink()
        os.link(TA / "pool-A" / fn_, dst)
    (DS / "dataset-metadata.json").write_text(json.dumps({
        "title": "casmi26-tier-a-pool", "id": POOL_DATASET, "licenses": [{"name": "other"}],
        "description": ("Private. casmi26-v2-pool (unchanged rows) merged in mass order with structures from LOTUS v11 "
                        "(Zenodo 19360665, CC BY 4.0), PubChemLite for Exposomics 3.5.0 (Zenodo 24777699, CC BY 4.0), "
                        "ChEBI (EBI, CC BY 4.0) and LIPID MAPS LMSD (CC0), featurised with the pool's own code. "
                        "Base rows retain casmi26-v2-pool's terms. Column src: 1-3 base, 4 LOTUS, 5 PubChemLite, "
                        "6 ChEBI, 7 LIPID MAPS. Hashes: MANIFEST-A.json.")}, indent=2) + "\n")
    receipt = dict(notebook_sha256=fsha(OUT / fn), kernel_metadata_sha256=fsha(OUT / "kernel-metadata.json"),
                   asset_manifest_sha256=digests["asset-manifest.json"], embedded_files=digests,
                   b0_unchanged_files=[n for n in files if n not in ("asset-manifest.json", "tier_a_rule.py")],
                   pool_dataset=POOL_DATASET, pool_files={f: man_a["files"][f] for f in fmap.values()})
    (HERE / "a3-notebook-build.json").write_text(json.dumps(receipt, indent=1) + "\n")
    print(json.dumps(receipt, indent=1))


if __name__ == "__main__":
    main()
