"""Read-only calibration audit: saved fold metadata and public-demo score arrays.

No spectra, encoder, training routine, reservation, or holdout is loaded. Output
contains counts/hashes, not candidate identities. See GN-FUSION-AUDIT.md for use.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

import gn_fusion as GF
import m5_submission as M

HERE = Path(__file__).resolve().parent


def sha(path):
    with Path(path).open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def metadata_audit(folder, heads_path):
    paths = [folder / f'fold-{k}.json' for k in range(5)]
    folds = [read(p) for p in paths]
    pkg = read(heads_path)
    ext = [set(f['outer_stage']['external_ids']) for f in folds]
    train = [set(f['outer_stage']['training_ids']) for f in folds]
    assert sorted(i for e in ext for i in e) == list(range(1280)), 'development partition differs'
    matches = []
    for k, f in enumerate(folds):
        stage = f['outer_stage']
        saved = stage['baseline']
        pairs = [(p, m) for p, m in zip(saved['provenance'], saved['models']) if p['kind'] == 'external']
        assert len(pairs) == 1
        provenance, model = pairs[0]
        assert provenance['fit_ids'] == stage['training_ids']
        assert provenance['predicted_ids'] == stage['external_ids']
        match = all(model[name] == pkg['heads'][k][name] for name in ('coefficients', 'scale', 'beta'))
        assert match, 'deployment head differs from archived external head'
        matches.append(match)
    matrix = [[len(ext[k] & train[j]) for j in range(5)] for k in range(5)]
    return dict(
        fold_sha256=[sha(p) for p in paths], heads_sha256=sha(heads_path),
        deployment_heads_exactly_match_archived_external_heads=matches,
        external_counts=[len(x) for x in ext], declared_training_counts=[len(x) for x in train],
        own_score_model_training_overlap=[matrix[k][k] for k in range(5)],
        calibration_score_model_training_overlap=matrix,
        matrix_axes='rows: evaluated fold k; columns: cached-score model j; count of k in declared training set of j',
        interpretation='Individual cached predictions are OOF, but calibration on the other OOF folds is not end-to-end nested: their models were trained on members of the evaluated fold.',
        neural_calibration_scorer='one held-out fold head per query',
        deployment_neural_scorer=pkg['ensemble'],
        deployment_accuracy_disclosure=pkg['provenance']['deployment_ensemble_accuracy'],
        geometry_training_source='likely_frag.fit uses these outer_stage.training_ids; confirm_h3 dev scoring uses lf-models.json by held-out fold',
        geometry_provenance_limit='Code and declared training sets checked; lf-models.json does not archive per-model effective identity hashes. No independent coefficient refit performed.')


def saved_score_audit(windows_path, kaggle_path, temps):
    def load(path):
        with np.load(path, allow_pickle=False) as z:
            return {k: z[k] for k in z.files}
    a, b = load(windows_path), load(kaggle_path)
    for key in ('molecule_ids', 'offsets', 'pids', 'identities'):
        np.testing.assert_array_equal(a[key], b[key])
    counts = {str(w): dict(full_order_cross_platform=0, top25_cross_platform=0,
                          top1_cross_platform=0, top1_changed_from_N=0) for w in (0., .5, 1.)}
    endpoints = dict(N_full_order_mismatches=0, M5_full_order_mismatches=0)
    available = 0
    for q in range(len(a['molecule_ids'])):
        lo, hi = map(int, a['offsets'][q:q+2])
        orders = []
        for z in (a, b):
            d, s, ids = z['distances'][lo:hi, 1], z['b0'][lo:hi], z['identities'][lo:hi]
            current = [GF.order(d, s, ids, temps['T_G'], temps['T_N'], w)[0] for w in (0., .5, 1.)]
            expected_n = np.lexsort((ids, -s))
            expected_g = M.rank(d[:, None], s, column=0, identities=ids)[0]
            endpoints['N_full_order_mismatches'] += int(not np.array_equal(current[0], expected_n))
            endpoints['M5_full_order_mismatches'] += int(not np.array_equal(current[2], expected_g))
            orders.append(current)
        available += int(np.isfinite(a['distances'][lo:hi, 1]).all() and hi > lo)
        for j, w in enumerate((0., .5, 1.)):
            x, y = orders[0][j], orders[1][j]
            c = counts[str(w)]
            c['full_order_cross_platform'] += int(not np.array_equal(x, y))
            c['top25_cross_platform'] += int(not np.array_equal(x[:25], y[:25]))
            c['top1_cross_platform'] += int(not np.array_equal(x[:1], y[:1]))
            c['top1_changed_from_N'] += int(not np.array_equal(x[:1], orders[0][0][:1]))
    assert not any(endpoints.values()), 'component endpoint recovery failed'
    return dict(windows_sha256=sha(windows_path), kaggle_sha256=sha(kaggle_path),
                queries=len(a['molecule_ids']), candidates=len(a['pids']), G_available=available,
                endpoint_checks_across_two_exports=endpoints, diagnostic_weights=counts,
                scope='Existing unlabeled public-demo outputs only. 0.5 is a diagnostic, not a selected weight. No accuracy inference.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folds', required=True, type=Path)
    parser.add_argument('--heads', required=True, type=Path)
    parser.add_argument('--windows', required=True, type=Path)
    parser.add_argument('--kaggle', required=True, type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    dev_path = HERE / 'gn-fusion-dev.json'
    dev = read(dev_path)
    receipt = dict(schema=1, policy=GF.POLICY, no_empirical_fitting=True, no_encoder_run=True,
                   no_holdout_access=True, metadata=metadata_audit(args.folds, args.heads),
                   archived_development=dict(sha256=sha(dev_path), calibration=dev['X5_calibration'],
                                             frozen_temperatures=dev['frozen_temperatures']),
                   replay=saved_score_audit(args.windows, args.kaggle, dev['frozen_temperatures']),
                   calibration_validated_for_deployment=False,
                   source_sha256={p: sha(HERE / p) for p in ('gn_fusion.py', 'audit_gn_calibration.py',
                       'gn_fusion_dev.py', 'likely_frag.py', 'confirm_h3.py', 'lf-models.json')})
    args.out.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: receipt[k] for k in ('metadata', 'replay', 'calibration_validated_for_deployment')}, indent=2))


if __name__ == '__main__':
    main()
