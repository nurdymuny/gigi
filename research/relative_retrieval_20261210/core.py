"""Measured-only relative retrieval primitives. No dataset loaders or fitting."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.special import expit


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verify(path, expected):
    require(sha(path) == expected, 'hash mismatch: '+str(path))


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def library_ids(src, keys, excluded):
    return np.flatnonzero((np.asarray(src) == 1) & ~np.isin(keys, list(excluded)))


def neutral_masses(rows, adducts):
    masses, skipped = [], Counter()
    for r in rows:
        a = adducts.get(r['adduct'])
        if a is None:
            skipped['unknown_adduct'] += 1; continue
        mode = str(r['ionization_mode']).lower()
        polarity = 1 if mode in ('positive', 'pos', '1') else -1 if mode in ('negative', 'neg', '-1') else 0
        if polarity == 0:
            skipped['unknown_polarity'] += 1; continue
        n, charge, delta, sign = a
        if polarity != sign:
            skipped['polarity_mismatch'] += 1; continue
        mass = (float(r['precursor_mz'])*charge-delta)/n
        if not np.isfinite(mass) or mass <= 0:
            skipped['invalid_mass'] += 1; continue
        masses.append(mass)
    return np.asarray(masses, float), dict(skipped)


def mass_pool(library_masses, measured, shifts, ppm=10.):
    a, measured, shifts = [np.asarray(x, float) for x in (library_masses, measured, shifts)]
    require(all(x.ndim == 1 and np.isfinite(x).all() for x in (a, measured, shifts))
            and (np.diff(a) >= 0).all() and (measured > 0).all() and np.isfinite(ppm) and ppm > 0, 'invalid masses')
    residual = {}
    for m in measured:
        for shift in shifts:
            target = m-shift
            lo = np.searchsorted(a, target-ppm*1e-6*m, side='left')
            hi = np.searchsorted(a, target+ppm*1e-6*m, side='right')
            for i in range(int(lo), int(hi)):
                residual[i] = min(residual.get(i, np.inf), abs(a[i]-target)/m*1e6)
    ids = np.array(sorted(residual), int)
    return ids, np.array([residual[i] for i in ids], float)


def predicted_scores(query, bits):
    require(set(query) == {'opaque_id', 'neutral_masses', 'fingerprint_logits'}, 'query boundary: measured predictions only')
    z, f = np.asarray(query['fingerprint_logits'], float), np.asarray(bits)
    require(z.ndim == 1 and f.ndim == 2 and f.shape[1] == len(z) and np.isfinite(z).all()
            and np.isin(f, [0, 1]).all(), 'invalid fingerprint shapes or values')
    return f @ z


def soft_tanimoto(bits, logits):
    p = expit(np.asarray(logits, float))
    f = np.asarray(bits, float)
    inter = f @ p
    return inter/np.maximum(1e-12, f.sum(axis=1)+p.sum()-inter)


def order(pids, scores):
    pids, scores = np.asarray(pids, int), np.asarray(scores, float)
    require(pids.shape == scores.shape and np.isfinite(scores).all(), 'invalid scores')
    return pids[np.lexsort((pids, -scores))]


def validate_views(groups, owners, z, e):
    owners = list(owners)
    require(z.ndim == 2 and e.shape == (len(z), 10) and len(owners) == len(z)
            and np.isfinite(z).all() and np.isfinite(e).all(), 'view binding: shape/values')
    cursor, seen = 0, set()
    for g in groups:
        count = g['singles']+g['merges']
        require(g['opaque_id'] not in seen and g['start'] == cursor and g['singles'] > 0 and g['merges'] > 0,
                'view binding: noncontiguous or repeated query')
        require(owners[cursor:cursor+count] == [g['opaque_id']]*count, 'view binding: query owners differ')
        cursor += count; seen.add(g['opaque_id'])
    require(cursor == len(z), 'view binding: unclaimed outputs')


def validate_ranking(pool, ranking, budget):
    pool, ranking = list(map(int, pool)), list(map(int, ranking))
    require(len(ranking) == min(budget, len(pool)) and len(set(ranking)) == len(ranking)
            and set(ranking) <= set(pool), 'pool/budget mismatch')


def verify_freeze(folder):
    folder = Path(folder)
    require((folder/'FREEZE.json').is_file(), 'freeze missing')
    receipt = json.loads((folder/'FREEZE.json').read_text())
    require(receipt['evaluated'] is False and receipt['files'], 'freeze invalid')
    for name, digest in receipt['files'].items():
        path = (folder/name).resolve()
        require(path.is_relative_to(folder.resolve()), 'freeze path escapes')
        verify(path, digest)
    return receipt


def hit(ranking, relevant, k):
    return float(bool(set(map(int, ranking[:k])) & set(relevant)))


def random_hit_probability(n, r, k):
    k = min(k, n)
    if r == 0 or k == 0:
        return 0.
    if n-r < k:
        return 1.
    return float(-np.expm1(sum(np.log1p(-r/(n-i)) for i in range(k))))


def rank_methods(pool, bits, mass_errors, query, single_logits, shuffled_logits, query_index, budget=100):
    scores = dict(predicted=predicted_scores(query, bits), soft_tanimoto=soft_tanimoto(bits, single_logits),
                  mass_only=-np.asarray(mass_errors),
                  mismatched=predicted_scores(dict(query, fingerprint_logits=shuffled_logits), bits))
    ranked = {name: order(pool, values)[:budget].tolist() for name, values in scores.items()}
    for rep in range(32):
        rng = np.random.default_rng(np.random.SeedSequence([20261210+rep, query_index]))
        ranked['random_'+str(rep)] = rng.permutation(pool)[:budget].tolist()
    for ranking in ranked.values():
        validate_ranking(pool, ranking, budget)
    return ranked
