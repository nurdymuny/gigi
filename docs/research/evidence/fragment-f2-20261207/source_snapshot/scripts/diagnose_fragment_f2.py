"""Replay the rejected loose oracle without changing the primary feature bank."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_rank_features import CACHE
from scripts.build_fragment_inputs import write,sha
from casmi.fragment_score import Graph,Node
from casmi.fragment_oracle import certify
from casmi.f2_fragment_oracle import certify_strict
from casmi.fragment_search import solve


def main():
    path=CACHE/'fragment-f2-v1/failure-graph.json'
    raw=json.loads(path.read_text())
    graph=Graph(tuple(raw['weights']),tuple(Node(n['id'],n['peak'],n['rho'],n['root'],tuple(n['parents'])) for n in raw['nodes']),raw['provenance'])
    previous=json.loads((ROOT/'evidence/fragment-f2/failure-diagnosis.json').read_text())
    assert sha(path)==previous['local_graph_sha256']
    assert graph.digest==previous['graph_sha256']
    k=previous['kappa'];loose=certify(graph,k);strict=certify_strict(graph,k);greedy=solve(graph,'greedy',k)
    assert loose['certified'] and loose['score']<greedy['score']-1e-8
    assert strict['certified'] and strict['score']>=greedy['score']-1e-8
    report=dict(graph_sha256=graph.digest,kappa=k,loose=loose,strict=strict,greedy=greedy,
                primary_bank_untouched=True)
    write(ROOT/'evidence/fragment-f2/oracle-failure-replay.json',report)
    print('PASS: reproduced the loose false certificate; strict oracle resolves the known feasible improvement')


if __name__=='__main__':main()
