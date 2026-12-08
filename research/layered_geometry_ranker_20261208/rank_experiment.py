"""Frozen nested development evaluation of complete layered graph corrections.

No fresh holdout measurements are inputs. Checkpoints are selected using the
original inner identities; each outer identity is scored after fitting only.
"""
import os
for variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[variable]='2'
from pathlib import Path
import argparse
import hashlib
import json
import time
import numpy as np

HERE=Path(__file__).resolve().parent
RUN=HERE/'local-work/neural-run-v2'
METHODS=('greedy','voracity','milp','selection_blind','unlinked')
EPOCHS=(0,1,2,4)


def require(value,message):
    if not bool(value):raise ValueError(message)


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def plain(value):
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,dict):return {str(k):plain(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [plain(v) for v in value]
    return value


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(plain(value),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    os.replace(temporary,path)


def choose_epoch(values):
    require(0 in values and set(values)<=set(EPOCHS),'unregistered checkpoint set')
    require(all(np.isfinite(x) for x in values.values()),'nonfinite validation metric')
    return max(values,key=lambda epoch:(values[epoch],-epoch))


def check_roles(stages,count):
    for stage in ('inner','outer'):
        training=stages[stage]['training_ids'];external=stages[stage]['external_ids']
        require(len(training)==len(set(training)) and len(external)==len(set(external)),'duplicate role identity')
        require(not set(training)&set(external),'training and external overlap')
        require(all(type(i) is int and 0<=i<count for i in training+external),'query outside opened cohort')
    require(set(stages['inner']['training_ids'])|set(stages['inner']['external_ids'])==set(stages['outer']['training_ids']),
            'inner identities must partition outer training')
    require(set(stages['outer']['training_ids'])|set(stages['outer']['external_ids'])==set(range(count)),
            'outer roles must partition opened cohort')


def check_partition(folds,count):
    values=[i for fold in folds for i in fold]
    require(len(values)==count and set(values)==set(range(count)),'external folds must cover each query exactly once')


def check_bindings(bindings):
    for path,digest in bindings.items():require(sha(path)==digest,f'Frozen source/input changed: {path}')


def census_loader(directory,records,loader):
    directory=Path(directory)
    def load(qi):
        require(type(qi) is int and 0<=qi<len(records),'query outside frozen census')
        expected=records[qi];path=directory/'queries'/f'{qi:04d}.npz'
        require(expected['index']==qi and read(path.with_suffix('.json'))==expected,'query receipt differs from frozen census')
        require(sha(path)==expected['tensor_sha256'],'query tensor differs from frozen census')
        return loader(qi,directory=directory)
    return load


def check_inner_resume(saved,roles,digest):
    require(saved['freeze_sha256']==digest,'inner checkpoint binding differs')
    require(saved['training_ids']==roles['training_ids'] and saved['validation_ids']==roles['external_ids'],'resumed inner roles changed')
    values={int(epoch):value for epoch,value in saved['validation_mrr'].items()}
    require(set(values)==set(EPOCHS),'resumed checkpoint set changed')
    require(saved['selected_epoch']==choose_epoch(values),'resumed epoch does not follow frozen selection rule')


def check_run_identity(record,fold,method):
    require(record['fold']==fold and record['method']==method,'checkpoint fold or method was relabelled')


def rows(data,ids):
    return np.concatenate([np.arange(data.starts[i],data.starts[i+1]) for i in ids]) if ids else np.array([],int)


def exact_fallback(epoch,candidate,reference,indices):
    result=np.array(candidate,copy=True)
    if epoch==0:result[indices]=reference[indices]
    return result


def metrics(data,scores,ids):
    require(scores.shape==(int(data.starts[-1]),),'candidate score axis changed')
    result=dict(ids=list(map(int,ids)),rr=[],ranks=[],orders=[])
    for qi in ids:
        a,b=map(int,data.starts[qi:qi+2]);g=data.groups[qi];value=scores[a:b]
        require(len(g['candidates'])==b-a and np.isfinite(value).all(),'candidate universe or finite scores changed')
        order=np.lexsort((np.asarray(g['candidates'],dtype=str),-value))
        truth=g['key'];rank=order.tolist().index(g['candidates'].index(truth))+1 if truth in g['candidates'] else None
        result['orders'].append(order.tolist());result['ranks'].append(rank)
        result['rr'].append(1/rank if rank is not None and rank<=25 else 0.)
    result['mrr']=float(np.mean(result['rr'])) if ids else None
    return result


def movement(data,before,after):
    ids=list(range(len(data.groups)));left=metrics(data,before,ids);right=metrics(data,after,ids)
    changed=sum(not np.allclose(before[a:b],after[a:b],rtol=0,atol=1e-9) for a,b in zip(data.starts[:-1],data.starts[1:]))
    delta=np.array(right['rr'])-np.array(left['rr'])
    return dict(changed_score_queries=int(changed),changed_full_orders=sum(a!=b for a,b in zip(left['orders'],right['orders'])),
        changed_top25_orders=sum(a[:25]!=b[:25] for a,b in zip(left['orders'],right['orders'])),
        changed_true_ranks=sum(a!=b for a,b in zip(left['ranks'],right['ranks'])),
        better_rr=int(np.sum(delta>0)),worse_rr=int(np.sum(delta<0)),tied_rr=int(np.sum(delta==0)))


def interval(difference):
    rng=np.random.default_rng(628431);difference=np.asarray(difference,dtype=float)
    values=np.array([np.mean(difference[rng.integers(len(difference),size=len(difference))]) for _ in range(2000)])
    return dict(mean=float(np.mean(difference)),ci95=np.quantile(values,[.025,.975]).tolist(),
                method='paired molecule bootstrap, 2000 draws; descriptive opened-development interval')


def load_inputs():
    import strong_offsets as offsets
    import tensor_bank
    data,_,_,centered,available,_,_=offsets.load_inputs()
    records=[read(HERE/f'offset-fold-{fold}.json') for fold in range(5)]
    for fold,rec in enumerate(records):
        check_roles(rec['stages'],len(data.groups))
        prior=read(offsets.CASMI/f'evidence/ranking-development-v2/fold-{fold}.json')
        for stage in ('inner','outer'):
            for role in ('training_ids','external_ids'):
                require(rec['stages'][stage][role]==prior[stage+'_stage'][role],'original role order changed')
        require(sha(HERE/f'offset-fold-{fold}.npz')==rec['npz_sha256'],'offset array binding changed')
    check_partition([rec['stages']['outer']['external_ids'] for rec in records],len(data.groups))
    census=read(tensor_bank.DEST/'census.json');bank=tensor_bank.bank_contract(str(tensor_bank.DEST))
    require(census['queries']==len(data.groups) and len(census['records'])==len(data.groups),'tensor bank incomplete')
    require([r['index'] for r in census['records']]==list(range(len(data.groups))),'tensor census order differs')
    require(census['freeze_sha256']==sha(tensor_bank.DEST/'freeze.json'),'tensor census freeze changed')
    frozen=read(tensor_bank.DEST/'freeze.json');sizes=tuple(len(v)+1 for v in frozen['vocabulary'])
    return data,centered,available,records,sizes,census


def freeze(records,config):
    import tensor_bank
    import platform
    import torch
    import scipy
    from dataclasses import asdict
    require(torch.are_deterministic_algorithms_enabled() and not torch.is_deterministic_algorithms_warn_only_enabled(),
            'Strict deterministic execution must be enabled before freezing')
    require(os.environ.get('CUBLAS_WORKSPACE_CONFIG')==':4096:8','Deterministic CUDA workspace must be configured before freezing')
    names=('rank_experiment.py','test_rank_experiment.py','neural_train.py','layered_model.py','tensor_bank.py','budget_search.py',
           'strong_offsets.py','condition_views.py','PROTOCOL.md')
    paths=[HERE/name for name in names]
    paths += [HERE/f'offset-fold-{fold}{suffix}' for fold in range(5) for suffix in ('.json','.npz')]
    paths += [HERE/name for name in ('offset-freeze.json','offset-common38.npz','offset-external.npz','condition-feature-manifest.json','experiment-controls.json',
                'neural-controls.json','model-controls.json','tensor-controls.json','budget-controls.json','condition-controls.json','offset-controls.json',
                'archive_reference.py','archived-reference.json','archived-reference.npz')]
    paths += [tensor_bank.DEST/'freeze.json',tensor_bank.DEST/'census.json']
    controls=read(HERE/'experiment-controls.json')
    require(controls['baseline_pass'] and controls['restored_pass'] and all(m['killed'] for m in controls['mutants'].values()),'integration removal controls failed')
    for name,digest in controls['sources'].items():require(sha(HERE/name)==digest,'integration controls stale')
    record=dict(schema=1,bindings={str(path):sha(path) for path in paths},config=asdict(config),methods=METHODS,
                epochs=EPOCHS,primary='voracity minus corrected common38',search='voracity minus greedy',
                geometry='selection_blind minus unlinked; unlinked retains the same common38 baseline',
                fresh_holdout_sealed=True,live_gigi_engine=False,selection='inner MRR, zero then earlier epoch wins exact ties')
    record['environment']=dict(python=platform.python_version(),platform=platform.platform(),numpy=np.__version__,
        scipy=scipy.__version__,torch=torch.__version__,cuda=torch.version.cuda,
        device=torch.cuda.get_device_name() if config.device.startswith('cuda') else 'cpu',
        precision='FP64 stored graph values and common head; FP32 graph network; FP64 full-query softmax',
        deterministic_algorithms=True,deterministic_warn_only=False,cublas_workspace=os.environ['CUBLAS_WORKSPACE_CONFIG'],
        deterministic_limit='Strict deterministic kernels on this hardware/software; two-pass logits still checked within 1e-6',
        revision='v2 repairs execution determinism after the archived v1 replay refusal; no scientific budgets or model architecture changed')
    record=plain(record);destination=RUN/'freeze.json'
    if destination.exists():require(read(destination)==record,'neural run freeze differs')
    else:write(destination,record)
    return record,sha(destination)


def save_checkpoint(path,record):
    import torch
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp');torch.save(record['state_dict'],temporary);os.replace(temporary,path)
    write(path.with_suffix('.json'),{k:v for k,v in record.items() if k!='state_dict'})


def run(folds,methods,device,max_nodes,max_incidences):
    import torch
    import neural_train as neural
    import tensor_bank
    from dataclasses import replace
    torch.set_num_threads(2)
    neural.configure_runtime()
    config=neural.NeuralConfig(device=device,max_nodes=max_nodes,max_incidences=max_incidences,cache_bytes=12*1024**3)
    data,centered,available,records,sizes,census=load_inputs()
    frozen,digest=freeze(records,config)
    cache=neural.PreparedGraphCache(census_loader(tensor_bank.DEST,census['records'],tensor_bank.load_query),config.cache_bytes)
    print(json.dumps(dict(event='frozen',queries=len(data.groups),candidates=int(data.starts[-1]),source_sha256=digest,config=plain(config.__dict__))),flush=True)
    for fold in folds:
        rec=records[fold]
        with np.load(HERE/f'offset-fold-{fold}.npz',allow_pickle=False) as raw:
            arrays={k:np.array(raw[k]) for k in raw.files}
        for method in methods:
            check_bindings(frozen['bindings'])
            folder=RUN/f'fold-{fold}'/method;done=folder/'result.json'
            if done.exists():
                result=read(done);require(result['freeze_sha256']==digest and sha(folder/'external.npz')==result['external_sha256'],'neural checkpoint changed')
                check_run_identity(result,fold,method)
                require(result['outer_external_ids']==rec['stages']['outer']['external_ids'],'resumed external identities changed')
                print(f'fold {fold} {method}: verified completed checkpoint',flush=True);continue
            began=time.perf_counter();inner=rec['stages']['inner'];outer=rec['stages']['outer']
            inner_head=rec['common38']['inner_selected'];outer_head=rec['common38']['outer_model']
            method_config=replace(config,method=method)
            progress=folder/'inner-complete.json'
            if progress.exists():
                saved=read(progress);check_inner_resume(saved,inner,digest)
                check_run_identity(saved,fold,method)
                selected=saved['selected_epoch'];inner_history=saved['history'];choices=saved['validation_mrr']
            else:
                fitted=neural.fit(inner['training_ids'],inner['external_ids'],data=data,baseline=arrays['inner_baseline'],
                    common=centered/np.asarray(inner_head['scale']),head_coefficients=inner_head['coefficients'],categorical_sizes=sizes,
                    cache=cache,config=method_config,on_checkpoint=lambda r:save_checkpoint(folder/f'inner-epoch-{r["epoch"]}.pt',r))
                choices={epoch:record['validation_mrr'] for epoch,record in fitted['checkpoints'].items()}
                # Exact independently fitted comparator is the authoritative zero option.
                choices[0]=float(inner_head['mrr']);selected=choose_epoch(choices);inner_history=fitted['history']
                write(progress,dict(freeze_sha256=digest,selected_epoch=selected,history=inner_history,validation_mrr=choices,
                                    training_ids=inner['training_ids'],validation_ids=inner['external_ids'],fold=fold,method=method))
                del fitted
            print(json.dumps(dict(fold=fold,method=method,selected_epoch=selected,inner_mrr=choices)),flush=True)
            final_scores=arrays['outer_common_external'].copy();outer_history=[]
            if selected:
                outer_config=replace(method_config,epochs=selected,checkpoints=(0,selected))
                fitted=neural.fit(outer['training_ids'],[],data=data,baseline=arrays['outer_baseline'],
                    common=centered/np.asarray(outer_head['scale']),head_coefficients=outer_head['coefficients'],categorical_sizes=sizes,
                    cache=cache,config=outer_config,on_checkpoint=lambda r:save_checkpoint(folder/f'outer-epoch-{r["epoch"]}.pt',r))
                evaluated=neural.evaluate(fitted['model'],outer['external_ids'],data=data,baseline=arrays['outer_baseline'],
                    common=centered/np.asarray(outer_head['scale']),cache=cache,config=outer_config)
                final_scores=evaluated['scores'];outer_history=fitted['history'];del fitted
            r=rows(data,outer['external_ids']);final_scores=exact_fallback(selected,final_scores,arrays['outer_common_external'],r)
            evaluated=metrics(data,final_scores,outer['external_ids'])
            check_bindings(frozen['bindings']);folder.mkdir(parents=True,exist_ok=True)
            np.savez_compressed(folder/'external.npz',scores=final_scores)
            result=dict(freeze_sha256=digest,fold=fold,method=method,selected_epoch=selected,inner_validation_mrr=choices,
                outer_external_ids=outer['external_ids'],external_metrics=evaluated,inner_history=inner_history,outer_history=outer_history,
                seconds=time.perf_counter()-began,external_sha256=sha(folder/'external.npz'),fresh_holdout_sealed=True,
                cache=cache.stats(),cuda_peak_bytes=torch.cuda.max_memory_allocated() if device.startswith('cuda') else None)
            write(done,result);print(json.dumps(dict(fold=fold,method=method,external_mrr=evaluated['mrr'],seconds=result['seconds'])),flush=True)
            cache.entries.clear();cache.bytes=0
            if device.startswith('cuda'):torch.cuda.empty_cache()
    if all((RUN/f'fold-{fold}'/method/'result.json').exists() for fold in range(5) for method in METHODS):
        summarize(data,records,digest)


def summarize(data,records,digest):
    check_bindings(read(RUN/'freeze.json')['bindings'])
    with np.load(HERE/'offset-external.npz',allow_pickle=False) as raw:
        scores={'corrected_b0':np.array(raw['baseline']),'common38':np.array(raw['common38'])}
    with np.load(HERE/'archived-reference.npz',allow_pickle=False) as raw:
        scores.update(archived_b0=np.array(raw['baseline']),archived_common38=np.array(raw['common38']))
    results={};choices={}
    for method in METHODS:
        full=np.full(int(data.starts[-1]),np.nan);choices[method]=[]
        for fold in range(5):
            folder=RUN/f'fold-{fold}'/method;rec=read(folder/'result.json')
            check_run_identity(rec,fold,method)
            require(rec['freeze_sha256']==digest and sha(folder/'external.npz')==rec['external_sha256'],'result binding changed')
            require(rec['outer_external_ids']==records[fold]['stages']['outer']['external_ids'],'external result identities differ')
            r=rows(data,rec['outer_external_ids'])
            with np.load(folder/'external.npz',allow_pickle=False) as raw:full[r]=raw['scores'][r]
            choices[method].append(rec['selected_epoch'])
        scores[method]=full
    for name,score in scores.items():results[name]=metrics(data,score,list(range(len(data.groups))))
    differences={}
    for first,second in [('voracity','common38'),('greedy','common38'),('milp','common38'),('voracity','greedy'),
                         ('selection_blind','unlinked'),('voracity','unlinked'),('selection_blind','common38'),
                         ('voracity','archived_common38'),('common38','archived_common38')]:
        key=first+'_minus_'+second
        differences[key]=dict(**interval(np.array(results[first]['rr'])-np.array(results[second]['rr'])),
                              movement=movement(data,scores[second],scores[first]))
    np.savez_compressed(RUN/'external-all.npz',**scores)
    summary=dict(freeze_sha256=digest,queries=len(data.groups),candidate_entries=int(data.starts[-1]),
                 mrr={k:v['mrr'] for k,v in results.items()},selected_epochs=choices,comparisons=differences,
                 scope='repeatedly opened development only; no Kaggle submission or fresh-holdout claim',
                 fresh_holdout_sealed=True,live_gigi_engine=False,external_sha256=sha(RUN/'external-all.npz'))
    write(HERE/'ranking-summary.json',summary);write(RUN/'external-metrics.json',results)
    print(json.dumps(summary),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--folds',nargs='+',type=int,default=list(range(5)))
    parser.add_argument('--methods',nargs='+',choices=METHODS,default=list(METHODS));parser.add_argument('--device',default='cuda')
    parser.add_argument('--max-nodes',type=int,default=100000);parser.add_argument('--max-incidences',type=int,default=250000)
    args=parser.parse_args();require(set(args.folds)<=set(range(5)),'only frozen folds allowed')
    run(args.folds,args.methods,args.device,args.max_nodes,args.max_incidences)
