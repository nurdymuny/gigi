"""Read-only post-run audit: hashes, independent ranks, real-measure transport LP.

Does not fit, change scores, resample candidate lists or open any new cohort.
python verify_circle.py PRIVATE_RUN_DIR
"""
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.optimize import linprog
from scipy.stats import wasserstein_distance

import circle as C
import run_circle as R


def main(out):
    pre = json.loads((out/'preflight.json').read_text())
    summary = json.loads((out/'results.json').read_text())
    ws = Path(pre['workspace'])
    for name, expected in pre['input_hashes'].items():
        C.require(R.sha(ws/name) == expected, 'input changed: '+name)
    for name, expected in pre['source_hashes'].items():
        C.require(R.sha(R.HERE/name) == expected, 'scoring source changed: '+name)
    for name, expected in json.loads((out/'output-hashes.json').read_text()).items():
        C.require(R.sha(out/'queries'/name) == expected, 'saved query changed: '+name)
    C.require(R.sha(R.REG) == pre['registration_sha256'], 'registration changed')
    C.require(R.sha(out/'query-metrics.json') == summary['evidence_sha256']['query-metrics.json'], 'metrics changed')
    groups = json.loads((ws/R.GROUP).read_text())
    rows = json.loads((out/'query-metrics.json').read_text())
    C.require([r['qi'] for r in rows] == pre['queries'], 'query set changed')
    rank_checks = 0; recalculated = {k: [] for k in R.NAMES+['B0']}
    nested = Path(pre['nested'])
    for name, expected in pre['b0_hashes'].items():
        C.require(R.sha(nested/name) == expected, 'B0 changed: '+name)
    neural = {}
    with np.load(nested/'block-0-scores.npz', allow_pickle=False) as z:
        off = 0
        for qi in z['query_indices']:
            n = len(groups[qi]['pids']); neural[int(qi)] = z['scores'][off:off+n]; off += n
    for row in rows:
        qi = row['qi']; g = groups[qi]
        truth = g['candidates'].index(g['key']) if g['key'] in g['candidates'] else None
        with np.load(out/'queries'/f'{qi:04d}.npz', allow_pickle=False) as z:
            values = [z['scores'][:, j].copy() for j in range(len(R.NAMES))] + [-neural[qi]]
        for name, vals in zip(R.NAMES+['B0'], values):
            rr = 0.
            if truth is not None and np.isfinite(vals[truth]):
                ds = [round(float(x), 12) if name != 'B0' else float(x) for x in vals]
                order = sorted(range(len(ds)), key=lambda i: (ds[i], g['candidates'][i]))
                rank = order.index(truth)+1
                rr = 1./rank if rank <= 25 else 0.
            C.require(abs(rr-row['metrics'][name]['rr']) < 1e-14, f'independent ranking mismatch: {qi}/{name}')
            recalculated[name].append(rr); rank_checks += 1
    for name, vals in recalculated.items():
        C.require(abs(np.mean(vals)-summary['all_queries'][name]['mrr']) < 1e-14, 'aggregate mismatch: '+name)

    # First twelve feasible real (query, first-candidate, spectrum) pairs in fixed
    # input order, capped by LP variable count only, not by score or truth label.
    R.init_worker(str(ws))
    checks = []
    for qi in pre['queries']:
        spectra, _ = R.prepare_spectra(R.header(ws, qi), qi, R.CHEM.ADDUCTS)
        if not groups[qi]['pids']:
            continue
        pid = int(groups[qi]['pids'][0])
        for s in spectra:
            neutral, ions, angle, nulls, csig, rsig = R.candidate(pid, s['adduct'])
            n, m = len(s['mz']), len(ions)
            if not n or not m or n*m > 10000:
                continue
            w = np.ones(m)/m
            dist = np.abs(s['angle'][:, None]-angle)
            cost = np.minimum(dist, 1.-dist)
            eq = sparse.vstack([sparse.kron(sparse.eye(n), np.ones((1, m))),
                                sparse.kron(np.ones((1, n)), sparse.eye(m))]).tocsr()
            fit = linprog(cost.ravel(), A_eq=eq, b_eq=np.r_[s['w'], w], bounds=(0, None), method='highs')
            C.require(fit.success, 'independent real LP failed')
            circular_error = abs(fit.fun-C.circle_w1(s['angle'], s['w'], angle, w))
            line_error = abs(wasserstein_distance(s['mz'], ions, s['w'], w)-C.line_w1(s['mz'], s['w'], ions, w))
            C.require(circular_error < 1e-7 and line_error < 1e-8, 'real measure numerical mismatch')
            checks.append(dict(query=qi, peaks=n, ions=m, circle_lp_error=circular_error, line_scipy_error=line_error))
            if len(checks) == 12:
                break
        if len(checks) == 12:
            break
    C.require(len(checks) == 12, 'insufficient independent numerical checks')
    available = [r for r in rows if r['available']]
    result = dict(pass_all=True, independent_rank_checks=rank_checks, checked_input_files=len(pre['input_hashes']),
                  source_and_output_hashes_verified=True, real_numerical_checks=checks,
                  common_b0_correct_damaged=sum(r['metrics']['B0']['rank'] == 1 and r['metrics']['circle']['rank'] != 1 for r in available),
                  common_b0_errors_rescued=sum(r['metrics']['B0']['rank'] != 1 and r['metrics']['circle']['rank'] == 1 for r in available),
                  no_new_cohort=True, no_fitting=True, results_sha256=R.sha(out/'results.json'))
    R.dump(out/'verification.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
