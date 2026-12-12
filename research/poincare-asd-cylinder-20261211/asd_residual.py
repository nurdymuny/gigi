"""Score the ASD direction of already archived Poincare path points."""
import argparse
from hashlib import sha256
import json
from math import fsum, isfinite, prod, sqrt
from pathlib import Path

TS = (.4, .4822, .6, 1., 1.5, 2., 2.1117, 2.5, 3.)
SOURCE_COMMIT = '204e7b14'
SPEC_SHA = '7ec90c7b3e7a197837a1a28d35d1630d39e6e795005d67e7af483dc527dffdab'
INPUT_PINS = {
    'stage1_plane.json': '23d167599945b6ad8b179eb173073925822630fdc7d93a4a52781b2c1cb2948f',
    'stage1.py': 'ba18cc6cda80af8befa831ebf9d743375bfe4e5a8449fde859f09dd6caf44bf8',
    'p04_flow.py': '842ba3a77d2dcbf7e8ae71736a06287b9714bbaa93b1a6ef58d93703482f7b4f',
    'p04_flow.json': '15f669ba36abb3548333492303e2ca467aeb4fb9b03196b4f20937a2f751ed28',
}


def diagonal(a, b):
    return ((a, 0., 0.), (0., b, 0.), (0., 0., b))


def flow(t, matrix):
    scale = (sqrt(t), 1., 1.)
    rows = []
    for k, i, j in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        u, v = matrix[i], matrix[j]
        cross = (u[1]*v[2] - u[2]*v[1], u[2]*v[0] - u[0]*v[2], u[0]*v[1] - u[1]*v[0])
        factor = 2*scale[k]/(scale[i]*scale[j])
        rows.append(tuple(factor*(c - m) for c, m in zip(cross, matrix[k])))
    return tuple(rows)


def derivative(x, y):
    mid = len(x)//2
    center = x[mid]
    # Differentiate each off-center Lagrange basis at the center node.
    terms = []
    for i, node in enumerate(x):
        if i != mid:
            numerator = prod(center - other for j, other in enumerate(x) if j not in (i, mid))
            denominator = prod(node - other for j, other in enumerate(x) if j != i)
            terms.append(numerator/denominator*(y[i] - y[mid]))
    return fsum(terms)


def tangent_score(t, matrix, tangent):
    scales = (sqrt(t), 1., 1.)
    def orthonormal(rows):
        return tuple(x/scale for row, scale in zip(rows, scales) for x in row)
    field, u = orthonormal(flow(t, matrix)), orthonormal(tangent)
    field_norm = sqrt(fsum(x*x for x in field))
    if not field_norm > 1e-12:
        raise ValueError('vanishing ASD vector field')
    speed = fsum(x*y for x, y in zip(field, u))/fsum(y*y for y in u)
    residual = tuple(speed*y-x for x, y in zip(field, u))
    absolute = sqrt(fsum(x*x for x in residual))
    return dict(speed=speed, forward=speed > 0, field_norm=field_norm, absolute=absolute,
                relative=absolute/field_norm, residual_orthonormal=residual)


def read_paths(document):
    paths = {t: [] for t in TS}
    for row in document['rows']:
        if row['kind'] != 'path':
            continue
        t, a, b = (row[key] for key in ('t', 'a', 'b'))
        if t not in paths or not all(isfinite(v) and 0 < v < 1 for v in (a, b)):
            raise ValueError('unexpected path parameter or non-interior sample')
        paths[t].append((a, b))
    for t, points in paths.items():
        if len(points) != 7:
            raise ValueError(f't={t}: expected seven saved points')
        points.sort(reverse=True)
        if not all(a1 > a2 and b1 > b2 for (a1, b1), (a2, b2) in zip(points, points[1:])):
            raise ValueError(f't={t}: path is not strictly monotone in both coordinates')
    return paths


def score_path(t, points):
    scores = {}
    for count in (3, 5):
        half = count//2
        rows = []
        for i in range(half, len(points)-half):
            a, b = points[i]
            ax, bx = zip(*points[i-half:i+half+1])
            slope = derivative(ax, bx)
            score = tangent_score(t, diagonal(a, b), diagonal(-1., -slope))
            rows.append(dict(index=i, a=a, b=b, db_da=slope, **score))
        scores[count] = rows
    shift = max(abs(p['relative']-q['relative']) for p, q in zip(scores[5], scores[3][1:-1]))
    return dict(t=t, saved_points=points, centered_five_point=scores[5], centered_three_point=scores[3],
                max_relative_five=max(r['relative'] for r in scores[5]),
                max_relative_three=max(r['relative'] for r in scores[3]),
                max_score_stencil_shift_at_common_samples=shift)


def main(output):
    if output.exists():
        raise FileExistsError(output)
    here = Path(__file__).resolve().parent
    inputs = here.parent/'poincare-small-volume-20261206'
    digest = lambda path: sha256(path.read_bytes()).hexdigest()
    for path, pin in [(here/'SPEC.md', SPEC_SHA), *((inputs/k, v) for k, v in INPUT_PINS.items())]:
        if digest(path) != pin:
            raise ValueError(f'frozen input hash mismatch: {path.name}')
    data = json.loads((inputs/'stage1_plane.json').read_text(encoding='utf-8'))
    scores = [score_path(t, points) for t, points in read_paths(data).items()]
    primary = [row for path in scores for row in path['centered_five_point']]
    sensitivity = [row for path in scores for row in path['centered_three_point']]
    misses = [dict(t=path['t'], index=row['index']) for path in scores for row in path['centered_five_point']
              if not row['forward'] or row['relative'] > .01]
    run = dict(source_commit=SOURCE_COMMIT, spec_sha256=SPEC_SHA, inputs_sha256=INPUT_PINS,
               driver_sha256=digest(here/Path(__file__).name), tests_sha256=digest(here/'test_asd_residual.py'),
               source='saved Stage 1 alpha-to-theta diagonal-plane coordinates only',
               orientation='d tau first; spatial orientation opposite to the ordered archived coframe',
               temporal_gauge=True, physical_timestamps_available=False, physical_time_residual_scored=False,
               max_allowed_relative_five=.01, directional_gate_passed=not misses, misses=misses,
               primary_count=len(primary), sensitivity_count=len(sensitivity),
               forward_primary_count=sum(r['forward'] for r in primary),
               forward_sensitivity_count=sum(r['forward'] for r in sensitivity),
               max_relative_five=max(r['relative'] for r in primary),
               max_relative_three=max(r['relative'] for r in sensitivity),
               max_absolute_five=max(r['absolute'] for r in primary),
               paths=scores)
    with output.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(run, handle, indent=2, allow_nan=False)
        handle.write('\n')
    print(f"Directional gate: {'PASS' if not misses else 'MISS'}; "
          f"max five-point residual: {run['max_relative_five']:.8g}; {output.name}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    main(parser.parse_args().output)
