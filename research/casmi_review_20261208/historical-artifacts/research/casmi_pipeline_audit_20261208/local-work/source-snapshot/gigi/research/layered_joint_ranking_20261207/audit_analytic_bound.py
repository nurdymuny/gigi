"""Read-only counterexample for accumulation of tolerated analytic-score ties.

The hypothesis residuals are planted. Peak weights are copied unchanged from an
already opened incident case, proving compatibility with this pipeline's actual
normalization; this does not claim that the original case has these residuals.
"""
import copy
import hashlib
import json
import math
from pathlib import Path
import time

import joint
from search import solve_both

HERE=Path(__file__).resolve().parent
SOURCE=HERE/'local-work/certification-incident-34-1/case.json'
DEST=HERE/'local-work/analytic-bound-incident'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    original=json.loads(SOURCE.read_text())['observations']
    epsilon=9e-11;count=len(original);observations=[];best=[];node_offset=0
    for si,row in enumerate(original):
        weights=copy.deepcopy(row['graph']['weights']);nodes=[]
        for peak,w in enumerate(weights):
            assert w>2*count*epsilon
            residual=math.sqrt(1-2*count*epsilon/w)
            for alternative,rho in ((0,1.),(1,residual)):
                token=si*100000+2*peak+alternative
                nodes.append(dict(id=f'{peak:03}:{token:06}:2',peak=peak,rho=rho,root=False,parents=[]))
            best.append(node_offset+2*peak+1)
        node_offset+=len(nodes)
        observations.append(dict(stratum=copy.deepcopy(row['stratum']),raw_energy=copy.deepcopy(row['raw_energy']),
                                 graph=dict(weights=weights,nodes=nodes,provenance='synthetic analytic tie counterexample with unchanged measured peak weights')))
    problem=joint.build(observations)
    assert not problem.factors
    before=time.perf_counter();oracle=joint.certify(problem,time_limit=2.,node_limit=100000)
    greedy,voracity=solve_both(problem,work_limit=100000)
    witnessed=problem.score(best)
    assert witnessed>oracle['bound']+1e-8 and oracle['certified']
    assert abs(greedy['score']-witnessed)<1e-18 and abs(voracity['score']-witnessed)<1e-18
    result=dict(counterexample_reproduced=True,kind='synthetic residuals using unchanged observed normalized peak weights',
        original_data_are_not_claimed_to_have_these_residuals=True,no_labels_read=True,no_source_or_original_data_changed=True,
        spectra=count,peaks=len(best),nodes=len(problem.node_ids),factors=len(problem.factors),
        peak_counts=[len(r['graph']['weights']) for r in observations],
        weight_sums=[math.fsum(r['graph']['weights']) for r in observations],
        minimum_weight=min(w for r in observations for w in r['graph']['weights']),
        planted_gain_per_peak=epsilon,direct_best_score=witnessed,reported_bound=oracle['bound'],reported_score=oracle['score'],
        reported_certified=oracle['certified'],feasible_excess=witnessed-oracle['bound'],
        greedy_score=greedy['score'],voracity_score=voracity['score'],heuristic_work=voracity['work'],
        component_count=oracle['components'],all_components_analytic=all(r['status']=='analytic' for r in oracle['component_receipts']),
        source_case_sha256=sha(SOURCE),core_sha256=sha(HERE/'joint.py'),search_sha256=sha(HERE/'search.py'),
        diagnostic_source_sha256=sha(Path(__file__)),seconds=time.perf_counter()-before,
        smallest_correction='Compare exhaustive scores strictly; only use the canonical support tie-break when trial == value, not when scores are within 1e-10.',
        scope='No cohort-wide prevalence assertion. The real cohort weight normalization and input domains permit the counterexample.')
    DEST.mkdir(exist_ok=True)
    out=DEST/'diagnostic.json'
    if out.exists():raise ValueError('preserve earlier diagnostic')
    out.write_text(json.dumps(result,indent=2)+'\n')
    (DEST/'synthetic-observations.json').write_text(json.dumps(observations,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
