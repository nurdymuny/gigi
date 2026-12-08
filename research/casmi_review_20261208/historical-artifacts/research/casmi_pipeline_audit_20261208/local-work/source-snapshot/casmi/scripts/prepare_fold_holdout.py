"""Verify public assets, re-key identities, then freeze a label-independent cohort.

Run once before fitting or looking at held-out ranking results. Source datasets
and model weights remain in the local cache and are not redistributed.
"""
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.ranking import canonical_identity, require_excluded
from casmi.evaluation import assign_split, assert_disjoint
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/voracity-casmi26'


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    out = ROOT / 'evidence/fold-holdout'
    out.mkdir(parents=True, exist_ok=True)
    assets = CACHE / 'baseline/assets'
    fold = CACHE / 'baseline/fold-safe'
    manifest = json.loads((ROOT / 'outputs/public-baseline/assets-docs/MANIFEST.json').read_text())['files']
    verified = {}
    for meta in manifest.values():
        path = assets / meta['path']
        if path.exists():
            digest = sha(path)
            if digest != meta['sha256']:
                raise ValueError(f'asset hash mismatch: {path}')
            verified[meta['path']] = digest
    config = json.loads((fold / 'MODEL_INPUTS.json').read_text())
    for name in ['checkpoint', 'fp_bits']:
        path = fold / config[name]
        digest = sha(path)
        if digest != config[name + '_sha256']:
            raise ValueError(f'model hash mismatch: {path}')
        verified[config[name]] = digest
    verified['split.parquet'] = sha(fold / 'split.parquet')
    if verified['split.parquet'] != 'dd62549f81b9540890e0da17a06d0dcd216a2781b2c31687bd333445fe57d45e':
        raise ValueError('published exclusion split changed')
    (out / 'asset-checksums.json').write_text(json.dumps(verified, indent=2) + '\n')
    st = pd.read_parquet(assets / 'casmi26-v2-pool/train_structs.parquet')
    split = pd.read_parquet(fold / 'split.parquet')
    keyed = CACHE / 'baseline/official-train-identities.parquet'
    if not keyed.exists():
        print(f'Canonicalizing {len(st)} structures under official metric', flush=True)
        with ProcessPoolExecutor(max_workers=6) as pool:
            keys = []
            for i, key in enumerate(pool.map(canonical_identity, st.smiles, chunksize=128), 1):
                keys.append(key)
                if i % 10000 == 0:
                    print(f'canonicalized {i}/{len(st)}', flush=True)
        pd.DataFrame({'sid': st.sid, 'smiles': st.smiles, 'official_key': keys}).to_parquet(keyed, index=False)
    keys = pd.read_parquet(keyed)
    if not keys.sid.equals(st.sid) or not keys.smiles.equals(st.smiles):
        raise ValueError('identity cache does not match source structures')
    st['official_key'] = keys.official_key
    excluded = set(split.sid)
    pre = st[~st.sid.isin(excluded)]
    prekeys = set(pre.official_key.dropna())
    held = st[st.sid.isin(split.loc[split.fold == 'hold', 'sid'])].copy()
    aliased = held.official_key.isin(prekeys)
    unresolved = held.official_key.isna()
    held = held[~aliased & ~unresolved].drop_duplicates('official_key')
    held['role'] = held.official_key.map(assign_split)
    held['selection_hash'] = held.official_key.map(lambda k: hashlib.sha256(f'cohort-v1:628431:{k}'.encode()).hexdigest())
    sizes = {'train': 512, 'validation': 256, 'test': 512}
    cohort = pd.concat([held[held.role == role].sort_values('selection_hash').head(n) for role, n in sizes.items()])
    assert_disjoint({r: cohort.loc[cohort.role == r, 'official_key'] for r in sizes})
    valid_pre = pre.dropna(subset=['official_key'])
    require_excluded(dict(zip(cohort.sid, cohort.official_key)), dict(zip(valid_pre.sid, valid_pre.official_key)))
    selected_keys = set(cohort.official_key)
    # Include all excluded raw identities for a selected official identity.
    members = st[st.official_key.isin(selected_keys)].copy()
    members['role'] = members.official_key.map(dict(zip(cohort.official_key, cohort.role)))
    dest = out / 'cohort.csv'
    content = members[['sid', 'inchikey14', 'official_key', 'role']].sort_values('sid').to_csv(index=False, lineterminator='\n')
    if dest.exists() and dest.read_text() != content:
        raise ValueError('frozen cohort changed; create a separately named protocol')
    dest.write_text(content)
    report = dict(training_structure_rows=len(st), excluded_rows=len(split),
                  canonical_alias_rows_removed=int(aliased.sum()), unparseable_held_rows=int(unresolved.sum()),
                  unparseable_pretraining_rows=int(pre.official_key.isna().sum()),
                  counts=cohort.role.value_counts().to_dict(), raw_member_rows=len(members),
                  cohort_sha256=sha(dest), official_identity_cache_sha256=sha(keyed),
                  limitation='Published exclusion audit, not independent reconstruction of historical model training.')
    (out / 'audit.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2), flush=True)


if __name__ == '__main__':
    main()
