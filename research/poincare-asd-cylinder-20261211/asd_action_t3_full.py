"""One all-nine-coordinate action minimization on the fixed t=3 cylinder."""
import argparse
from bisect import bisect_left
from hashlib import sha256
import json
from math import fsum, sqrt
from pathlib import Path

import numpy as np
from numpy.polynomial import chebyshev as C
from scipy import sparse

import asd_action_t3 as planar
import asd_residual as reference
import asd_timed_t3 as timed
from asd_timed_t3_tight import summarize

PINS = {'T3-ACTION-9-SPEC.md': '9de13b16f1ad76dcbd153ac32e2c1d5108b5ec85d15024dc7d86ac28a915bf94',
        'asd_action_t3.py': 'ed29c50755dfdfc838ab99382b1bd06b33b6dc18001ad97a3936620c71c39d1c',
        'asd_residual.py': '548949609a7b64a08f14cd8a4e3c1aac36e373585db8ca705e56b462cfc8fd8d',
        'asd_timed_t3.py': 'a532e1277ba3dd6146144b831e0b789eaebfdb48e70a852f7f83c916c6c5cb9f',
        'asd_timed_t3_tight.py': '05d2977a15cfb142709dc0d1f2c27eaa0155778e922481d587df57e38b0a0d44',
        'action-t3/receipt.json': '9b833c9be7fd806b6e2436cc94b087da2fea0ca5180bc103b063bd85f74aa140',
        'action-t3/action-path.json': 'f5707e62ae26c1bb06e8cc9c4691506d58521671ae3de154f7a62f78ceaab6aa'}
NUDGE = 1e-3


def curvature_quadratics(metric):
    # Curvature components are L*x + (x^T Q_l x)/2 before their metric factors.
    linear = -np.eye(9)
    second = np.zeros((9, 9, 9))
    weights = np.empty(9)
    cyclic = ((0, 1, 2), (1, 2, 0), (2, 0, 1))
    for k, i, j in cyclic:
        weights[3*k:3*k+3] = 4/(metric[i]*metric[j])
        for c, u, v in cyclic:
            out = 3*k+c
            x, y = 3*i+u, 3*j+v
            second[out, x, y] = second[out, y, x] = 1.
            x, y = 3*i+v, 3*j+u
            second[out, x, y] = second[out, y, x] = -1.
    return linear, second, weights


class Action9:
    def __init__(self, edges, degree, t):
        if t != 3.:
            raise ValueError('the nine-coordinate lane is frozen at t=3')
        self.mesh = planar.Action(edges, degree, t)
        self.size = self.mesh.size
        self.kinetic = 1/np.repeat([t, 1., 1.], 3)
        self.linear, self.second, self.magnetic = curvature_quadratics([t, 1., 1.])
        phase = np.flatnonzero(self.mesh.nodes == 0).item()
        blocks = np.arange(9)*self.size
        self.fixed = np.r_[blocks, blocks+self.size-1, phase]
        self.fixed_values = np.r_[np.eye(3).ravel(), np.zeros(9), .5]
        self.free = np.setdiff1d(np.arange(9*self.size), self.fixed)

    def seed(self):
        scalar = self.mesh.seed()[:self.size]
        normal = (np.array([3., 1., 1.])[:, None]*np.array([[0., 1., -2.], [1., 1., 1.], [-2., 1., -1.]]))/sqrt(24)
        bump = np.maximum(0., 1-(self.mesh.nodes/4)**2)**3
        state = (np.eye(3).ravel()[:, None]*scalar + NUDGE*normal.ravel()[:, None]*bump).ravel()
        state[self.fixed] = self.fixed_values
        return state

    def expand(self, free_values, state):
        full = state.copy()
        full[self.free] = free_values
        return full

    def assemble(self, state, curvature=None):
        mesh = self.mesh
        nodal = state.reshape(9, self.size).T
        q, dq = mesh.value@nodal, mesh.deriv@nodal
        qform = np.einsum('lij,qj->qli', self.second, q)
        jac = self.linear + qform
        forms = q@self.linear.T + .5*np.einsum('qli,qi->ql', qform, q)
        w = mesh.weights[:, None]
        energy = float(np.sum(w*(dq*dq*self.kinetic + forms*forms*self.magnetic)))
        pot_grad = np.einsum('ql,qli->qi', 2*self.magnetic*forms, jac)
        grad = mesh.deriv.T @ (w*2*dq*self.kinetic) + mesh.value.T @ (w*pot_grad)
        if curvature is None:
            return energy, grad.T.ravel(), None
        local = np.einsum('l,qli,qlj->qij', 2*self.magnetic, jac, jac)
        if curvature == 'exact':
            local += np.einsum('ql,lij->qij', 2*self.magnetic*forms, self.second)
        blocks = [[None]*9 for _ in range(9)]
        for i in range(9):
            for j in range(i+1):
                block = mesh.value.T @ mesh.value.multiply(w*local[:, i, j, None])
                if i == j:
                    blocks[i][i] = block + mesh.stiffness*(2*self.kinetic[i])
                else:
                    blocks[i][j], blocks[j][i] = block, block.T
        return energy, grad.T.ravel(), sparse.bmat(blocks, format='csr')

    def export(self, state):
        mesh = self.mesh
        nodal = state.reshape(9, self.size).T
        segments = []
        for i in range(len(mesh.edges)-1):
            j = i*mesh.degree
            local = nodal[j:j+mesh.degree+1]
            coeff = mesh.to_polynomial@(local-local[0])
            coeff[0] += local[0]
            segments.append(coeff.T.tolist())
        return dict(format='piecewise-Chebyshev-nine-physical-time-v1', t=mesh.t, degree=mesh.degree,
                    components=[f'M{i}{j}' for i in range(3) for j in range(3)],
                    breakpoints=mesh.edges.tolist(), segments=segments)


def kinetic_norm(t, vector):
    return sqrt(fsum(x*x/(t if k < 3 else 1.) for k, x in enumerate(vector)))


def plane_distance(t, value):
    a, b = value[0], (value[4]+value[8])/2
    projected = (a, 0., 0., 0., b, 0., 0., 0., b)
    return kinetic_norm(t, (x-y for x, y in zip(value, projected)))


def score_value(t, value, slope):
    matrix = (value[:3], value[3:6], value[6:])
    field = tuple(x for row in reference.flow(t, matrix) for x in row)
    residual = tuple(d-b for d, b in zip(slope, field))
    absolute, norm = kinetic_norm(t, residual), kinetic_norm(t, field)
    return dict(field_norm=norm, absolute=absolute, relative=absolute/norm if norm else None)


def audit(dense, control):
    t, knots = dense['t'], dense['breakpoints']
    if knots != control['breakpoints']:
        raise ValueError('nine-coordinate and planar domains do not match')
    path, rows, jumps = [], [], []

    def record(kind, index, tau):
        value, slope = planar.evaluate_piece(dense, index, tau)
        a, b = planar.evaluate_piece(control, index, tau)[0]
        planar_value = (a, 0., 0., 0., b, 0., 0., 0., b)
        coords = dict(zip(dense['components'], value))
        rows.append(dict(sample=kind, segment=index, tau=tau, **coords,
                         **dict(zip((f'd{name}_dtau' for name in dense['components']), slope)),
                         off_plane_distance=plane_distance(t, value),
                         control_distance=kinetic_norm(t, (x-y for x, y in zip(value, planar_value))),
                         **score_value(t, value, slope)))
        return dict(tau=tau, **coords)

    for tau in np.linspace(knots[0], knots[-1], timed.UNIFORM_COUNT).tolist():
        path.append(record('uniform', max(0, bisect_left(knots, tau)-1), tau))
    for i, (lo, hi) in enumerate(zip(knots, knots[1:])):
        for fraction in (.25, .5, .75):
            record('segment_interior', i, lo+fraction*(hi-lo))
        record('knot_right', i, lo)
        record('knot_left', i, hi)
        if i:
            left, right = (planar.evaluate_piece(dense, j, lo)[1] for j in (i-1, i))
            jumps.append(dict(tau=lo, absolute=kinetic_norm(t, (x-y for x, y in zip(left, right)))))
    return path, rows, max(jumps, key=lambda row: row['absolute'])


def control_readback(here):
    root = here/'action-t3'
    receipt = json.loads((root/'receipt.json').read_text(encoding='utf-8'))
    saved = json.loads((root/'action-path.json').read_text(encoding='utf-8'))
    _, rows, _ = planar.audit(saved)
    result = summarize(rows)
    for key, measure in (('worst_absolute', 'absolute'), ('worst_gated_relative', 'relative')):
        if result[key][measure] != receipt['variational'][key][measure]:
            raise ValueError('planar control did not reproduce its saved score')
    return saved, dict(action=receipt['optimization']['trace'][-1]['action'], **result)


def main(output):
    if output.exists():
        raise FileExistsError(output)
    here = Path(__file__).resolve().parent
    digest = lambda path: sha256(path.read_bytes()).hexdigest()
    for name, pin in PINS.items():
        if digest(here/name) != pin:
            raise ValueError(f'frozen input hash mismatch: {name}')
    control, control_summary = control_readback(here)
    p = Action9(np.linspace(-20, 20, 41), 14, timed.T)
    state, trace, reason = planar.minimize_action(p)
    fixed = bool(np.array_equal(state[p.fixed], p.fixed_values))
    optimized = reason == 'stationary' and fixed and trace[-1]['action'] < trace[0]['action']
    output.mkdir()
    polynomial = output/'action-path.json'
    polynomial.write_text(json.dumps(p.export(state), separators=(',', ':'), allow_nan=False)+'\n', encoding='utf-8')
    dense = json.loads(polynomial.read_text(encoding='utf-8'))
    path, rows, jump = audit(dense, control)
    path_file = output/'timed-path.csv'
    residual_file = output/'residuals.csv'
    timed.write_csv(path_file, path)
    timed.write_csv(residual_file, rows)
    summary = summarize(rows)
    def peak(key):
        row = max(rows, key=lambda r: r[key])
        return dict(tau=row['tau'], value=row[key])
    receipt = dict(t=timed.T, interval=[-20, 20], elements=40, degree=14, free_coordinates=len(p.free),
                   minimizations=1, asd_integrations=0, inputs_sha256=PINS,
                   driver_sha256=digest(Path(__file__)), tests_sha256=digest(here/'test_asd_action_t3_full.py'),
                   optimization=dict(gate=optimized, reason=reason, fixed_values_intact=fixed, trace=trace),
                   planar_control=control_summary, full_path=summary, all_gates=optimized and all(summary['gates'].values()),
                   seed_max_off_plane_norm=NUDGE, max_off_plane_distance=peak('off_plane_distance'),
                   max_planar_control_distance=peak('control_distance'),
                   action_difference=trace[-1]['action']-control_summary['action'],
                   thresholds=dict(absolute=timed.ABS_TOL, relative=timed.REL_TOL,
                                   relative_field_floor=timed.FIELD_CUTOFF, free_gradient=planar.GRAD_LIMIT),
                   uniform_count=len(path), worst_knot_jump=jump,
                   artifacts_sha256={f.name: digest(f) for f in (polynomial, path_file, residual_file)})
    (output/'receipt.json').write_text(json.dumps(receipt, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(f"Nine-coordinate minimization: {reason}; ASD gates: {summary['gates']}; "
          f"max off-plane distance {receipt['max_off_plane_distance']['value']:.8g}")


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output', required=True, type=Path)
    main(cli.parse_args().output)
