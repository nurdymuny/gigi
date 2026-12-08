"""Independent post-run membership, native-version and non-degradation audit."""
import hashlib
import json
import os
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
CACHE = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/voracity-casmi26/bits-v1/development'


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    groups = json.loads((CACHE / 'groups.json').read_text())
    old = {g['key'] for g in groups}
    reserved = set(pd.read_csv(ROOT / 'evidence/bit-holdout/reservation.csv').official_key)
    assert len(old) == 1280 and not old & reserved
    expected_engine = json.loads((ROOT / 'evidence/ranking-pilot-v1/selection-before-test.json').read_text())['engine_binary_sha256']
    checks = 0
    counts = {}
    for folder, pattern, expected in [('bit-dense-gate', 'repeat-*-fold-*.json', 20), ('bit-working-sets', 'variance-*-*.json', 20), ('bit-working-sets', 'hash-*-*.json', 20)]:
        files = sorted((ROOT / 'evidence' / folder).glob(pattern))
        assert len(files) == expected, (folder, pattern, len(files))
        seen = {}
        for path in files:
            record = json.loads(path.read_text())
            train, test, inner = map(set, [record['train'], record['test'], record['inner_validation']])
            assert train | test == old and not train & test and inner < train
            assert len(test) == 256 and not (train | test) & reserved
            for name, scores in record['scores'].items():
                assert set(scores) == test, (path, name)
                assert all(0 <= value <= 1 for value in scores.values())
            previous = seen.setdefault(record['repeat'], set())
            assert not previous & test
            previous.update(test)
            if folder == 'bit-working-sets':
                receipt_path = CACHE / f'native/{record["rule"]}-{record["repeat"]}-{record["fold"]}/receipts.json'
                assert sha(receipt_path) == record['native_receipts_sha256']
                receipts = json.loads(receipt_path.read_text())
                assert receipts['binary_sha256'] == expected_engine
                for budget in [1, 2, 4]:
                    proposal = record['native_proposals'][f'v2:{budget}']
                    forward = record['native_proposals'][f'forward:{budget}']
                    assert len(proposal['support']) <= budget
                    assert proposal['loss'] <= forward['loss'] + 1e-7
                    checks += 1
                assert record['compact_rows'] <= 65
        assert len(seen) == 4 and all(keys == old for keys in seen.values())
        counts[pattern] = len(files)
    for folder in ['bit-dense-gate', 'bit-working-sets']:
        frozen = json.loads((ROOT / 'evidence' / folder / 'freeze.json').read_text())
        filename = 'run_bit_dense_gate.py' if folder == 'bit-dense-gate' else 'run_bit_working_sets.py'
        assert sha(ROOT / 'scripts' / filename) == frozen['source_sha256']
    report = dict(fold_counts=counts, old_development_identities=1280, reserved_identities=len(reserved),
                  reservation_overlap=0, all_outer_and_inner_splits_disjoint=True,
                  native_forward_retention_checks=checks, all_native_binary_hashes=expected_engine,
                  full_receipt_hashes_verified=True, fresh_results_opened=False)
    destination = ROOT / 'evidence/bit-final-audit.json'
    destination.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
