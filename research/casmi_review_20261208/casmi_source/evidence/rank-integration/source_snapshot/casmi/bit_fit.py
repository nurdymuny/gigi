"""Training-only listwise correction fitting, shared by dense and sparse models."""
from dataclasses import dataclass
import numpy as np
from scipy import sparse
from scipy.optimize import minimize
from .bit_experiment import listwise_value_gradient
from .ranking import stable_rank


class Dataset:
    def __init__(self, groups, lengths, baseline):
        self.groups = groups
        self.lengths = np.array(lengths)
        self.starts = np.r_[0, np.cumsum(lengths)]
        self.baseline = np.array(baseline, dtype=float)
        assert self.starts[-1] == len(self.baseline)

    def rows(self, ids):
        return np.concatenate([np.arange(self.starts[i], self.starts[i + 1]) for i in ids])

    def scores(self, values, ids):
        scores = {}
        for i in ids:
            g = self.groups[i]
            local = values[self.starts[i]:self.starts[i + 1]]
            order = stable_rank(local, g['candidates'])
            guesses = [g['candidates'][j] for j in order[:25]]
            scores[g['key']] = 1. / (guesses.index(g['key']) + 1) if g['key'] in guesses else 0.
        return scores


@dataclass
class Training:
    x: object
    offset: np.ndarray
    starts: np.ndarray
    truth: np.ndarray
    scale: np.ndarray
    beta: float
    ids: list


def prepare_training(data, matrix, ids):
    ids = [int(i) for i in ids if data.groups[i]['key'] in data.groups[i]['candidates']]
    if not ids:
        raise ValueError('no available training answers')
    lengths = data.lengths[ids]
    starts = np.r_[0, np.cumsum(lengths)[:-1]]
    rows = data.rows(ids)
    truth = np.array([start + data.groups[i]['candidates'].index(data.groups[i]['key']) for start, i in zip(starts, ids)])
    x = matrix[rows].tocsr()
    weights = np.repeat(1. / (len(ids) * lengths), lengths)
    scale = np.sqrt(np.asarray(x.power(2).T @ weights).ravel())
    scale = np.maximum(scale, 1e-6)
    x = x.multiply(1. / scale).tocsr()
    b = data.baseline[rows]
    calibration = minimize(listwise_value_gradient, np.ones(1), args=(sparse.csr_matrix(b[:, None]),
                           np.zeros(len(b)), starts, truth, 0.), jac=True, method='L-BFGS-B',
                           bounds=[(.01, 100.)], options=dict(maxiter=1000, ftol=1e-12, gtol=1e-8))
    if not calibration.success:
        raise ValueError('baseline calibration did not converge: ' + str(calibration.message))
    beta = float(calibration.x[0])
    return Training(x, beta * b, starts, truth, scale, beta, ids)


def fit_correction(training, penalty):
    result = minimize(listwise_value_gradient, np.zeros(training.x.shape[1]),
                      args=(training.x, training.offset, training.starts, training.truth, penalty),
                      method='L-BFGS-B', jac=True, options=dict(maxiter=1000, ftol=1e-10, gtol=1e-6))
    if not result.success:
        raise ValueError('correction did not converge: ' + str(result.message))
    return dict(coefficients=result.x, scale=training.scale, beta=training.beta,
                penalty=penalty, objective=float(result.fun), iterations=int(result.nit),
                gradient_max=float(np.max(np.abs(result.jac))), optimizer_message=str(result.message))


def predict(model, matrix, baseline):
    return model['beta'] * baseline + matrix @ (model['coefficients'] / model['scale'])
