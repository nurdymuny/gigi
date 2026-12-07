"""Build shared candidate evidence from immutable measured spectra and FPNet.

No model fitting or ranking metric is performed here. Truth is attached only
after candidate generation and feature construction. See FOLD_SAFE_PROTOCOL.md.
"""
import hashlib
import importlib
import json
import os
import sys
import time
import types
from pathlib import Path

os.environ.setdefault('OMP_NUM_THREADS', '4')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '4')
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.ranking import canonical_identity, mass_candidates, expand_context
from casmi.peaks import peak_digest
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/voracity-casmi26'
ASSETS = CACHE / 'baseline/assets'
POOL = ASSETS / 'casmi26-v2-pool'
OUT = CACHE / 'pilot-v1'
EVIDENCE = ROOT / 'evidence/fold-holdout'
BASE_NAMES = ['fp_mean', 'fp_max', 'fp_min', 'fp_merged', 'soft_tanimoto',
              'element_agreement', 'precursor_agreement', 'fragment_coverage']
FEATURE_NAMES = [name + suffix for suffix in ['', '_positive_fraction', '_high_energy', '_multiple_spectra'] for name in BASE_NAMES]


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def load_upstream():
    path = ASSETS / 'casmi26-v3-models/code/casmi'
    manifest = json.loads((ROOT / 'outputs/public-baseline/assets-docs/MANIFEST.json').read_text())['files']
    for name in ['chem.py', 'fpnet.py', 'spectra.py', 'frag.py']:
        if sha(path / name) != manifest[f'v3_models/code/casmi/{name}']['sha256']:
            raise ValueError('upstream source changed: ' + name)
    package = types.ModuleType('public_casmi')
    package.__path__ = [str(path)]
    sys.modules['public_casmi'] = package
    return [importlib.import_module('public_casmi.' + name) for name in ['chem', 'fpnet', 'spectra', 'frag']]


def extract_and_audit(cohort):
    destination = OUT / 'spectra.parquet'
    if destination.exists():
        return pd.read_parquet(destination)
    raw = CACHE / 'data/raw/train.parquet'
    wanted = set(cohort.inchikey14)
    raw_to_key = dict(zip(cohort.inchikey14, cohort.official_key))
    columns = ['inchikey14', 'ms2_mzs', 'ms2_normalized_intensities', 'precursor_mz',
               'adduct', 'collision_energy_ev', 'ionization_mode', 'ingest_lib', 'instrument_type', 'normalized_smiles']
    selected, offset = [], 0
    for batch in pq.ParquetFile(raw).iter_batches(batch_size=16384, columns=columns):
        ids = batch.column(0).to_pylist()
        take = [i for i, k in enumerate(ids) if k in wanted]
        if take:
            rows = batch.take(np.array(take)).to_pylist()
            for i, row in zip(take, rows):
                row['row_id'] = offset + i
                row['official_key'] = raw_to_key[row['inchikey14']]
                if canonical_identity(row['normalized_smiles']) != row['official_key']:
                    raise ValueError(f'raw/published structure identity disagreement at source row {offset + i}')
                row['peak_sha256'] = peak_digest(row['ms2_mzs'], row['ms2_normalized_intensities'])
                selected.append(row)
        offset += batch.num_rows
    print(f'extracted {len(selected)} selected spectra; auditing all measured spectra', flush=True)
    owners = {}
    for row in selected:
        owners.setdefault(row['peak_sha256'], set()).add(row['official_key'])
    st = pd.read_parquet(POOL / 'train_structs.parquet', columns=['sid', 'inchikey14'])
    keyed = pd.read_parquet(CACHE / 'baseline/official-train-identities.parquet')
    st['official_key'] = keyed.official_key
    mapping = dict(zip(st.inchikey14, st.official_key))
    conflicts = set()
    for j, batch in enumerate(pq.ParquetFile(raw).iter_batches(batch_size=16384, columns=columns[:3])):
        for row in batch.to_pylist():
            digest = peak_digest(row['ms2_mzs'], row['ms2_normalized_intensities'])
            if digest in owners and owners[digest] != {mapping.get(row['inchikey14'])}:
                conflicts.add(digest)
        if (j + 1) % 40 == 0:
            print(f'peak audit: {(j + 1) * 16384} rows', flush=True)
    good = [r for r in selected if r['peak_sha256'] not in conflicts]
    df = pd.DataFrame(good)
    df.to_parquet(destination, index=False)
    report = dict(source_rows=offset, selected_rows=len(selected), usable_rows=len(good),
                  raw_selected_identity_parity=True,
                  conflicting_peak_hashes=len(conflicts), removed_rows=len(selected) - len(good),
                  rule='identical sorted float64 peak coordinates and intensities under different official identities are excluded from query inputs',
                  source_sha256=sha(raw), spectra_sha256=sha(destination))
    (EVIDENCE / 'peak-overlap-audit.json').write_text(json.dumps(report, indent=2) + '\n')
    return df


def energy_values(row):
    value = row['collision_energy_ev']
    values = np.asarray([] if value is None else value, float).reshape(-1)
    return values[np.isfinite(values)]


def model_item(row, chem, fpnet, mz=None, intensity=None, energy=None, n_merged=None):
    mz = row['ms2_mzs'] if mz is None else mz
    intensity = row['ms2_normalized_intensities'] if intensity is None else intensity
    energies = energy_values(row)
    ce = (float(energies.mean()) if len(energies) else np.nan) if energy is None else energy
    pm, pi = fpnet.prep_peaks(mz, intensity, row['precursor_mz'])
    return dict(mz=pm, it=pi, prec=float(row['precursor_mz']), adduct_ix=chem.adduct_index(row['adduct']),
                ce=ce if np.isfinite(ce) else 0., ce_known=float(np.isfinite(ce)),
                n_merged=min(max(1, len(energies)) if n_merged is None else n_merged, 8),
                mode=1. if str(row['ionization_mode']).lower() in ['positive', 'pos', '1'] else -1.)


def main():
    started = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    cache_reused = (OUT / 'spectra.parquet').exists() and (OUT / 'fpnet-predictions.npz').exists()
    cohort_path = EVIDENCE / 'cohort.csv'
    audit = json.loads((EVIDENCE / 'audit.json').read_text())
    if sha(cohort_path) != audit['cohort_sha256']:
        raise ValueError('frozen cohort changed')
    identity_path = CACHE / 'baseline/official-train-identities.parquet'
    if sha(identity_path) != audit['official_identity_cache_sha256']:
        raise ValueError('official identity cache changed')
    manifest = json.loads((ROOT / 'outputs/public-baseline/assets-docs/MANIFEST.json').read_text())['files']
    for name in ['pool_meta.parquet', 'pool_fp.npy', 'pool_frag_mass.npy', 'pool_frag_off.npy']:
        if sha(POOL / name) != manifest['v2_pool/' + name]['sha256']:
            raise ValueError('candidate asset changed: ' + name)
    identity_cache = pd.read_parquet(identity_path)
    key_by_smiles = dict(zip(identity_cache.smiles, identity_cache.official_key))
    cohort = pd.read_csv(cohort_path)
    spectra = extract_and_audit(cohort)
    chem, fpnet, spec, frag = load_upstream()
    pool = pd.read_parquet(POOL / 'pool_meta.parquet')
    mass = pool.mass.to_numpy(float)
    assert np.all(np.diff(mass) >= 0)
    packed = np.load(POOL / 'pool_fp.npy', mmap_mode='r')
    fragments = np.load(POOL / 'pool_frag_mass.npy', mmap_mode='r')
    frag_off = np.load(POOL / 'pool_frag_off.npy', mmap_mode='r')
    import torch
    torch.set_num_threads(4)
    torch.manual_seed(628431)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    checkpoint = CACHE / 'baseline/fold-safe/fpnet_fold0.pt'
    config = json.loads((CACHE / 'baseline/fold-safe/MODEL_INPUTS.json').read_text())
    if sha(checkpoint) != config['checkpoint_sha256']:
        raise ValueError('checkpoint changed')
    ck = torch.load(checkpoint, map_location='cpu', weights_only=True)
    model = fpnet.FPNet(ck['nbits'], d=ck['d'], layers=ck['layers'], heads=ck.get('heads', 8))
    model.load_state_dict(ck['model'], strict=True)
    model.to(device).eval()
    dtype = fpnet.autocast_dtype(device)
    print(f'Loaded published model: {device}, {dtype}, {model.nbits} bits', flush=True)
    def infer(items):
        zs, es = [], []
        with torch.inference_mode():
            for start in range(0, len(items), 16):
                with torch.autocast('cuda', dtype=dtype, enabled=device == 'cuda'):
                    z, e = model(*fpnet.collate(items[start:start + 16], device))
                zs.append(z.float().cpu().numpy()); es.append(e.float().cpu().numpy())
        return np.concatenate(zs), np.concatenate(es)
    molecules, views, grouped_rows = [], [], {}
    for key in sorted(set(cohort.official_key)):
        rows = spectra[spectra.official_key == key].sort_values('row_id')
        rows = rows.groupby('ionization_mode', sort=True).head(8).to_dict('records')
        grouped_rows[key] = rows
        singles = [model_item(r, chem, fpnet) for r in rows]
        merges = []
        for mode in sorted({r['ionization_mode'] for r in rows}):
            group = [r for r in rows if r['ionization_mode'] == mode]
            mz, it = spec.merge_spectra([(r['ms2_mzs'], r['ms2_normalized_intensities']) for r in group])
            energies = [v for r in group for v in energy_values(r)]
            merges.append(model_item(group[0], chem, fpnet, mz, it,
                                     float(np.mean(energies)) if energies else np.nan,
                                     sum(max(1, len(energy_values(r))) for r in group)))
        lo = len(views); views.extend(singles + merges)
        molecules.append(dict(key=key, start=lo, singles=len(singles), merges=len(merges)))
    prediction_path = OUT / 'fpnet-predictions.npz'
    if prediction_path.exists():
        pred = np.load(prediction_path); z, e = pred['z'], pred['e']
        if pred['view_hash'].item() != sha(OUT / 'spectra.parquet'):
            raise ValueError('prediction cache belongs to different inputs')
    else:
        z, e = infer(views)
        np.savez_compressed(prediction_path, z=z, e=e, view_hash=sha(OUT / 'spectra.parquet'))
    print(f'Inferred {len(views)} single/merged spectral views', flush=True)
    role_map = dict(zip(cohort.official_key, cohort.role))
    from concurrent.futures import ProcessPoolExecutor
    from scripts import candidate_features as candidates
    tasks = [(i, mol, grouped_rows[mol['key']], role_map[mol['key']]) for i, mol in enumerate(molecules)]
    candidates.initialize()
    serial = {i: candidates.calculate(tasks[i]) for i in range(min(4, len(tasks)))}
    candidates.STATE = None
    os.environ['OPENBLAS_NUM_THREADS'] = '1'
    os.environ['OMP_NUM_THREADS'] = '1'
    data, records = {}, []
    with ProcessPoolExecutor(max_workers=6, initializer=candidates.initialize) as workers:
        for i, x, rawbase, record in workers.map(candidates.calculate, tasks, chunksize=4):
            assert i == len(records) and record['key'] == tasks[i][1]['key'], 'candidate result alignment changed'
            if i in serial:
                np.testing.assert_allclose(x, serial[i][1], rtol=1e-10, atol=1e-10)
                np.testing.assert_allclose(rawbase, serial[i][2], rtol=1e-10, atol=1e-10)
                assert record == serial[i][3], 'parallel candidate lists changed'
            data[f'x_{i}'] = x; data[f'base_{i}'] = rawbase
            records.append(record)
            if (i + 1) % 50 == 0:
                print(f'candidate features: {i + 1}/{len(molecules)}', flush=True)
    np.savez_compressed(OUT / 'features.npz', **data)
    (OUT / 'groups.json').write_text(json.dumps(records))
    report = dict(molecules=len(records), views=len(views), features=FEATURE_NAMES, device=device,
                  torch=torch.__version__, elapsed_seconds=time.perf_counter() - started,
                  workers=6, serial_parallel_checks=len(serial), input_cache_reused=cache_reused,
                  cohort_sha256=sha(cohort_path), groups_sha256=sha(OUT / 'groups.json'),
                  features_sha256=sha(OUT / 'features.npz'), checkpoint_sha256=sha(checkpoint))
    (EVIDENCE / 'feature-build.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2), flush=True)


if __name__ == '__main__':
    main()
