"""Read-only CPU audit of learned graph wiring, without ranking labels."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='2'
from pathlib import Path
import argparse
import copy
import hashlib
import json
import numpy as np
import torch

HERE=Path(__file__).resolve().parent


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def changed_weights(before,after,prefix):
    old=torch.cat([value.double().reshape(-1) for key,value in before.items() if key.startswith(prefix)])
    new=torch.cat([value.double().reshape(-1) for key,value in after.items() if key.startswith(prefix)])
    denominator=old.square().sum()
    scale=float(torch.dot(old,new)/denominator) if denominator>0 else None
    residual=new-old*scale if scale is not None else new
    return dict(initial_l2=float(old.norm()),trained_l2=float(new.norm()),
                change_l2=float((new-old).norm()),best_scalar_multiple=scale,
                beyond_scalar_decay_l2=float(residual.norm()))


def stats(values):
    values=np.asarray(values,dtype=float)
    return dict(count=len(values),minimum=float(values.min()),maximum=float(values.max()),
                mean=float(values.mean()),standard_deviation=float(values.std()),
                nonzero_over_1e_9=int(np.count_nonzero(abs(values)>1e-9)))


def review(checkpoint):
    import neural_train as nt
    import tensor_bank
    torch.set_num_threads(2)
    checkpoint=Path(checkpoint).resolve();initial=checkpoint.with_name('inner-epoch-0.pt')
    if checkpoint.name!='inner-epoch-1.pt':raise ValueError('audit only the first trained inner checkpoint')
    metadata=checkpoint.with_suffix('.json')
    if not metadata.exists():raise ValueError('checkpoint metadata not complete yet')
    before=torch.load(initial,map_location='cpu',weights_only=True)
    after=torch.load(checkpoint,map_location='cpu',weights_only=True)
    frozen=tensor_bank.read(tensor_bank.DEST/'freeze.json')
    sizes=tuple(len(v)+1 for v in frozen['vocabulary'])
    model=nt.NeuralScorer(np.zeros(38),sizes,hidden=16,layers=2)
    model.load_state_dict(after);model.eval()
    parameter_motion={prefix:changed_weights(before,after,prefix) for prefix in
                      ('graph.metric_raw','graph.node_encoder','graph.relation_embedding',
                       'graph.factor_messages.0','graph.factor_messages.1','graph.readout.2')}
    if not all(value['beyond_scalar_decay_l2']>1e-9 for value in parameter_motion.values()):
        raise AssertionError(('some graph component has no learned change beyond scalar decay',parameter_motion))
    method=checkpoint.parent.name
    records=[]
    for qi in (0,9,34):
        graphs,selections=tensor_bank.load_query(qi)
        graphs,selected=nt.method_evidence(graphs,selections,method)
        erased=[]
        for graph in graphs:
            if graph is None:erased.append(None);continue
            g=dict(graph)
            for key in ('factor_type','incidence_factor','incidence_node','incidence_side'):
                g[key]=np.empty(0,dtype=np.int64)
            g['factor_x']=np.empty((0,3),dtype=np.float64)
            g['incidence_weight']=np.empty(0,dtype=np.float64);erased.append(g)
        original=[];removed=[]
        with torch.no_grad():
            for a,b in nt.partition_candidates(graphs,100000,250000):
                original.extend(model.graph(nt.collate_graphs(graphs[a:b],selected[a:b])).tolist())
                removed.extend(model.graph(nt.collate_graphs(erased[a:b],selected[a:b])).tolist())
        original=np.array(original);removed=np.array(removed)
        records.append(dict(query=qi,candidates=len(graphs),full_graph_correction=stats(original),
                            relation_removed_correction=stats(removed),
                            relationship_channel_difference=stats(original-removed),
                            selection_channels_held_fixed=True))
    if not all(r['full_graph_correction']['standard_deviation']>1e-9 for r in records):
        raise AssertionError('learned graph correction does not vary across candidates')
    if not all(r['relationship_channel_difference']['nonzero_over_1e_9']>0 for r in records):
        raise AssertionError('relationships do not affect measured graph correction')
    result=dict(scope='CPU wiring audit only; no ranking labels, ranking metrics or parameter updates',
                checkpoint=str(checkpoint.relative_to(HERE)),checkpoint_sha256=sha(checkpoint),
                initial_checkpoint_sha256=sha(initial),method=method,parameter_motion=parameter_motion,
                records=records,no_holdout_read=True,no_ranking_labels_read=True,device='cpu',
                gradient_scope='learned parameter motion beyond any scalar weight decay; persisted epoch gradient history is not yet required',
                source_sha256={name:sha(HERE/name) for name in ('neural_train.py','layered_model.py','trained_wiring_review.py')})
    (HERE/'trained-wiring-review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--checkpoint');args=parser.parse_args()
    if args.checkpoint:checkpoint=Path(args.checkpoint)
    else:
        found=[p for p in (HERE/'local-work/neural-run-v1').glob('fold-*/*/inner-epoch-1.pt') if p.with_suffix('.json').exists()]
        if not found:raise SystemExit('No complete epoch1 checkpoint yet; no audit run.')
        checkpoint=min(found,key=lambda p:p.stat().st_mtime)
    review(checkpoint)
