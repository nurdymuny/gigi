"""Build the M5 Kaggle notebook from the submitted B0 notebook (cells 1-2 byte-identical; cell 3 replaced).
usage: python build_m5_notebook.py B0_NOTEBOOK.ipynb BUNDLE_MANIFEST.json VARIANT OUT.ipynb
"""
import json
import sys
from pathlib import Path

B0, MANIFEST, VARIANT, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
assert VARIANT in ("b0", "m5", "fuse", "gn")
nb = json.loads(Path(B0).read_text())
bundle_sha = json.loads(Path(MANIFEST).read_text())["files"]

intro = f"""# CASMI: B0 plus confirmed likely-fragment geometry (M5)

Bee Rosa Davis

The B0 baseline runs exactly as in submission 59522055. Then M5 scores the same candidate lists: exact optimal
transport between the measured spectrum and each candidate's fragments, weighted by how likely each fragment is to
form. M5 was confirmed once, on 4,096 sealed molecules (MRR@25 0.491 to 0.626 over uniform weights).

This version writes **{VARIANT}** to `submission.csv`. Every variant's CSV is also written for audit. The variant
was fixed before the run, and nothing is fitted at inference time.
"""
run_cell = f'''# M5: confirmed code, unchanged (hash-checked against the bundle manifest), on B0's candidates.
import hashlib, importlib, subprocess
VARIANT = {VARIANT!r}
BUNDLE_SHA = {json.dumps(bundle_sha)}
import shutil
mounted = resolve_kaggle_root("/kaggle/input", "missgigi/voracity-m5-bundle")
for rel, digest in BUNDLE_SHA.items():
    assert sha256(mounted / rel) == digest, "bundle file differs: " + rel
# The dataset is flat; rebuild the two folders the code expects in the working directory.
bundle = Path("/kaggle/working/m5-bundle")
(bundle / "workbench").mkdir(parents=True, exist_ok=True)
for rel in BUNDLE_SHA:
    dest = bundle / "workbench" / rel[len("workbench__"):] if rel.startswith("workbench__") else bundle / rel
    shutil.copyfile(mounted / rel, dest)
try:
    import ot
    assert ot.__version__ == "0.9.6"
except (ImportError, AssertionError):
    whl = next(bundle.glob("pot-0.9.6-*.whl"))
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--no-index", "--no-deps", "--force-reinstall", str(whl)])
    for name in [m for m in sys.modules if m == "ot" or m.startswith("ot.")]:
        del sys.modules[name]
    importlib.invalidate_caches()
    import ot
assert ot.__version__ == "0.9.6", "Loaded POT differs from the confirmed runtime"
print("POT", ot.__version__)
sys.path.insert(0, str(bundle))
from run_m5 import run as run_m5
from runtime_assets import load_manifest
asset_manifest = PACKAGE / "asset-manifest.json"
head = PACKAGE / "baseline_heads.json"
manifest = load_manifest(asset_manifest, EXPECTED["asset-manifest.json"])
roots = {{key: resolve_kaggle_root("/kaggle/input", dataset) for key, dataset in manifest["datasets"].items()}}
competition = Path("/kaggle/input/enveda-CASMI26-molecule-id-mass-spectra")
if not competition.is_dir():
    competition = Path("/kaggle/input/competitions/enveda-CASMI26-molecule-id-mass-spectra")
input_path = competition / "test.parquet"
assert input_path.is_file(), "Official test.parquet mount is required"
gn_file = bundle / "gn-fusion-params.json"       # hash-checked above with the rest of the bundle
gn_params = json.loads(gn_file.read_text()) if gn_file.exists() else None
assert VARIANT != "gn" or gn_params is not None, "the gn variant needs its frozen parameters"
audit = run_m5(input_path, asset_manifest, EXPECTED["asset-manifest.json"], head, EXPECTED["baseline_heads.json"],
               roots, Path("/kaggle/working"), bundle, VARIANT, device="cpu", workers=4, gn_params=gn_params)
assert audit["seconds"]["total"] < 8 * 3600, "Less than one hour of runtime margin remains"
print("Wrote /kaggle/working/submission.csv (" + VARIANT + "); this run alone is not a scored submission")
'''
nb["cells"][0]["source"] = intro.splitlines(keepends=True)
nb["cells"][3]["source"] = run_cell.splitlines(keepends=True)
for c in nb["cells"]:
    if c["cell_type"] == "code":
        c["outputs"], c["execution_count"] = [], None
Path(OUT).write_text(json.dumps(nb, indent=1) + "\n")
print("wrote", OUT)
