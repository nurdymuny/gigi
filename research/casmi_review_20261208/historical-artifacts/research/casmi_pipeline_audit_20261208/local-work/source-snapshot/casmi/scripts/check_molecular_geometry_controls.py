"""Break each representation mechanism in a disposable copy; require assertion failures."""
import hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'evidence/molecular-geometry-controls'
MUTATIONS=[
 ('remove_learned_geometry','head=vectors[:,order].copy()','head=np.eye(d,dimensions)','test_learned_geometry_resolves_oblique_contrast'),
 ('remove_unmeasured_guard',"if 'measured' in data and not data['measured'][i]:\n            result[lo:hi]=0.;continue",'if False:continue','test_unmeasured_query_keeps_zero_correction'),
 ('remove_negative_geometry','a+=shifted.T@shifted/len(shifted)/n','a+=np.eye(d)/n','test_negative_scatter_changes_the_selected_direction'),
 ('remove_view_covariance','c=p+within','c=p','test_repeated_view_covariance_changes_the_geometry'),
 ('remove_alignment','bias=positive.mean(axis=0)','bias=np.zeros(d)','test_alignment_is_learned_and_frozen'),
 ('remove_context','contextual=energy/(1.+variance)','contextual=energy','test_context_block_preserves_mean_and_measured_reliability'),
 ('leak_external_geometry','for i in ids:','for i in range(len(data["query"])):','test_geometry_ignores_external_labels_and_measurements'),
 ('weight_views_as_independent','within+=centered.T@centered/len(views);multi+=1','within+=centered.T@centered;multi+=len(views)','test_duplicate_views_do_not_reweight_molecules'),
 ('give_selectors_different_geometry','p=RankProblem(x,offset,starts,truth,penalty,max_fits=max_fits)','p=RankProblem(x if method!=\'v2\' else np.zeros_like(x),offset,starts,truth,penalty,max_fits=max_fits)','test_greedy_and_voracity_receive_identical_geometry')]


def main():
    source=(ROOT/'casmi/molecular_geometry.py').read_text();OUT.mkdir(exist_ok=True);records=[]
    with tempfile.TemporaryDirectory(prefix='molecular-geometry-controls-') as directory:
        temp=Path(directory)
        for name in ['casmi','tests']:shutil.copytree(ROOT/name,temp/name,ignore=shutil.ignore_patterns('__pycache__'))
        def run(name,gate=None):
            cmd=[sys.executable,'-m','unittest','discover','-s','tests','-p','test_molecular_geometry.py','-v']
            if gate:cmd+=['-k',gate]
            r=subprocess.run(cmd,cwd=temp,capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1'))
            log=r.stdout+r.stderr;(OUT/(name+'.txt')).write_text(log)
            if gate:assert r.returncode!=0 and 'AssertionError' in log and 'FAIL:' in log,log
            else:assert r.returncode==0,log
            records.append(dict(name=name,exit_code=r.returncode,assertion_failed='AssertionError' in log))
        run('intact')
        for name,old,new,gate in MUTATIONS:
            assert old in source
            # Only the training loop, not the feature materialization loop, is mutated.
            (temp/'casmi/molecular_geometry.py').write_text(source.replace(old,new,1));run(name,gate)
        (temp/'casmi/molecular_geometry.py').write_text(source);run('restored')
    assert (ROOT/'casmi/molecular_geometry.py').read_text()==source
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['casmi/molecular_geometry.py','tests/test_molecular_geometry.py']}
    (OUT/'summary.json').write_text(json.dumps(dict(records=records,sources_sha256=hashes),indent=2)+'\n')
    print('Nine geometry removals failed their intended assertions; intact/restored passed')


if __name__=='__main__':main()
