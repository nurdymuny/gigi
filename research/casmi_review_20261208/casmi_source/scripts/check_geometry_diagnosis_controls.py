"""Controls for the diagnostic instrument, in disposable source copies."""
import hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'evidence/molecular-diagnosis-controls'
MUTATIONS=[
 ('remove_support_refits',[('fit=problem.fit(support)','fit=incumbent'),("gap=problem.certificates[support]['gap_bound'] if support else 0.",'gap=0.')],
  'test_exhaustive_audit_catches_a_planted_greedy_miss'),
 ('hide_sketch_loss',[('sketch_squared_separation=squared_separation','sketch_squared_separation=float(delta@delta)')],'test_sketch_alias_is_distinct_from_raw_alias'),
 ('hide_head_loss',[('head_squared_separation=float(head_delta@head_delta)','head_squared_separation=squared_separation')],'test_head_loss_and_squaring_loss_are_distinct'),
 ('conflate_logits_and_probabilities',[('probability_distance_margin=float(delta@(2*probability-1))','probability_distance_margin=float(delta@logits)')],'test_probability_distance_can_reverse_a_logit_margin'),
 ('hide_squaring_loss',[('energy_difference_norm=float(np.linalg.norm(w_head**2-c_head**2))','energy_difference_norm=float(np.linalg.norm(head_delta))')],'test_head_loss_and_squaring_loss_are_distinct')]


def main():
    OUT.mkdir(exist_ok=True);source=(ROOT/'casmi/geometry_diagnosis.py').read_text();records=[]
    with tempfile.TemporaryDirectory(prefix='geometry-diagnosis-') as directory:
        temp=Path(directory)
        for name in ['casmi','tests']:shutil.copytree(ROOT/name,temp/name,ignore=shutil.ignore_patterns('__pycache__'))
        def run(name,gate=None):
            cmd=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_geometry_diagnosis.py','-v']
            if gate:cmd+=['-k',gate]
            r=subprocess.run(cmd,cwd=temp,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1'))
            log=r.stdout+r.stderr;(OUT/(name+'.txt')).write_text(log)
            if gate:assert r.returncode!=0 and 'AssertionError' in log and 'FAIL:' in log,log
            else:assert r.returncode==0,log
            records.append(dict(name=name,exit_code=r.returncode,assertion_failed='AssertionError' in log))
        run('intact')
        for name,replacements,gate in MUTATIONS:
            changed=source
            for old,new in replacements:assert changed.count(old)==1;changed=changed.replace(old,new)
            (temp/'casmi/geometry_diagnosis.py').write_text(changed);run(name,gate)
        (temp/'casmi/geometry_diagnosis.py').write_text(source);run('restored')
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['casmi/geometry_diagnosis.py','tests/test_geometry_diagnosis.py']}
    (OUT/'summary.json').write_text(json.dumps(dict(records=records,sources_sha256=hashes),indent=2)+'\n')
    print('Five diagnostic mechanism removals failed; intact/restored passed')


if __name__=='__main__':main()
