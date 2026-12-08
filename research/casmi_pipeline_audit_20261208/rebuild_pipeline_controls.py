"""Isolated source-removal gates for clean runner wiring, no real data loads."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

HERE=Path(__file__).resolve().parent


def execute(directory,test=None):
    environment=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(HERE))
    command=[sys.executable,'-B','-m','unittest','-v',test or 'test_rebuild_pipeline']
    result=subprocess.run(command,cwd=directory,env=environment,capture_output=True,text=True)
    return dict(command=command,exit_code=result.returncode,output=result.stdout+result.stderr)


def main():
    source=(HERE/'rebuild_pipeline.py').read_text(encoding='utf-8')
    baseline=execute(HERE);assert baseline['exit_code']==0,baseline
    original='return reader.project_joint(common,scalar,row_mask)'
    mutations={
        'drop_scalar':(original,'return reader.project_joint(common,np.zeros_like(scalar),row_mask)','test_scalar_promotes_planted_truth'),
        'ignore_joint_mask':(original,'return reader.project_joint(common,scalar,np.ones(len(scalar),bool))','test_masked_scalar_does_not_promote_truth'),
        'swap_common_and_scalar_columns':(original,'return reader.project_joint(common,scalar,row_mask)[:,[38]+list(range(1,38))+[0]]','test_scalar_promotes_planted_truth'),
        'drop_head_correction':('return predict(data,normalized_input,offset,external,model)','return offset.copy()','test_scalar_promotes_planted_truth'),
        'ignore_original_availability':('normalized_input=center(data,matrix,available)','normalized_input=center(data,matrix,np.ones(len(available),bool))','test_original_unavailable_preserves_exact_offset'),
    }
    receipts={}
    for name,(before,after,test) in mutations.items():
        assert source.count(before)==1,(name,source.count(before))
        directory=HERE/'local-work/pipeline-mutants'/name;directory.mkdir(parents=True,exist_ok=True)
        (directory/'rebuild_pipeline.py').write_text(source.replace(before,after,1),encoding='utf-8')
        (directory/'test_rebuild_pipeline.py').write_bytes((HERE/'test_rebuild_pipeline.py').read_bytes())
        record=execute(directory,'test_rebuild_pipeline.PipelineTests.'+test)
        record['killed']=record['exit_code']!=0 and 'FAIL:' in record['output'] and 'AssertionError' in record['output']
        assert record['killed'],(name,record)
        receipts[name]=record
    restored=execute(HERE);assert restored['exit_code']==0,restored
    sources={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in
        ('rebuild_pipeline.py','test_rebuild_pipeline.py','rebuild_pipeline_controls.py','rebuild_inputs.py','ranking_reference.py')}
    result=dict(baseline=baseline,restored=restored,tests=6,mutants=receipts,no_real_measurements_read=True,sources=sources)
    (HERE/'rebuild-pipeline-controls.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('6 planted runner tests pass; 5 source-removal mutants killed; restored green')
    return result


if __name__=='__main__':main()
