"""Reversible, train-only shared/contrast coordinates with explicit fallback."""
from dataclasses import dataclass
import numpy as np
from scipy import sparse


@dataclass
class Fold:
    scale: np.ndarray
    rotation: np.ndarray
    pairs: list
    status: str
    columns: tuple

    def transform(self, matrix, columns=None):
        if matrix.shape[1] != len(self.scale):
            raise ValueError('fold input width differs from fitted coordinates')
        if columns is not None and tuple(columns) != self.columns:
            raise ValueError('fold feature order differs; use its fitted column IDs')
        if not np.isfinite(matrix.data if sparse.issparse(matrix) else matrix).all():
            raise ValueError('fold requires finite measured coordinates')
        value = matrix.toarray() if sparse.issparse(matrix) else np.asarray(matrix)
        return sparse.csr_matrix((value / self.scale) @ self.rotation)

    def inverse(self, matrix):
        value = matrix.toarray() if sparse.issparse(matrix) else np.asarray(matrix)
        return (value @ self.rotation.T) * self.scale

    def footprint(self, support):
        return sorted(np.flatnonzero(np.any(np.abs(self.rotation[:, support]) > 1e-12, axis=1)).tolist()) if len(support) else []

    def record(self):
        return dict(status=self.status, pairs=self.pairs, scale=self.scale.tolist(), rotation=self.rotation.tolist(), columns=list(self.columns))


def covariance(data, matrix, ids):
    ids = [i for i in ids if data.lengths[i] > 0]
    if not ids:
        raise ValueError('fold requires nonempty training candidate groups')
    value = matrix[data.rows(ids)].toarray()
    if not np.isfinite(value).all():
        raise ValueError('fold requires finite training measurements')
    start = 0
    for i in ids:
        length = data.lengths[i]
        block = value[start:start+length]
        block -= block.mean(axis=0)
        block /= np.sqrt(len(ids) * length)
        start += length
    gram = value.T @ value
    scale = np.sqrt(np.maximum(0., np.diag(gram)))
    denominator = np.where(scale > 1e-12, scale, 1.)
    correlation = gram / np.outer(denominator, denominator)
    return denominator, np.clip(correlation, -1., 1.)


def fit_fold(data, matrix, ids, columns=None):
    ids = sorted(set(int(i) for i in ids))
    width = matrix.shape[1]
    columns = tuple(range(width)) if columns is None else tuple(int(j) for j in columns)
    if len(columns) != width or len(set(columns)) != width:
        raise ValueError('unique feature IDs must match fold width')
    if len(ids) < 16:
        return Fold(np.ones(width), np.eye(width), [], 'unfolded_insufficient_groups', columns)
    scale, pooled = covariance(data, matrix, ids)
    _, first = covariance(data, matrix, ids[::2])
    _, second = covariance(data, matrix, ids[1::2])
    candidates = []
    for i in range(width):
        for j in range(i+1, width):
            values = np.array([pooled[i, j], first[i, j], second[i, j]])
            stable = np.all(np.abs(values) >= .5) and np.all(np.sign(values) == np.sign(values[0]))
            if stable:
                candidates.append((-float(np.min(np.abs(values))), i, j, int(np.sign(values[0])), values.tolist()))
    used, pairs = set(), []
    rotation = np.eye(width)
    for score, i, j, sign, correlations in sorted(candidates):
        if i in used or j in used:
            continue
        used.update([i, j])
        rotation[np.ix_([i, j], [i, j])] = np.array([[1., 1.], [sign, -sign]]) / np.sqrt(2.)
        pairs.append(dict(shared=i, contrast=j, raw_columns=[i, j], sign=sign, correlations=correlations))
    if not pairs:
        return Fold(np.ones(width), rotation, [], 'unfolded_no_stable_pairs', columns)
    np.testing.assert_allclose(rotation.T @ rotation, np.eye(width), rtol=0, atol=1e-12)
    return Fold(scale, rotation, pairs, 'folded', columns)


def choose_representation(raw_mrr, folded_mrr):
    if not np.isfinite([raw_mrr, folded_mrr]).all():
        raise ValueError('finite development validation scores required')
    return 'folded' if folded_mrr > raw_mrr else 'raw'
