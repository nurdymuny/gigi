"""Reproduce the B1-rich replay failure without changing any frozen source."""
from pathlib import Path
import numpy as np
from run_ranking import (HERE, WORK, load_inputs, read, offsets, fit_rank,
                         predict_saved, score_digest, write, sha)


def main():
    bank = HERE / 'energy-v2'
    data, base, matrices, available, fresh, inputs = load_inputs(bank)
    prior = read(WORK / 'evidence/ranking-development-v2/fold-0.json')
    index = {g['key']: qi for qi, g in enumerate(data.groups)}
    training = [index[k] for k in prior['train']]
    external = [index[k] for k in prior['inner_validation']]
    fit = [qi for qi in training if qi not in set(external)]
    offset = offsets(data, base, prior['inner_stage'], fit, external)
    matrix = matrices['b1_rich']
    fitted = fit_rank(data, matrix, offset, fit, external, available, .1)
    model = dict(zero=False, coefficients=fitted['coefficients'], scale=fitted['scale'])
    c_replay = predict_saved(data, matrix, offset, external, available, model)
    # The only change is the copy order; this is exactly fit_rank's array creation.
    x = np.array(matrix, copy=True, dtype=float)
    for qi, (a, b) in enumerate(zip(data.starts[:-1], data.starts[1:])):
        if b > a: x[a:b] -= x[a:b].mean(axis=0)
        if not available[qi]: x[a:b] = 0.
    x /= fitted['scale']
    k_replay = offset.copy()
    rows = data.rows(external)
    k_replay[rows] += x[rows] @ fitted['coefficients']
    for qi in external:
        if not available[qi]:
            a, b = data.starts[qi:qi + 2]
            k_replay[a:b] = offset[a:b]
    original = fitted['scores'][rows]
    error = c_replay[rows] - original
    report = dict(scope='exact failed predeclared B1-rich inner fit, fold 0, penalty .1; no tuning',
                  matrix_c_contiguous=matrix.flags.c_contiguous, matrix_f_contiguous=matrix.flags.f_contiguous,
                  original_score_sha256=score_digest(original),
                  c_order_replay_sha256=score_digest(c_replay[rows]),
                  keep_order_replay_sha256=score_digest(k_replay[rows]),
                  c_order_differing_values=int(np.count_nonzero(error)),
                  c_order_max_absolute_difference=float(np.max(np.abs(error))),
                  keep_order_bit_exact=bool(np.array_equal(k_replay[rows], original)),
                  reciprocal_ranks_unchanged=(data.scores(c_replay, external) == data.scores(fitted['scores'], external)),
                  certificate=fitted['certificate'],
                  source_sha256=sha(Path(__file__)), inputs=inputs)
    assert report['c_order_differing_values'] > 0
    assert report['keep_order_replay_sha256'] == report['original_score_sha256']
    write(HERE / 'replay-layout-diagnosis.json', report)
    print(report)


if __name__ == '__main__':
    main()
