"""Actual source-removal controls, run on disposable copies only."""
import hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1];output=root/'outputs/controls';output.mkdir(parents=True,exist_ok=True)
original=(root/'casmi/evaluation.py').read_bytes();source=original.decode()
mutations=[
 ('wrong_rank_cutoff','guesses[:25]','guesses[:24]','test_rank_and_cutoff'),
 ('deduplicate_before_scoring','guesses=predictions[molecule]','guesses=list(dict.fromkeys(predictions[molecule]))','test_duplicate_guesses_do_not_improve_rank'),
 ('remove_group_leakage_guard','if seen & current:','if False:','test_molecule_leakage_refused'),
 ('remove_spectrum_leakage_guard','if set(reference)&set(queries):','if False:','test_spectrum_leakage_refused'),
 ('drop_failed_candidates','scores[molecule]=0. if rank is None else 1./rank','\n        if rank is not None:scores[molecule]=1./rank','test_candidate_generation_failures_stay_in_denominator'),
]
records=[]
with tempfile.TemporaryDirectory(prefix='casmi-gates-') as td:
    temp=Path(td);shutil.copytree(root/'casmi',temp/'casmi',ignore=shutil.ignore_patterns('__pycache__'));shutil.copytree(root/'tests',temp/'tests',ignore=shutil.ignore_patterns('__pycache__'))
    def run(name,gate=None):
        command=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_evaluation.py','-v']
        if gate:command+=['-k',gate]
        r=subprocess.run(command,cwd=temp,text=True,capture_output=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'));log=r.stdout+r.stderr
        (output/f'{name}.txt').write_text(log)
        if gate:assert r.returncode!=0 and 'AssertionError' in log and 'FAIL:' in log,name
        else:assert r.returncode==0,name
        records.append(dict(name=name,exit=r.returncode,assertion_failure='AssertionError' in log))
    run('baseline')
    for name,old,new,gate in mutations:
        assert source.count(old)==1,name
        (temp/'casmi/evaluation.py').write_text(source.replace(old,new))
        run(name,gate)
    (temp/'casmi/evaluation.py').write_bytes(original)
    run('restored')
assert (root/'casmi/evaluation.py').read_bytes()==original
(output/'summary.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(original).hexdigest(),records=records,original_unchanged=True),indent=2)+'\n')
print(json.dumps(records,indent=2))
