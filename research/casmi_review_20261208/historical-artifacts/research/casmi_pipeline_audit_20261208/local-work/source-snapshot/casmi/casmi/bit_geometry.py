"""Common label-free screens and loss-preserving input to actual native Voracity."""
import hashlib
import numpy as np
from scipy import sparse
from .bit_experiment import compress_pairs
from .ranking import stable_rank


def screen(data, matrix, ids, rule, limit=64):
    ids = [i for i in ids if data.lengths[i] > 0]
    lengths = data.lengths[ids]
    rows = data.rows(ids)
    x = matrix[rows]
    group_index = np.repeat(np.arange(len(ids)), lengths)
    averaging = sparse.csr_matrix((np.repeat(1./lengths, lengths), (group_index, np.arange(len(rows)))), shape=(len(ids), len(rows)))
    means = averaging @ x
    variance = np.asarray(x.power(2).T @ np.repeat(1./(len(ids)*lengths), lengths)).ravel() - np.asarray(means.power(2).mean(axis=0)).ravel()
    available = np.flatnonzero(variance > 1e-12)
    if rule == 'variance':
        order = sorted(available, key=lambda j: (-variance[j], int(j)))
    elif rule == 'hash':
        order = sorted(available, key=lambda j: hashlib.sha256(f'bit-screen:2026120601:{j}'.encode()).hexdigest())
    else:
        raise ValueError('unknown common screen')
    return np.array(order[:limit], dtype=int)


def pair_problem(data, matrix, ids, beta, columns):
    pair_rows, target = [], []
    for i in ids:
        group = data.groups[i]
        if group['key'] not in group['candidates'] or len(group['candidates']) < 2:
            continue
        positive = group['candidates'].index(group['key'])
        baseline = data.baseline[data.starts[i]:data.starts[i+1]]
        negatives = [j for j in stable_rank(baseline, group['candidates']) if j != positive][:8]
        weight = 1. / np.sqrt(len(negatives))
        rows = matrix[data.starts[i]:data.starts[i+1], columns].toarray()
        pair_rows.extend((rows[positive] - rows[negatives]) * weight)
        target.extend((1. - beta * (baseline[positive] - baseline[negatives])) * weight)
    d, y = np.array(pair_rows), np.array(target)
    norms = np.linalg.norm(d, axis=0)
    active = np.flatnonzero(norms > 1e-12)
    d = d[:, active] / norms[active]
    compressed, target = compress_pairs((d[start:start+1024], y[start:start+1024]) for start in range(0, len(y), 1024))
    return dict(dictionary=compressed, target=target, columns=columns[active], scales=norms[active], pairs=len(y),
                source_norm_y=float(y@y), source_gram=d.T@d, source_cross=d.T@y)
