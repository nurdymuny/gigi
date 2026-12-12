"""Evaluate the gauge-reduced Hessian on the archived t=3 homogeneous path."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from numpy.polynomial import chebyshev as cheb
from numpy.polynomial.legendre import leggauss
from scipy import linalg, sparse

from asd_action_t3_full import Action9, curvature_quadratics


PINS = {
    'T3-TRANSVERSE-SPEC.md': 'c9fd88e75b7f4216d0b26634e2d94880f858b415e39feb125bbe19dad9288cd1',
    'action-t3-full/action-path.json': 'a0ca7a4fc879d02c689e3489bc05d03c5939b7167f077cef238af6c29e3e7d8e',
    'action-t3-full/receipt.json': '7457c02eb84e2da6bfae83cea81a06e6f68ef48ed0234bb0f0ccd27350544ae8',
    'asd_action_t3_full.py': 'a5f3253f5db37cbcc4925640515d0fb998fb0d959a25bfb641e8b039383a2170',
    'asd_action_t3.py': 'ed29c50755dfdfc838ab99382b1bd06b33b6dc18001ad97a3936620c71c39d1c',
}
SCALE = np.repeat([np.sqrt(3.), 1., 1.], 3)
E = np.eye(9)
PLANE = np.column_stack((E[0], (E[4]+E[8])/np.sqrt(2.)))
NORMAL = np.column_stack(((E[4]-E[8])/np.sqrt(2.), (E[5]+E[7])/np.sqrt(2.), E[1], E[2]))
GENERATORS = np.zeros((3, 3, 3))
for index, (i, j) in enumerate(((0, 1), (0, 2), (1, 2))):
    GENERATORS[index, i, j], GENERATORS[index, j, i] = 1., -1.
LINEAR, SECOND, MAGNETIC = curvature_quadratics([3., 1., 1.])


def gauge(x):
    return (x.reshape(3, 3) @ GENERATORS).reshape(3, 9).T


def projection(a, da, basis):
    analysis = linalg.solve(a.T@a, a.T, assume_a='pos')
    projector = E-a@analysis
    half_derivative = projector@da@analysis
    return projector@basis, -(half_derivative+half_derivative.T)@basis


def frames(x, dx):
    scale = linalg.norm(x)
    t, dt = gauge(x)/scale, gauge(dx)/scale
    # The derivative of the scalar normalization is in the gauge span and cancels in P'.
    both = np.column_stack((t, PLANE))
    min_singular = min(linalg.svdvals(t)[-1], linalg.svdvals(both)[-1])
    if min_singular < .05:
        raise ValueError(f'gauge/plane rank guard: {min_singular}')
    a, da = projection(t, dt, PLANE)
    b, db = projection(both, np.column_stack((dt, np.zeros_like(PLANE))), NORMAL)
    frame, derivative = np.column_stack((a, b)), np.column_stack((da, db))
    gram = linalg.eigvalsh(frame.T@frame)[0]
    orth = max(np.max(abs(t.T@frame)), np.max(abs(PLANE.T@b)), np.max(abs(a.T@b)))
    if gram < .1 or orth > 1e-12:
        raise ValueError(f'frame guard: minimum Gram {gram}, orthogonality {orth}')
    return frame, derivative, dict(min_singular=min_singular, basis_min_gram=gram, orthogonality=orth)


def density(x, dx):
    # Independent oracle for the local finite-difference control.
    m = (SCALE*x).reshape(3, 3)
    mag = sum(w*np.dot(f, f) for w, f in zip(
        MAGNETIC[::3], (np.cross(m[1], m[2])-m[0], np.cross(m[2], m[0])-m[1],
                        np.cross(m[0], m[1])-m[2])))
    tangent = gauge(x)
    residual = dx-tangent@linalg.lstsq(tangent, dx)[0]
    return mag+residual@residual


def local_hessian(x, dx, v, dv):
    scale = linalg.norm(x)
    t = gauge(x)/scale
    gram = t.T@t
    eta_scaled = linalg.solve(gram, t.T@dx, assume_a='pos')
    u = dx-t@eta_scaled
    tv = np.stack([gauge(col)/scale for col in v.T], axis=-1)
    w = dv-np.einsum('iam,a->im', tv, eta_scaled)
    b = t.T@w+np.einsum('iam,i->am', tv, u)
    kinetic = w.T@w-b.T@linalg.solve(gram, b, assume_a='pos')

    m, vm = SCALE*x, SCALE[:, None]*v
    jac_extra = SECOND@m
    f = LINEAR@m+.5*(jac_extra@m)
    ds = (LINEAR+jac_extra)@vm
    potential = ds.T@(MAGNETIC[:, None]*ds)
    potential += vm.T@np.einsum('l,lij->ij', MAGNETIC*f, SECOND)@vm
    return 2*(kinetic+potential), u


def replay(data, problem):
    mesh = problem.mesh
    if (data['format'] != 'piecewise-Chebyshev-nine-physical-time-v1'
            or data['t'] != 3 or data['degree'] != 14
            or not np.array_equal(data['breakpoints'], np.arange(-20, 21))
            or data['components'] != [f'M{i}{j}' for i in range(3) for j in range(3)]):
        raise ValueError('unexpected path format/discretization')
    coeff = np.asarray(data['segments'])
    if coeff.shape != (40, 9, 15) or not np.all(np.isfinite(coeff)):
        raise ValueError('unexpected or nonfinite path coefficients')
    nodes = -np.cos(np.pi*np.arange(15)/14)
    pieces = np.einsum('ni,eji->enj', cheb.chebvander(nodes, 14), coeff)
    jump = float(np.max(abs(pieces[:-1, -1]-pieces[1:, 0])))
    nodal = np.vstack((pieces[:, :-1].reshape(-1, 9), pieces[-1, -1])).T
    flat = nodal.ravel()
    fixed = float(np.max(abs(flat[problem.fixed]-problem.fixed_values)))
    energy, grad, _ = problem.assemble(flat)
    free_gradient = float(np.max(abs(grad[problem.free])))
    gauss = leggauss(29)[0]
    value = np.einsum('ni,eji->enj', cheb.chebvander(gauss, 14), coeff)
    deriv = 2*np.einsum('ni,eji->enj', cheb.chebvander(gauss, 13), cheb.chebder(coeff, axis=-1))
    if value.shape[0]*value.shape[1] != len(mesh.weights):
        raise ValueError('quadrature size mismatch')
    return (value.reshape(-1, 9)/SCALE, deriv.reshape(-1, 9)/SCALE,
            dict(endpoint_and_clock_error=fixed, max_value_jump=jump, action=energy,
                 temporal_free_gradient_inf=free_gradient))


def assemble(mesh, x, dx):
    records, bases, masses, velocity = [], [], [], []
    for y, dy in zip(x, dx):
        e, de, diagnostics = frames(y, dy)
        h, u = local_hessian(y, dy, np.column_stack((e, np.zeros_like(e))),
                             np.column_stack((de, e)))
        records.append((h, diagnostics))
        bases.append(e)
        masses.append(e.T@e)
        velocity.append(u)
    h = np.stack([r[0] for r in records])
    if not np.all(np.isfinite(h)):
        raise ValueError('nonfinite Hessian integrand')
    basis, gm, u = np.array(bases), np.array(masses), np.array(velocity)
    diagnostics = {key: fun([r[1][key] for r in records]) for key, fun in
                   [('min_singular', min), ('basis_min_gram', min), ('orthogonality', max)]}
    v, d, w = mesh.value[:, 1:-1], mesh.deriv[:, 1:-1], mesh.weights

    def pair(a, b, weight):
        return a.T@b.multiply((w*weight)[:, None])

    hess, mass = [[None]*6 for _ in range(6)], [[None]*6 for _ in range(6)]
    for i in range(6):
        for j in range(6):
            hess[i][j] = (pair(v, v, h[:, i, j]) + pair(v, d, h[:, i, j+6])
                          + pair(d, v, h[:, i+6, j]) + pair(d, d, h[:, i+6, j+6]))
            mass[i][j] = pair(v, v, gm[:, i, j])
    rhs = (v.T@(w[:, None]*np.einsum('qia,qi->qa', basis, u))).T.ravel()
    return (sparse.bmat(hess, format='csr'), sparse.bmat(mass, format='csr'), rhs,
            (basis, u, v, w), diagnostics)


def whiten(h, mass):
    l = linalg.cholesky(mass, lower=True)
    a = linalg.solve_triangular(l, h, lower=True)
    a = linalg.solve_triangular(l, a.T, lower=True)
    return .5*(a+a.T), l


def lowest(a):
    values, vectors = linalg.eigh(a, subset_by_index=(0, 2), driver='evr')
    errors = linalg.norm(a@vectors-vectors*values, axis=0)/np.maximum(1., abs(values))
    return values, vectors, errors


def remove_clock(a, clock):
    reflector = clock/linalg.norm(clock)
    reflector[0] += 1 if reflector[0] >= 0 else -1
    reflector /= linalg.norm(reflector)
    # Restrict H A H to the last coordinates, with H the Householder reflector.
    tail = reflector[1:]
    p = a@reflector
    reduced = (a[1:, 1:]-2*(np.outer(p[1:], tail)+np.outer(tail, p[1:]))
               +4*(reflector@p)*np.outer(tail, tail))
    return reduced, reflector


def lift_clock(vectors, reflector):
    lifted = np.vstack((np.zeros(vectors.shape[1]), vectors))
    return lifted-2*reflector[:, None]*(reflector@lifted)


def symmetry(a):
    delta = a-a.T
    return float(sparse.linalg.norm(delta)/sparse.linalg.norm(a))


def norm_l2(values, weights):
    return np.sqrt(weights@np.einsum('qi,qi->q', values, values))


def classify(value):
    return 'positive' if value > 1e-7 else 'negative' if value < -1e-7 else 'unresolved'


def score(root):
    digest = lambda p: sha256(p.read_bytes()).hexdigest()
    for name, pin in PINS.items():
        if digest(root/name) != pin:
            raise ValueError(f'frozen input hash mismatch: {name}')
    archived = json.loads((root/'action-t3-full/receipt.json').read_text(encoding='utf-8'))
    data = json.loads((root/'action-t3-full/action-path.json').read_text(encoding='utf-8'))
    if not archived['all_gates']:
        raise ValueError('saved path gates did not pass')
    problem = Action9(np.arange(-20, 21), 14, 3.)
    x, dx, path_check = replay(data, problem)
    path_check['saved_action_error'] = abs(path_check['action']-archived['optimization']['trace'][-1]['action'])
    preflight = (path_check['endpoint_and_clock_error'] <= 1e-12
                 and path_check['max_value_jump'] <= 5e-12
                 and path_check['saved_action_error'] <= 5e-12
                 and path_check['temporal_free_gradient_inf'] <= 2e-11)
    if not preflight:
        raise ValueError(f'path preflight failed: {path_check}')
    h, mass, rhs, (basis, u, v, w), frame = assemble(problem.mesh, x, dx)
    sym = [symmetry(h), symmetry(mass)]
    if max(sym) > 1e-12:
        raise ValueError(f'assembled symmetry failed: {sym}')
    n = problem.size-2
    normal_a, _ = whiten(h[2*n:, 2*n:].toarray(), mass[2*n:, 2*n:].toarray())
    normal, _, rn = lowest(normal_a)
    del normal_a
    a, l = whiten(h.toarray(), mass.toarray())
    sliced, sv, rs = lowest(a)
    clock = linalg.solve_triangular(l, rhs, lower=True)
    speed_coeff = linalg.solve_triangular(l.T, clock, lower=False)
    speed = np.einsum('qia,qa->qi', basis, v@speed_coeff.reshape(6, n).T)
    projection_error = norm_l2(speed-u, w)/norm_l2(u, w)
    clock_unit = clock/linalg.norm(clock)
    rayleigh = float(clock_unit@a@clock_unit)
    clock_residual = float(linalg.norm(a@clock_unit-rayleigh*clock_unit))
    overlap = float(abs(sv[:, 0]@clock_unit))
    clock_gate = (projection_error <= 1e-5 and abs(rayleigh) <= 1e-6
                  and abs(sliced[0]) <= 1e-6 and overlap >= .999 and clock_residual <= 1e-4)
    reduced, reflector = remove_clock(a, clock)
    del a
    deflated, dv, rd = lowest(reduced)
    del reduced
    mode_coeff = linalg.solve_triangular(l.T, lift_clock(dv[:, :1], reflector)[:, 0], lower=False)
    normal_mode = mode_coeff[2*n:]
    normal_weight = normal_mode@(mass[2*n:, 2*n:]@normal_mode)/(mode_coeff@(mass@mode_coeff))
    residual_gate = max(*rn, *rs, *rd) <= 1e-8

    def spectrum(values, residuals):
        return dict(lowest_three=values.tolist(), mass_whitened_residuals=residuals.tolist(),
                    lowest_sign=classify(values[0]))

    return dict(inputs_sha256=PINS, driver_sha256=digest(Path(__file__)),
                tests_sha256=digest(root/'test_asd_transverse_t3.py'), t=3, interval=[-20, 20],
                elements=40, degree=14, quadrature_nodes=len(w),
                transverse_dofs=4*n, released_dofs=6*n, clock_deflated_dofs=6*n-1,
                path_preflight=path_check, frame_guards=frame, relative_symmetry=sym,
                clock=dict(projection_error=projection_error, rayleigh=rayleigh, residual=clock_residual,
                           overlap=overlap), transverse=spectrum(normal, rn),
                released=spectrum(sliced, rs), deflated=spectrum(deflated, rd),
                deflated_lowest_normal_weight=normal_weight, no_path_solves=True,
                gates=dict(path=True, frame=True, symmetry=True, clock=bool(clock_gate),
                           eigensolve=bool(residual_gate)))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--output', type=Path, required=True)
    output = cli.parse_args().output
    if output.exists():
        raise FileExistsError(output)
    root = Path(__file__).resolve().parent
    result = score(root)
    with output.open('x', encoding='utf-8', newline='\n') as dest:
        json.dump(result, dest, indent=2, allow_nan=False)
        dest.write('\n')
    print(json.dumps({k: result[k] for k in ('transverse', 'released', 'deflated', 'clock', 'gates')}, indent=2))
    if not all(result['gates'].values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
