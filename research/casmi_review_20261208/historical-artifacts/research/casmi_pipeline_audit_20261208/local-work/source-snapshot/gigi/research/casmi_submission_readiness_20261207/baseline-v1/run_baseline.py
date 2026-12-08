"""Offline baseline inference from measured spectra; no fit or research loader."""
from __future__ import annotations

import argparse
import json
import platform
import time
from pathlib import Path

from runtime_assets import load_manifest, verify_assets, import_helpers, resolve_kaggle_root, sha256


def read_measurements(path):
    import pandas as pd
    from inference_adapter import MEASURED_COLUMNS
    # The parquet schema can contain other columns; they are never loaded.
    frame = pd.read_parquet(path, columns=list(MEASURED_COLUMNS))
    if frame.empty or frame['molecule_id'].isna().any():
        raise ValueError('nonempty spectra and nonnull molecule IDs required')
    frame['molecule_id'] = frame['molecule_id'].astype(str)
    if (frame['molecule_id'].str.len() == 0).any():
        raise ValueError('nonempty molecule IDs required')
    return frame


def run(input_path, asset_manifest_path, asset_manifest_sha, head_path, head_sha,
        roots, working, device='cuda'):
    import numpy as np
    import pandas as pd
    import scipy
    import torch
    import rdkit
    import numba
    from inference_adapter import (Helpers, CandidateAssets, FPNetEncoder,
                                   prepare_views, build_evidence, canonical_identity)
    from baseline_head import load_package, score_ensemble, stable_order
    from submission_contract import write_submission

    started = time.perf_counter()
    working = Path(working)
    working.mkdir(parents=True, exist_ok=True)
    manifest = load_manifest(asset_manifest_path, asset_manifest_sha)
    if rdkit.__version__ != manifest['rdkit_version']:
        raise ValueError('official RDKit version mismatch before inference')
    print('Verifying frozen public assets', flush=True)
    paths = verify_assets(manifest, roots)
    package = load_package(head_path, head_sha)
    if device == 'cuda' and torch.cuda.is_available():
        torch.cuda.reset_peak_memory_stats()
    helpers = Helpers(*import_helpers(paths, working / 'verified-code'))
    if not np.array_equal(np.load(paths['pool_bits'], allow_pickle=False),
                          np.load(paths['fold_bits'], allow_pickle=False)):
        raise ValueError('candidate/encoder bit ordering mismatch')
    encoder = FPNetEncoder(paths['checkpoint'], manifest['assets']['checkpoint']['sha256'],
                           helpers, device=device, batch_size=manifest['encoder']['batch_size'])
    if encoder.nbits != manifest['encoder']['output_bits']:
        raise ValueError('encoder bit width differs from frozen manifest')
    pool = pd.read_parquet(paths['pool_meta'], columns=['smiles', 'mass', 'formula'])
    assets = CandidateAssets(pool, np.load(paths['pool_fp'], mmap_mode='r', allow_pickle=False),
                             np.load(paths['pool_frag_mass'], mmap_mode='r', allow_pickle=False),
                             np.load(paths['pool_frag_off'], mmap_mode='r', allow_pickle=False), encoder.nbits)
    input_path = Path(input_path)
    frame = read_measurements(input_path)
    plan = prepare_views(frame, helpers)
    loaded = time.perf_counter()
    print(f'Inferring {len(plan.items)} views for {len(plan.groups)} molecules on {device}', flush=True)
    z, e = encoder.infer(plan.items)
    encoded = time.perf_counter()
    predictions, counts, source_rows, used_rows = [], [], len(frame), 0
    for i, group in enumerate(plan.groups):
        evidence = build_evidence(group, z, e, assets, helpers)
        scores = score_ensemble(package, evidence.base8, evidence.baseline)
        order = stable_order(scores, evidence.identities)[:25]
        guesses = [str(pool.iloc[evidence.pids[j]].smiles) for j in order]
        predictions.append({'molecule_id': group.molecule_id, 'smiles': ';'.join(guesses)})
        counts.append(len(evidence.pids))
        used_rows += group.singles
        if (i + 1) % 25 == 0 or i + 1 == len(plan.groups):
            print(f'Ranked {i + 1}/{len(plan.groups)} molecules', flush=True)
    expected_ids = list(dict.fromkeys(frame['molecule_id']))
    write_submission(working / 'submission.csv', predictions, expected_ids, canonical_identity)
    finished = time.perf_counter()
    peak_host_bytes = None
    if platform.system() == 'Linux':
        import resource
        peak_host_bytes = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024
    receipt = {'schema': 1, 'kind': 'frozen_b0_inference', 'no_fitting': True,
               'asset_manifest_sha256': asset_manifest_sha, 'head_sha256': head_sha,
               'input_sha256': sha256(input_path), 'submission_sha256': sha256(working / 'submission.csv'),
               'molecules': len(plan.groups), 'source_spectra': source_rows, 'retained_spectra': used_rows,
               'views': len(plan.items), 'candidate_entries': sum(counts),
               'candidate_count_min': min(counts), 'candidate_count_max': max(counts),
               'candidate_count_median': float(np.median(counts)),
               'predicted_molecule_coverage': 1.0,
               'answer_candidate_recall': 'unknown; inference labels are not read',
               'device': device, 'encoder_autocast_dtype': str(encoder.dtype),
               'memory': {'process_peak_host_rss_bytes': peak_host_bytes,
                          'gpu_peak_allocated_bytes': torch.cuda.max_memory_allocated() if device == 'cuda' else None,
                          'gpu_peak_reserved_bytes': torch.cuda.max_memory_reserved() if device == 'cuda' else None,
                          'host_peak_scope': 'whole notebook process on Linux; not just model tensors'},
               'environment': {'python': platform.python_version(), 'system': platform.platform(),
                               'numpy': np.__version__, 'pandas': pd.__version__, 'scipy': scipy.__version__,
                               'torch': torch.__version__, 'rdkit': rdkit.__version__, 'numba': numba.__version__,
                               'gpu': torch.cuda.get_device_name() if device == 'cuda' else None},
               'seconds': {'load_verify_prepare': loaded - started, 'encoder': encoded - loaded,
                           'candidate_features_ranking_csv': finished - encoded, 'total': finished - started}}
    (working / 'inference-audit.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2), flush=True)
    return receipt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--manifest-sha', required=True)
    parser.add_argument('--head', type=Path, required=True)
    parser.add_argument('--head-sha', required=True)
    parser.add_argument('--input-root', type=Path, default=Path('/kaggle/input'))
    parser.add_argument('--working', type=Path, default=Path('/kaggle/working'))
    parser.add_argument('--device', choices=['cpu', 'cuda'], default='cuda')
    args = parser.parse_args()
    manifest = load_manifest(args.manifest, args.manifest_sha)
    roots = {key: resolve_kaggle_root(args.input_root, dataset)
             for key, dataset in manifest['datasets'].items()}
    run(args.input, args.manifest, args.manifest_sha, args.head, args.head_sha,
        roots, args.working, args.device)


if __name__ == '__main__':
    main()
