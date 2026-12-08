"""Remove numerical acceptance/fallback mechanisms; demand assertion failures."""
import hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'evidence/rank-solver'
MUTATIONS=[
 ('ignore_stationarity','if np.isfinite(gap) and gap<=gap_tolerance:','if True:','test_false_optimizer_success_is_refused_without_newton'),
 ('remove_newton','range(newton_steps+1)','range(1)','test_failed_optimizer_is_repaired_by_newton'),
 ('reject_all_warnings','theta=np.array(result.x,copy=True)',"\n    if not result.success:raise ValueError('all warnings refused')\n    theta=np.array(result.x,copy=True)",'test_warning_status_with_stationary_solution_is_accepted'),
 ('remove_curvature','return loss,gradient,(h+h.T)/2','return loss,gradient,np.diag(np.diag(h))','test_same_objective_and_derivatives'),
 ('remove_common_shift','self._centered=self.x-np.repeat(self.x[self.starts],self.lengths,axis=0)','self._centered=self.x','test_exact_representable_common_shifts_are_removed')]


def main():
    source=(ROOT/'casmi/rank_certified.py').read_text();OUT.mkdir(parents=True,exist_ok=True);records=[]
    with tempfile.TemporaryDirectory(prefix='rank-solver-controls-') as directory:
        temp=Path(directory)
        for name in ['casmi','tests']:shutil.copytree(ROOT/name,temp/name,ignore=shutil.ignore_patterns('__pycache__'))
        def run(name,gate=None):
            cmd=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_rank_solver.py','-v']
            if gate:cmd+=['-k',gate]
            r=subprocess.run(cmd,cwd=temp,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
            log=r.stdout+r.stderr;(OUT/(name+'.txt')).write_text(log)
            if gate:assert r.returncode!=0 and 'AssertionError' in log and 'FAIL:' in log,log
            else:assert r.returncode==0,log
            records.append(dict(name=name,exit_code=r.returncode,assertion_failed='AssertionError' in log))
        run('intact')
        for name,old,new,gate in MUTATIONS:
            assert source.count(old)==1;(temp/'casmi/rank_certified.py').write_text(source.replace(old,new));run(name,gate)
        (temp/'casmi/rank_certified.py').write_text(source);run('restored')
    assert (ROOT/'casmi/rank_certified.py').read_text()==source
    hashes={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['casmi/rank_certified.py','casmi/rank_development_pipeline.py','tests/test_rank_solver.py']}
    (OUT/'summary.json').write_text(json.dumps(dict(records=records,sources_sha256=hashes),indent=2)+'\n')
    print('Five numerical removals failed their assertions; intact/restored passed')


if __name__=='__main__':main()
