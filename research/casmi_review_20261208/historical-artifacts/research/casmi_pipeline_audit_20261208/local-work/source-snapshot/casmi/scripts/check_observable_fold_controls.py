"""Source removals for query preservation, multiplicity and reconstruction."""
import json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'evidence/observable-fold-controls'
MUTATIONS=[
 ('ignore_multiplicity','weighted_scores = scores + np.log(multiplicity)','weighted_scores = scores','test_quotient_loss_preserves_multiplicity_and_individual_answer'),
 ('answer_whole_group','-scores[truth])','-weighted_scores[truth])','test_quotient_loss_preserves_multiplicity_and_individual_answer'),
 ('round_distinctions','value[row].tobytes()','np.round(value[row],8).tobytes()','test_near_equal_contrasts_are_not_identified'),
 ('remove_lift','return np.asarray(values)[self.inverse]','return np.asarray(values)','test_lift_retains_wrong_candidate_before_answer'),
 ('ignore_scale_multiplicity','weights=q.multiplicity/','weights=np.ones_like(q.multiplicity)/','test_quotient_fit_matches_full_fit_and_training_scale'),
 ('ignore_observable','if not np.array_equal(c,p@reduced):','if False:','test_notebook_query_certificate_and_forbidden_destination'),
 ('ignore_equitable','if not np.array_equal(ap,p@b):','if False:','test_notebook_query_certificate_and_forbidden_destination'),
]


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    source=(ROOT/'casmi/observable_fold.py').read_text(); records=[]
    with tempfile.TemporaryDirectory(prefix='observable-fold-removals-') as directory:
        temp=Path(directory)
        for name in ['casmi','tests']:
            shutil.copytree(ROOT/name,temp/name,ignore=shutil.ignore_patterns('__pycache__'))
        def run(name,gate=None):
            cmd=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_observable_fold.py','-v']
            if gate:cmd+=['-k',gate]
            r=subprocess.run(cmd,cwd=temp,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
            log=r.stdout+r.stderr;(OUT/(name+'.txt')).write_text(log)
            if gate:assert r.returncode!=0 and 'AssertionError' in log and 'FAIL:' in log,log
            else:assert r.returncode==0,log
            records.append(dict(name=name,exit_code=r.returncode,assertion_failed='AssertionError' in log))
        run('intact')
        for name,old,new,gate in MUTATIONS:
            assert source.count(old)==1,(name,source.count(old))
            (temp/'casmi/observable_fold.py').write_text(source.replace(old,new));run(name,gate)
        (temp/'casmi/observable_fold.py').write_text(source);run('restored')
    assert (ROOT/'casmi/observable_fold.py').read_text()==source
    (OUT/'summary.json').write_text(json.dumps(dict(records=records),indent=2)+'\n')
    print(json.dumps(records,indent=2))


if __name__=='__main__':main()
