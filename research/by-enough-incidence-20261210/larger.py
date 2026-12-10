"""Stage 2 only: classify all sector-4 charge-zero incidences on [-3, 1]."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import sympy as sp

import incidence
from incidence import S3, X, analyze, at_point, determinant, sha256

ARCHIVE_SHA = 'd860f8841cbd275c9ad5e961cdb994ade0362202d35592e28beb7d7a59da2bec'
LATEX_SHA = '1ee6dbc26740080a452f18733c063c5cb8eb3ed4dbfcb12fe3a7ab7308e67c73'
PAPER_SHA = 'b7fe894f96f7743a930f352f9fa0337b5e608fa15aea3523fc318ed5ddeeb987'
POLYNOMIAL = 'research/su2-floor-family-20261119/edge_polynomial.srepr'
ASSEMBLY = ('edge_wp3_slice_iff.py', 'ricci_su2_exact_edge.py', 'ricci_su2_gap_certificates_t.py',
            'ricci_su3_test2_family.py', 'ricci_su2_outward.py')


def require_stage1(path):
    if not path.is_file():
        raise ValueError('Stage 1 receipt required before assembling sector 4')
    saved = json.loads(path.read_text(encoding='utf-8'))
    expected = incidence.common_receipt() | dict(stage=1, block=[0, -1], results=incidence.sector0())
    if saved != json.loads(json.dumps(expected)):
        raise ValueError('Stage 1 receipt does not match the current exact control')
    return sha256(path)


def read_archive_polynomial(src):
    """Parse the archive's constructor notation, taking the frozen slice immediately."""
    funcs = dict(Add=sp.Add, Mul=sp.Mul, Pow=sp.Pow, Integer=sp.Integer)
    symbols = {'x': X, 's': S3, 'y': sp.Rational(3, 2)}

    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, str):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            value = walk(node.operand)
            if type(value) is int:
                return -value
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if name in funcs and not node.keywords:
                return funcs[name](*(walk(a) for a in node.args))
            if name == 'Symbol' and len(node.args) == 1 and all(
                k.arg in ('real', 'positive') and isinstance(k.value, ast.Constant) and k.value.value is True
                for k in node.keywords
            ):
                return symbols[walk(node.args[0])]
        raise ValueError('unsupported archived polynomial syntax')

    return walk(ast.parse(src.strip(), mode='eval').body)


def require_stage2_events(events):
    bounds = [ ('-.371582', '-.371581'), ('-.008269', '-.008268'), ('.10', '.16') ]
    if len(events) != len(bounds):
        raise ValueError('published sector-4 root count mismatch on [-3,1]')
    for event, (lo, hi) in zip(events, bounds):
        a, b = sp.Rational(event['lo']), sp.Rational(event['hi'])
        if not sp.Rational(lo) < a < b < sp.Rational(hi) or b-a > sp.Rational('1e-10'):
            raise ValueError('published sector-4 isolating bracket mismatch')
    if events[0]['kind'] != 'floor_loss':
        raise ValueError('first sector-4 root is not the published floor loss')
    if events[1]['kind'] != 'excited_tie':
        raise ValueError('second sector-4 root did not preserve a lower rival')


def load_published_block(archive_path):
    if sha256(archive_path) != ARCHIVE_SHA:
        raise ValueError('published code archive hash mismatch')
    with ZipFile(archive_path) as archive, TemporaryDirectory(prefix='by-enough-block-') as scratch:
        raw = archive.read(POLYNOMIAL)
        provenance = {POLYNOMIAL: hashlib.sha256(raw).hexdigest()}
        reference = read_archive_polynomial(raw.decode('utf-8'))
        for name in ASSEMBLY:
            path = f'scripts/{name}'
            data = archive.read(path)
            provenance[path] = hashlib.sha256(data).hexdigest()
            (Path(scratch) / name).write_bytes(data)
        sys.path.insert(0, scratch)
        try:
            from edge_wp3_slice_iff import lam_sym, slice_block, symbolic_data

            y, t = sp.Rational(3, 2), sp.Integer(3)
            states, block = slice_block(symbolic_data(), 4, sp.Integer(0), y, t)
            shifted = (block - lam_sym(4, y, t)*sp.eye(9)).applyfunc(sp.expand)
        finally:
            sys.path[:] = [entry for entry in sys.path if entry != scratch]
    if len(states) != 9 or shifted.shape != (9, 9) or shifted.free_symbols != {X}:
        raise ValueError('published sector-4 charge-0 assembly dimensions or variables differ')
    return shifted, reference, provenance


def stage2(stage1_path, archive_path, latex_path):
    incidence.check_spec()
    stage1_hash = require_stage1(stage1_path)
    if sha256(latex_path) != LATEX_SHA:
        raise ValueError('published LaTeX archive hash mismatch')
    with ZipFile(latex_path) as latex:
        if hashlib.sha256(latex.read('docs/papers/by-enough/paper.tex')).hexdigest() != PAPER_SHA:
            raise ValueError('published manuscript hash mismatch')
    matrix, reference, manifest = load_published_block(archive_path)
    det = determinant(matrix)
    if not sp.Poly(reference - 3**9*det.as_expr(), X, extension=S3).is_zero:
        raise ValueError('exact published sector-4 determinant mismatch')
    report = analyze(matrix, -3, 1, det)
    require_stage2_events(report['events'])
    boundaries = [at_point(matrix, x) for x in (-3, 1)]
    return incidence.common_receipt() | dict(
        stage=2, block=[4, 0], stage1_sha256=stage1_hash, larger_module_sha256=sha256(Path(__file__)),
        doi='10.5281/zenodo.25068826', archive_sha256=ARCHIVE_SHA, latex_sha256=LATEX_SHA,
        paper_tex_sha256=PAPER_SHA, used_archive_members=manifest, published_determinant_exact=True,
        boundaries=boundaries, results=report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('stage1', 'archive', 'latex', 'output'):
        parser.add_argument(f'--{arg}', type=Path, required=True)
    args = parser.parse_args()
    result = stage2(args.stage1, args.archive, args.latex)
    with args.output.open('x', encoding='utf-8', newline='\n') as file:
        json.dump(result, file, indent=2)
        file.write('\n')


if __name__ == '__main__':
    main()
