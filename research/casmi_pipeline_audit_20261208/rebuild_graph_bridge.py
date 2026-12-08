"""Clean independent raw-graph -> assignment ledger -> candidate scalar bridge.

Only graph_reference, NumPy and the standard library are imported. No production
CASMI/joint/search/bank module is imported or executed. Archived assignments are
replayed as witnesses; this script does not solve or refit the historical bank.
"""
import sys
sys.dont_write_bytecode = True
from copy import deepcopy
import gzip
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from graph_reference import Reconstruction, validate_graph


HERE = Path(__file__).resolve().parent
F3 = HERE.parent/'fragment_f3_20261207'
BANK = HERE.parent/'layered_joint_ranking_20261207/local-work/full-v4'
CASES = ((0, 0), (0, 6))


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def close(actual, expected, tolerance=1e-9):
    if not math.isfinite(actual) or not math.isfinite(expected) or abs(actual-expected)>tolerance:
        raise AssertionError((actual, expected, tolerance))


def reconstruct_case(query, candidate):
    raw_trace = F3/'cache/full/queries'/f'{query:04d}.jsonl.gz'
    energy_file = F3/'energy-v2/cache/full/queries'/f'{query:04d}.npz'
    original_receipt = read(energy_file.with_suffix('.json'))
    joint_receipt_file = BANK/'queries'/f'{query:04d}.json'
    joint_receipt = read(joint_receipt_file)
    joint_trace = BANK/joint_receipt['joint_trace_file']
    joint_arrays = BANK/joint_receipt['file']
    for path, expected in ((raw_trace,original_receipt['trace_sha256']),
                           (energy_file,original_receipt['features_sha256']),
                           (joint_trace,joint_receipt['joint_trace_sha256']),
                           (joint_arrays,joint_receipt['features_sha256'])):
        assert sha(path)==expected, str(path)
    with np.load(energy_file,allow_pickle=False) as source:
        strata = source['strata'].tolist()
        row_ids = source['row_ids'].tolist()
        indices = source['source_indices'].tolist()
        offsets = source['raw_energy_offsets']
        energies = source['raw_energy_values']
        assert indices==original_receipt['common_indices']
        assert len(offsets)==len(indices)+1 and offsets[0]==0 and offsets[-1]==len(energies)
        assert np.all(np.diff(offsets)>=0)
        per_energy = [energies[offsets[s]:offsets[s+1]].tolist() for s in range(len(indices))]
    cells = []
    with gzip.open(raw_trace,'rt',encoding='utf-8') as stream:
        header = json.loads(next(stream))
        assert header['row_ids']==row_ids and header['strata']==strata
        assert header['source_indices']==indices
        for line in stream:
            item = json.loads(line)
            if item['candidate_index']==candidate: cells.append(item)
            if item['candidate_index']>candidate: break
    assert len(cells)==len(indices)==original_receipt['common_spectra']
    observations = []
    for s,cell in enumerate(cells):
        assert cell['source_index']==indices[s] and cell['pid']==header['pids'][candidate]
        assert validate_graph(cell['graph'])==cell['graph_sha256']
        measured = next(row for row in header['spectra'] if row['source_index']==indices[s])
        weights = np.sqrt(measured['intensity']); weights/=weights.sum()
        assert np.allclose(weights,cell['graph']['weights'],atol=1e-14,rtol=0.)
        observations.append(dict(graph=cell['graph'],stratum=strata[s],raw_energy=per_energy[s],
                                 source_index=indices[s],spectrum_id=row_ids[s]))
    archived = None
    with gzip.open(joint_trace,'rt',encoding='utf-8') as stream:
        for line in stream:
            entry = json.loads(line)
            if entry['candidate_index']==candidate:
                archived=entry;break
    assert archived is not None and archived['pid']==header['pids'][candidate] and archived['certified']
    model = Reconstruction(observations)
    assert len(model.flat)==archived['node_count'] and len(model.terms)==archived['factor_count']
    assert len(model.pairs)==joint_receipt['pair_count'] and len(model.ordered)==joint_receipt['energy_pair_count']
    ledgers = {}
    with np.load(joint_arrays,allow_pickle=False) as features:
        assert features['certified'][candidate] and features['attempted'][candidate]
        for method in ('greedy','voracity','milp'):
            saved=archived[method]
            ledger=model.ledger(saved['assignment'])
            close(ledger['score'],saved['score']);close(ledger['score'],float(features[method][candidate]))
            close(ledger['score'],model.factor_score(saved['assignment']))
            ledgers[method]=dict(assignment=saved['assignment'],selected_node_ids=[model.node_ids[i] for i in saved['assignment']],
                                reconstructed=ledger,archived_scalar=float(features[method][candidate]),
                                absolute_error=abs(ledger['score']-float(features[method][candidate])))
        # Reconstruct the exact original ablation scalars without importing their
        # scoring modules: cached independent-layer witnesses and closed form.
        layer_separable=[];layer_unlinked=[]
        for row,cell in zip(observations,cells):
            local=Reconstruction([row],beta=0.,gamma=0.)
            lookup={node['id']:i for i,node in enumerate(row['graph']['nodes'])}
            selected=[lookup[key] for key in cell['results']['milp']['assignment']]
            layer_separable.append(local.ledger(selected)['score'])
            best={}
            for node in row['graph']['nodes']:
                w=row['graph']['weights'][node['peak']]
                value=w*(1-.5*node['rho']**2-.5*(not node['root']))
                best[node['peak']]=max(best.get(node['peak'],0.),value)
            layer_unlinked.append(math.fsum(best.values()))
        separable=math.fsum(layer_separable)/len(observations)
        unlinked=math.fsum(layer_unlinked)/len(observations)
        close(separable,float(features['separable'][candidate]));close(unlinked,float(features['unlinked'][candidate]))
    # These are assignment-level removals, not reoptimized ablation ranks.
    # The independent planted removal controls are linked below as their own
    # evidence; real witness deltas make the bridge's relationship use visible.
    selected=archived['voracity']['assignment']
    no_identity=Reconstruction(observations,beta=0.).ledger(selected)
    no_energy=Reconstruction(observations,gamma=0.).ledger(selected)
    parentless=deepcopy(observations)
    for row in parentless:
        for node in row['graph']['nodes']:node['parents']=[]
    no_parents=Reconstruction(parentless).ledger(selected)
    intact=ledgers['voracity']['reconstructed']['score']
    assert intact>no_identity['score']+1e-8 and intact>no_energy['score']+1e-8 and intact>no_parents['score']+1e-8
    return dict(query=query,candidate=candidate,layers=len(observations),nodes=len(model.flat),factors=len(model.terms),
                graph_sha256=model.graph_hashes,source_indices=indices,row_ids=row_ids,
                compatible_pairs=model.pairs,ordered_energy_pairs=model.ordered,raw_energies=per_energy,
                methods=ledgers,separable=dict(score=separable,per_layer=layer_separable),
                unlinked=dict(score=unlinked,per_layer=layer_unlinked),
                assignment_removal_diagnostics=dict(intact=intact,zero_identity=no_identity,zero_energy=no_energy,
                    remove_parent_edges=no_parents,scope='same feasible archived Voracity assignment, no reoptimization'),
                source_sha256={str(path):sha(path) for path in (raw_trace,energy_file,joint_trace,joint_arrays,joint_receipt_file)})


def main():
    controls_path=HERE/'graph_receipt.json'
    prior=read(controls_path)
    assert prior['pass_all']
    reference_path=HERE/'graph_reference.py'
    assert prior['source_sha256'][str(reference_path)]==sha(reference_path)
    control_names=('parent_term','identity_term','energy_term')
    controls={name:prior['synthetic']['source_removal_controls'][name] for name in control_names}
    assert all(control['killed'] for control in controls.values())
    cases=[reconstruct_case(query,candidate) for query,candidate in CASES]
    result=dict(pass_all=True,scope='independent input graph -> full assignment ledger -> stored candidate scalar bridge',
                imported_numeric_modules=['numpy','graph_reference (internally SciPy; no solver invoked by this entry point)'],
                original_numeric_modules_imported=False,cases=cases,
                planted_mechanism_controls=dict(receipt='graph_receipt.json',receipt_sha256=sha(controls_path),controls=controls),
                source_sha256={str(Path(__file__)):sha(__file__),str(reference_path):sha(reference_path)},
                no_new_optimization=True,no_new_ranking_fit=True,no_raw_spectrum_cache_read=True,
                no_fresh_holdout_read=True,originals_unchanged=True)
    output=HERE/'rebuilt-graph-bridge.json'
    output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(pass_all=True,output=str(output),cases=len(cases),
                         maximum_scalar_error=max(x['absolute_error'] for case in cases for x in case['methods'].values()))))


if __name__=='__main__':main()
