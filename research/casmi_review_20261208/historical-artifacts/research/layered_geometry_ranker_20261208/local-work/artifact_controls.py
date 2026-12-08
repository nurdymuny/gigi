from pathlib import Path
import hashlib,json,subprocess,sys
HERE=Path(__file__).resolve().parents[1]
source=(HERE/'artifact_manifest.py').read_text()
changes={
    'remove_completion_guard':('require(completed==expected,','require(True,','test_incomplete_final_report_is_refused'),
    'remove_score_mask_guard':("require(np.array_equal(np.isfinite(scores),np.isfinite(reference)),'external score availability mask differs')",
                              "require(True,'external score availability mask differs')",'test_changed_score_mask_is_refused'),
}
receipts={}
for name,(before,after,test) in changes.items():
    assert source.count(before)==1
    target=HERE/'local-work/artifact-mutants'/name;target.mkdir(parents=True,exist_ok=True)
    (target/'artifact_manifest.py').write_text(source.replace(before,after,1))
    (target/'test_artifact_manifest.py').write_bytes((HERE/'test_artifact_manifest.py').read_bytes())
    result=subprocess.run([sys.executable,'-B','-m','unittest','-v','test_artifact_manifest.ArtifactManifestTests.'+test],
                          cwd=target,capture_output=True,text=True)
    output=result.stdout+result.stderr
    assert result.returncode!=0 and 'FAIL:' in output and 'AssertionError' in output,(name,output)
    receipts[name]=dict(killed=True,exit_code=result.returncode,output=output)
result=dict(mutants=receipts,source_sha256=hashlib.sha256((HERE/'artifact_manifest.py').read_bytes()).hexdigest(),
            no_run_artifacts_modified=True,no_holdout_read=True)
(HERE/'artifact-audit-controls.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:dict(killed=v['killed'],exit_code=v['exit_code']) for k,v in receipts.items()}))
