"""Read-only independent audit of saved buoyancy scores and nested selection."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import root
from scipy.special import softmax, logsumexp

import buoyancy as B
import run_buoyancy as R


def main(out):
    pre = json.loads((out/'preflight.json').read_text()); ws = Path(pre['workspace'])
    results = json.loads((out/'results.json').read_text())
    groups = json.loads((ws/R.GROUP).read_text())
    for name, expected in pre['input_hashes'].items():
        B.require(R.sha(ws/name) == expected, 'input changed: '+name)
    for name, expected in pre['source_hashes'].items():
        B.require(R.sha(R.HERE/name) == expected, 'scoring code changed: '+name)
    for name, expected in pre['b0_hashes'].items():
        B.require(R.sha(Path(pre['nested'])/name) == expected, 'B0 changed: '+name)
    B.require(R.sha(R.REG) == pre['registration_sha256'], 'registration changed')
    for name, expected in json.loads((out/'output-hashes.json').read_text()).items():
        B.require(R.sha(out/'queries'/name) == expected, 'query output changed')
    for name, expected in results['evidence_sha256'].items():
        B.require(R.sha(out/name) == expected, 'evidence changed: '+name)
    rows = json.loads((out/'query-metrics.json').read_text())
    selected = json.loads((out/'selections.json').read_text())
    choice_for = {}; loss = np.full((1280, 25), np.nan); null_loss = loss.copy()
    for selection, p in zip(selected, pre['plan']):
        B.require((selection['block'], selection['half']) == (p['block'], p['half']), 'selection roles differ')
        B.require(not set(p['calibration']) & set(p['evaluation']) and not set(p['training']) & (set(p['calibration']) | set(p['evaluation'])), 'split overlap')
        for qi in p['evaluation']:
            B.require(qi not in choice_for, 'query evaluated twice')
            choice_for[qi] = selection['parameters']
    checks, rank_checks, endpoints = [], 0, 0
    for row in rows:
        qi = row['qi']; g = groups[qi]
        truth = g['candidates'].index(g['key']) if g['key'] in g['candidates'] else None
        with np.load(out/'queries'/f'{qi:04d}.npz', allow_pickle=False) as z:
            B.check_order(g['candidates'], g['pids'], list(z['identities']), list(z['pids']))
            B.require(np.array_equal(z['original'][:, 0], z['b0']), 'endpoint differs'); endpoints += 1
            if truth is not None:
                loss[qi] = logsumexp(z['original'], axis=0)-z['original'][truth]
                null_loss[qi] = logsumexp(z['shuffled'], axis=0)-z['shuffled'][truth]
            logits = {'B0': z['b0'], 'NP_only': z['phi']}
            for name, pars in choice_for[qi].items():
                ix = B.GRID.index(tuple(pars))
                logits[name] = z['shuffled' if name == 'shuffled' else 'original'][:, ix]
            for name, values in logits.items():
                order = sorted(range(len(values)), key=lambda i: (-float(values[i]), g['candidates'][i]))
                rank = order.index(truth)+1 if truth is not None else None
                rr = 1./rank if rank is not None and rank <= 25 else 0.
                B.require(row['metrics'][name]['rank'] == rank and abs(row['metrics'][name]['rr']-rr) < 1e-14,
                          'independent rank mismatch')
                rank_checks += 1
            # First eight small full candidate lists, fixed parameters of both signs.
            if len(checks) < 16 and 2 <= len(z['b0']) <= 32:
                k, s, phi = z['kernel'], z['b0'], z['phi']
                for lam in (-1.5, 1.5):
                    a = s+.5*phi
                    def fun(t):
                        p = softmax(np.r_[t, 0.]); kp = k@p
                        return t-(a[:-1]-a[-1])+lam*(kp[:-1]-kp[-1])
                    fit = root(fun, a[:-1]-a[-1], method='hybr', options={'xtol': 1e-10})
                    error = float(np.max(np.abs(fun(fit.x))))
                    B.require(fit.success and error < 1e-8, 'independent stationarity solver failed')
                    independent = a-lam*k@softmax(np.r_[fit.x, 0.])
                    stored = z['original'][:, B.GRID.index((.5, lam))]
                    delta = float(np.max(np.abs(independent-stored)))
                    B.require(delta < 1e-8, 'independent real equilibrium differs')
                    checks.append(dict(qi=qi, n=len(s), lam=lam, stationarity_error=error, logit_error=delta))
    B.require(len(checks) == 16 and endpoints == 1280 and rank_checks == 7680, 'audit incomplete')
    rules = dict(prior=[i for i, (b, l) in enumerate(B.GRID) if l == 0],
                 interactions=[i for i, (b, l) in enumerate(B.GRID) if b == 0],
                 full=list(range(25)), shuffled=list(range(25)))
    selection_checks = 0
    for selection, p in zip(selected, pre['plan']):
        for name, eligible in rules.items():
            arr = null_loss if name == 'shuffled' else loss
            cal = [qi for qi in p['calibration'] if np.isfinite(arr[qi]).all()]
            means = [sum(float(arr[qi, j]) for qi in cal)/len(cal) for j in eligible]
            picked = B.GRID.index(tuple(selection['parameters'][name]))
            B.require(abs(means[eligible.index(picked)]-min(means)) < 1e-12, 'selected parameter not calibration minimizer')
            # The verifier does not read evaluation labels for coefficient selection.
            selection_checks += 1
    for name, metric in results['metrics'].items():
        mean = sum(r['metrics'][name]['rr'] for r in rows)/len(rows)
        B.require(abs(mean-metric['mrr']) < 1e-13, 'summary MRR differs')
    receipt = dict(pass_all=True, endpoint_checks=endpoints, independent_rank_checks=rank_checks,
                   independent_selection_checks=selection_checks, real_equilibrium_checks=checks,
                   input_source_output_hashes_verified=True, results_sha256=R.sha(out/'results.json'), no_fitting=True)
    R.dump(out/'verification.json', receipt)
    public = dict(receipt)
    public['real_equilibrium_checks'] = dict(count=len(checks), max_logit_error=max(v['logit_error'] for v in checks),
                                             max_stationarity_error=max(v['stationarity_error'] for v in checks))
    R.dump(out/'verification-public.json', public)
    print(json.dumps(public, indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
