"""Source-removal controls in disposable copies; assertions must fail."""
import hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'evidence/rank-controls'
MUTATIONS=[
 ('trust_quadratic_prediction','rank_voracity.py','if np.isfinite(actual) and actual < old - 1e-10:','if True:','test_actual_loss_acceptance_refuses_bad_quadratic_proposal'),
 ('remove_curvature_coupling','rank_voracity.py','conditional=h[np.ix_(new,new)];gradient=g[new]','conditional=np.diag(np.diag(h)[new]);gradient=g[new]','test_curvature_prioritizes_complementary_group'),
 ('wrong_hessian','rank_voracity.py','return loss,gradient,(h+h.T)/2','return loss,gradient,np.diag(np.diag(h))','test_derivatives_and_confusion_geometry'),
 ('remove_groups','rank_voracity.py',"if method in ['v2','groups_only']:", 'if False:','test_complementary_group_beats_single_swap_local_minimum'),
 ('remove_backward','rank_voracity.py',"if method in ['backward','v2']:",'if False:','test_complementary_group_beats_single_swap_local_minimum'),
 ('remove_swaps','rank_voracity.py','def polish(problem,start):\n    best=start','def polish(problem,start):\n    return start\n    best=start','test_swaps_repair_a_planted_greedy_choice'),
 ('remove_retention','rank_voracity.py','return accept_move(problem,greedy,candidate)','return candidate','test_forward_retention_rejects_a_worse_valid_fit'),
 ('erase_contrast','rank_bank.py','(raw[:,0]-s*raw[:,1])/np.sqrt(2)','np.zeros(len(raw))','test_full_catalog_folds_before_bounded_blocks'),
 ('erase_ranking_contrast','rank_bank.py','(raw[:,0]-s*raw[:,1])/np.sqrt(2)','np.zeros(len(raw))','test_pre_screen_contrast_repairs_ranking_across_blocks'),
 ('discard_unscreened','rank_bank.py','return blocks','return blocks[:1]','test_full_catalog_folds_before_bounded_blocks'),
 ('remove_pre_screen_pair_discovery','rank_bank.py','for a,b in candidates:','for a,b in []:','test_full_catalog_folds_before_bounded_blocks'),
 ('read_heldout_geometry','rank_bank.py','ids=sorted(set(int(i) for i in ids));p=x.shape[1]','ids=list(range(len(starts)));p=x.shape[1]','test_bank_ignores_heldout_rows_and_keeps_feature_identity'),
 ('remove_feature_binding','rank_bank.py','(feature_ids is not None and tuple(feature_ids)!=self.feature_ids)','False','test_bank_ignores_heldout_rows_and_keeps_feature_identity'),
 ('leak_crossfit_labels','strong_baseline.py','train_baseline(data,x,fit,penalties)','train_baseline(data,x,order,penalties)','test_crossfit_baseline_and_zero_correction'),
 ('remove_provenance_guard','strong_baseline.py',"if fit&predicted:raise ValueError('baseline fit/prediction overlap')",'if False:raise ValueError("disabled")','test_crossfit_baseline_and_zero_correction'),
 ('remove_strong_baseline_offset','rank_pipeline.py','return baseline+bank.materialize(x,fit.support)@fit.coefficients','return bank.materialize(x,fit.support)@fit.coefficients','test_work_exhaustion_reports_partial_coverage'),
 ('hide_unvisited_blocks','rank_pipeline.py','complete and limit==len(blocks)','complete','test_work_exhaustion_reports_partial_coverage'),
 ('remove_catalog_retention','rank_pipeline.py','best=accept_move(p,old,proposed)','best=proposed','test_catalog_retains_global_greedy_not_only_local_windows'),
]
# Restore the previous unit-margin squared objective inside the actual evaluator.
OLD_LOSS='''theta=np.asarray(theta,float);scores=self.offset+x@theta
        positive=np.repeat(self.truth,self.lengths);rows=np.arange(len(scores));keep=rows!=positive
        d=x[positive[keep]]-x[keep];margin=scores[positive[keep]]-scores[keep];err=margin-1
        value=float(np.mean(err**2)+.5*self.penalty*(theta@theta))
        grad=2*d.T@err/len(err)+self.penalty*theta
        if hessian:return value,grad,2*d.T@d/len(err)+self.penalty*np.eye(len(theta))
        return value,grad'''
MUTATIONS.append(('restore_old_squared_objective','rank_voracity.py','theta=np.asarray(theta,float);scores=self.offset+x@theta',OLD_LOSS,'test_ranking_objective_does_not_reward_shrinking_correct_margin'))


def main():
    OUT.mkdir(parents=True,exist_ok=True);records=[]
    sources={name:(ROOT/'casmi'/name).read_text() for name in {m[1] for m in MUTATIONS}}
    with tempfile.TemporaryDirectory(prefix='rank-controls-') as directory:
        temp=Path(directory)
        for folder in ['casmi','tests']:shutil.copytree(ROOT/folder,temp/folder,ignore=shutil.ignore_patterns('__pycache__'))
        def run(name,gate=None):
            cmd=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_rank_voracity.py','-v']
            if gate:cmd+=['-k',gate]
            result=subprocess.run(cmd,cwd=temp,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
            log=result.stdout+result.stderr;(OUT/(name+'.txt')).write_text(log)
            if gate:assert result.returncode!=0 and 'AssertionError' in log and 'FAIL:' in log,log
            else:assert result.returncode==0,log
            records.append(dict(name=name,exit_code=result.returncode,assertion_failed='AssertionError' in log))
        run('intact')
        for name,file,old,new,gate in MUTATIONS:
            source=sources[file];assert source.count(old)==1,(name,source.count(old))
            (temp/'casmi'/file).write_text(source.replace(old,new));run(name,gate)
            (temp/'casmi'/file).write_text(source)
        run('restored')
    for name,value in sources.items():assert (ROOT/'casmi'/name).read_text()==value
    hashes={f'casmi/{name}':hashlib.sha256((ROOT/'casmi'/name).read_bytes()).hexdigest() for name in sources}
    hashes['tests/test_rank_voracity.py']=hashlib.sha256((ROOT/'tests/test_rank_voracity.py').read_bytes()).hexdigest()
    (OUT/'summary.json').write_text(json.dumps(dict(records=records,sources_sha256=hashes),indent=2)+'\n')
    print(json.dumps(records,indent=2))


if __name__=='__main__':main()
