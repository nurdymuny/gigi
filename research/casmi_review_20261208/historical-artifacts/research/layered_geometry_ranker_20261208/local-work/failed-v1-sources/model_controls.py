"""Run isolated model source removals; no real measurements are loaded."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

HERE=Path(__file__).resolve().parent


def execute(directory,test=None):
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
    p=subprocess.run([sys.executable,'-B','-m','unittest','-v',test or 'test_layered_model'],cwd=directory,env=env,capture_output=True,text=True)
    return dict(exit_code=p.returncode,output=p.stdout+p.stderr)


def main():
    source=(HERE/'layered_model.py').read_text(encoding='utf-8')
    intact=execute(HERE);assert intact['exit_code']==0,intact
    changes={
        'remove_relationship_geometry':('relation=self._relation_messages(b,h,depth)','relation=torch.zeros_like(h)','test_same_marginals_different_relationships_change_ranking'),
        'remove_learned_metric':('gate=torch.exp(-.5*((delta@metric)*delta).sum(1).clamp(max=50.))','gate=torch.ones(len(delta),device=delta.device)','test_metric_is_positive_definite_and_learned'),
        'remove_raw_energy_multiset':('return base+raw_state','return base','test_raw_energy_multisets_survive_equal_mean'),
        'remove_condition_categories':('base=self.layer_encoder(torch.cat([b.layer_x,categories],dim=1))','base=self.layer_encoder(torch.cat([b.layer_x,torch.zeros_like(categories)],dim=1))','test_condition_categories_reach_score'),
        'erase_selection_missingness':('selected=torch.stack([b.selected,b.selected_known],dim=1)','selected=torch.stack([b.selected,torch.zeros_like(b.selected_known)],dim=1)','test_selection_unknown_is_not_known_false'),
        'make_identity_directional':('direction=torch.where(kind==1,torch.zeros_like(side),side+1)','direction=side+1','test_identity_factor_side_swap_invariance'),
        'remove_hydrogen_shift':('shifts=self.h_shift_embedding(shift_index)','shifts=torch.zeros((len(shift_index),4),device=shift_index.device)','test_hydrogen_shift_is_not_discarded'),
        'remove_category_bounds':("require(actual<size,'condition vocabulary exceeded')","pass",'test_cached_category_bounds_refuse_out_of_vocabulary'),
    }
    mutants={}
    for name,(before,after,test) in changes.items():
        assert source.count(before)==1,(name,source.count(before))
        target=HERE/'local-work/model-mutants'/name;target.mkdir(parents=True,exist_ok=True)
        (target/'layered_model.py').write_text(source.replace(before,after,1),encoding='utf-8')
        (target/'test_layered_model.py').write_bytes((HERE/'test_layered_model.py').read_bytes())
        result=execute(target,'test_layered_model.LayeredModelTests.'+test)
        result['killed']=result['exit_code']!=0 and 'FAIL:' in result['output'] and 'AssertionError' in result['output']
        assert result['killed'],(name,result)
        mutants[name]=result
    restored=execute(HERE);assert restored['exit_code']==0,restored
    # Save a positive ranking witness, not only pass/fail test names.
    from test_layered_model import trained_fixture,fixture,without_relations
    from layered_model import collate_graphs
    import torch
    model,batch=trained_fixture()
    with torch.no_grad():
        score=model(batch).tolist();erased=model(collate_graphs([without_relations(fixture(2)),without_relations(fixture(3))])).tolist()
    result=dict(intact=intact,restored=restored,tests=16,mutants=mutants,
        planted_relation_ranking=dict(scores=score,margin=score[0]-score[1],relations_removed_scores=erased,relations_removed_margin=erased[0]-erased[1]),
        source_sha256={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('layered_model.py','test_layered_model.py','model_controls.py')},
        device='cpu',no_real_measurements_read=True,no_holdout_read=True,
        parameter_count=sum(p.numel() for p in model.parameters()))
    (HERE/'model-controls.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('intact','restored','mutants')},indent=2))


if __name__=='__main__':main()
