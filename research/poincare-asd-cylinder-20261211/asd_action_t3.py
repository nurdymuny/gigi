"""Minimize the t=3 two-coordinate action without integrating the ASD RHS."""
import argparse
from bisect import bisect_left
from hashlib import sha256
import json
from math import hypot, sqrt
from pathlib import Path

import numpy as np
from numpy.polynomial import chebyshev as C
from numpy.polynomial.legendre import leggauss
from scipy import sparse
from scipy.sparse.linalg import spsolve

import asd_timed_t3 as timed
from asd_timed_t3_tight import summarize

GRAD_LIMIT = 5e-12
PINS = {'T3-ACTION-SPEC.md': '376cb191064d42773ea84cf47ebd5a9740d3e946a4d9f21df67f20f73ae30b36',
        'asd_residual.py': '548949609a7b64a08f14cd8a4e3c1aac36e373585db8ca705e56b462cfc8fd8d',
        'asd_timed_t3.py': 'a532e1277ba3dd6146144b831e0b789eaebfdb48e70a852f7f83c916c6c5cb9f',
        'asd_timed_t3_tight.py': '05d2977a15cfb142709dc0d1f2c27eaa0155778e922481d587df57e38b0a0d44',
        'timed-t3-tight/receipt.json': '1a4b440ee2ee896712d371e0f27c1897e926fcc02173ca0eea6811aa1c6b2d9b',
        'timed-t3-tight/dense-interpolant.json': 'cb2e7f5fc501bd291a9b9de5f9f3baa9e2ae4859af3b2204442659a9d4e16711'}


class Action:
    def __init__(self, edges, degree, t):
        self.edges, self.degree, self.t = np.asarray(edges, dtype=float), degree, t
        widths = np.diff(self.edges)
        reference = -np.cos(np.pi*np.arange(degree+1)/degree)
        self.nodes = np.r_[np.concatenate([lo+width*(reference[:-1]+1)/2
                                          for lo, width in zip(self.edges, widths)]), self.edges[-1]]
        self.size = len(self.nodes)
        self.to_polynomial = np.linalg.solve(C.chebvander(reference, degree), np.eye(degree+1))
        g, w = leggauss(2*degree+1)
        value = C.chebvander(g, degree) @ self.to_polynomial
        derivative = C.chebvander(g, degree-1) @ C.chebder(self.to_polynomial, axis=0)
        rows = np.repeat(np.arange(len(widths)*len(g)), degree+1)
        cols = np.concatenate([np.tile(np.arange(i*degree, (i+1)*degree+1), len(g))
                               for i in range(len(widths))])
        shape = (len(widths)*len(g), self.size)
        self.value = sparse.csr_matrix((np.tile(value.ravel(), len(widths)), (rows, cols)), shape=shape)
        self.deriv = sparse.csr_matrix((np.concatenate([derivative.ravel()*2/h for h in widths]),
                                        (rows, cols)), shape=shape)
        self.weights = np.concatenate([w*h/2 for h in widths])
        self.stiffness = self.deriv.T @ self.deriv.multiply(self.weights[:, None])
        self.fixed = np.array([0, self.size-1, self.size, 2*self.size-1, np.where(self.nodes == 0)[0].item()])
        self.fixed_values = np.array([1., 0., 1., 0., .5])
        self.free = np.setdiff1d(np.arange(2*self.size), self.fixed)

    def seed(self):
        z = np.clip((self.nodes+4)/8, 0., 1.)
        curve = 1-z**3*(10-15*z+6*z*z)
        state = np.tile(curve, 2)
        state[self.fixed] = self.fixed_values
        return state

    def expand(self, free_values, state):
        full = state.copy()
        full[self.free] = free_values
        return full

    def assemble(self, state, curvature=None):
        a, b = np.split(state, 2)
        aq, bq = self.value@a, self.value@b
        da, db = self.deriv@a, self.deriv@b
        f, g = aq-bq*bq, bq*(1-aq)
        t, w = self.t, self.weights
        energy = float(w @ (da*da/t+2*db*db+4*f*f+(8/t)*g*g))
        grad = np.r_[self.deriv.T@(w*da*(2/t)) + self.value.T@(w*(8*f-(16/t)*bq*g)),
                     self.deriv.T@(w*db*4) + self.value.T@(w*(-16*bq*f+(16/t)*(1-aq)*g))]
        if curvature is None:
            return energy, grad, None
        aa = 8+(16/t)*bq*bq
        ab = -16*bq-(16/t)*bq*(1-aq)
        bb = 32*bq*bq+(16/t)*(1-aq)**2
        if curvature == 'exact':
            ab -= (16/t)*g
            bb -= 16*f

        def mass(weights):
            return self.value.T @ self.value.multiply((w*weights)[:, None])

        hab = mass(ab)
        hess = sparse.bmat([[self.stiffness*(2/t)+mass(aa), hab],
                            [hab.T, self.stiffness*4+mass(bb)]], format='csr')
        return energy, grad, hess

    def export(self, state):
        a, b = np.split(state, 2)
        segments = []
        for i in range(len(self.edges)-1):
            j = i*self.degree
            nodal = np.array([a[j:j+self.degree+1], b[j:j+self.degree+1]]).T
            coeff = self.to_polynomial@(nodal-nodal[0])
            coeff[0] += nodal[0]
            segments.append(coeff.T.tolist())
        return dict(format='piecewise-Chebyshev-physical-time-v1', t=self.t, degree=self.degree,
                    breakpoints=self.edges.tolist(), segments=segments)


def minimize_action(problem):
    state = problem.seed()
    free = problem.free
    trace = []
    for it in range(31):
        energy, grad, hess = problem.assemble(state, 'exact')
        g = grad[free]
        norm = float(np.max(np.abs(g)))
        trace.append(dict(accepted_steps=it, action=energy, free_gradient_infinity_norm=norm))
        if norm <= GRAD_LIMIT:
            return state, trace, 'stationary'
        if it == 30:
            return state, trace, 'iteration limit'
        direction = spsolve(hess[free][:, free].tocsc(), -g)
        descent = float(g@direction)
        mode = 'newton'
        if not np.all(np.isfinite(direction)) or not descent < 0:
            _, _, approx = problem.assemble(state, 'gauss-newton')
            direction = spsolve(approx[free][:, free].tocsc(), -g)
            descent = float(g@direction)
            mode = 'gauss-newton'
            if not np.all(np.isfinite(direction)) or not descent < 0:
                return state, trace, 'no descent direction'
        for backtracks in range(21):
            length = 2.**(-backtracks)
            candidate = problem.expand(state[free] + length*direction, state)
            cost, target_grad, _ = problem.assemble(candidate)
            decrease = cost < energy and cost <= energy + 1e-4*length*descent
            rounding = (-length*descent < 2e-14 and cost <= energy+2e-14
                        and np.max(np.abs(target_grad[free])) <= norm/2)
            if decrease or rounding:
                state = candidate
                trace[-1].update(direction=mode, step=length)
                break
        else:
            return state, trace, 'line search exhausted'


def evaluate_piece(dense, index, tau):
    lo, hi = dense['breakpoints'][index:index+2]
    x = 2*(tau-lo)/(hi-lo)-1
    coeffs = dense['segments'][index]
    return (tuple(float(C.chebval(x, c)) for c in coeffs),
            tuple(float(C.chebval(x, C.chebder(c)))*2/(hi-lo) for c in coeffs))


def audit(dense):
    knots = dense['breakpoints']
    path, rows, jumps = [], [], []

    def record(kind, index, tau):
        value, slope = evaluate_piece(dense, index, tau)
        a, b = value
        rows.append(dict(sample=kind, segment=index, tau=tau, a=a, b=b, da_dtau=slope[0], db_dtau=slope[1],
                         **timed.timed_score(timed.T, value, slope)))
        return dict(tau=tau, a=a, b=b)

    for tau in np.linspace(knots[0], knots[-1], timed.UNIFORM_COUNT).tolist():
        path.append(record('uniform', max(0, bisect_left(knots, tau)-1), tau))
    for i, (lo, hi) in enumerate(zip(knots, knots[1:])):
        for fraction in (.25, .5, .75):
            record('segment_interior', i, lo+fraction*(hi-lo))
        record('knot_right', i, lo)
        record('knot_left', i, hi)
        if i:
            da, db = (a-b for a, b in zip(evaluate_piece(dense, i-1, lo)[1], evaluate_piece(dense, i, lo)[1]))
            jumps.append(dict(tau=lo, absolute=hypot(da/sqrt(timed.T), sqrt(2)*db)))
    return path, rows, max(jumps, key=lambda x: x['absolute'])


def control_readback(here):
    root = here/'timed-t3-tight'
    old = json.loads((root/'receipt.json').read_text(encoding='utf-8'))['tighter']
    dense = json.loads((root/'dense-interpolant.json').read_text(encoding='utf-8'))
    knots = dense['breakpoints']
    times = np.linspace(knots[0], knots[-1], timed.UNIFORM_COUNT).tolist()
    _, rows, _ = timed.audit_dense(dense, times)
    summary = summarize(rows)
    for key, measure in (('worst_absolute', 'absolute'), ('worst_gated_relative', 'relative')):
        if summary[key][measure] != old[key][measure]:
            raise ValueError('saved tighter control did not reproduce its receipt')
    quad, weights = leggauss(29)
    action = 0.
    for piece, lo, hi in zip(dense['segments'], knots, knots[1:]):
        for q, w in zip(quad, weights):
            (a, b), (da, db) = timed.evaluate_piece(piece, lo+(q+1)*(hi-lo)/2)
            action += w*(hi-lo)/2*(da*da/timed.T+2*db*db+4*(a-b*b)**2+(8/timed.T)*(b*(1-a))**2)
    return dict(interval=[knots[0], knots[-1]], action=float(action), **summary)


def main(output):
    if output.exists():
        raise FileExistsError(output)
    here = Path(__file__).resolve().parent
    digest = lambda p: sha256(p.read_bytes()).hexdigest()
    for name, pin in PINS.items():
        if digest(here/name) != pin:
            raise ValueError(f'frozen input hash mismatch: {name}')
    control = control_readback(here)
    problem = Action(np.linspace(-20, 20, 41), 14, timed.T)
    state, trace, reason = minimize_action(problem)
    fixed = bool(np.array_equal(state[problem.fixed], problem.fixed_values))
    optimized = reason == 'stationary' and fixed and trace[-1]['action'] < trace[0]['action']

    output.mkdir()
    polynomial = output/'action-path.json'
    polynomial.write_text(json.dumps(problem.export(state), separators=(',', ':'), allow_nan=False)+'\n', encoding='utf-8')
    dense = json.loads(polynomial.read_text(encoding='utf-8'))
    path, residuals, jump = audit(dense)
    path_file = output/'timed-path.csv'
    residual_file = output/'residuals.csv'
    timed.write_csv(path_file, path)
    timed.write_csv(residual_file, residuals)
    score = summarize(residuals)
    report = dict(t=timed.T, interval=[-20, 20], degree=problem.degree, elements=len(problem.edges)-1,
                  gauge='temporal; same descending ASD orientation as timed control',
                  free_coordinates=len(problem.free), minimizations=1, asd_integrations=0,
                  inputs_sha256=PINS, driver_sha256=digest(Path(__file__)),
                  tests_sha256=digest(here/'test_asd_action_t3.py'),
                  optimization=dict(gate=optimized, reason=reason, fixed_values_intact=fixed,
                                    b_at_clock_origin=float(state[problem.size+problem.size//2]), trace=trace),
                  normalized_infinite_time_action_bound=2/sqrt(timed.T), tighter_control=control,
                  variational=score, all_gates=optimized and all(score['gates'].values()),
                  thresholds=dict(absolute=timed.ABS_TOL, relative=timed.REL_TOL,
                                  relative_field_floor=timed.FIELD_CUTOFF, free_gradient=GRAD_LIMIT),
                  uniform_count=len(path), worst_knot_jump=jump,
                  artifacts_sha256={p.name: digest(p) for p in (polynomial, path_file, residual_file)})
    (output/'receipt.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(f"Minimization: {reason}; ASD gates: {score['gates']}; "
          f"max absolute {score['worst_absolute']['absolute']:.8g}, "
          f"max gated relative {score['worst_gated_relative']['relative']:.8g}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    main(parser.parse_args().output)
