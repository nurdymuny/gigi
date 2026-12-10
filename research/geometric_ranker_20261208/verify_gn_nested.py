"""Independent post-fit arithmetic and role audit; never fits a head or encoder."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp

import gn_nested as N


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--cache', required=True, type=Path)
    ap.add_argument('--folds', required=True, type=Path)
    ap.add_argument('--geometry-zip', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    args = ap.parse_args()
    here = Path(__file__).resolve().parent
    data, matrix, plan = N.load_development(args.cache, args.folds)
    geometry, _ = N.load_geometry_zip(args.geometry_zip, data, plan, here)
    config = json.loads((args.out/'configuration.json').read_text())
    N.require(config['plan'] == plan, 'stored plan differs')
    for name, expected in config['source_hashes'].items():
        N.verify_file(here/name, expected)
    results = json.loads((args.out/'results.json').read_text())
    saved = json.loads((args.out/'query-metrics.json').read_text())
    score_lists = [None]*len(data.groups)
    max_error = 0.
    checked_heads = 0
    model_hashes = {}
    for k in range(5):
        model_path = args.out/f'block-{k}-model.json'
        model = json.loads(model_path.read_text()); pkg = model['package']
        model_hashes[model_path.name] = N.sha(model_path)
        p = next(p for p in plan if p['block'] == k)
        N.require(model['training'] == p['training'], 'saved model pool differs')
        allowed = set(p['training'])
        inner = N.ordered(data.groups, p['training'], 'gn-nested-head-v1')
        N.require(len(pkg['heads']) == len(model['provenance']) == 5, 'five distinct heads required')
        for j, provenance in enumerate(model['provenance']):
            fit = set(provenance['fit_ids'])
            expected = allowed-set(inner[j::5])
            N.require(fit == expected, 'wrong head fit identities')
            N.validate_roles(provenance['fit_ids'], p['calibration'], p['evaluation'])
            a, b = set(provenance['tuning_fit']), set(provenance['tuning_validation'])
            N.require(not a & b and a | b == fit, 'wrong tuning roles')
            N.require(provenance['penalty'] == max(provenance['trials'], key=lambda v:(v[0],v[1]))[1], 'wrong selected penalty')
            checked_heads += 1
        score_path = args.out/f'block-{k}-scores.npz'
        N.verify_file(score_path, model['score_sha256'])
        with np.load(score_path, allow_pickle=False) as z:
            indices, stored = z['query_indices'], z['scores']
        expected_ids = sorted(p['calibration']+p['evaluation'])
        N.require(indices.tolist() == expected_ids == model['prediction'], 'wrong prediction identities')
        rows = data.rows(expected_ids)
        # Independent dense expression; no call to score_head/score_ensemble.
        x, offset = matrix[rows].toarray(), data.baseline[rows]
        independent = sum(float(h['beta'])*offset + x @ (np.array(h['coefficients'])/np.array(h['scale']))
                          for h in pkg['heads']) / 5.
        np.testing.assert_allclose(independent, stored, rtol=1e-12, atol=1e-12)
        max_error = max(max_error, float(np.max(np.abs(independent-stored))))
        cursor = 0
        for i in expected_ids:
            n = data.lengths[i]; score_lists[i] = stored[cursor:cursor+n]; cursor += n
    N.require([r['query_index'] for r in saved] == list(range(len(data.groups))), 'metric coverage differs')
    checked_metrics = 0
    for p in plan:
        temp = next(t for t in results['temperatures'] if t['block']==p['block'] and t['half']==p['half'])
        for channel, sign, lists in (('N', 1, score_lists), ('G', -1, geometry)):
            t = temp[channel]['T']
            N.require(np.isfinite(t) and t > 0 and temp[channel]['success'], 'invalid temperature')
            cal_nll = 0.; cal_n = 0
            for i in p['calibration']:
                g, s = data.groups[i], lists[i]
                if s is None or g['key'] not in g['candidates']:
                    continue
                target = g['candidates'].index(g['key'])
                v = sign*s/t; cal_nll += float(logsumexp(v)-v[target]); cal_n += 1
            np.testing.assert_allclose(cal_nll, temp[channel]['calibration_nll'], atol=1e-10, rtol=1e-12)
            N.require(cal_n == temp[channel]['n'], 'temperature calibration population differs')
        tn, tg = temp['N']['T'], temp['G']['T']
        for i in p['evaluation']:
            g, s, d, r = data.groups[i], score_lists[i], geometry[i], saved[i]
            target = g['candidates'].index(g['key']) if g['key'] in g['candidates'] else None
            ids = g['candidates']; normal = np.lexsort((ids, -s))
            if len(s):
                ln = s/tn-logsumexp(s/tn)
                if d is not None:
                    lg = -d/tg-logsumexp(-d/tg)
                    mix = np.logaddexp(np.log(N.WEIGHT)+lg, np.log1p(-N.WEIGHT)+ln)
                    fused = np.lexsort((ids, -s, -np.round(mix, 10)))
                    g_rank = np.lexsort((ids, -s, np.round(d, 12)))
                else:
                    mix, fused, g_rank = ln, normal, normal
            else:
                fused = g_rank = normal
            for name, order in (('rr_N',normal),('rr_G_with_N_fallback',g_rank),('rr_fusion',fused)):
                rank = list(order).index(target)+1 if target is not None else 26
                expected = 1./rank if rank <= 25 else 0.
                N.require(r[name] == expected, 'reciprocal rank differs: '+name)
                checked_metrics += 1
            if target is not None:
                np.testing.assert_allclose(r['nll_fusion'], -mix[target], atol=1e-10)
    for name, metric in results['pooled'].items():
        values = [r[name] for r in saved if r[name] is not None]
        N.require(len(values) == metric['n'], 'aggregate denominator differs')
        np.testing.assert_allclose(np.mean(values), metric['mean'], atol=1e-12)
    receipt = dict(pass_=True, audited_heads=checked_heads, evaluated_queries=len(saved),
                   per_query_rank_checks=checked_metrics, maximum_independent_score_error=max_error,
                   training_calibration_evaluation_overlap=0, empirical_refits=0, encoder_runs=0,
                   model_receipt_sha256=model_hashes, configuration_sha256=N.sha(args.out/'configuration.json'),
                   results_sha256=N.sha(args.out/'results.json'), query_metrics_sha256=N.sha(args.out/'query-metrics.json'))
    (args.out/'verification.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
