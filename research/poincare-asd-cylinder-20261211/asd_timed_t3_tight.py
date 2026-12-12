"""Run the one tighter t=3 integration; re-score the original without solving it."""
import argparse
import csv
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
import warnings

import numpy as np
from scipy.integrate import solve_ivp

import asd_timed_t3 as original

RTOL, ATOL = 3e-14, 3e-16
PINS = {
    **original.PINS,
    'TIMED-T3-TIGHT-SPEC.md': '42fa045cbd2e4cffe4a6e4ec7141427213d513a5595f078f6f712258fde744fe',
    'asd_timed_t3.py': 'a532e1277ba3dd6146144b831e0b789eaebfdb48e70a852f7f83c916c6c5cb9f',
    'timed-t3/receipt.json': '379f0667e526c7a86d7889e1921fa5dad23ca44ab3161e898d18b57bae0a8a9c',
    'timed-t3/dense-interpolant.json': '5a28ea13e6beb64d885593d0f4708e7fded6937e5027f138e42d4e750247b8b5',
    'timed-t3/timed-path.csv': 'fadfd3b164e514bddc74f03c5b61fa2fbb67d70ad9e0eda42ec80b945e791aa7',
    'timed-t3/residuals.csv': '62afa26d477cd9e488f1cdeaf9441f72febac97f8952d95b7dddfd178e638b9d',
}


def solve_tight_t3():
    # The original driver is hash-pinned; keep its initial-value problem and change only tolerances.
    t = original.T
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
    with warnings.catch_warnings():
        warnings.filterwarnings('error', message=r'.*rtol.*too small.*')
        sol = solve_ivp(rhs, [0, 500], start, method='DOP853', rtol=RTOL, atol=ATOL,
                        dense_output=True, events=event)
    if sol.status != 1 or len(sol.t_events[0]) != 1 or sol.t_events[0][0] != sol.t[-1]:
        raise ValueError('did not reach the original terminal event')
    return sol


def summarize(rows):
    worst_absolute = max(rows, key=lambda r: r['absolute'])
    relative = [r for r in rows if r['relative'] is not None]
    gated = [r for r in relative if r['field_norm'] >= original.FIELD_CUTOFF]
    worst_relative = max(gated, key=lambda r: r['relative'])
    return dict(residual_count=len(rows), gated_relative_count=len(gated),
                worst_absolute=worst_absolute, worst_gated_relative=worst_relative,
                worst_ungated_relative=max(relative, key=lambda r: r['relative']),
                absolute_misses=sum(r['absolute'] > original.ABS_TOL for r in rows),
                relative_misses=sum(r['relative'] > original.REL_TOL for r in gated),
                gates=dict(absolute=worst_absolute['absolute'] <= original.ABS_TOL,
                           relative=worst_relative['relative'] <= original.REL_TOL))


def control_readback(here):
    control_path = here/'timed-t3'
    control = json.loads((control_path/'receipt.json').read_text(encoding='utf-8'))
    dense = json.loads((control_path/'dense-interpolant.json').read_text(encoding='utf-8'))
    times = np.linspace(0, dense['breakpoints'][-1], original.UNIFORM_COUNT).tolist()
    path, residuals, _ = original.audit_dense(dense, times)
    summary = summarize(residuals)
    keys = ('residual_count', 'gated_relative_count', 'gates')
    maxima = {'worst_absolute': 'absolute', 'worst_gated_relative': 'relative', 'worst_ungated_relative': 'relative'}
    if (len(path) != control['uniform_count'] or any(summary[k] != control[k] for k in keys)
            or any(summary[k][measure] != control[k][measure] for k, measure in maxima.items())):
        raise ValueError('original control did not reproduce the original receipt')
    return dense, summary


def common_summary(control, tighter):
    end = min(d['breakpoints'][-1] for d in (control, tighter))
    rows = ([], [])
    displacement = 0.
    for tau in np.linspace(0, end, original.UNIFORM_COUNT).tolist():
        states = []
        for dense, output_rows in zip((control, tighter), rows):
            _, state, slope = original.evaluate(dense, tau)
            output_rows.append(dict(tau=tau, **original.timed_score(original.T, state, slope)))
            states.append(state)
        displacement = max(displacement, *(abs(a-b) for a, b in zip(*states)))
    def brief(summary):
        return dict(max_absolute=summary['worst_absolute']['absolute'],
                    max_gated_relative=summary['worst_gated_relative']['relative'],
                    gated_relative_count=summary['gated_relative_count'])
    return dict(times=original.UNIFORM_COUNT, terminal_time=end, max_coordinate_difference=displacement,
                control=brief(summarize(rows[0])), tighter=brief(summarize(rows[1])))


def main(output):
    if output.exists():
        raise FileExistsError(output)
    if original.scipy.__version__ != '1.16.3':
        raise ValueError('expected the frozen SciPy 1.16.3 dense-output format')
    here = Path(__file__).resolve().parent
    digest = lambda p: sha256(p.read_bytes()).hexdigest()
    for name, pin in PINS.items():
        if digest(here/name) != pin:
            raise ValueError(f'frozen input hash mismatch: {name}')
    control_dense, control = control_readback(here)
    archived = json.loads((here/'../poincare-small-volume-20261206/stage1_plane.json').read_text(encoding='utf-8'))
    reference = original.prior.read_paths(archived)[original.T]
    sol = solve_tight_t3()
    uniform = np.linspace(0, sol.t[-1], original.UNIFORM_COUNT)
    scipy_values = sol.sol(uniform)
    arclength = np.r_[0, np.cumsum(np.hypot(*np.diff(scipy_values, axis=1)))]
    sample_times = np.interp(np.linspace(0, arclength[-1], 9)[1:-1], arclength, uniform)
    replay_delta = float(np.max(np.abs(sol.sol(sample_times).T - reference)))
    if not replay_delta <= 1e-10:
        raise ValueError(f'archived path replay exceeded tolerance: {replay_delta}')

    output.mkdir()
    dense = dict(format=control_dense['format'], scipy=original.scipy.__version__, t=original.T,
                 source_commit=original.prior.SOURCE_COMMIT, rtol=RTOL, atol=ATOL,
                 breakpoints=sol.sol.ts.tolist(),
                 segments=[dict(t_old=float(p.t_old), h=float(p.h), y_old=p.y_old.tolist(), F=p.F.tolist())
                           for p in sol.sol.interpolants])
    polynomial = output/'dense-interpolant.json'
    polynomial.write_text(json.dumps(dense, separators=(',', ':'), allow_nan=False)+'\n', encoding='utf-8')
    reloaded = json.loads(polynomial.read_text(encoding='utf-8'))
    path, residuals, jump = original.audit_dense(reloaded, uniform.tolist())
    roundtrip = float(np.max(np.abs(np.array([(r['a'], r['b']) for r in path]) - scipy_values.T)))
    if not roundtrip <= 5e-15:
        raise ValueError(f'dense-output readback exceeded tolerance: {roundtrip}')
    path_file = output/'timed-path.csv'
    original.write_csv(path_file, path)
    with path_file.open(encoding='utf-8', newline='') as handle:
        if [{k: float(v) for k, v in r.items()} for r in csv.DictReader(handle)] != path:
            raise ValueError('time series CSV did not reproduce all floats')
    residual_file = output/'residuals.csv'
    original.write_csv(residual_file, residuals)
    tight = summarize(residuals)
    improvement = {measure: control[key][measure]/tight[key][measure] for key, measure in
                   (('worst_absolute', 'absolute'), ('worst_gated_relative', 'relative'))}
    last = reloaded['segments'][-1]
    report = dict(t=original.T, solver_calls=1, original_control_solver_calls=0,
                  rtol=RTOL, atol=ATOL, scipy=original.scipy.__version__, inputs_sha256=PINS,
                  driver_sha256=digest(Path(__file__)), tests_sha256=digest(here/'test_asd_timed_t3_tight.py'),
                  thresholds=dict(absolute=original.ABS_TOL, relative=original.REL_TOL,
                                  relative_field_floor=original.FIELD_CUTOFF),
                  original_control_reproduced=True, control=control, tighter=tight,
                  improvement_factors=improvement, common_physical_grid=common_summary(control_dense, reloaded),
                  archived_points_compared=7, archived_point_max_abs_difference=replay_delta,
                  dense_values_max_abs_difference_vs_scipy=roundtrip, csv_roundtrip_exact=True,
                  segments=len(reloaded['segments']), terminal_time=float(sol.t[-1]),
                  terminal_value=sol.y[:, -1].tolist(), solver_function_evaluations=sol.nfev,
                  final_polynomial_step=last['h'], final_valid_duration=float(sol.t[-1])-last['t_old'],
                  uniform_count=len(path), worst_knot_jump=jump,
                  artifacts_sha256={p.name: digest(p) for p in (path_file, polynomial, residual_file)})
    (output/'receipt.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(f"t=3 tighter: {tight['gates']}; max absolute {tight['worst_absolute']['absolute']:.8g}, "
          f"max gated relative {tight['worst_gated_relative']['relative']:.8g}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    main(parser.parse_args().output)
