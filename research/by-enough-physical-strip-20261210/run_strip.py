"""Certify the last physical-floor strip using only published block formulas."""
import argparse
from contextlib import contextmanager
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import mpmath
import sympy as sp

from physical_strip import (PRECISION, certify_block, dyadic_endpoints,
                            outward_hull, strip_bounds, validate_inventory)

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
SPEC = 'a994a33a9b733f19e1e2c1cabcd35c1db9fc0af4c2e06b0ccbb47405bb9de318'
ARCHIVE = 'd860f8841cbd275c9ad5e961cdb994ade0362202d35592e28beb7d7a59da2bec'
LATEX = '1ee6dbc26740080a452f18733c063c5cb8eb3ed4dbfcb12fe3a7ab7308e67c73'
PAPER = 'b7fe894f96f7743a930f352f9fa0337b5e608fa15aea3523fc318ed5ddeeb987'
FIXED = ('by-enough-incidence-20261210/stage2.json',
         '21cb4fa53e242b6823e7be8102a1356a289d30e23b69c34eb732e97b1bf4f043')
SLICE = ('by-enough-slice-incidence-20261210/slice.json',
         '1da1db485cbcef70c989fbd531a6de3368aed6352fa6a0fd9b2bd0fe2c3ac75f')
MEMBERS = ('edge_wp3_slice_iff.py', 'ricci_su2_exact_edge.py', 'ricci_su2_gap_certificates_t.py',
           'ricci_su3_test2_family.py', 'ricci_su2_outward.py')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def check_hash(path, digest):
    if sha(path) != digest:
        raise ValueError(f'hash mismatch for {path.name}')


def validate_inputs(archive, latex):
    for path, digest in [(HERE/'SPEC.md', SPEC), (archive, ARCHIVE), (latex, LATEX),
                         (RESEARCH/FIXED[0], FIXED[1]), (RESEARCH/SLICE[0], SLICE[1])]:
        check_hash(path, digest)
    with ZipFile(latex) as src:
        manuscript = src.read('docs/papers/by-enough/paper.tex')
    if hashlib.sha256(manuscript).hexdigest() != PAPER:
        raise ValueError('published manuscript hash mismatch')
    paper = ' '.join(manuscript.decode('utf-8').split())
    clause = (r'every charge block $B_{j,q}$ with $j\le12$ other than $B_{4,0}$ and the two twist blocks '
              r'has $\lambda_{\min}(B_{j,q})>\lambda_j$ on $[-3,x^*+0.02]$')
    if clause not in paper:
        raise ValueError('published item 2 hypothesis did not match')

    fixed = json.loads((RESEARCH/FIXED[0]).read_text(encoding='utf-8'))
    sliced = json.loads((RESEARCH/SLICE[0]).read_text(encoding='utf-8'))
    if any(r['status'] != 'PASS' or r['archive_sha256'] != ARCHIVE or
           r['block'] != [4,0] or r['t'] != '3' or r['y'] != '3/2'
           for r in [fixed,sliced]) or sliced['window'] != ['-3','1']:
        raise ValueError('prior receipt scope or status changed')
    A, S = fixed['results']['events'], sliced['slice']['events']
    if len(A) != 3 or len(S) != 2:
        raise ValueError('prior root census did not match')
    for e, order in zip((A[0],*S), [([0,0,9],[0,1,8],[1,0,8]),
                                   ([0,0,6],[0,1,5],[1,0,5]),
                                   ([1,0,5],[1,1,4],[2,0,4])]):
        if (e['left'],e['at'],e['right']) != order or e['kind'] != (
            'floor_loss' if order[0][0] == 0 else 'excited_tie'
        ):
            raise ValueError('prior signed root counts changed')
    if [e['slice'] for e in sliced['slice']['cells']] != [[0,0,6],[1,0,5],[2,0,4]]:
        raise ValueError('prior physical open-interval counts changed')
    if [(e['x'], e['slice']) for e in sliced['endpoints']] != [('-3',[0,0,6]),('1',[2,0,4])]:
        raise ValueError('prior physical endpoint counts changed')
    brackets = [[Q(e['lo']), Q(e['hi'])] for e in (A[0],S[0])]
    return strip_bounds(*brackets), brackets, sliced['members']


@contextmanager
def assembly(archive, pins):
    with TemporaryDirectory(prefix='by-enough-physical-strip-') as scratch:
        with ZipFile(archive) as src:
            for name in MEMBERS:
                member = f'scripts/{name}'
                data = src.read(member)
                if hashlib.sha256(data).hexdigest() != pins[member]:
                    raise ValueError(f'archived member mismatch: {member}')
                (Path(scratch)/name).write_bytes(data)
        sys.path.insert(0,scratch)
        try:
            import edge_wp3_slice_iff as published
            if Path(published.__file__).parent != Path(scratch) or published.iv.prec != PRECISION:
                raise ValueError('wrong published assembly or interval precision')
            yield published
        finally:
            sys.path.remove(scratch)


def inventory(published):
    y, t = sp.Rational(3,2), sp.Integer(3)
    data = published.symbolic_data()
    rows, twist = [], []
    excluded = None
    for j in range(13):
        lam = sp.expand(published.lam_sym(j,y,t))
        for h in range(-j-4,j+5,2):
            q = sp.Rational(h,2)
            states, block = published.slice_block(data,j,q,y,t)
            n = sum(abs(h-2*(f+c)) <= j for f in (-1,0,1) for c in (-1,0,1))
            if block.shape != (n,n) or len(states) != n or not n or block != block.T or any(
                entry.is_real is not True or entry.free_symbols - {published.X} for entry in block
            ):
                raise ValueError(f'malformed archived block {(j,h)}')
            shifted = (block-lam*sp.eye(n)).applyfunc(sp.expand)
            if abs(h) == j+4:
                if n != 1 or shifted != sp.zeros(1):
                    raise ValueError(f'twist equality failed at {(j,h)}')
                twist.append((j,h))
            elif (j,h) == (4,0):
                excluded = len(states)
            else:
                rows.append(((j,h),block,lam,shifted))
    validate_inventory(key for key,*_ in rows)
    if len(rows) != 116 or sum(B.rows for _,B,_,_ in rows) != 784 or len(twist) != 26 or excluded != 9:
        raise ValueError('charge decomposition, excluded dimension or competitor count changed')
    return rows, twist


def run(archive, latex, output):
    if output.exists():
        raise FileExistsError(output)
    (lo,hi), brackets, pins = validate_inputs(archive, latex)
    hull = outward_hull(lo,hi)
    results = []
    with assembly(archive,pins) as published:
        rows, twist = inventory(published)
        archived_hull = published.iv.make_mpf(hull._mpi_)
        if dyadic_endpoints(archived_hull) != dyadic_endpoints(hull):
            raise ValueError('the two factorizations received different interval hulls')
        print('Published pins and complete inventory verified: 116 competitors, 26 exact twist blocks.', flush=True)
        for (j,h), B, lam, shifted in rows:
            bounds = certify_block(shifted,published.X,lo,hi)
            chol_ok, chol_pivot = published.iv_cholesky_pd(published.IvBlock(B,lam)(archived_hull))
            results.append(dict(j=j, twice_q=h, dimension=B.rows,
                                ldl_pivot_lowers=None if bounds is None else list(map(str,bounds)),
                                archived_cholesky_min_pivot_lower=(
                                    str(dyadic_endpoints(chol_pivot)[0]) if chol_ok else None)))

    refusals = [[r['j'],r['twice_q']] for r in results
                if r['ldl_pivot_lowers'] is None or r['archived_cholesky_min_pivot_lower'] is None]
    receipt = dict(
        status='REFUSED' if refusals else 'PASS', t='3', y='3/2', max_sector=12,
        operator='H+GG* positive before compression; on ker(G*) the quadratic form is H',
        pin_hashes={'spec':SPEC,'code_archive':ARCHIVE,'latex_archive':LATEX,'paper_tex':PAPER,
                    FIXED[0]:FIXED[1],SLICE[0]:SLICE[1]},
        implementation_hashes={name:sha(HERE/name) for name in (
            'physical_strip.py','test_physical_strip.py','run_strip.py')},
        branch_controls=dict(unit_first_root=list(map(str,brackets[0])),
                             physical_first_root=list(map(str,brackets[1])),
                             physical_below_counts=[0,1,2], physical_first_tie_inertia=[0,1,5]),
        closed_interval=list(map(str,(lo,hi))), dyadic_hull=list(map(str,dyadic_endpoints(hull))),
        rational_interval_width=str(hi-lo), interval_bits=PRECISION, unique_interval_count=1,
        block_count=len(results), block_dimension_total=sum(r['dimension'] for r in results),
        twist_equalities=[list(pair) for pair in twist], saved_b40_dimension=9,
        sympy=sp.__version__, mpmath=mpmath.__version__, refusals=refusals, blocks=results,
    )
    if not refusals:
        proof_keys = [('ldl_pivot_lowers', lambda row: min(map(Q,row['ldl_pivot_lowers']))),
                      ('archived_cholesky_min_pivot_lower', lambda row: Q(row['archived_cholesky_min_pivot_lower']))]
        weakest = {}
        for name, key in proof_keys:
            row = min(results,key=key)
            weakest[name] = dict(j=row['j'], twice_q=row['twice_q'], pivot_lower=str(key(row)))
        receipt['smallest_reported_pivots'] = weakest
    with output.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(receipt,f,indent=2)
        f.write('\n')
    print(f"{receipt['status']}: {len(results)-len(refusals)}/{len(results)} blocks, {output.name}", flush=True)
    return 1 if refusals else 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('archive','latex','output'):
        parser.add_argument(f'--{name}', type=Path, required=True)
    args = parser.parse_args()
    sys.exit(run(args.archive,args.latex,args.output))
