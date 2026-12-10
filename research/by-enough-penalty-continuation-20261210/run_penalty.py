"""Run the pinned sector-4 penalty continuation, without a larger assembly."""
import argparse
import hashlib
import json
from pathlib import Path

import sympy as sp

from penalty import (RESEARCH, S3, X, Z, authorize_trace, boundary_events,
                     compact_polynomial, exact, no_collision, station)
import larger
from run_slice import gauge_map

HERE = Path(__file__).resolve().parent
FIXED = RESEARCH / 'by-enough-incidence-20261210'
SLICE = RESEARCH / 'by-enough-slice-incidence-20261210'
PINS = {
    HERE / 'SPEC.md': 'f5ab48ac19505973abaf1e2350c95dc34b80b79905f31466451c6c65c59caed5',
    FIXED / 'stage2.json': '21cb4fa53e242b6823e7be8102a1356a289d30e23b69c34eb732e97b1bf4f043',
    SLICE / 'preflight.json': 'aafe3ae0fd79d2190a71ca8ac5683d4bddb686f1ece1920a23e9b73d2641b94a',
    SLICE / 'slice.json': '1da1db485cbcef70c989fbd531a6de3368aed6352fa6a0fd9b2bd0fe2c3ac75f',
}


def verify(path, want):
    if exact.sha256(path) != want:
        raise ValueError(f'input hash mismatch: {path.name}')


def controls():
    for path, want in PINS.items():
        verify(path, want)
    fixed = json.loads((FIXED / 'stage2.json').read_text(encoding='utf-8'))
    physical = json.loads((SLICE / 'slice.json').read_text(encoding='utf-8'))
    for root, name, receipt, key in (
        (FIXED, 'incidence.py', fixed, 'python_module_sha256'),
        (FIXED, 'larger.py', fixed, 'larger_module_sha256'),
        (SLICE, 'run_slice.py', physical, 'driver_sha256'),
        (SLICE, 'slice_audit.py', physical, 'slice_module_sha256'),
    ):
        verify(root / name, receipt[key])
    verify(SLICE / 'preflight.json', physical['preflight_sha256'])
    if fixed['archive_sha256'] != larger.ARCHIVE_SHA or physical['archive_sha256'] != larger.ARCHIVE_SHA:
        raise ValueError('prior endpoints cite different source archives')
    return fixed['results']['events'], physical['slice']['events']


def verify_endpoint(row, expected, count):
    if row['status'] != 'interior_census' or len(row['events']) != count or len(expected) != count:
        raise ValueError(f'endpoint root census mismatch at z={row["z"]}')
    for got, want in zip(row['events'], expected):
        l = max(sp.Rational(got['x_lo']), sp.Rational(want['lo']))
        u = min(sp.Rational(got['x_hi']), sp.Rational(want['hi']))
        if l > u or got['floor_verdict'] != want['kind'] or any(
            tuple(got[a]) != tuple(want[b])
            for a, b in [('before', 'left'), ('at', 'at'), ('after', 'right')]
        ):
            raise ValueError(f'endpoint enclosure or inertia mismatch at z={row["z"]}')


def run(archive, output):
    if output.exists():
        raise FileExistsError(output)
    old, sliced = controls()
    M, reference, members = larger.load_published_block(archive)
    if not sp.Poly(3**9 * exact.determinant(M).as_expr()-reference, X, extension=S3).is_zero:
        raise ValueError('unit penalty determinant does not match published polynomial')
    R, _, _, _ = gauge_map()
    F = compact_polynomial(M, R)
    degree = list(map(int, sp.Poly(F, X, Z, extension=S3).degree_list()))
    if degree[1] > R.cols:
        raise ValueError('penalty polynomial degree exceeds gauge rank')
    unit, limit = [station(F, M, R, z) for z in (sp.S.One, sp.S.Zero)]
    verify_endpoint(unit, old, 3)
    verify_endpoint(limit, sliced, 2)
    print('Pinned endpoints reproduce all five roots and their signed inertia.', flush=True)

    left, right = boundary_events(F, M, R)
    certificate = no_collision(F)
    interior = [station(F, M, R, sp.Rational(1, 1)/sp.Rational(alpha))
                for alpha in ('5/4', '3/2', '2', '3', '5', '10')]
    rows = [unit, *interior, limit]
    ancestry = False
    if certificate['proved'] and all(e['kind'] != 'unresolved' for e in left+right):
        ancestry = authorize_trace(certificate, left+right, rows)

    receipt = dict(
        status='PASS' if ancestry else 'ANCESTRY_NOT_CERTIFIED',
        doi='10.5281/zenodo.25068826', block=[4,0], t='3', y='3/2', x_window=['-3','1'],
        inertias=['strictly_below_twist', 'equal_to_twist', 'strictly_above_twist'],
        archive_sha256=larger.ARCHIVE_SHA, archive_members=members, sympy=sp.__version__,
        pinned_inputs={path.relative_to(RESEARCH).as_posix(): digest
                       for path, digest in PINS.items()},
        driver_sha256=exact.sha256(Path(__file__)),
        continuation_module_sha256=exact.sha256(HERE / 'penalty.py'),
        control_tests_sha256=exact.sha256(HERE / 'test_penalty.py'),
        endpoint_parity=dict(rational_brackets_and_inertia=True, unit_roots=3, slice_roots=2,
                             published_determinant=True, direct_border_at_half=True,
                             gauge_rank=R.cols),
        polynomial=dict(degree_x_z=degree,
                        expanded_srepr_sha256=hashlib.sha256(sp.srepr(F).encode('ascii')).hexdigest()),
        boundary={'left': left, 'right': right}, no_collision=certificate,
        ancestry_certified=ancestry, stations=rows,
    )
    with output.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(receipt, f, indent=2)
        f.write('\n')
    print(f"{receipt['status']}: {output.name}", flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--archive', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    run(args.archive, args.output)
