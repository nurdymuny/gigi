"""Replay only: preserve the memory-order semantics of the frozen fitter."""
import numpy as np


def predict_preserving_order(data, matrix, offset, external, available, model):
    if model['zero']:
        return offset.copy()
    # fit_rank -> center_and_scale uses np.array(..., copy=True), whose default
    # is order='K'. C-copying an F-contiguous B1 view changes reduction rounding.
    x = np.array(matrix, copy=True, dtype=float, order='K')
    for qi, (start, stop) in enumerate(zip(data.starts[:-1], data.starts[1:])):
        if stop > start:
            x[start:stop] -= x[start:stop].mean(axis=0)
        if not available[qi]:
            x[start:stop] = 0.
    x /= np.asarray(model['scale'])
    scores = offset.copy()
    rows = data.rows(external)
    scores[rows] += x[rows] @ np.asarray(model['coefficients'])
    for qi in external:
        if not available[qi]:
            start, stop = data.starts[qi:qi + 2]
            scores[start:stop] = offset[start:stop]
    return scores
