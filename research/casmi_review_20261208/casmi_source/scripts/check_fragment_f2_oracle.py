"""Replay every F1 oracle case using the strict F2 numerical settings."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_fragment_inputs import LOCAL,write,sha
from casmi.fragment_score import Graph,Node
from casmi.f2_fragment_oracle import certify_strict


def main():
    cases=0;changes=[]
    for path in sorted((ROOT/'evidence/fragment-explanation/f1-graphs').glob('*.json')):
        old=json.loads(path.read_text());raw=json.loads((LOCAL/'graphs'/(old['key']+'.json')).read_text())
        graph=Graph(tuple(raw['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in raw['nodes']),raw['provenance'])
        for run in old['runs']:
            result=certify_strict(graph,run['kappa']);assert result['certified']
            assert result['score']>=max(v['score'] for v in run['methods'].values())-1e-8
            changes.append(abs(result['score']-run['oracle']['score']));cases+=1
    assert cases==600
    report=dict(cases=cases,all_certified=True,all_above_heuristics=True,
                score_changes_above_1e_minus_8=sum(v>1e-8 for v in changes),max_score_change=max(changes),
                oracle_source_sha256=sha(ROOT/'casmi/f2_fragment_oracle.py'))
    write(ROOT/'evidence/fragment-f2/strict-oracle-f1-replay.json',report)
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
