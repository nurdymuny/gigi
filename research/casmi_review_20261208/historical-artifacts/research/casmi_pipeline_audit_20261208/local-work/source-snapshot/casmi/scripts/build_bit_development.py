"""Build sparse bit contributions from opened-cohort cached logits; no fresh data."""
import hashlib
import json
import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.bit_experiment import bit_contributions
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/voracity-casmi26'
OLD = CACHE / 'pilot-v1'
OUT = CACHE / 'bits-v1/development'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    if (OUT / 'manifest.json').exists():
        raise ValueError('development inputs already frozen; do not overwrite')
    reservation_path = ROOT / 'evidence/bit-holdout/reservation.csv'
    reservation_audit = json.loads((ROOT / 'evidence/bit-holdout/reservation.json').read_text())
    assert sha(reservation_path) == reservation_audit['reservation_sha256']
    reserved = set(pd.read_csv(reservation_path).official_key)
    old_audit = json.loads((ROOT / 'evidence/fold-holdout/feature-build.json').read_text())
    peak_audit = json.loads((ROOT / 'evidence/fold-holdout/peak-overlap-audit.json').read_text())
    assert sha(OLD / 'groups.json') == old_audit['groups_sha256']
    assert sha(OLD / 'features.npz') == old_audit['features_sha256']
    assert sha(OLD / 'spectra.parquet') == peak_audit['spectra_sha256']
    groups = json.loads((OLD / 'groups.json').read_text())
    assert not ({g['key'] for g in groups} & reserved), 'fresh identity exposed to development'
    assert [g['key'] for g in groups] == sorted(g['key'] for g in groups)
    pool = CACHE / 'baseline/assets/casmi26-v2-pool/pool_fp.npy'
    pinned = json.loads((ROOT / 'evidence/fold-holdout/asset-checksums.json').read_text())
    assert sha(pool) == pinned['casmi26-v2-pool/pool_fp.npy']
    packed = np.load(pool, mmap_mode='r')
    spectra = pd.read_parquet(OLD / 'spectra.parquet')
    with np.load(OLD / 'fpnet-predictions.npz') as predictions:
        assert predictions['view_hash'].item() == sha(OLD / 'spectra.parquet')
        logits = predictions['z']
    all_bits, all_base, all_context, baseline, lengths, alignment = [], [], [], [], [], []
    offset = 0
    with np.load(OLD / 'features.npz') as features:
        for i, group in enumerate(groups):
            rows = spectra[spectra.official_key == group['key']].sort_values('row_id')
            rows = rows.groupby('ionization_mode', sort=True).head(8)
            singles, merges = len(rows), len(set(rows.ionization_mode))
            assert singles == group['spectra']
            z = logits[offset + singles:offset + singles + merges].astype(float).mean(axis=0) if merges else np.zeros(logits.shape[1])
            contribution = bit_contributions(packed[group['pids']], z)
            raw = features[f'base_{i}'][:, 3]
            np.testing.assert_allclose(np.asarray(contribution.sum(axis=1)).ravel(), raw, rtol=1e-10, atol=1e-9)
            std = float(np.std(raw)) if len(raw) else 1.
            std = std if std > 1e-12 else 1.
            all_bits.append(contribution / std)
            all_base.append(sparse.csr_matrix(features[f'x_{i}'][:, :8]))
            all_context.append(sparse.csr_matrix(features[f'x_{i}']))
            baseline.extend(raw / std); lengths.append(len(raw))
            alignment.append(dict(key=group['key'], start=offset, singles=singles, merges=merges, score_scale=std))
            offset += singles + merges
    assert offset == len(logits)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, blocks in [('bits', all_bits), ('base8', all_base), ('context32', all_context)]:
        matrix = sparse.vstack(blocks, format='csr')
        matrix.eliminate_zeros()
        sparse.save_npz(OUT / f'{name}.npz', matrix)
        print(f'{name}: {matrix.shape}, {matrix.nnz} nonzeros', flush=True)
    np.savez_compressed(OUT / 'layout.npz', baseline=np.array(baseline), lengths=np.array(lengths))
    (OUT / 'groups.json').write_text(json.dumps(groups))
    (OUT / 'view-alignment.json').write_text(json.dumps(alignment, indent=2))
    report = dict(molecules=len(groups), candidates=sum(lengths), bits=logits.shape[1], views=offset,
                  fresh_identities_accessed=0, bit_sum_matches_merged_score=True,
                  reservation_sha256=sha(reservation_path), source_logits_sha256=sha(OLD / 'fpnet-predictions.npz'),
                  source_fingerprints_sha256=sha(pool), source_groups_sha256=sha(OLD / 'groups.json'),
                  files={p.name: sha(p) for p in OUT.iterdir() if p.is_file()})
    (OUT / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n')
    evidence = ROOT / 'evidence/bit-development'
    evidence.mkdir(parents=True, exist_ok=True)
    (evidence / 'input-manifest.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'files'}, indent=2))


if __name__ == '__main__':
    main()
