"""Run the frozen sector-4 charge-zero comparison on one published slice."""
import argparse
import json
from pathlib import Path

import numpy as np
import sympy as sp

from slice_audit import PRIOR_DIR, S3, X, audit, cell, exact
import larger  # From the pinned prior replay directory.

SPEC_HASH = '5e9419656b2afa0c0d47c8c24d954aeb7875a120ab0ca9e62fb540a54e79274a'
CONTROL_HASH = '21cb4fa53e242b6823e7be8102a1356a289d30e23b69c34eb732e97b1bf4f043'
Y = sp.Rational(3, 2)
LAM = sp.expand((X+6/S3)**2 + 2*S3*X - Y**2)
WITNESSES = (-3, sp.Rational(-1, 2), 0, 1)


def gauge_map():
    """Exact -2i spin convention in the same charge basis as the archive rows."""
    size, l = 5, 2
    m = list(range(l, -l-1, -1))
    Jz = sp.diag(*m)
    Jp = sp.zeros(size)
    for k in range(1, size):
        Jp[k-1, k] = sp.sqrt((l-m[k])*(l+m[k]+1))
    rho = [-2*sp.I*Jz, -sp.I*(Jp+Jp.T), -(Jp-Jp.T)]
    for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        if rho[i]*rho[j] - rho[j]*rho[i] != 2*rho[k]:
            raise ValueError('spin bracket convention mismatch')
    U3 = sp.Matrix([[0, 1, 0], [1/sp.sqrt(2), 0, 1/sp.sqrt(2)],
                    [-sp.I/sp.sqrt(2), 0, sp.I/sp.sqrt(2)]])
    U = sp.kronecker_product(U3, U3, sp.eye(size))
    V = sp.kronecker_product(U3, sp.eye(size))
    strengths = (X, Y, Y)
    identity = sp.eye(3)
    D = sp.Matrix.vstack(*(sp.kronecker_product(identity, r/s)
                           for r, s in zip(rho, (S3, 1, 1))))
    # [e_i,.] in the orthonormal colour coordinates.
    ad = sp.Matrix.vstack(*(sp.kronecker_product(strengths[i]*sp.Matrix(3, 3, lambda j, k:
                            sp.LeviCivita(i, k, j)), sp.eye(size)) for i in range(3)))
    cols = [ci*size+2+cl for ci, cl in enumerate((-1, 0, 1))]
    rows = [(fi*3+ci)*size+2+cf+cl for fi, cf in enumerate((-1, 0, 1))
            for ci, cl in enumerate((-1, 0, 1))]
    complement = [i for i in range(45) if i not in rows]
    V0 = V[:, cols]
    g = (U.H*(D+ad)*V0).applyfunc(sp.expand)
    if g[complement, :] != sp.zeros(36, 3):
        raise ValueError('gauge map does not preserve charge zero')
    R = (g[rows, :]/sp.I).applyfunc(sp.expand)
    if any(a.is_real is not True for a in R):
        raise ValueError('gauge phase does not give a real matrix')
    gram_D = (V0.H*D.H*D*V0).applyfunc(sp.expand)
    limit = sp.Rational(64, 3)
    if gram_D != sp.diag(limit, 24, limit) or not sp.Rational(27, 2) < limit:
        raise ValueError('uniform gauge rank proof failed')
    return R, U[:, rows], V0, rho


def as_complex(matrix):
    return np.asarray(matrix.tolist(), dtype=complex)


def numeric_parity(B, R, U, V, rho):
    # load_published_block has already imported this from the hash-pinned ZIP.
    from ricci_su3_test2_family import hessian_and_gauge

    U, V = as_complex(U), as_complex(V)
    eps = np.array([[[float(sp.LeviCivita(i,j,k)) for k in range(3)]
                     for j in range(3)] for i in range(3)])
    probes = []
    for x in WITNESSES:
        M = [s*np.eye(3)[i] for i, s in enumerate((float(x), float(Y), float(Y)))]
        H, G = hessian_and_gauge(2*eps, [3,1,1], eps, M, list(map(as_complex, rho)))
        numeric_g = U.conj().T @ G @ V
        numeric_a = U.conj().T @ (H + G @ G.conj().T) @ U
        b_err = float(np.max(np.abs(numeric_a - as_complex(B.subs(X, x)))))
        g_err = float(np.max(np.abs(numeric_g - 1j*as_complex(R.subs(X, x)))))
        Q, singular, _ = np.linalg.svd(numeric_g, full_matrices=True)
        if min(singular) <= 1e-8 or max(b_err, g_err) > 1e-10:
            raise ValueError(f'published direct-builder parity failed at {x}: {b_err:g}, {g_err:g}')
        N = U @ Q[:, 3:]
        values = np.linalg.eigvalsh(N.conj().T @ H @ N) - float(LAM.subs(X, x))
        inertia = (int(sum(values < 0)), 0, int(sum(values > 0)))
        if min(abs(values)) <= 1e-8 or inertia != cell(B, R, LAM, x)['slice']:
            raise ValueError(f'direct numerical slice inertia did not validate at {x}')
        probes.append(dict(x=str(x), B_max_entry_error=b_err, G_max_entry_error=g_err,
                           gauge_min_singular=float(min(singular)), slice_inertia=inertia,
                           nearest_gap=float(min(abs(values)))))
    return probes


def write_json(path, data):
    with path.open('x', encoding='utf-8', newline='\n') as file:
        json.dump(data, file, indent=2)
        file.write('\n')


def run(archive, preflight_path, output):
    if exact.sha256(Path(__file__).with_name('SPEC.md')) != SPEC_HASH:
        raise ValueError('frozen slice spec hash mismatch')
    frozen = PRIOR_DIR / 'stage2.json'
    if exact.sha256(frozen) != CONTROL_HASH:
        raise ValueError('pinned gauge-fixed receipt changed')
    receipt = json.loads(frozen.read_text(encoding='utf-8'))
    for name, key in [('incidence.py', 'python_module_sha256'), ('larger.py', 'larger_module_sha256')]:
        if exact.sha256(PRIOR_DIR / name) != receipt[key]:
            raise ValueError(f'pinned gauge-fixed source changed: {name}')
    shifted, reference, source_files = larger.load_published_block(archive)
    fixed_det = exact.determinant(shifted)
    if not sp.Poly(reference - 3**9*fixed_det.as_expr(), X, extension=S3).is_zero:
        raise ValueError('exact gauge-fixed determinant differs from the archive')
    fixed = exact.analyze(shifted, -3, 1, fixed_det)
    if json.loads(json.dumps(fixed)) != receipt['results']:
        raise ValueError('exact gauge-fixed root census differs from pinned control')
    B = (shifted+LAM*sp.eye(9)).applyfunc(sp.expand)
    R, U, V, rho = gauge_map()
    probes = numeric_parity(B, R, U, V, rho)
    common = dict(spec_sha256=SPEC_HASH, status='PASS', control_sha256=CONTROL_HASH,
                  archive_sha256=larger.ARCHIVE_SHA, members=source_files,
                  driver_sha256=exact.sha256(Path(__file__)),
                  slice_module_sha256=exact.sha256(Path(__file__).with_name('slice_audit.py')),
                  sympy=sp.__version__, numpy=np.__version__, block=[4,0], t='3', y='3/2',
                  window=['-3','1'], inertia_order=['negative','zero','positive'])
    write_json(preflight_path, common | dict(gauge_fixed_exact_parity=True, charge_preserved=True,
                                            gauge_rank=3, physical_dimension=6,
                                            derivative_gram=['64/3','24','64/3'],
                                            ad_norm_bound_squared='27/2', direct_builder_probes=probes))

    report = audit(B, R, LAM, -3, 1, fixed_det)
    endpoints = [cell(B, R, LAM, x) for x in (-3, 1)]
    compared = [dict(approx=e['approx'], fixed_rank=min(e['left'][0], e['right'][0])+1,
                     before=cell(B, R, LAM, e['lo']), after=cell(B, R, LAM, e['hi']))
                for e in fixed['events']]
    write_json(output, common | dict(preflight_sha256=exact.sha256(preflight_path),
                                     endpoints=endpoints, fixed_root_side_witnesses=compared,
                                     fixed=fixed, slice=report))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('archive', 'preflight', 'output'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    args = parser.parse_args()
    run(args.archive, args.preflight, args.output)


if __name__ == '__main__':
    main()
