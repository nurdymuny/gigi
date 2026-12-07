"""Record inspected specification sources; no experiment inputs are read."""
import hashlib
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
GIGI = HERE.parents[3]
CASMI = GIGI.parent / 'voracity-casmi26'
UPSTREAM = Path(os.environ['LOCALAPPDATA']) / 'DavisGeometric/voracity-casmi26/baseline/assets/casmi26-v3-models/code/casmi'
SOURCES = [
    (GIGI/'docs/research/voracity-fragment-relations-design-review-2026-12-07.md', '## 1. The question'),
    (CASMI/'scripts/candidate_features.py', '                base[j, 7] ='),
    (CASMI/'scripts/build_rank_features.py', "        rows = rows.groupby('ionization_mode', sort=True).head(8).to_dict('records')"),
    (UPSTREAM/'fpnet.py', 'def prep_peaks('),
    (UPSTREAM/'frag.py', 'def fragment_masses('),
    (UPSTREAM/'frag.py', 'def explain_peaks('),
    (UPSTREAM/'frag.py', 'def ion_deltas('),
    (UPSTREAM/'frag.py', 'def frag_features('),
    (UPSTREAM/'chem.py', 'ADDUCTS:'),
    (CASMI/'scripts/run_molecular_geometry.py', 'def baseline_predictions('),
    (CASMI/'casmi/rank_study.py', 'def assert_partition('),
    (CASMI/'casmi/evaluation.py', 'def paired_interval('),
    (CASMI/'casmi/rank_certified.py', 'def solve_support('),
    (CASMI/'docs/RANKING_DEVELOPMENT_PROTOCOL.md', '## Cohort and nesting'),
    (CASMI/'THIRD_PARTY_NOTICES.md', '# Public research inputs'),
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    records = []
    for path, needle in SOURCES:
        lines = path.read_text(encoding='utf-8-sig').splitlines()
        matched = [i+1 for i,line in enumerate(lines) if line.startswith(needle)]
        assert len(matched) == 1, (path, needle, matched)
        records.append(dict(path=path.as_posix(), line=matched[0], anchor=lines[matched[0]-1], sha256=sha(path)))
    review = SOURCES[0][0]
    pushed = subprocess.check_output(['git','-C',str(GIGI),'show',
        '10e43c986cb3628110860e15f0a8829e5cde6579:docs/research/voracity-fragment-relations-design-review-2026-12-07.md'])
    assert review.read_bytes().replace(b'\r\n',b'\n') == pushed.replace(b'\r\n',b'\n')
    reservation = CASMI/'evidence/bit-holdout/reservation.csv'
    expected = 'a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
    assert sha(reservation) == expected
    spec = GIGI/'docs/research/voracity-fragment-explanation-spec-2026-12-07.md'
    text = spec.read_text(encoding='utf-8')
    assert text.count(r'\[') == text.count(r'\]')
    assert text.count(r'\(') == text.count(r'\)')
    payload = dict(date='2026-12-07', user_push_reviewed='10e43c986cb3628110860e15f0a8829e5cde6579',
                   review_unchanged=True, casmi_head=subprocess.check_output(['git','-C',str(CASMI),'rev-parse','HEAD'],text=True).strip(),
                   spec_sha256=sha(spec), reservation_sha256=expected,
                   molecular_inputs_loaded=False, cache_regeneration_verified_by_this_script=False,
                   references=records)
    (HERE/'sources.json').write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(f'{len(records)} source anchors checked; pushed review unchanged; reservation unchanged; {len(text.split())} spec words')


if __name__ == '__main__':
    main()
