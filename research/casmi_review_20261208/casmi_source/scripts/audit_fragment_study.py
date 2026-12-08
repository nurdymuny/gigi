"""Replay first-gate receipts without opening fresh data or fitting a ranker."""
import json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_fragment_inputs import OUT,LOCAL,RESERVATION,sha,write
from casmi.fragment_score import Graph,Node,Problem


def main():
    freeze=json.loads((OUT/'implementation-freeze.json').read_text())
    for name,digest in freeze['sources'].items():
        assert sha(ROOT/name)==digest,('source changed',name)
    assert sha(OUT/'input-manifest.json')==freeze['inputs']
    assert sha(OUT/'f1-census.json')==freeze['census']
    assert sha(ROOT/'evidence/bit-holdout/reservation.csv')==RESERVATION
    parity=json.loads((OUT/'f0-parity.json').read_text());assert parity['complete'] and parity['baseline_parity_passed']
    census=json.loads((OUT/'f1-census.json').read_text())
    controls=json.loads((OUT/'controls/summary.json').read_text())
    assert all(r['exit_code']!=0 if r['gate'] else r['exit_code']==0 for r in controls['records'])
    totals={m:dict(scores=[],seconds=[],evaluations=[],exhausted=0) for m in ('greedy','greedy_swap','voracity')}
    by_k={str(k):dict(certified=0,greedy_gaps=0,voracity_improvements=0,swap_improvements=0,voracity_over_swap=0,max_greedy_gap=0.,max_voracity_gap=0.) for k in (.25,.5,1.)}
    different=0;graphs_with_edges=0;verified=0
    for item in census['selected']:
        raw=json.loads((LOCAL/'graphs'/(item['key']+'.json')).read_text())
        g=Graph(tuple(raw['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in raw['nodes']),raw['provenance'])
        assert g.digest==item['graph_sha256'];graphs_with_edges+=item['edges']>0
        result=json.loads((OUT/'f1-graphs'/(item['key']+'.json')).read_text())
        assignments=[]
        for run in result['runs']:
            k=run['kappa'];p=Problem(g,k);methods=run['methods'];o=run['oracle'];stats=by_k[str(k)]
            for m,r in methods.items():
                assert r['graph_sha256']==g.digest and r['work_limit']==100000
                assert r['evaluations']<=100000 and abs(p.score(r['assignment'])-r['score'])<1e-10
                t=totals[m];t['scores'].append(r['score']);t['seconds'].append(r['seconds']);t['evaluations'].append(r['evaluations']);t['exhausted']+=r['budget_exhausted']
            greedy=methods['greedy']['score'];v=methods['voracity']['score'];sw=methods['greedy_swap']['score']
            assert v>=greedy-1e-9;stats['voracity_improvements']+=v>greedy+1e-6
            stats['swap_improvements']+=sw>greedy+1e-6;stats['voracity_over_swap']+=v>sw+1e-6
            if o['certified']:
                assert abs(p.score(o['assignment'])-o['score'])<1e-8
                assert 0<=o['gap']<=1e-8 and o['score']>=max(v,greedy,sw)-1e-8
                stats['certified']+=1;stats['greedy_gaps']+=o['score']-greedy>1e-6
                stats['max_greedy_gap']=max(stats['max_greedy_gap'],o['score']-greedy)
                stats['max_voracity_gap']=max(stats['max_voracity_gap'],o['score']-v)
            assignments.append(tuple(methods['voracity']['assignment']));verified+=1
        different+=len(set(assignments))>1
    efficiency={m:dict(total_seconds=sum(t['seconds']),median_seconds=float(np.median(t['seconds'])),
                       total_evaluations=sum(t['evaluations']),budget_exhaustions=t['exhausted']) for m,t in totals.items()}
    report=dict(verified_parameter_runs=verified,graphs_with_edges=graphs_with_edges,
                graphs_with_different_voracity_assignments_across_kappa=different,by_kappa=by_k,
                efficiency=efficiency,mutation_controls=sum(bool(r['gate']) for r in controls['records']),
                source_freeze_verified=True,holdout_reservation_unchanged=True,
                conclusion_scope='search objective only; not molecular identification or MRR')
    write(OUT/'audit.json',report);print(json.dumps(report,indent=2))


if __name__=='__main__':main()
