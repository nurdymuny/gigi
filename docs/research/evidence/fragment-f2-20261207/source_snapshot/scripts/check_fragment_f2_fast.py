"""Require the compiled path to replay every frozen F1 decision and budget."""
import os,sys,json,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_fragment_inputs import LOCAL,write,sha
from casmi.fragment_score import Graph,Node
from casmi.f2_fragment_fast import solve_fast


def main():
    out=ROOT/'evidence/fragment-f2';start=time.perf_counter();count=0;elapsed=0.
    for path in sorted((ROOT/'evidence/fragment-explanation/f1-graphs').glob('*.json')):
        old=json.loads(path.read_text());raw=json.loads((LOCAL/'graphs'/(old['key']+'.json')).read_text())
        graph=Graph(tuple(raw['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in raw['nodes']),raw['provenance'])
        for run in old['runs']:
            for name,reference in run['methods'].items():
                began=time.perf_counter();result=solve_fast(graph,name,run['kappa'],expected_hash=reference['graph_sha256']);elapsed+=time.perf_counter()-began
                for key in ['evaluations','budget_exhausted','greedy_complete']:
                    assert result[key]==reference[key],(path.name,name,run['kappa'],key,result[key],reference[key])
                assert list(result['assignment'])==reference['assignment'],(path.name,name,'assignment')
                assert abs(result['score']-reference['score'])<=1e-10,(path.name,name,'score')
                count+=1
        if count%180==0:print(f'compiled F1 parity: {count}/1800',flush=True)
    write(out/'fast-parity.json',dict(cases=count,assignments_scores_budgets_match=True,seconds_including_jit=elapsed,
        source_sha256=sha(ROOT/'casmi/f2_fragment_fast.py'),cache_hit_counts='implementation-specific, not a budget unit'))
    print(f'PASS: {count} cases; {time.perf_counter()-start:.2f}s including compilation',flush=True)


if __name__=='__main__':main()
