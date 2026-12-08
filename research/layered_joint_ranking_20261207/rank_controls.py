"""Execute targeted assertions against isolated broken joint-ranking code."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
MUTANTS={
 'erase_joint_score':('masked=np.where(mask,scalar,0.)','masked=np.zeros_like(scalar)','test_joint_optimized_score_reaches_ranking'),
 'leak_scalar_into_baseline':("if view=='common':return np.array(rich,copy=True,order='C')","if view=='common':return np.array(np.column_stack((rich,scalar)),copy=True,order='C')",'test_common_baseline_excludes_new_score'),
 'ignore_common_query_mask':('masked=np.where(mask,scalar,0.)','masked=scalar.copy()','test_unavailable_joint_masks_only_scalar'),
 'erase_rich_when_joint_unavailable':('return np.ascontiguousarray(np.column_stack((rich,masked)))','return np.ascontiguousarray(np.column_stack((rich,masked))*mask[:,None])','test_unavailable_joint_masks_only_scalar'),
 'ignore_certification_mask':('return old & (pairs>0) & cert','return old & (pairs>0)','test_common_mask_requires_every_candidate_certified'),
 'ignore_pair_availability':('return old & (pairs>0) & cert','return old & cert','test_common_mask_requires_old_evidence_and_actual_cross_pair'),
 'remove_fresh_guard':('shared.validate_partition(training,external,inner,fresh)','pass','test_partition_refuses_fresh'),
 'remove_baseline_rank_parity':("require(result['scores']['common_rich']==archived['scores']['milp_rich'],'archived common rich reciprocal ranks changed')","require(True,'archived common rich reciprocal ranks changed')",'test_common_parity_checks_scores_and_choices'),
 'remove_baseline_choice_parity':("require(result['choices']['common_rich']==archived['choices']['milp_rich'],'archived common rich model choice changed')","require(True,'archived common rich model choice changed')",'test_common_parity_checks_scores_and_choices'),
 'accept_forged_query_certificate':("require(record['certified_all']==expected_certified,'query certification claim differs from candidate certificates')","require(True,'query certification claim differs from candidate certificates')",'test_certificate_claim_cannot_disagree_with_candidates'),
 'continue_after_failed_certificate':("if len(failed):require(len(failed)==1 and failed[0]==count-1,'candidate attempts continue after failed certificate')","if len(failed):require(True,'candidate attempts continue after failed certificate')",'test_attempts_stop_after_failed_certificate'),
 'fabricate_uncertified_heuristic_score':("for name in ('greedy','voracity'):require(np.all(np.asarray(arrays[name])[~certified]==0),'uncertified candidate has fabricated heuristic score')","for name in ('greedy','voracity'):require(True,'uncertified candidate has fabricated heuristic score')",'test_uncertified_candidate_cannot_claim_heuristic_score'),
 'prefer_nonzero_on_tie':("return max(options,key=lambda o:(o['mrr'],o['zero'],o.get('penalty',0)))","return max(options,key=lambda o:(o['mrr'],not o['zero'],o.get('penalty',0)))",'test_zero_choice_wins_tie'),
}


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(path,target=None):
    command=[sys.executable,'-B','-m','unittest','-v','test_rank' if target is None else 'test_rank.RankTests.'+target]
    p=subprocess.run(command,cwd=path,capture_output=True,text=True,timeout=120)
    return dict(command=command,exit_code=p.returncode,output=p.stdout+p.stderr)


def main():
    baseline=run(HERE)
    if baseline['exit_code']:raise RuntimeError('intact tests failed: '+baseline['output'])
    source=(HERE/'rank.py').read_text(encoding='utf-8')
    hashes={name:sha(HERE/name) for name in ('rank.py','test_rank.py','rank_controls.py')}
    records={}
    for name,(old,new,target) in MUTANTS.items():
        if source.count(old)!=1:raise RuntimeError('source anchor changed: '+name)
        with tempfile.TemporaryDirectory(prefix='joint-rank-mutant-') as directory:
            path=Path(directory)
            (path/'rank.py').write_text(source.replace(old,new),encoding='utf-8')
            (path/'test_rank.py').write_bytes((HERE/'test_rank.py').read_bytes())
            result=run(path,target)
        result['target']=target
        result['killed']=result['exit_code']!=0 and 'FAIL: '+target in result['output'] and 'ERROR:' not in result['output'] and 'Ran 1 test' in result['output']
        if not result['killed']:raise RuntimeError('mutant survived or wrong failure: '+name+': '+result['output'])
        records[name]=result;print('KILLED '+name,flush=True)
    restored=run(HERE)
    if restored['exit_code']:raise RuntimeError('restored tests failed')
    if any(sha(HERE/name)!=digest for name,digest in hashes.items()):raise RuntimeError('intact source changed')
    first_red=(HERE/'rank-test-first-red.txt').read_text(encoding='utf-8')
    added_red=(HERE/'rank-query-first-red.txt').read_text(encoding='utf-8')
    receipt=dict(sources=hashes,baseline_pass=True,restored_pass=True,baseline=baseline,restored=restored,
        mutants=records,test_count=23,mutant_count=len(records),initial_red=first_red,additional_red=added_red,
        uncertified_score_first_red=(HERE/'rank-query-second-red.txt').read_text(encoding='utf-8'),
        scope='synthetic direct-score ranking fixtures; no opened or fresh measurements read',
        inherited_fitter='immutable previous audited numerical helpers; existing training/fallback controls remain required inputs')
    (HERE/'rank-controls.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(tests=23,mutants=len(records),killed=len(records),intact=True,restored=True)),flush=True)


if __name__=='__main__':main()
