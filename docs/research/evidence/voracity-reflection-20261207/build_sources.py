"""Bind the reflection's local source links to inspected files and line anchors."""
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIGI = HERE.parents[3]
DOCS = GIGI.parent
LOCAL = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric'
ROOTS = {
    'bio': DOCS / 'biochar-phosphorus-gigi',
    'dual': LOCAL / 'biochar-next-measurement/source',
    'native': LOCAL / 'gigi-voracity-runtime/source',
    'casmi': DOCS / 'voracity-casmi26',
}
REFERENCES = [
    ('bio-overview','bio','README.md','## Research overview'),
    ('bio-calibration','bio','docs/COLUMN_CALIBRATION_AND_BENCHMARK_PROTOCOL.md','## 1. Attribution'),
    ('package-results','bio','benchmarks/package_benchmark/REPAIRED_RESULTS.md','## Same test'),
    ('cycle-spec','bio','docs/CYCLE_SCREENING_SPEC.md','**Composition residual.**'),
    ('cycle-c1','bio','docs/CYCLE_SCREENING_C1.md','# C1'),
    ('cycle-c2','bio','experiments/cycle_screening_c2/README.md','| Material |'),
    ('design-math','bio','experiments/measurement_design/MATH_REVIEW.md','## The exact math'),
    ('design-results','bio','experiments/measurement_design/RESULTS.md','## Complete paired scores'),
    ('consumption-contract','native','docs/specs/VORACITY_STRUCTURAL_CONSUMPTION.md','## Required architecture'),
    ('v1-code','dual','experiments/voracity_search/algorithm.py','def discover('),
    ('v1-results','dual','experiments/voracity_search/RESULTS.md','# '),
    ('dual-code','dual','experiments/voracity_dual/algorithm.py','    def deletion_costs('),
    ('dual-results','dual','experiments/voracity_dual/RESULTS.md','# '),
    ('prepared-code','dual','experiments/voracity_dual/algorithm.py','class PreparedDictionary:'),
    ('runtime-results','native','docs/VORACITY_RUNTIME_RESULTS.md','# '),
    ('qr-delete','native','src/voracity/solver.rs','fn qr_delete('),
    ('deployment','native','research/voracity-runtime/deployment.json','  "code_commit"'),
    ('pilot-scope','casmi','docs/VORACITY_CASMI_REVIEW_PACKET.md','## 4. Data, split'),
    ('pilot-results','casmi','docs/VORACITY_CASMI_REVIEW_PACKET.md','| Method | Pairwise'),
    ('old-bottleneck','casmi','docs/VORACITY_BOTTLENECK_AUDIT.md','## Finding 1'),
    ('pair-code','casmi','casmi/bit_geometry.py','def pair_problem('),
    ('bit-results','casmi','docs/BIT_LEVEL_RESULTS.md','## Does the bit representation'),
    ('fold-code','casmi','casmi/folding.py','def fit_fold('),
    ('graph-code','casmi','casmi/observable_fold.py','def certify_walks('),
    ('fold-results','casmi','docs/FOLD_RESULTS.md','# '),
    ('ranking-search','casmi','casmi/rank_voracity.py','def group_gain('),
    ('solver-amendment','casmi','docs/RANKING_SOLVER_AMENDMENT.md','# '),
    ('solver-code','casmi','casmi/rank_certified.py','class RankProblem('),
    ('ranking-results','casmi','docs/RANKING_DEVELOPMENT_RESULTS.md','# '),
    ('geometry-protocol','casmi','docs/MOLECULAR_GEOMETRY_PROTOCOL.md','## Representation'),
    ('sketch-code','casmi','scripts/build_molecular_geometry_inputs.py','def projection('),
    ('metric-code','casmi','casmi/molecular_geometry.py','def learn_metric('),
    ('blocks-code','casmi','casmi/molecular_geometry.py','def distance_blocks('),
    ('geometry-results','casmi','docs/MOLECULAR_GEOMETRY_RESULTS.md','# '),
    ('exhaust-code','casmi','casmi/geometry_diagnosis.py','def exhaust_supports('),
    ('diagnosis-results','casmi','evidence/molecular-diagnosis/results.json','  "search"'),
    ('pair-audit','casmi','scripts/diagnose_molecular_geometry.py','def compression('),
    ('diagnosis-note','casmi','docs/GEOMETRY_DIAGNOSIS_RESULTS.md','# '),
]


def git(root, *args):
    return subprocess.check_output(['git','-C',str(root),*args], text=True).strip()


def main():
    note = GIGI / 'docs/research/voracity-what-the-representation-must-preserve-2026-12-07.md'
    body = note.read_text(encoding='utf-8').split('<!-- SOURCE_LINKS -->')[0]
    refs, links = [], []
    for name, owner, relative, needle in REFERENCES:
        root = ROOTS[owner]
        path = root / relative
        data = path.read_bytes()
        lines = data.decode('utf-8-sig').splitlines()
        matches = [i+1 for i,line in enumerate(lines) if line.startswith(needle)]
        assert len(matches) == 1, (name, matches)
        line = matches[0]
        tracked = bool(git(root,'ls-files','--',relative))
        status = git(root,'status','--porcelain','--',relative)
        refs.append(dict(id=name, path=path.as_posix(), repository_relative_path=relative,
                         line=line, anchor=lines[line-1], sha256=hashlib.sha256(data).hexdigest(),
                         bytes=len(data), repository_head=git(root,'rev-parse','HEAD'),
                         tracked=tracked, working_status=status or 'clean'))
        links.append(f'[{name}]: <{path.as_posix()}:{line}>')
    used = set(re.findall(r'\]\[([a-z0-9-]+)\]',body))
    assert used == {r['id'] for r in refs}, (used, {r['id'] for r in refs})
    final = body + '<!-- SOURCE_LINKS -->\n\n' + '\n'.join(links) + '\n'
    note.write_text(final, encoding='utf-8', newline='\n')
    manifest = dict(date='2026-12-07', scope='Local source review; no new experiments or external research',
                    note=note.relative_to(GIGI).as_posix(), note_sha256=hashlib.sha256(note.read_bytes()).hexdigest(),
                    gigi_head=git(GIGI,'rev-parse','HEAD'), references=refs)
    (HERE/'sources.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(f'Bound {len(refs)} references; {len(final.split())} whitespace-separated words; note SHA-256 {manifest["note_sha256"]}')


if __name__ == '__main__':
    main()
