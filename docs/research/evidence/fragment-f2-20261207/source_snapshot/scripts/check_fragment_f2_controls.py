"""Ranking-path source removals; assertion failures, never import failures."""
import os,sys,json,hashlib,difflib,shutil,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'evidence/fragment-f2/controls'
MUTANTS=[
 ('restore_loose_oracle','f2_fragment_oracle.py',[
  ('OBJECTIVE_SCALE=1e6','OBJECTIVE_SCALE=1.'),('mip_feasibility_tolerance=1e-9,primal_feasibility_tolerance=1e-9,','mip_feasibility_tolerance=1e-6,primal_feasibility_tolerance=1e-7,'),
  ('dual_feasibility_tolerance=1e-9','dual_feasibility_tolerance=1e-7')],'test_oracle_resolves_small_objective_difference'),
 ('remove_relationships_through_ranker','fragment_score.py',[
  ('bool(selected.intersection(n.parents))','False'),('selected.intersection(self.nodes[i].parents)','set()')],'test_relationship_reaches_fitted_ranker'),
 ('discard_relational_features','f2_fragment_rank.py',[
  ('x,scale=center_and_scale(data,matrix,training,available)','x,scale=center_and_scale(data,matrix,training,available)\n    x[:,4:]=0.')],'test_relationship_reaches_fitted_ranker'),
 ('remove_native_parents','f2_fragment_fast.py',[
  ('if x[parents[q]]:supported=True;break','if False:supported=True;break')],'test_compiled_parent_relationship'),
 ('remove_native_budget','f2_fragment_fast.py',[
  ('if len(cache)>=limit:','if False:')],'test_compiled_parent_relationship'),
 ('collapse_wide_key','f2_fragment_fast.py',[
  ('if x[i]:w[i//64]|=np.uint64(1)<<np.uint64(i%64)','if x[i]:w[0]|=np.uint64(1)<<np.uint64(i%64)')],'test_compiled_wide_key'),
 ('use_external_scale','f2_fragment_rank.py',[
  ('ids=[i for i in training if available[i] and data.lengths[i]>0]','ids=[i for i in range(len(data.groups)) if available[i] and data.lengths[i]>0]')],'test_scale_training_only'),
 ('remove_unavailable_bypass','f2_fragment_rank.py',[
  ('if not available[i]:x[start:end]=0.','if False:x[start:end]=0.'),
  ('if not available[i]:scores[data.starts[i]:data.starts[i+1]]=offset[data.starts[i]:data.starts[i+1]]','if False:scores[data.starts[i]:data.starts[i+1]]=offset[data.starts[i]:data.starts[i+1]]')],'test_unavailable_baseline_and_denominator'),
 ('remove_train_external_guard','f2_fragment_rank.py',[
  ("if set(training)&set(external):raise ValueError('ranking training/external overlap')",'if False:raise ValueError("disabled")')],'test_no_training_overlap'),
 ('remove_common_mask','f2_fragment_graph.py',[('common[si]=False','common[si]=True')],'test_candidate_wide_common_spectrum'),
 ('only_one_candidate_consistent','f2_fragment_graph.py',[
  ('np.all(np.abs(np.asarray(masses)-observed)/observed*1e6<=10)','np.any(np.abs(np.asarray(masses)-observed)/observed*1e6<=10)')],'test_candidate_wide_common_spectrum'),
 ('reject_zero_tie','f2_fragment_rank.py',[("o['zero']","not o['zero']")],'test_selection_ties_prefer_zero'),
]


def main():
    OUT.mkdir(exist_ok=True,parents=True);sources={f:(ROOT/'casmi'/f).read_text() for _,f,_,_ in MUTANTS};records=[]
    with tempfile.TemporaryDirectory(prefix='fragment-f2-controls-') as folder:
        temp=Path(folder)
        for name in ('casmi','tests'):shutil.copytree(ROOT/name,temp/name,ignore=shutil.ignore_patterns('__pycache__'))
        def run(name,gate=None):
            cmd=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_fragment_f2.py','-v']
            if gate:cmd+=['-k',gate]
            r=subprocess.run(cmd,cwd=temp,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
            log=r.stdout+r.stderr;(OUT/(name+'.txt')).write_text(log)
            if gate:assert r.returncode!=0 and 'FAIL:' in log and 'AssertionError' in log and 'ERROR:' not in log,(name,log)
            else:assert r.returncode==0,log
            records.append(dict(name=name,gate=gate,exit_code=r.returncode));print(name,'killed' if gate else 'passed',flush=True)
        run('intact')
        for name,file,changes,gate in MUTANTS:
            old=sources[file];new=old
            for a,b in changes:assert new.count(a)==1,(name,a);new=new.replace(a,b)
            (temp/'casmi'/file).write_text(new)
            (OUT/(name+'.diff')).write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile=file,tofile=file)))
            run(name,gate);(temp/'casmi'/file).write_text(old)
        run('restored')
    hashes={f'casmi/{f}':hashlib.sha256((ROOT/'casmi'/f).read_bytes()).hexdigest() for f in sources}
    hashes['tests/test_fragment_f2.py']=hashlib.sha256((ROOT/'tests/test_fragment_f2.py').read_bytes()).hexdigest()
    (OUT/'summary.json').write_text(json.dumps(dict(records=records,sources=hashes),indent=2)+'\n')


if __name__=='__main__':main()
