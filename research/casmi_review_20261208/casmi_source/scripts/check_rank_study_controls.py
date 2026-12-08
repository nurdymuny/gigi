"""Removal-sensitive gates for development model choice, roles and access."""
import hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'evidence/rank-study-controls'
MUTATIONS=[
 ('remove_zero_tie_preference',"o['penalty'] is not None","o['penalty'] is None",'test_zero_correction_wins_ties_and_worse_validation'),
 ('reverse_validation_selection',"-o['mrr']","o['mrr']",'test_zero_correction_wins_ties_and_worse_validation'),
 ('allow_external_overlap',"if training&external:","if False:",'test_partition_refuses_external_or_fresh_overlap'),
 ('allow_fresh_overlap',"if (training|external)&fresh:","if False:",'test_partition_refuses_external_or_fresh_overlap'),
 ('allow_invalid_inner',"if not inner<training:","if False:",'test_partition_refuses_external_or_fresh_overlap'),
 ('ignore_hash_order',"if self.order=='gradient':","if True:",'test_shared_access_across_representations_and_orders'),
 ('remove_representation',"if self.representation=='folded':","if False:",'test_shared_access_across_representations_and_orders')]


def main():
    source=(ROOT/'casmi/rank_study.py').read_text();OUT.mkdir(parents=True,exist_ok=True);records=[]
    with tempfile.TemporaryDirectory(prefix='rank-study-controls-') as directory:
        temp=Path(directory)
        for name in ['casmi','tests']:shutil.copytree(ROOT/name,temp/name,ignore=shutil.ignore_patterns('__pycache__'))
        def run(name,gate=None):
            cmd=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_rank_study.py','-v']
            if gate:cmd+=['-k',gate]
            r=subprocess.run(cmd,cwd=temp,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
            log=r.stdout+r.stderr;(OUT/(name+'.txt')).write_text(log)
            if gate:assert r.returncode!=0 and 'AssertionError' in log and 'FAIL:' in log,log
            else:assert r.returncode==0,log
            records.append(dict(name=name,exit_code=r.returncode,assertion_failed='AssertionError' in log))
        run('intact')
        for name,old,new,gate in MUTATIONS:
            assert source.count(old)==1; (temp/'casmi/rank_study.py').write_text(source.replace(old,new));run(name,gate)
        (temp/'casmi/rank_study.py').write_text(source);run('restored')
    assert (ROOT/'casmi/rank_study.py').read_text()==source
    hashes={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['casmi/rank_study.py','tests/test_rank_study.py']}
    (OUT/'summary.json').write_text(json.dumps(dict(records=records,sources_sha256=hashes),indent=2)+'\n')
    print('Seven removals failed their intended assertions; intact/restored passed')


if __name__=='__main__':main()
