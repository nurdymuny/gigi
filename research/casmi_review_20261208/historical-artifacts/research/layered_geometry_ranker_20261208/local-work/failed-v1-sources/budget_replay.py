"""Opened-only labelled-by-audit search witnesses; never reads molecule labels."""
import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
import csv,gzip,hashlib,json,sys,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'layered_joint_ranking_20261207'
AUDIT=HERE.parent/'casmi_pipeline_audit_20261208'
F3=HERE.parent/'fragment_f3_20261207'
WORK=HERE.parents[1].parent/'voracity-casmi26'
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/bits-v1/development'
sys.path[:0]=[str(OLD),str(AUDIT)]
from joint import build
from graph_reference import Reconstruction,validate_graph
from budget_search import solve_both


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def admission():
    reservation=WORK/'evidence/bit-holdout/reservation.csv'
    assert sha(reservation)=='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
    with reservation.open(encoding='utf-8-sig',newline='') as f:fresh={r['official_key'] for r in csv.DictReader(f)}
    assert sha(CACHE/'groups.json')=='26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022'
    groups=read(CACHE/'groups.json');assert len(groups)==1280 and not {g['key'] for g in groups}&fresh
    return groups


def raw_case(qi,ci,groups):
    assert 0<=qi<len(groups) and 0<=ci<len(groups[qi]['candidates'])
    energy_path=F3/'energy-v2/cache/full/queries'/f'{qi:04d}.npz'
    trace=F3/'cache/full/queries'/f'{qi:04d}.jsonl.gz';receipt=read(energy_path.with_suffix('.json'))
    assert sha(energy_path)==receipt['features_sha256'] and sha(trace)==receipt['trace_sha256']
    with np.load(energy_path,allow_pickle=False) as a:
        strata=a['strata'].tolist();ids=a['row_ids'].tolist();ix=a['source_indices'].tolist()
        off=a['raw_energy_offsets'];ev=a['raw_energy_values'];energies=[ev[off[s]:off[s+1]].tolist() for s in range(len(strata))]
    cells=[]
    with gzip.open(trace,'rt',encoding='utf-8') as stream:
        header=json.loads(next(stream))
        assert header['row_ids']==ids and header['strata']==strata and header['source_indices']==ix
        for line in stream:
            row=json.loads(line)
            if row['candidate_index']==ci:cells.append(row)
            if row['candidate_index']>ci:break
    assert len(cells)==len(ix)
    observations=[]
    for s,row in enumerate(cells):
        assert row['pid']==header['pids'][ci]==groups[qi]['pids'][ci] and row['source_index']==ix[s]
        assert validate_graph(row['graph'])==row['graph_sha256']
        observations.append(dict(graph=row['graph'],stratum=strata[s],raw_energy=energies[s],spectrum_id=ids[s]))
    jr=read(OLD/'local-work/full-v4/queries'/f'{qi:04d}.json');old_trace=OLD/'local-work/full-v4'/jr['joint_trace_file']
    assert sha(old_trace)==jr['joint_trace_sha256']
    archived=None
    with gzip.open(old_trace,'rt',encoding='utf-8') as stream:
        for line in stream:
            row=json.loads(line)
            if row['candidate_index']==ci:archived=row;break
    assert archived is not None
    return observations,archived,dict(raw_trace_sha256=sha(trace),energy_sha256=sha(energy_path),joint_trace_sha256=sha(old_trace))


def main():
    groups=admission();cases=[]
    for qi,ci in ((0,0),(0,1),(0,6),(9,4)):
        observations,old,hashes=raw_case(qi,ci,groups)
        problem=build(observations);reference=Reconstruction(observations)
        started=time.perf_counter();g,v=solve_both(problem,100000)
        assert abs(g['score']-old['greedy']['score'])<1e-12 and g['assignment']==old['greedy']['assignment']
        assert g['work']==old['greedy']['work']
        for method in (g,v):
            assert abs(reference.ledger(method['assignment'])['score']-method['score'])<1e-10
        optimum=reference.solve_milp(12.)
        record=dict(query=qi,candidate=ci,nodes=len(problem.node_ids),greedy=g,voracity=v,
                    old_voracity_score=old['voracity']['score'],independent_milp=optimum,input_sha256=hashes,elapsed_seconds=time.perf_counter()-started)
        if (qi,ci)==(9,4):
            assert v['seed_exhausted'] and v['stage_work']['single']>0 and v['stage_work']['pair']>0
        cases.append(record);print(qi,ci,g['score'],v['score'],v['stage_work'],flush=True)
    result=dict(scope='four opened audit witnesses; no new ranking fit; frozen objective and candidate universe',
                cases=cases,equal_total_proposal_cap=100000,independent_milp_cap_seconds=12.,
                no_holdout_measurements=True,original_files_unchanged=True,
                sources={name:sha(HERE/name) for name in ('budget_search.py','budget_replay.py','test_budget_search.py')},
                reference_sha256=sha(AUDIT/'graph_reference.py'),objective_sha256=sha(OLD/'joint.py'))
    (HERE/'budget-real-replay.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':main()
