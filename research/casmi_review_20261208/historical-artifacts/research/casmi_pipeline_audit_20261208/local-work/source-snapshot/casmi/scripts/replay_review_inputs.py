"""Run from the exported review folder. No Kaggle, CUDA or live engine required."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS', '4')
import hashlib
import json
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'source/reference'), str(ROOT / 'source/workbench')]


def verify_manifest(root):
    manifest = json.loads((root / 'MANIFEST.json').read_text())
    for name, expected in manifest.items():
        with (root / name).open('rb') as handle:
            actual = hashlib.file_digest(handle, 'sha256').hexdigest()
        if actual != expected['sha256']:
            raise ValueError('Review input checksum mismatch: ' + name)
    return len(manifest)


def main():
    count = verify_manifest(ROOT)
    from experiments.voracity_dual.algorithm import PreparedDictionary, query
    from casmi.ranking import stable_rank
    from casmi.evaluation import molecule_scores
    selection = json.loads((ROOT / 'evidence/ranking-pilot-v1/selection-before-test.json').read_text())
    predictions = json.loads((ROOT / 'inputs/predictions.json').read_text())
    expected_scores = json.loads((ROOT / 'evidence/ranking-pilot-v1/per-molecule-scores.json').read_text())
    groups = json.loads((ROOT / 'inputs/groups.json').read_text())
    with np.load(ROOT / 'inputs/fit-inputs.npz') as fit:
        d, y, active, scale = [fit[k] for k in ['dictionary', 'target', 'active', 'scales']]
    prepared = PreparedDictionary.prepare(d)
    observation = prepared.project(y)
    output = {'verified_files': count, 'matrix_shape': list(d.shape), 'methods': {}}
    with np.load(ROOT / 'inputs/features.npz') as features:
        for method in ['forward', 'forward_swap', 'backward', 'hybrid', 'v2', 'v2_no_context']:
            columns = np.flatnonzero(active < 8) if method == 'v2_no_context' else np.arange(len(active))
            frame = PreparedDictionary.prepare(d[:, columns]) if method == 'v2_no_context' else prepared
            obs = frame.project(y) if method == 'v2_no_context' else observation
            result = query(frame, obs, 4, 'v2' if method == 'v2_no_context' else method)
            archived = selection['fit_report'][method]['result']
            assert result.backward_status == archived['backward_status'], method
            assert list(result.fit.support) == archived['support'], method
            np.testing.assert_allclose(result.fit.loss, archived['loss'], rtol=1e-8, atol=1e-8)
            np.testing.assert_allclose(result.fit.coefficients, archived['coefficients'], rtol=1e-6, atol=1e-8)
            coef = np.zeros(len(active))
            coef[columns[list(result.fit.support)]] = result.fit.coefficients
            guessed, truth = {}, {}
            for i, group in enumerate(groups):
                if group['role'] != 'test':
                    continue
                values = (features[f'x_{i}'][:, active] / scale) @ coef
                ranked = [group['candidates'][j] for j in stable_rank(values, group['candidates'])][:25]
                assert ranked == predictions[method][group['key']], (method, group['key'])
                guessed[group['key']] = ranked
                truth[group['key']] = group['key']
            scores = molecule_scores(truth, guessed)
            assert scores == expected_scores[method], method
            output['methods'][method] = dict(loss=result.fit.loss, mrr25=float(np.mean(list(scores.values()))),
                                            support_original=active[columns[list(result.fit.support)]].tolist(),
                                            test_molecules=len(scores), trace=result.trace)
    print(json.dumps(output, indent=2))
    print('PASS: all six sparse methods reproduce archived supports, coefficients, test rankings and scores.')


if __name__ == '__main__':
    main()
