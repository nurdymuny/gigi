"""Predeclared first64-view FP16 diagnostic; no fitting or accuracy evaluation."""
from __future__ import annotations

import json
from pathlib import Path
import time

import numpy as np
import pandas as pd
import torch

from baseline_head import load_package, score_ensemble, stable_order
from inference_adapter import Helpers, FPNetEncoder, NoCandidatesError, prepare_views, build_evidence
from runtime_assets import load_manifest, verify_assets, import_helpers
from verify_development import (HERE, CACHE, WORK, MANIFEST_HASH, RESERVATION, sha, read,
                                require, measured_records, load_assets)


def delta(actual, reference):
    require(actual.shape == reference.shape, 'encoder output shape changed')
    require(np.isfinite(actual).all() and np.isfinite(reference).all(), 'nonfinite encoder output')
    difference = actual.astype(float) - reference.astype(float)
    return dict(max_abs=float(np.max(np.abs(difference))), rms=float(np.sqrt(np.mean(difference ** 2))),
                exact_values=int(np.count_nonzero(actual == reference)), values=int(actual.size))


def main():
    began = time.perf_counter()
    output = HERE / 'encoder-fp16-diagnostic'
    output.mkdir(exist_ok=True)
    protocol = read(HERE / 'development-parity/freeze.json')
    manifest = load_manifest(HERE / 'asset-manifest.json', MANIFEST_HASH)
    paths = verify_assets(manifest, dict(pool=CACHE / 'baseline/assets/casmi26-v2-pool',
        models=CACHE / 'baseline/assets/casmi26-v3-models', folds=CACHE / 'baseline/fold-safe'))
    original = CACHE / 'pilot-v1'
    files = dict(groups=original / 'groups.json', spectra=original / 'spectra.parquet',
                 encoder_cache=original / 'fpnet-predictions.npz')
    for name, path in files.items():
        require(sha(path) == protocol['inputs'][name], 'opened input changed: ' + name)
    require(sha(WORK / 'evidence/bit-holdout/reservation.csv') == RESERVATION, 'reservation changed')
    groups = read(files['groups'])
    sources = {name: sha(HERE / name) for name in ('verify_encoder_fp16.py', 'ENCODER_FP16_PROTOCOL.md',
               'verify_development.py', 'inference_adapter.py', 'baseline_head.py', 'runtime_assets.py')}
    for name in ('verify_development.py', 'inference_adapter.py', 'baseline_head.py', 'runtime_assets.py'):
        require(sources[name] == protocol['sources'][name], 'main parity source changed')
    frozen = dict(protocol_sha256=sha(HERE / 'ENCODER_FP16_PROTOCOL.md'), sources=sources,
        original_parity_freeze_sha256=sha(HERE / 'development-parity/freeze.json'),
        input_sha256={name: sha(path) for name, path in files.items()},
        asset_manifest_sha256=MANIFEST_HASH, views='first64 global views', batch_size=16,
        device='cuda', forced_dtype='torch.float16', accuracy_evaluation=False)
    freeze_path = output / 'freeze.json'
    require(not freeze_path.exists() or read(freeze_path) == frozen, 'FP16 diagnostic freeze changed')
    freeze_path.write_text(json.dumps(frozen, indent=2) + '\n', encoding='utf-8')
    chem, fpnet, spec, frag = import_helpers(paths, HERE / 'local-work/fp16')
    helpers = Helpers(chem, fpnet, spec, frag)
    plan = prepare_views(measured_records(pd.read_parquet(files['spectra']), [g['key'] for g in groups]), helpers)
    require(len(plan.items) == 9798, 'view count changed')
    encoder = FPNetEncoder(paths['checkpoint'], manifest['assets']['checkpoint']['sha256'], helpers,
                           device='cuda', batch_size=16, threads=4)
    encoder.dtype = torch.float16
    z, e = encoder.infer(plan.items[:64])
    with np.load(files['encoder_cache']) as cache:
        zcache, ecache = cache['z'], cache['e']
    logits, elements = delta(z, zcache[:64]), delta(e, ecache[:64])
    heads = read(HERE / 'head-assets.json')
    package = load_package(HERE / 'assets/baseline_heads.json', heads['assets']['baseline_heads.json'])
    assets = load_assets(paths, helpers, manifest['encoder']['output_bits'])
    results = []
    for group in plan.groups:
        if group.start + group.singles + group.merges > 64:
            continue
        try:
            current = build_evidence(group, z, e, assets, helpers)
            reference = build_evidence(group, zcache, ecache, assets, helpers)
        except NoCandidatesError:
            results.append(dict(molecule_id=group.molecule_id, no_candidates=True))
            continue
        require(current.identities == reference.identities, 'dtype changed candidate universe')
        new = score_ensemble(package, current.base8, current.baseline)
        old = score_ensemble(package, reference.base8, reference.baseline)
        current_order, reference_order = stable_order(new, current.identities), stable_order(old, reference.identities)
        results.append(dict(molecule_id=group.molecule_id, candidates=len(new), scores=delta(new, old),
            full_order_changed=current_order != reference_order,
            top25_changed=current_order[:25] != reference_order[:25], top1_changed=current_order[0] != reference_order[0]))
    require(bool(results), 'no complete query in fixed encoder slice')
    for name, expected in sources.items():
        require(sha(HERE / name) == expected, 'diagnostic source changed: ' + name)
    result = dict(completed=True, diagnostic_not_equivalence_claim=True,
        local_hardware_not_kaggle_t4=True, gpu=torch.cuda.get_device_name(0), torch=torch.__version__,
        forced_dtype='torch.float16', cache_dtype='original BF16 inference exported as float32',
        view_count=64, logits=logits, elements=elements, complete_queries=results,
        rank_changes={name: sum(item.get(name, False) for item in results)
                      for name in ('full_order_changed', 'top25_changed', 'top1_changed')},
        freeze_sha256=sha(freeze_path), holdout_sealed=True, reservation_sha256=RESERVATION,
        no_model_fit=True, accuracy_evaluated=False, seconds=time.perf_counter() - began)
    (output / 'audit.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
