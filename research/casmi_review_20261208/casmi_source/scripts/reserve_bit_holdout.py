"""Reserve all fresh identities before bit-level development or model fitting."""
import hashlib
import json
import os
import sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from casmi.bit_experiment import reserve_keys
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/voracity-casmi26'
OUT = ROOT / 'evidence/bit-holdout'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    identity = CACHE / 'baseline/official-train-identities.parquet'
    old_path = ROOT / 'evidence/fold-holdout/cohort.csv'
    audit = json.loads((ROOT / 'evidence/fold-holdout/audit.json').read_text())
    assert sha(identity) == audit['official_identity_cache_sha256']
    assert sha(old_path) == audit['cohort_sha256']
    structures = pd.read_parquet(CACHE / 'baseline/assets/casmi26-v2-pool/train_structs.parquet')
    keyed = pd.read_parquet(identity)
    assert structures.sid.equals(keyed.sid) and structures.smiles.equals(keyed.smiles)
    split_path = CACHE / 'baseline/fold-safe/split.parquet'
    assert sha(split_path) == 'dd62549f81b9540890e0da17a06d0dcd216a2781b2c31687bd333445fe57d45e'
    split = pd.read_parquet(split_path)
    structures['official_key'] = keyed.official_key
    pre = set(structures.loc[~structures.sid.isin(split.sid), 'official_key'].dropna())
    eligible = set(structures.loc[structures.sid.isin(split.loc[split.fold == 'hold', 'sid']), 'official_key'].dropna()) - pre
    opened = set(pd.read_csv(old_path).official_key)
    roles = reserve_keys(eligible, opened)
    rows = pd.DataFrame(sorted(roles.items()), columns=['official_key', 'role'])
    content = rows.to_csv(index=False, lineterminator='\n')
    OUT.mkdir(parents=True, exist_ok=True)
    destination = OUT / 'reservation.csv'
    if destination.exists() and destination.read_text() != content:
        raise ValueError('holdout reservation changed; never overwrite it')
    if not destination.exists():
        destination.write_text(content, encoding='utf-8', newline='')
    report = dict(seed=2026120601, counts=rows.role.value_counts().to_dict(),
                  old_development_molecules=len(opened), canonical_pretraining_overlap=0,
                  reservation_sha256=sha(destination), opened_cohort_sha256=sha(old_path),
                  identity_sha256=sha(identity), split_sha256=sha(split_path),
                  policy='Fresh validation/test excluded from feature fitting, screening, development CV and tuning. Train pool is eligible, not yet used.',
                  limitation='Fresh to this project, not independently verified untouched by historical upstream model development.')
    target = OUT / 'reservation.json'
    serialized = json.dumps(report, indent=2) + '\n'
    if target.exists() and target.read_text() != serialized:
        raise ValueError('reservation audit changed')
    target.write_text(serialized)
    print(serialized)


if __name__ == '__main__':
    main()
