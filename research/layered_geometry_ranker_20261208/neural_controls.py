"""Isolated exact-denominator/graph/ablation/leakage source-removal controls."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

HERE=Path(__file__).resolve().parent


def run(directory,test=None):
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(HERE),OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
    p=subprocess.run([sys.executable,'-B','-m','unittest','-v',test or 'test_neural_train'],cwd=directory,env=env,capture_output=True,text=True)
    return dict(exit_code=p.returncode,output=p.stdout+p.stderr)


def main():
    source=(HERE/'neural_train.py').read_text();intact=run(HERE);assert intact['exit_code']==0,intact
    mutations={
        'normalize_each_chunk_separately':('probabilities=torch.softmax(joined,dim=0)','probabilities=torch.cat([torch.softmax(part,dim=0) for part in parts])','test_chunked_gradient_matches_full_candidate_softmax'),
        'drop_graph_from_scorer':('graph=self.graph(batch)','graph=offset.new_zeros(len(offset))','test_graph_correction_promotes_planted_truth'),
        'keep_relations_in_unlinked':('return result,selected','return graphs,selected','test_unlinked_removes_edges_and_matches_blind_mask'),
        'leak_linked_selection_into_unlinked':('return result,selected',"return result,selections['greedy']",'test_unlinked_removes_edges_and_matches_blind_mask'),
        'allow_role_overlap':("require(not set(training)&set(validation),'training/validation overlap')","pass",'test_training_validation_overlap_refused'),
        'replace_unknown_by_known_false':("selected_known=np.zeros(len(g['node_x']) if g is not None else 0,bool)","selected_known=np.ones(len(g['node_x']) if g is not None else 0,bool)",'test_selection_blind_erases_selection_knowledge'),
        'shortcut_trained_graph_as_zero':('zero_graph=bool(torch.count_nonzero(final.weight)==0 and torch.count_nonzero(final.bias)==0)','zero_graph=True','test_nonzero_graph_evaluation_keeps_relationship_ranking'),
        'remove_deterministic_cuda_reductions':('torch.use_deterministic_algorithms(True)','torch.use_deterministic_algorithms(False)','test_cuda_graph_scores_and_gradients_repeat_exactly'),
        'remove_two_pass_replay_guard':('require(error<=1e-6,','require(True,','test_replay_refusal_names_error_and_query_context'),
    }
    results={}
    for name,(before,after,test) in mutations.items():
        assert source.count(before)==1,(name,source.count(before))
        directory=HERE/'local-work/neural-mutants'/name;directory.mkdir(parents=True,exist_ok=True)
        (directory/'neural_train.py').write_text(source.replace(before,after,1))
        (directory/'test_neural_train.py').write_bytes((HERE/'test_neural_train.py').read_bytes())
        value=run(directory,'test_neural_train.NeuralTrainTests.'+test)
        value['killed']=value['exit_code']!=0 and 'FAIL:' in value['output'] and 'AssertionError' in value['output']
        assert value['killed'],(name,value)
        results[name]=value
    restored=run(HERE);assert restored['exit_code']==0,restored
    receipt=dict(tests=14,intact=intact,restored=restored,mutants=results,
        source_sha256={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ('neural_train.py','test_neural_train.py','neural_controls.py','layered_model.py')},
        no_real_measurements_read=True,no_holdout_read=True)
    (HERE/'neural-controls.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k not in ('intact','restored','mutants')},indent=2))


if __name__=='__main__':main()
