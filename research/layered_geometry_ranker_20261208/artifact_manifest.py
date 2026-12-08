"""Read-only integrity audit; write a new manifest only after explicit audit.

This inventories saved artifacts and verifies declared identity and structure.
It does not rerun inference or establish which weights generated an output.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import numpy as np

HERE=Path(__file__).resolve().parent


def require(value,message):
    if not bool(value):raise ValueError(message)


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def inside(path,root):
    value=Path(path).resolve()
    require(value.is_relative_to(root.resolve()),f'audit path outside admitted research directory: {value}')
    return value


def entry(path):
    path=inside(path,HERE)
    return dict(path=path.relative_to(HERE).as_posix(),bytes=path.stat().st_size,sha256=sha(path))


def validate_identity(record,fold,method,freeze_sha):
    require(record['fold']==fold,'artifact fold identity differs')
    require(record['method']==method,'artifact method identity differs')
    require(record['freeze_sha256']==freeze_sha,'artifact freeze binding differs')


def validate_epoch(metadata,epoch):
    require(metadata['epoch']==epoch,'checkpoint epoch differs from filename')


def validate_completion(completed,expected,final):
    if final:require(completed==expected,f'final audit refused: only {completed}/{expected} results complete')


def validate_scores(scores,reference,selected_epoch):
    require(scores.dtype==np.float64 and scores.shape==reference.shape,'external score dtype/shape differs')
    require(not np.isinf(scores).any(),'infinite external score')
    require(np.array_equal(np.isfinite(scores),np.isfinite(reference)),'external score availability mask differs')
    if selected_epoch==0:
        require(np.array_equal(scores,reference,equal_nan=True),'epoch-zero scores differ from frozen common baseline')


def validate_state(state,expected):
    import torch
    require(set(state)==set(expected),'checkpoint parameter keys differ')
    for name,value in state.items():
        require(torch.is_tensor(value),'checkpoint entry is not a tensor')
        require(value.shape==expected[name].shape and value.dtype==expected[name].dtype,
                f'checkpoint parameter shape/dtype differs: {name}')
        require(torch.isfinite(value).all(),f'nonfinite checkpoint parameter: {name}')


def expected_state(frozen):
    import torch
    from neural_train import NeuralScorer
    torch.set_num_threads(1)
    require(not torch.cuda.is_initialized(),'artifact audit must not initialize CUDA')
    bank_path=next(Path(p) for p in frozen['bindings'] if Path(p).name=='freeze.json' and 'tensor-bank-v2' in p)
    bank=read(inside(bank_path,HERE))
    sizes=tuple(len(v)+1 for v in bank['vocabulary'])
    model=NeuralScorer(np.zeros(38),sizes,hidden=frozen['config']['hidden'],layers=frozen['config']['layers'])
    state=model.state_dict()
    schema={name:dict(shape=list(value.shape),dtype=str(value.dtype)) for name,value in state.items()}
    encoded=json.dumps(schema,sort_keys=True,separators=(',',':')).encode()
    return state,schema,hashlib.sha256(encoded).hexdigest()


def inspect_completed(folder,fold,method,frozen,freeze_sha,expected,schema_sha,offsets):
    import torch
    result_path=folder/'result.json';result=read(result_path)
    validate_identity(result,fold,method,freeze_sha)
    progress_path=folder/'inner-complete.json';progress=read(progress_path)
    validate_identity(progress,fold,method,freeze_sha)
    selected=result['selected_epoch'];choices={int(k):float(v) for k,v in progress['validation_mrr'].items()}
    require(set(choices)==set(frozen['epochs']),'checkpoint choice set differs')
    require(selected==progress['selected_epoch']==max(choices,key=lambda e:(choices[e],-e)),
            'selected checkpoint does not follow frozen earliest-tie rule')
    require(result['inner_validation_mrr']==progress['validation_mrr'],'result and inner choices differ')
    roles=offsets[fold]['record']['stages']
    require(progress['training_ids']==roles['inner']['training_ids'],'inner training identities differ')
    require(progress['validation_ids']==roles['inner']['external_ids'],'inner validation identities differ')
    require(result['outer_external_ids']==roles['outer']['external_ids'],'external identities differ')
    require(result['fresh_holdout_sealed'] is True,'result does not attest sealed holdout')
    require(len(progress['history'])==frozen['config']['epochs'],'inner epoch history incomplete')
    require([row['epoch'] for row in progress['history']]==list(range(1,frozen['config']['epochs']+1)),
            'inner epoch history axis differs')
    require(len(result['outer_history'])==selected,'outer epoch history incomplete')
    require(result['inner_history']==progress['history'],'result and persisted inner history differ')
    max_replay=max([float(row['max_two_pass_replay_error']) for row in progress['history']+result['outer_history']],default=0.)
    require(np.isfinite(max_replay) and max_replay<=1e-6,'history exceeds replay tolerance')

    expected_checkpoints={f'inner-epoch-{e}.pt' for e in frozen['epochs']}
    if selected:
        expected_checkpoints|={f'outer-epoch-{e}.pt' for e in (0,selected)}
    actual={p.name for p in folder.glob('*.pt')}
    require(actual==expected_checkpoints,'saved checkpoint set differs from declared run')
    artifacts=[entry(result_path),entry(progress_path)]
    for name in sorted(expected_checkpoints):
        path=folder/name;metadata_path=path.with_suffix('.json');metadata=read(metadata_path)
        match=re.fullmatch(r'(inner|outer)-epoch-(\d+)\.pt',name);stage,epoch=match.group(1),int(match.group(2))
        validate_epoch(metadata,epoch)
        require(isinstance(metadata['seconds'],(int,float)) and metadata['seconds']>=0,'invalid checkpoint time')
        if stage=='inner':
            require(set(map(int,metadata['validation_rr']))==set(roles['inner']['external_ids']),
                    'checkpoint validation identities differ')
            if epoch:require(metadata['validation_mrr']==choices[epoch],'checkpoint score metadata differs')
        else:
            require(metadata['validation_mrr'] is None and metadata['validation_rr']=={},
                    'outer checkpoint unexpectedly contains validation results')
        state=torch.load(path,map_location='cpu',weights_only=True)
        validate_state(state,expected)
        if epoch==0:
            head_key='inner_selected' if stage=='inner' else 'outer_model'
            coefficients=np.asarray(offsets[fold]['record']['common38'][head_key]['coefficients'])
            require(np.array_equal(state['common_head'].numpy(),coefficients),'initial common head differs')
            require(torch.count_nonzero(state['graph.readout.2.weight'])==0 and
                    torch.count_nonzero(state['graph.readout.2.bias'])==0,'initial graph head is not zero')
        value=entry(path);value.update(stage=stage,epoch=epoch,state_schema_sha256=schema_sha)
        artifacts.extend((value,entry(metadata_path)))

    external=folder/'external.npz'
    require(sha(external)==result['external_sha256'],'external NPZ hash differs from result')
    with np.load(external,allow_pickle=False) as archive:
        require(archive.files==['scores'],'unexpected external NPZ arrays')
        validate_scores(archive['scores'],offsets[fold]['reference'],selected)
    artifacts.append(entry(external))
    expected_files={Path(a['path']).name for a in artifacts}
    require({p.name for p in folder.iterdir() if p.is_file()}==expected_files,
            'completed folder has unaccounted files')
    return dict(fold=fold,method=method,selected_epoch=selected,max_two_pass_replay_error=max_replay,
                checkpoints=len(expected_checkpoints),artifact_count=len(artifacts),artifacts=artifacts)


def audit(run,final=False):
    run=inside(run,HERE);freeze_path=run/'freeze.json';frozen=read(freeze_path);freeze_sha=sha(freeze_path)
    methods=frozen['methods'];folds=list(range(5));admitted=[(f,m) for f in folds for m in methods]
    require(len(methods)==5 and len(set(methods))==5,'expected five distinct declared methods')
    complete=[(f,m) for f,m in admitted if (run/f'fold-{f}'/m/'result.json').exists()]
    missing=[dict(fold=f,method=m) for f,m in admitted if (f,m) not in complete]
    validate_completion(len(complete),25,final)
    bindings=[]
    for path,digest in frozen['bindings'].items():
        record=entry(path);require(record['sha256']==digest,f'frozen binding changed: {path}')
        bindings.append(record)
    expected,schema,schema_sha=expected_state(frozen)
    offsets={}
    for fold in sorted({f for f,m in complete}):
        record=read(HERE/f'offset-fold-{fold}.json')
        with np.load(HERE/f'offset-fold-{fold}.npz',allow_pickle=False) as archive:
            reference=np.array(archive['outer_common_external'])
        offsets[fold]=dict(record=record,reference=reference)
    records=[inspect_completed(run/f'fold-{fold}'/method,fold,method,frozen,freeze_sha,expected,schema_sha,offsets)
             for fold,method in complete]
    import torch
    require(not torch.cuda.is_initialized(),'artifact audit initialized CUDA')
    return dict(schema=1,status='final' if final else 'partial',run=run.relative_to(HERE).as_posix(),
                freeze=entry(freeze_path),expected_runs=25,completed_runs=len(records),missing=missing,
                all_saved_completed_artifacts_hashed=True,bound_sources_and_inputs=bindings,
                state_schema=schema,state_schema_sha256=schema_sha,runs=records,
                artifact_count=sum(r['artifact_count'] for r in records),
                scope='Hashes, declared identity, epoch, role, shape, dtype, finite state and score-mask audit; no inference replay or independent training-provenance proof',
                no_holdout_read=True,no_measurement_bank_read=True,no_fitting=True,no_cuda_initialized=True,
                auditor_sha256=sha(Path(__file__)))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run',default=str(HERE/'local-work/neural-run-v2'))
    mode=parser.add_mutually_exclusive_group(required=True);mode.add_argument('--partial',action='store_true');mode.add_argument('--final',action='store_true')
    parser.add_argument('--output');args=parser.parse_args()
    result=audit(args.run,final=args.final)
    output=Path(args.output) if args.output else HERE/('artifact-manifest-v2.json' if args.final else 'artifact-manifest-v2-partial.json')
    require(not output.resolve().is_relative_to(Path(args.run).resolve()),'manifest output cannot replace a run artifact')
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('status','completed_runs','expected_runs','artifact_count','state_schema_sha256')}))


if __name__=='__main__':main()
