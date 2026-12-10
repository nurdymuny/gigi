"""Nested ensemble calibration primitives; no raw data or encoder imports."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import logsumexp

from gn_b0_reference import baseline_head as B
from gn_b0_reference.bit_fit import Dataset

CACHE_PINS = {
    'base8.npz': '40b3d0f4dd7e23907d17ce2e2b46983ddbdf21a8ef2eb1038bdeb50d3bf960e1',
    'layout.npz': 'b55435ea0c7737cc337d11bcd0a941d370b4c42f3bf0eec3332f5ba712e6780a',
    'groups.json': '26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022',
}
FOLD_PINS = [
    '8290b01d1d8663eaa00a1613c60b5d13141a339e652ffea04a2a9c8521546532',
    '5fa94b18ff92040a7e3f7d4b47a94344496b0d4e369cd08110933a5d154c3821',
    'eed7a8ddfd1e67fd60bcdd59c58391b28b0e16690d4e418e10e2963f4da39d43',
    '6763a5552bac2d7666c35f25aca4666d631dc839ac735de6629bbd0360768ed0',
    '33459a2a068d35747ca72a1f1a82fa2a1041f1596e250448252d2208457d2604',
]
WEIGHT = .186 / (.186 + .295)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verify_file(path, expected):
    require(sha(path) == expected, 'hash mismatch: ' + str(path))


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(',', ':'), sort_keys=True).encode()).hexdigest()


def validate_roles(training, calibration, evaluation):
    roles = [set(training), set(calibration), set(evaluation)]
    require(all(len(s) == len(v) and len(s) for s, v in zip(roles, (training, calibration, evaluation))),
            'unique nonempty roles required')
    require(not (roles[0] & roles[1] or roles[0] & roles[2] or roles[1] & roles[2]),
            'training/calibration/evaluation overlap')


def ordered(groups, ids, tag):
    return sorted(ids, key=lambda i: hashlib.sha256(f'{tag}:{groups[i]["key"]}'.encode()).hexdigest())


def make_plan(groups, blocks):
    require(sorted(i for b in blocks for i in b) == list(range(len(groups))), 'blocks must partition development')
    require(len({g['key'] for g in groups}) == len(groups), 'unique development identities required')
    plan = []
    for k, block in enumerate(blocks):
        order = ordered(groups, block, 'gn-nested-cal-v1')
        train = sorted(set(range(len(groups))) - set(block))
        for half in (0, 1):
            ev, cal = order[half::2], order[1-half::2]
            validate_roles(train, cal, ev)
            plan.append(dict(block=k, half=half, training=train, calibration=cal, evaluation=ev))
    return plan


def training_subset(data, matrix, ids):
    rows = data.rows(ids)
    return Dataset([data.groups[i] for i in ids], data.lengths[ids], data.baseline[rows]), matrix[rows].tocsr()


def score_ensemble(package, matrix, baseline):
    return B.score_ensemble(package, matrix, baseline)


def fit_temperature(lists, truths, sign):
    require(len(lists) == len(truths) and len(lists) > 0, 'nonempty aligned calibration observations required')
    def nll(log_t):
        t = np.exp(log_t)
        return sum(float(logsumexp(sign*z/t) - sign*z[y]/t) for z, y in zip(lists, truths))
    fit = minimize_scalar(nll, bounds=(-12., 12.), method='bounded', options=dict(xatol=1e-10))
    require(fit.success and np.isfinite(fit.fun) and np.isfinite(fit.x), 'temperature fit failed')
    return dict(T=float(np.exp(fit.x)), success=bool(fit.success), boundary=bool(abs(fit.x) > 11.99),
                n=int(len(lists)), calibration_nll=float(fit.fun), calibration_nll_T1=float(nll(0.)))


def calibrate(scores, truths, calibration, evaluation, sign):
    require(not set(calibration) & set(evaluation), 'calibration/evaluation overlap')
    ids = [i for i in calibration if truths[i] is not None and scores[i] is not None]
    return fit_temperature([scores[i] for i in ids], [truths[i] for i in ids], sign)


def validate_geometry_binding(manifest, groups_sha, models_sha, folds_sha, model_for):
    require(manifest['groups_sha256'] == groups_sha and manifest['models_sha256'] == models_sha
            and manifest['fold_sha256'] == folds_sha and manifest['model_for_query'] == model_for,
            'geometry provenance mismatch')


def load_development(cache, folds):
    from scipy import sparse
    cache, folds = Path(cache), Path(folds)
    for name, expected in CACHE_PINS.items():
        verify_file(cache/name, expected)
    groups = json.loads((cache/'groups.json').read_text())
    with np.load(cache/'layout.npz', allow_pickle=False) as z:
        data = Dataset(groups, z['lengths'], z['baseline'])
    x = sparse.load_npz(cache/'base8.npz').tocsr()
    require(x.shape == (len(data.baseline), 8) and np.isfinite(x.data).all(), 'eight aligned finite cached features required')
    require(all(len(g['candidates']) == data.lengths[i] for i, g in enumerate(groups)), 'candidate/row alignment differs')
    blocks = []
    for k, expected in enumerate(FOLD_PINS):
        p = folds/f'fold-{k}.json'; verify_file(p, expected)
        f = json.loads(p.read_text())['outer_stage']
        block = f['external_ids']
        require(set(f['training_ids']) == set(range(len(groups))) - set(block), 'original fold roles differ')
        blocks.append(block)
    return data, x, make_plan(groups, blocks)


def portable_package(heads):
    return dict(schema=1, kind='frozen_b0_outer_fold_score_mean', feature_names=list(B.FEATURE_NAMES),
                heads=[dict(fold=j, coefficients=np.asarray(h['coefficients']).tolist(),
                            scale=np.asarray(h['scale']).tolist(), beta=float(h['beta'])) for j, h in enumerate(heads)],
                ensemble=dict(rule='arithmetic_mean_of_scores', fold_order=list(range(5))))


def train_block(data, matrix, plan, progress=None):
    from gn_b0_reference.strong_baseline import train_baseline
    validate_roles(plan['training'], plan['calibration'], plan['evaluation'])
    pool = plan['training']
    # Training routines cannot see external labels: crop the dataset first.
    local, x = training_subset(data, matrix, pool)
    inner = ordered(local.groups, list(range(len(pool))), 'gn-nested-head-v1')
    heads, provenance = [], []
    for j in range(5):
        withheld = set(inner[j::5]); ids = [i for i in inner if i not in withheld]
        model, tuning = train_baseline(local, x, ids, (.001, .01, .1, 1.))
        fit_ids = [pool[i] for i in ids]
        validate_roles(fit_ids, plan['calibration'], plan['evaluation'])
        record = dict(head=j, fit_ids=fit_ids, tuning_fit=[pool[i] for i in tuning['tuning_fit']],
                      tuning_validation=[pool[i] for i in tuning['tuning_validation']], trials=tuning['trials'],
                      penalty=float(model['penalty']), iterations=int(model['iterations']),
                      gradient_max=float(model['gradient_max']), optimizer_message=model['optimizer_message'])
        require(set(record['tuning_fit']) | set(record['tuning_validation']) == set(fit_ids), 'tuning leaves allowed training')
        require(not set(record['tuning_fit']) & set(record['tuning_validation']), 'tuning roles overlap')
        heads.append(model); provenance.append(record)
        if progress:
            progress(j)
    return portable_package(heads), provenance


def load_geometry_zip(path, data, plan, here):
    import io
    import zipfile
    verify_file(path, '188c26cb44b733d32273c65f2b95e34cdb0d9db280765b82d881333d29f2e416')
    model_for = [-1]*len(data.groups)
    for p in plan:
        for i in p['evaluation']:
            model_for[i] = p['block']
    with zipfile.ZipFile(path) as z:
        prefix = 'casmi-dev-geometry-scores/'
        manifest_bytes = z.read(prefix+'MANIFEST.json')
        m = json.loads(manifest_bytes)
        queries = m['queries']
        require([q['query_index'] for q in queries] == list(range(len(data.groups))), 'geometry query order differs')
        binding = dict(groups_sha256=m['groups_json_sha256'], models_sha256=m['lf_models_sha256'],
                       fold_sha256=[m['fold_file_sha256'][str(k)] for k in range(5)],
                       model_for_query=[q['model_index'] for q in queries])
        validate_geometry_binding(binding, CACHE_PINS['groups.json'], sha(here/'lf-models.json'), FOLD_PINS, model_for)
        require(m['confirm_h3_sha256'] == sha(here/'confirm_h3.py'), 'geometry producer hash differs')
        result = []
        for i, (q, g) in enumerate(zip(queries, data.groups)):
            require(q['key'] == g['key'] and q['fold'] == model_for[i], 'geometry fold/key differs')
            candidate_hash = hashlib.sha256(json.dumps(g['candidates']).encode()).hexdigest()
            require(q['candidates_sha256'] == candidate_hash and q['n_candidates'] == len(g['candidates']),
                    'geometry candidate order differs')
            blob = z.read(prefix+'scores/'+g['key']+'.npz')
            require(hashlib.sha256(blob).hexdigest() == q['score_file_sha256'], 'geometry score file changed')
            with np.load(io.BytesIO(blob), allow_pickle=False) as a:
                s = a['S']
            require(s.shape == (len(g['candidates']), 2), 'geometry score shape differs')
            d = s[:, 1]
            available = bool(len(d) and np.isfinite(d).all())
            require(available or np.isnan(d).all(), 'partially nonfinite geometry refused')
            require(available == q['G_available'], 'geometry availability differs')
            result.append(d.copy() if available else None)
    receipt = dict(archive_sha256=sha(path), manifest_sha256=hashlib.sha256(manifest_bytes).hexdigest(),
                   queries=len(result), available=sum(d is not None for d in result), candidate_alignment_mismatches=0,
                   file_hash_mismatches=0, model_binding_mismatches=0, binding=binding,
                   producer=m['produced_by'], independent_geometry_recomputation=False)
    return result, receipt
