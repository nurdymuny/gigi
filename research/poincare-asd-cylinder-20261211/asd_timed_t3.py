"""Replay one Stage 1 path and audit the derivative of its saved dense output."""
import argparse
from bisect import bisect_left
import csv
from hashlib import sha256
import json
from math import fsum, hypot, sqrt
from pathlib import Path

import numpy as np
import scipy
from scipy.integrate import solve_ivp

import asd_residual as prior

T = 3.
UNIFORM_COUNT = 4001
FIELD_CUTOFF = 1e-5
ABS_TOL = 1e-9
REL_TOL = 1e-6
PINS = {
    'TIMED-T3-SPEC.md': '5c74a1a7b39f1bdeac421e2358850cd8d993d11c67543a8c0c1897938d0c6f72',
    'asd_residual.py': '548949609a7b64a08f14cd8a4e3c1aac36e373585db8ca705e56b462cfc8fd8d',
    '../poincare-small-volume-20261206/stage1.py': prior.INPUT_PINS['stage1.py'],
    '../poincare-small-volume-20261206/stage1_plane.json': prior.INPUT_PINS['stage1_plane.json'],
}


def solve_original_t3():
    t = T
    root = sqrt(t)
    mu = -root + sqrt(t + 8)
    v = np.array([1.0, 2/(root*mu)])
    v /= np.linalg.norm(v)
    start = np.array([1., 1.]) - 1e-6*v

    def rhs(tau, y):
        return [-2*root*(y[0] - y[1]**2), -(2/root)*y[1]*(1-y[0])]

    def event(tau, y):
        return max(abs(y[0]), abs(y[1])) - 1e-6

    event.terminal = True
    sol = solve_ivp(rhs, [0, 500], start, method='DOP853', rtol=1e-12, atol=1e-14,
                    dense_output=True, events=event)
    if sol.status != 1 or len(sol.t_events[0]) != 1 or sol.t_events[0][0] != sol.t[-1]:
        raise ValueError('did not reach the original terminal event')
    return sol


def evaluate_piece(piece, tau):
    h = piece['h']
    x = (tau-piece['t_old'])/h
    value, rate = (0., 0.), (0., 0.)
    for i, coef in enumerate(reversed(piece['F'])):
        shifted = tuple(a+b for a, b in zip(value, coef))
        factor, sign = (x, 1.) if i % 2 == 0 else (1-x, -1.)
        rate = tuple(factor*d+sign*y for d, y in zip(rate, shifted))
        value = tuple(factor*y for y in shifted)
    return tuple(y+y0 for y, y0 in zip(value, piece['y_old'])), tuple(d/h for d in rate)


def evaluate(dense, tau):
    knots = dense['breakpoints']
    if not knots[0] <= tau <= knots[-1]:
        raise ValueError('tau is outside the saved time interval')
    index = max(0, bisect_left(knots, tau)-1)
    return (index, *evaluate_piece(dense['segments'][index], tau))


def timed_score(t, value, slope):
    field = prior.flow(t, prior.diagonal(*value))
    derivative = prior.diagonal(*slope)
    scales = (sqrt(t), 1., 1.)
    residual = tuple((d-b)/s for drow, brow, s in zip(derivative, field, scales)
                     for d, b in zip(drow, brow))
    norm = sqrt(fsum((b/s)**2 for row, s in zip(field, scales) for b in row))
    absolute = sqrt(fsum(r*r for r in residual))
    return dict(B_a=field[0][0], B_b=field[1][1], field_norm=norm, absolute=absolute,
                relative=absolute/norm if norm else None,
                R_a=derivative[0][0]-field[0][0], R_b=derivative[1][1]-field[1][1])


def audit_dense(dense, times):
    records, path = [], []

    def record(kind, tau, index, value, slope):
        records.append(dict(sample=kind, segment=index, tau=tau, a=value[0], b=value[1],
                            da_dtau=slope[0], db_dtau=slope[1], **timed_score(T, value, slope)))

    for tau in times:
        index, value, slope = evaluate(dense, tau)
        record('uniform', tau, index, value, slope)
        path.append(dict(tau=tau, a=value[0], b=value[1]))

    knots = dense['breakpoints']
    for index, (lo, hi) in enumerate(zip(knots, knots[1:])):
        piece = dense['segments'][index]
        for frac in (.25, .5, .75):
            tau = lo + frac*(hi-lo)
            record('segment_interior', tau, index, *evaluate_piece(piece, tau))
        record('knot_right', lo, index, *evaluate_piece(piece, lo))
        record('knot_left', hi, index, *evaluate_piece(piece, hi))

    def jump(index):
        tau = knots[index]
        left, right = (evaluate_piece(dense['segments'][i], tau)[1] for i in (index-1, index))
        return hypot((left[0]-right[0])/sqrt(T), sqrt(2)*(left[1]-right[1]))

    i = max(range(1, len(knots)-1), key=jump)
    return path, records, dict(tau=knots[i], absolute=jump(i))


def write_csv(path, rows):
    with path.open('x', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main(output):
    if output.exists():
        raise FileExistsError(output)
    if scipy.__version__ != '1.16.3':
        raise ValueError('expected the frozen SciPy 1.16.3 dense-output format')
    here = Path(__file__).resolve().parent
    digest = lambda path: sha256(path.read_bytes()).hexdigest()
    for name, pin in PINS.items():
        if digest(here/name) != pin:
            raise ValueError(f'frozen input hash mismatch: {name}')
    archived = json.loads((here/'../poincare-small-volume-20261206/stage1_plane.json').read_text(encoding='utf-8'))
    reference = prior.read_paths(archived)[T]
    sol = solve_original_t3()
    uniform = np.linspace(0, sol.t[-1], UNIFORM_COUNT)
    original_values = sol.sol(uniform)
    arclength = np.r_[0, np.cumsum(np.hypot(*np.diff(original_values, axis=1)))]
    sample_times = np.interp(np.linspace(0, arclength[-1], 9)[1:-1], arclength, uniform)
    replay_delta = float(np.max(np.abs(sol.sol(sample_times).T - reference)))
    if not replay_delta <= 1e-10:
        raise ValueError(f'archived path replay exceeded tolerance: {replay_delta}')

    output.mkdir()
    dense = dict(format='scipy-dop853-alternating-polynomial-v1', scipy=scipy.__version__, t=T,
                 source_commit=prior.SOURCE_COMMIT, breakpoints=sol.sol.ts.tolist(),
                 segments=[dict(t_old=float(p.t_old), h=float(p.h), y_old=p.y_old.tolist(), F=p.F.tolist())
                           for p in sol.sol.interpolants])
    polynomial = output/'dense-interpolant.json'
    polynomial.write_text(json.dumps(dense, separators=(',', ':'), allow_nan=False)+'\n', encoding='utf-8')
    reloaded = json.loads(polynomial.read_text(encoding='utf-8'))
    path, residuals, jump = audit_dense(reloaded, uniform.tolist())
    roundtrip = float(np.max(np.abs(np.array([(r['a'], r['b']) for r in path]) - original_values.T)))
    if not roundtrip <= 5e-15:
        raise ValueError(f'dense-output readback exceeded tolerance: {roundtrip}')
    path_file = output/'timed-path.csv'
    write_csv(path_file, path)
    with path_file.open(encoding='utf-8', newline='') as handle:
        if [{k: float(v) for k, v in r.items()} for r in csv.DictReader(handle)] != path:
            raise ValueError('time series CSV did not reproduce all floats')
    residual_file = output/'residuals.csv'
    write_csv(residual_file, residuals)

    worst_absolute = max(residuals, key=lambda r: r['absolute'])
    relative = [r for r in residuals if r['relative'] is not None]
    gated = [r for r in relative if r['field_norm'] >= FIELD_CUTOFF]
    worst_relative = max(gated, key=lambda r: r['relative'])
    verdict = dict(absolute=worst_absolute['absolute'] <= ABS_TOL,
                   relative=worst_relative['relative'] <= REL_TOL)
    last = reloaded['segments'][-1]
    report = dict(t=T, solver_calls=1, source_commit=prior.SOURCE_COMMIT, scipy=scipy.__version__,
                  inputs_sha256=PINS, driver_sha256=digest(Path(__file__)),
                  tests_sha256=digest(here/'test_asd_timed_t3.py'), gates=verdict,
                  thresholds=dict(absolute=ABS_TOL, relative=REL_TOL, relative_field_floor=FIELD_CUTOFF),
                  archived_points_compared=7, archived_point_max_abs_difference=replay_delta,
                  dense_values_max_abs_difference_vs_scipy=roundtrip, csv_roundtrip_exact=True,
                  segments=len(reloaded['segments']), terminal_time=float(sol.t[-1]),
                  terminal_value=sol.y[:, -1].tolist(), solver_function_evaluations=sol.nfev,
                  final_polynomial_step=last['h'], final_valid_duration=float(sol.t[-1])-last['t_old'],
                  uniform_count=len(path), residual_count=len(residuals), gated_relative_count=len(gated),
                  worst_absolute=worst_absolute, worst_gated_relative=worst_relative,
                  worst_ungated_relative=max(relative, key=lambda r: r['relative']), worst_knot_jump=jump,
                  artifacts_sha256={p.name: digest(p) for p in (path_file, polynomial, residual_file)})
    (output/'receipt.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(f"t=3: {verdict}; max absolute {worst_absolute['absolute']:.8g}, "
          f"max gated relative {worst_relative['relative']:.8g}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    main(parser.parse_args().output)
