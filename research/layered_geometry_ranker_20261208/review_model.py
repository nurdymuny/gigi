"""Independent, label-free checks on two frozen opened-development graph banks.

No model fitting, truth labels, encoder inference, or holdout files are read.
Uses random fixed weights solely to check that the implemented paths are live.
"""
from pathlib import Path
import copy
import gzip
import hashlib
import json
import os
for name in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[name]='1'
import numpy as np
import torch
from layered_model import LayeredRanker, collate_graphs, validate_graph

HERE=Path(__file__).resolve().parent
BANK=HERE/'local-work/tensor-bank-v2'
F3=HERE.parent/'fragment_f3_20261207'
torch.set_num_threads(2)


def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


# Declared independently, rather than importing pack/unpack indexing code.
AXES={
    'node':('node_x','node_peak','node_layer','node_h_shift','selected','selected_known'),
    'peak':('peak_x','peak_layer'),
    'layer':('layer_x','layer_categorical'),
    'factor':('factor_type','factor_x'),
    'incidence':('incidence_node','incidence_factor','incidence_side','incidence_weight'),
    'energy':('layer_energy_values','layer_energy_index'),
}
TARGET={'node_peak':'peak','node_layer':'layer','peak_layer':'layer',
        'incidence_node':'node','incidence_factor':'factor','layer_energy_index':'layer'}


def unpack(z,index):
    out={}
    for axis,names in AXES.items():
        a,b=z[axis+'_offsets'][index:index+2]
        for name in names:
            out[name]=z[name][a:b].copy()
            if name in TARGET:out[name]-=z[TARGET[name]+'_offsets'][index]
    return out


def permute(g,rng):
    out=copy.deepcopy(g);inverse={}
    for axis,names in AXES.items():
        order=rng.permutation(len(g[names[0]]));inverse[axis]=np.argsort(order)
        for name in names:out[name]=g[name][order].copy()
    for name,axis in TARGET.items():out[name]=inverse[axis][out[name]]
    return out


def erase_relations(g):
    out=copy.deepcopy(g)
    for axis in ('factor','incidence'):
        for name in AXES[axis]:out[name]=out[name][:0]
    return out


def changed(a,b):
    delta=a-b
    return dict(max_abs=float(np.max(abs(delta),initial=0)),changed_above_1e_7=int(np.sum(abs(delta)>1e-7)),
        centered_max_abs=float(np.max(abs(delta-delta.mean()),initial=0)),
        candidate_positions_changed=int(np.sum(np.argsort(-a,kind='stable')!=np.argsort(-b,kind='stable'))))


def score(model,graphs):
    # Every selection is intentionally unknown, to isolate direct graph inputs.
    unknown=[dict(selected=np.zeros(len(g['node_x']),bool),selected_known=np.zeros(len(g['node_x']),bool)) for g in graphs]
    with torch.no_grad():return model(collate_graphs(graphs,unknown)).cpu().numpy()


def source_check(q,graph):
    energy=F3/'energy-v2/cache/full/queries'/f'{q:04d}.npz'
    trace=F3/'cache/full/queries'/f'{q:04d}.jsonl.gz'
    with np.load(energy,allow_pickle=False) as z:
        indices=z['source_indices'].tolist()
        offsets=z['raw_energy_offsets'];raw=z['raw_energy_values']
        energy_values=raw/100.
        energy_index=np.repeat(np.arange(len(indices)),np.diff(offsets))
    np.testing.assert_array_equal(graph['layer_energy_values'],energy_values)
    np.testing.assert_array_equal(graph['layer_energy_index'],energy_index)
    with gzip.open(trace,'rt',encoding='utf-8') as f:
        header=json.loads(next(f));spectra={r['source_index']:r for r in header['spectra']}
        peak_x=[];node_x=[];h_shift=[];node_peak=[];node_layer=[];peak_layer=[];po=0
        for li,si in enumerate(indices):
            row=json.loads(next(f));assert row['candidate_index']==0 and row['source_index']==si
            old=row['graph'];mz=spectra[si]['mz']
            for pi,w in enumerate(old['weights']):peak_x.append([w,mz[pi]/1000.,1.]);peak_layer.append(li)
            for n in old['nodes']:
                pi=n['peak'];node_x.append([old['weights'][pi],n['rho'],float(n['root']),mz[pi]/1000.])
                node_peak.append(po+pi);node_layer.append(li);h_shift.append(int(n['id'].split(':')[2])-2)
            po+=len(old['weights'])
    np.testing.assert_array_equal(graph['peak_x'],np.asarray(peak_x).reshape(-1,3))
    np.testing.assert_array_equal(graph['node_x'][:,:4],np.asarray(node_x).reshape(-1,4))
    for name,want in (('node_peak',node_peak),('node_layer',node_layer),('peak_layer',peak_layer),('node_h_shift',h_shift)):
        np.testing.assert_array_equal(graph[name],want)
    return dict(raw_energy_exact=True,all_peaks_exact=True,all_alternatives_and_hydrogen_shifts_exact=True,
                source_trace_sha256=sha(trace),energy_source_sha256=sha(energy))


def main():
    frozen=read(BANK/'freeze.json');frozen_sha=sha(BANK/'freeze.json')
    vocab_sizes=tuple(len(v)+1 for v in frozen['vocabulary'])
    for name,pin in frozen['source'].items():assert sha(HERE/name)==pin
    results=[]
    for qi in (0,34):
        path=BANK/'queries'/f'{qi:04d}.npz';receipt=read(path.with_suffix('.json'))
        assert receipt['freeze_sha256']==frozen_sha and receipt['tensor_sha256']==sha(path)
        with np.load(path,allow_pickle=False) as z:
            graphs=[unpack(z,i) for i in range(len(z['node_offsets'])-1)]
            mask=z['selection_known'];selected={m:int(z['selection_'+m].sum()) for m in ('greedy','voracity','milp')}
            assert mask.all() if receipt['assignment_available'] else not mask.any()
        assert len(graphs)==frozen['candidate_counts'][qi]
        for g in graphs:validate_graph(g)
        source=source_check(qi,graphs[0])
        rng=np.random.default_rng(8817+qi)
        order=rng.permutation(len(graphs));permuted=[permute(graphs[i],rng) for i in order]
        unlinked=[erase_relations(g) for g in graphs]
        shifted=copy.deepcopy(graphs)
        for g in shifted:g['node_h_shift'][:]=0
        raw_erased=copy.deepcopy(graphs)
        for g in raw_erased:
            g['layer_energy_values']=g['layer_energy_values'][:0];g['layer_energy_index']=g['layer_energy_index'][:0]
        marked=copy.deepcopy(graphs)
        for i,g in enumerate(marked):g['candidate_id']='ignored-'+str(100000-i);g['answer']=i%2
        seeds=[]
        for seed in (57,628431):
            torch.manual_seed(seed);model=LayeredRanker(hidden=12,layers=2,categorical_sizes=vocab_sizes).eval()
            baseline=score(model,graphs)
            pscore=score(model,permuted)[np.argsort(order)]
            np.testing.assert_allclose(pscore,baseline,atol=2e-7,rtol=2e-6)
            np.testing.assert_array_equal(score(model,marked),baseline)
            rel=changed(baseline,score(model,unlinked));assert rel['changed_above_1e_7']>0
            sh=changed(baseline,score(model,shifted));assert sh['changed_above_1e_7']>0
            energy=changed(baseline,score(model,raw_erased));assert energy['changed_above_1e_7']>0
            empty=model(collate_graphs([None])).detach().cpu().numpy();assert empty[0]==0
            seeds.append(dict(seed=seed,all_axis_and_candidate_permutation=changed(baseline,pscore),
                relationship_removal=rel,zero_hydrogen_shifts=sh,raw_energy_removal=energy,
                ignored_identity_metadata_exactly_invariant=True,missing_graph_exact_zero=True))
        first=graphs[0];counts=receipt['counts']
        results.append(dict(query_index=qi,candidates=len(graphs),counts=counts,
            graph_available=receipt['graph_available'],assignment_available=receipt['assignment_available'],
            selection_counts=selected,first_candidate_source_conservation=source,
            first_candidate_energy_state_counts=dict(single=int(first['layer_x'][:,1].sum()),mixed=int(first['layer_x'][:,5].sum()),
                missing=int(np.sum((first['layer_x'][:,1]==0)&(first['layer_x'][:,5]==0)))),
            first_candidate_h_shift_counts={str(k):int(v) for k,v in zip(*np.unique(first['node_h_shift'],return_counts=True))},
            seeds=seeds))
    report=dict(kind='independent_label_free_model_wiring_review',status='pass',query_indices=[0,34],
        no_fitting=True,no_labels_read=True,holdout_sealed=True,
        claims='Random-weight sensitivity and conservation only; no ranking-performance claim.',
        source={name:sha(HERE/name) for name in ('review_model.py','layered_model.py','tensor_bank.py','model_report.md')},
        tensor_freeze_sha256=frozen_sha,results=results)
    (HERE/'model-review.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
