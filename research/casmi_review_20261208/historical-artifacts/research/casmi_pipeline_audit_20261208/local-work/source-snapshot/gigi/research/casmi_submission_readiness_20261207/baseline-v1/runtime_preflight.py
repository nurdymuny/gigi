"""Public-asset and synthetic encoder check; opens no competition spectra."""
import json
import platform
import time
from pathlib import Path


def synthetic_records():
    return [{'molecule_id': 'synthetic-canary', 'precursor_mz': 201.007276,
             'adduct': '[M+H]+', 'ionization_mode': 'positive',
             'collision_energy_ev': [energy],
             'ms2_mzs': [50., 80., 120., 140., 180.],
             'ms2_normalized_intensities': [0.1, 0.3, 1., 0.2, 0.05]}
            for energy in [10., 30.]]


def preflight(package, expected, working, input_root='/kaggle/input', device='cuda'):
    import numpy as np
    import scipy
    import pandas as pd
    import torch
    import rdkit
    import numba
    from runtime_assets import load_manifest, resolve_kaggle_root, verify_assets, import_helpers, sha256
    from inference_adapter import Helpers, FPNetEncoder, prepare_views
    from baseline_head import load_package, score_ensemble
    started = time.perf_counter()
    package, working = Path(package), Path(working)
    manifest = load_manifest(package / 'asset-manifest.json', expected['asset-manifest.json'])
    roots = {key: resolve_kaggle_root(input_root, dataset) for key, dataset in manifest['datasets'].items()}
    paths = verify_assets(manifest, roots)
    heads = load_package(package / 'baseline_heads.json', expected['baseline_heads.json'])
    helpers = Helpers(*import_helpers(paths, working / 'verified-code'))
    encoder = FPNetEncoder(paths['checkpoint'], manifest['assets']['checkpoint']['sha256'], helpers, device=device)
    plan = prepare_views(synthetic_records(), helpers)
    z, e = encoder.infer(plan.items)
    np.savez_compressed(working / 'synthetic-canary.npz', z=z, e=e)
    base = np.arange(32, dtype=np.float64).reshape(4, 8) / 16 - 1
    offsets = np.array([-2., -1., 0., 1.])
    head_scores = score_ensemble(heads, base, offsets)
    # Exercise first-use Numba with fabricated masses, not a real query.
    frag = helpers.frag.frag_features(np.array([50., 80., 120.]),
            [(np.array([51.007276], dtype=np.float32), np.array([1.], dtype=np.float32), '[M+H]+')])
    result = {'kind': 'synthetic_only_runtime_preflight', 'competition_spectra_read': False,
              'submission_generated': False, 'seconds': time.perf_counter() - started,
              'asset_manifest_sha256': expected['asset-manifest.json'],
              'head_sha256': expected['baseline_heads.json'],
              'synthetic_canary_sha256': sha256(working / 'synthetic-canary.npz'),
              'synthetic_head_scores': head_scores.tolist(),
              'synthetic_fragment_features': np.asarray(frag).tolist(),
              'environment': {'python': platform.python_version(), 'platform': platform.platform(),
                              'torch': torch.__version__, 'numpy': np.__version__, 'scipy': scipy.__version__,
                              'pandas': pd.__version__, 'numba': numba.__version__, 'rdkit': rdkit.__version__,
                              'device': device, 'gpu': torch.cuda.get_device_name() if device == 'cuda' else None,
                              'autocast_dtype': str(encoder.dtype)}}
    (working / 'runtime-preflight.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2), flush=True)
    return result
