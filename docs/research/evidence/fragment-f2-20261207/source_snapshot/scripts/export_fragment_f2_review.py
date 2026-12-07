"""Publish owned F2 source and small receipts; never copy protected cache data."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('destination',type=Path);args=parser.parse_args()
    destination=args.destination.resolve()
    evidence=ROOT/'evidence/fragment-f2'
    for name in ('results.json','audit.json','common-spectrum-census.json'):
        assert (evidence/name).is_file(),f'F2 is not complete: {name}'
    freeze=json.loads((evidence/'feature-freeze.json').read_text())
    sources={Path(p) for p in freeze['sources']}
    for path,expected in freeze['sources'].items():assert digest(ROOT/path)==expected
    sources.update(Path('casmi')/n for n in ('__init__.py','bit_experiment.py','ranking.py','peaks.py','rank_study.py'))
    sources.update(Path('scripts')/n for n in ('build_fragment_inputs.py','build_rank_features.py',
        'check_fragment_f2_fast.py','check_fragment_f2_graph.py','audit_fragment_f2.py','diagnose_fragment_f2.py',
        'export_fragment_f2_review.py','summarize_fragment_f2.py','check_fragment_f2_baseline.py','check_fragment_f2_oracle.py'))
    sources.update(Path(n) for n in ('requirements.txt','THIRD_PARTY_NOTICES.md','tests/test_fragments.py',
        'docs/FRAGMENT_F2_REPRODUCTION.md'))
    copied={}
    def copy(src,relative):
        assert src.is_file() and src.suffix in ('.py','.md','.json','.txt','.diff'),src
        assert src.stat().st_size<20_000_000,src
        target=destination/relative;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,target);assert digest(src)==digest(target)
        copied[relative.as_posix()]=digest(target)
    for path in sorted(sources):copy(ROOT/path,Path('source_snapshot')/path)
    for path in sorted(evidence.rglob('*')):
        if path.is_file():copy(path,path.relative_to(evidence))
    for fold,expected in freeze['prior_folds'].items():
        path=ROOT/f'evidence/ranking-development-v2/fold-{fold}.json'
        assert digest(path)==expected
        copy(path,Path('prior_baseline')/path.name)
    copy(ROOT/'evidence/ranking-development-v2/freeze.json',Path('prior_baseline/freeze.json'))
    for src,dst in [('docs/FRAGMENT_F2_REPRODUCTION.md','REPRODUCTION.md'),
                    ('docs/FRAGMENT_F2_PROTOCOL.md','FRAGMENT_F2_PROTOCOL.md'),
                    ('docs/FRAGMENT_EXPLANATION_REPRODUCTION.md','FRAGMENT_EXPLANATION_REPRODUCTION.md'),
                    ('docs/REPRODUCING_PILOT.md','REPRODUCING_PILOT.md'),
                    ('THIRD_PARTY_NOTICES.md','THIRD_PARTY_NOTICES.md')]:copy(ROOT/src,Path(dst))
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    manifest=dict(source_workbench_commit=commit,files=copied,
        protected_inputs_included=False,fresh_measurements_included=False,
        scope='Review export; full replay requires the workbench and authorized local inputs.')
    (destination/'MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(f'Exported and byte-verified {len(copied)} owned source/receipt files from {commit}')


if __name__=='__main__':main()
