"""Build a private, self-contained code notebook around public mounted assets."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CODE_FILES = ['runtime_assets.py', 'inference_adapter.py', 'baseline_head.py', 'run_baseline.py', 'runtime_preflight.py']
WHEEL_DATASET = 'metric/rdkit-2026-3-3-wheel'
WHEELS = {
    (3, 12): ('rdkit-2026.3.3-cp312-cp312-manylinux_2_28_x86_64.whl',
              'c69a40ad52a2489cf592d55b41f5f6fa482f028341c038f3ed7d6b46834d1d3d'),
    (3, 13): ('rdkit-2026.3.3-cp313-cp313-manylinux_2_28_x86_64.whl',
              '9a21f96d92c434c32a4c0d1cc6ebde5f0e57ddbbf24cbfbfd085a3a80e1ceab3'),
}
DOCKER_IMAGE = 'gcr.io/kaggle-private-byod/python@sha256:fc720c15545eb096a510e1f085b17fc118387a007599424d953a4f327b71cacf'


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def cell(kind, text):
    result = {'cell_type': kind, 'metadata': {}, 'source': text.splitlines(keepends=True)}
    if kind == 'code':
        compile(text, '<notebook-cell>', 'exec')
        result.update(execution_count=None, outputs=[])
    return result


def require_development_gate(root):
    audit = json.loads((root / 'development-parity/audit.json').read_text())
    freeze_path = root / 'development-parity/freeze.json'
    freeze = json.loads(freeze_path.read_text())
    if audit.get('pass_all') is not True or audit.get('holdout_sealed') is not True:
        raise ValueError('completed development parity gate is required')
    if sha(freeze_path.read_bytes()) != audit['freeze_sha256']:
        raise ValueError('development freeze changed')
    for name, digest in freeze['sources'].items():
        if sha((root / name).read_bytes()) != digest:
            raise ValueError('verified source changed: ' + name)
    if sha((root / 'asset-manifest.json').read_bytes()) != freeze['asset_manifest_sha256']:
        raise ValueError('verified public asset manifest changed')
    if sha((root / 'assets/baseline_heads.json').read_bytes()) != freeze['heads_sha256']:
        raise ValueError('verified baseline heads changed')


def build(preflight=True, device='cuda'):
    if not preflight:
        require_development_gate(ROOT)
    # Preserve exact Windows/LF bytes; universal-newline reads would change digests.
    files = {name: (ROOT / name).read_bytes().decode('utf-8') for name in CODE_FILES}
    files['submission_contract.py'] = (ROOT.parent / 'submission_contract.py').read_bytes().decode('utf-8')
    files['asset-manifest.json'] = (ROOT / 'asset-manifest.json').read_bytes().decode('utf-8')
    files['baseline_heads.json'] = (ROOT / 'assets/baseline_heads.json').read_bytes().decode('utf-8')
    files['UPSTREAM_CODE_LICENSE.txt'] = (ROOT / 'UPSTREAM_CODE_LICENSE.txt').read_bytes().decode('utf-8')
    digests = {name: sha(content.encode('utf-8')) for name, content in files.items()}
    original_heads = json.loads((ROOT / 'head-assets.json').read_text())
    assert digests['baseline_heads.json'] == original_heads['assets']['baseline_heads.json']
    assert digests['baseline_head.py'] == original_heads['scorer_sha256']
    manifest = json.loads(files['asset-manifest.json'])
    intro = '''# CASMI — frozen B0 deployment baseline

Bee Rosa Davis

This first runnable version calibrates the existing research baseline on Kaggle.
It uses one fixed, fold-excluded FPNet encoder and an equal-score ensemble of the
five saved eight-feature B0 ranking heads. It does not include a Voracity search
or the later fragment-relationship augmentation. No model is fitted here.

The development out-of-fold result was MRR@25 0.8553707. It is not a Kaggle score,
and it is not an evaluation of this deployment ensemble on unseen molecules.
Fresh local validation and test measurements are not attached or read.

Original architecture/chemistry code and candidate pool: Ahmed Berat Ozer,
`ahmedberatozer/casmi26-v3-models` and `ahmedberatozer/casmi26-v2-pool`.
Fold-excluded checkpoint: Dmitrii Gluzdov, `dmitriigluzdov/casmi26-fold-safe-fpnet`.
Candidate data retain competition and COCONUT terms; checkpoint retains
competition-derived noncommercial terms. Upstream model code is MIT per its
source card. RDKit retains BSD-3-Clause. New owned inference code has not been
relicensed by this private preparation; no GIGI engine source is embedded.

The notebook verifies exact public asset bytes, reads only measured test columns,
checks every output ID and canonical guess, and refuses an empty candidate list.
It does not invent guesses from the sample submission. Internet remains off.
'''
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
WHEELS = {WHEELS!r}
assert sys.version_info[:2] in WHEELS, "No reviewed RDKit wheel for this Python ABI"
wheel_name, wheel_sha = WHEELS[sys.version_info[:2]]
wheel_root = resolve_kaggle_root("/kaggle/input", {WHEEL_DATASET!r})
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
    run = f'''from run_baseline import run
from runtime_assets import load_manifest
asset_manifest = PACKAGE / "asset-manifest.json"
head = PACKAGE / "baseline_heads.json"
manifest = load_manifest(asset_manifest, EXPECTED["asset-manifest.json"])
roots = {{key: resolve_kaggle_root("/kaggle/input", dataset)
         for key, dataset in manifest["datasets"].items()}}
competition = Path("/kaggle/input/enveda-CASMI26-molecule-id-mass-spectra")
if not competition.is_dir():
    competition = Path("/kaggle/input/competitions/enveda-CASMI26-molecule-id-mass-spectra")
input_path = competition / "test.parquet"
assert input_path.is_file(), "Official test.parquet mount is required"
audit = run(input_path, asset_manifest, EXPECTED["asset-manifest.json"],
            head, EXPECTED["baseline_heads.json"], roots,
            Path("/kaggle/working"), device={device!r})
assert audit["seconds"]["total"] < 8 * 3600, "Less than one hour of runtime margin remains"
print("Validated /kaggle/working/submission.csv; this run alone is not a scored submission")
'''
    if preflight:
        intro = '# PRIVATE RUNTIME PREFLIGHT — synthetic inputs only\n\nNo competition spectra are read; no submission CSV is produced.\n\n' + intro
        run = f'''from runtime_preflight import preflight
audit = preflight(PACKAGE, EXPECTED, Path("/kaggle/working"), device={device!r})
'''
    notebook = {'cells': [cell('markdown', intro), cell('code', write_sources), cell('code', wheel), cell('code', run)],
                'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
                             'language_info': {'name': 'python', 'version': '3.13'}},
                'nbformat': 4, 'nbformat_minor': 4}
    out = ROOT / 'notebook'
    out.mkdir(exist_ok=True)
    filename = 'voracity-casmi-spectrum-relationships.ipynb'
    (out / filename).write_text(json.dumps(notebook, indent=2) + '\n', encoding='utf-8')
    metadata = {'id': 'missgigi/voracity-casmi-spectrum-relationships',
                'title': 'Voracity CASMI — Spectrum Relationships', 'code_file': filename,
                'language': 'python', 'kernel_type': 'notebook', 'is_private': True,
                'enable_gpu': device == 'cuda', 'enable_tpu': False, 'enable_internet': False,
                'dataset_sources': list(manifest['datasets'].values()) + [WHEEL_DATASET],
                'competition_sources': ['enveda-CASMI26-molecule-id-mass-spectra'],
                'kernel_sources': [], 'model_sources': [],
                'docker_image': DOCKER_IMAGE, 'docker_image_pinning_type': 'original'}
    (out / 'kernel-metadata.json').write_text(json.dumps(metadata, indent=2) + '\n', encoding='utf-8')
    (ROOT / 'notebook-build.json').write_text(json.dumps({'files': digests,
        'notebook_sha256': sha((out / filename).read_bytes()),
        'metadata_sha256': sha((out / 'kernel-metadata.json').read_bytes()),
        'scope': 'private synthetic runtime preflight' if preflight else 'private baseline inference; no local measurements or labels embedded'}, indent=2) + '\n')
    print(out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--preflight', action='store_true')
    mode.add_argument('--inference', action='store_true')
    parser.add_argument('--device', choices=['cpu', 'cuda'], default='cuda')
    args = parser.parse_args()
    build(preflight=not args.inference, device=args.device)
