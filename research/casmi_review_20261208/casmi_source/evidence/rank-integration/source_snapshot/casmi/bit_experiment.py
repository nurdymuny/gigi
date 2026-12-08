"""Bit-level contracts. Reservation and geometry never inspect held-out answers."""
import hashlib
import numpy as np
from scipy import sparse


def reserve_keys(eligible, opened, validation=2048, test=4096, seed=2026120601):
    fresh = set(eligible) - set(opened)
    if len(fresh) <= validation + test:
        raise ValueError('not enough fresh identities for reservation and training')
    order = sorted(fresh, key=lambda k: (hashlib.sha256(f'bits-v1:{seed}:{k}'.encode()).hexdigest(), k))
    return {key: 'test' if i < test else 'validation' if i < test + validation else 'train_pool'
            for i, key in enumerate(order)}


def compress_pairs(chunks):
    """Streaming augmented QR preserves every subset loss including orthogonal energy."""
    compact = None
    width = None
    for d, y in chunks:
        d, y = np.asarray(d, float), np.asarray(y, float)
        if d.ndim != 2 or y.shape != (len(d),) or not np.isfinite(d).all() or not np.isfinite(y).all():
            raise ValueError('finite aligned pair matrix and target required')
        if width is None:
            width = d.shape[1]
        if width != d.shape[1]:
            raise ValueError('changing dictionary width')
        block = np.column_stack((d, y))
        stacked = block if compact is None else np.vstack((compact, block))
        _, compact = np.linalg.qr(stacked, mode='reduced')
    if compact is None:
        raise ValueError('empty training pairs')
    return compact[:, :-1], compact[:, -1]


def bit_contributions(packed, logits):
    logits = np.asarray(logits, float)
    bits = np.unpackbits(packed, axis=1, bitorder='big')[:, :len(logits)]
    return sparse.csr_matrix(bits).multiply(logits).tocsr()


def listwise_value_gradient(theta, x, offset, starts, truth, penalty):
    """Mean softmax cross-entropy per molecule plus L2 coefficient penalty."""
    scores = offset + x @ theta
    lengths = np.diff(np.r_[starts, len(scores)])
    maxima = np.maximum.reduceat(scores, starts)
    exp = np.exp(scores - np.repeat(maxima, lengths))
    sums = np.add.reduceat(exp, starts)
    loss = np.mean(maxima + np.log(sums) - scores[truth])
    error = exp / np.repeat(sums, lengths)
    error[truth] -= 1.
    error /= len(starts)
    loss += .5 * penalty * np.dot(theta, theta)
    gradient = np.asarray(x.T @ error).ravel() + penalty * theta
    return float(loss), gradient
