"""Frozen development CV: shared/contrast coordinates, exact row quotient, native selection."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4'
os.environ['OMP_NUM_THREADS']='4'
import json,sys,time
from pathlib import Path
import numpy as np
from scipy import sparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from casmi.folding import fit_fold,choose_representation
from casmi.observable_fold import prepare_quotient_training,fit_quotient_correction,prediction_quotient,predict_quotient
from casmi.bit_geometry import pair_problem
from casmi.native import NativeEngine
from casmi.evaluation import paired_interval
from scripts.run_bit_dense_gate import load,sha,CACHE
from scripts.run_bit_working_sets import REFERENCE,PreparedDictionary,query,jsonable
DEPS=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric'
OUT=ROOT/'evidence/fold-experiment'
WORK=DEPS/'voracity-casmi26/fold-v1'
METHODS=['forward','forward_swap','v2']
PENALTIES=[.001,.01,.1,1.,10.,100.]
BUDGETS=[1,2,4]


def stage(engine,data,small,ids):
    # Exact row quotient is used in calibration; pair QR retains every original pair.
    prepared=prepare_quotient_training(data,small,ids)
    beta=prepared[0].beta
    problem=pair_problem(data,small,ids,beta,np.arange(small.shape[1]))
    matrix=small[:,problem['columns']].tocsr()
    frame=engine.prepare(problem['dictionary'],problem['target'])
    pyframe=PreparedDictionary.prepare(problem['dictionary']); obs=pyframe.project(problem['target'])
    np.testing.assert_allclose(problem['dictionary'].T@problem['dictionary'],problem['source_gram'],atol=1e-10)
    np.testing.assert_allclose(problem['target']@problem['target'],problem['source_norm_y'],rtol=1e-10)
    proposals={}
    for method in METHODS:
        for budget in BUDGETS:
            native=engine.query(frame,budget=budget,method=method)
            reference=query(pyframe,obs,budget,method)
            assert native['backward_status']==reference.backward_status
            assert native['support']==list(reference.fit.support),(method,budget,native,reference)
            np.testing.assert_allclose(native['loss'],reference.fit.loss,rtol=1e-8,atol=1e-8)
            np.testing.assert_allclose(native['coefficients'],reference.fit.coefficients,rtol=1e-6,atol=1e-8)
            proposals[f'{method}:{budget}']=native
    return dict(matrix=matrix,active=problem['columns'],proposals=proposals,pair_rows=problem['pairs'],
                compact_rows=len(problem['target']),condition=pyframe.condition)


def refit(data,staged,ids,support,penalty,cache):
    support=tuple(support)
    if (support,penalty) not in cache:
        matrix=staged['matrix'][:,support].tocsr()
        if ('prepared',support) not in cache:
            cache['prepared',support]=prepare_quotient_training(data,matrix,ids)
            cache['inference',support]=prediction_quotient(data,matrix)
        model=fit_quotient_correction(cache['prepared',support],penalty)
        cache[support,penalty]=(predict_quotient(model,cache['inference',support]),model)
    return cache[support,penalty]


def evaluate_representation(data,inner,full,fit,hold,train,test,fold_map,raw_columns):
    output=dict(scores={},choices={},native_proposals=full['proposals'],active=full['active'].tolist(),
                pair_rows=full['pair_rows'],compact_rows=full['compact_rows'])
    inner_cache={}; full_cache={}
    baseline_mrr=float(np.mean(list(data.scores(data.baseline,hold).values())))
    for method in METHODS+['dense']:
        trials=[dict(budget=0,penalty=None,mrr=baseline_mrr)]
        for budget in BUDGETS if method in METHODS else [inner['matrix'].shape[1]]:
            support=inner['proposals'][f'{method}:{budget}']['support'] if method in METHODS else list(range(inner['matrix'].shape[1]))
            for penalty in PENALTIES:
                values,_=refit(data,inner,fit,support,penalty,inner_cache)
                trials.append(dict(budget=budget,penalty=penalty,mrr=float(np.mean(list(data.scores(values,hold).values())))))
        choice=min(trials,key=lambda v:(-v['mrr'],v['budget'],-(v['penalty'] or 0.)))
        if choice['budget']==0:
            values=data.baseline; model=dict(zero_correction=True); original_bits=[]; support=[]
        else:
            support=full['proposals'][f'{method}:{choice["budget"]}']['support'] if method in METHODS else list(range(full['matrix'].shape[1]))
            values,model=refit(data,full,train,support,choice['penalty'],full_cache)
            coordinates=full['active'][support]
            footprint=fold_map.footprint(coordinates) if fold_map is not None else coordinates.tolist()
            original_bits=np.asarray(raw_columns)[footprint].tolist()
        output['scores'][method]=data.scores(values,test)
        output['choices'][method]=dict(selected=choice,validation=trials,model=jsonable(model),
                                       support=support,original_bit_footprint=original_bits,
                                       fitted_coefficients=len(support),original_bit_count=len(original_bits))
    return output


def main():
    started=time.perf_counter(); data,matrices=load(); bits=matrices['bits']; del matrices
    OUT.mkdir(parents=True,exist_ok=True); WORK.mkdir(parents=True,exist_ok=True)
    if (OUT/'results.json').exists():raise ValueError('fold experiment already complete; do not overwrite')
    paths=['docs/FOLD_PROTOCOL.md','docs/FOLD_QUERY_CERTIFICATE_AMENDMENT.md','casmi/folding.py','casmi/observable_fold.py',
           'casmi/bit_geometry.py','casmi/bit_experiment.py','casmi/bit_fit.py','scripts/run_fold_experiment.py',
           'scripts/run_bit_dense_gate.py','scripts/run_bit_working_sets.py']
    freeze=dict(sources={p:sha(ROOT/p) for p in paths},input_manifest=sha(CACHE/'manifest.json'),
                reservation=sha(ROOT/'evidence/bit-holdout/reservation.csv'),
                source_folds={p.name:sha(p) for rule in ['variance','hash'] for p in sorted((ROOT/'evidence/bit-working-sets').glob(f'{rule}-*-*.json'))},
                engine_sha256=sha(DEPS/'gigi-voracity-runtime/target/release/gigi-stream.exe'),
                reference_sha256=sha(REFERENCE/'experiments/voracity_dual/algorithm.py'))
    frozen=OUT/'freeze.json'
    if frozen.exists() and json.loads(frozen.read_text())!=freeze:raise ValueError('frozen fold experiment changed')
    frozen.write_text(json.dumps(freeze,indent=2)+'\n')
    key_to_index={g['key']:i for i,g in enumerate(data.groups)}
    records=[]
    for repeat in range(4):
        for fold in range(5):
            for rule in ['variance','hash']:
                path=OUT/f'{rule}-{repeat}-{fold}.json'
                if path.exists():records.append(json.loads(path.read_text()));continue
                source=json.loads((ROOT/'evidence/bit-working-sets'/path.name).read_text())
                train=[key_to_index[k] for k in source['train']]; test=[key_to_index[k] for k in source['test']]
                hold=[key_to_index[k] for k in source['inner_validation']]; held=set(hold);fit=[i for i in train if i not in held]
                inner_raw=bits[:,source['inner_columns']].tocsr();full_raw=bits[:,source['columns']].tocsr()
                inner_fold=fit_fold(data,inner_raw,fit,source['inner_columns'])
                full_fold=fit_fold(data,full_raw,train,source['columns'])
                inner_z=inner_fold.transform(inner_raw,source['inner_columns']); full_z=full_fold.transform(full_raw,source['columns'])
                np.testing.assert_allclose(inner_fold.inverse(inner_z),inner_raw.toarray(),rtol=1e-11,atol=1e-11)
                np.testing.assert_allclose(full_fold.inverse(full_z),full_raw.toarray(),rtol=1e-11,atol=1e-11)
                record=dict(repeat=repeat,fold=fold,rule=rule,train=source['train'],test=source['test'],inner_validation=source['inner_validation'],
                            source_fold_sha256=freeze['source_folds'][path.name],
                            inner_map=inner_fold.record(),map=full_fold.record(),representations={},scores={})
                with NativeEngine(DEPS/'gigi-voracity-runtime/target/release/gigi-stream.exe',WORK/f'native/{rule}-{repeat}-{fold}') as engine:
                    for label,small_train,small_full,mapping in [('raw',inner_raw,full_raw,None),('folded',inner_z,full_z,full_fold)]:
                        inner=stage(engine,data,small_train,fit);full=stage(engine,data,small_full,train)
                        result=evaluate_representation(data,inner,full,fit,hold,train,test,mapping,source['columns'])
                        record['representations'][label]=result
                        for method,scores in result['scores'].items():record['scores'][f'{label}_{method}']=scores
                receipt=WORK/f'native/{rule}-{repeat}-{fold}/receipts.json'
                record['receipt_sha256']=sha(receipt)
                assert json.loads(receipt.read_text())['binary_sha256']==freeze['engine_sha256']
                record['acceptance']={}
                for method in METHODS+['dense']:
                    raw_mrr=record['representations']['raw']['choices'][method]['selected']['mrr']
                    folded_mrr=record['representations']['folded']['choices'][method]['selected']['mrr']
                    accepted=choose_representation(raw_mrr,folded_mrr)
                    record['acceptance'][method]=accepted
                    record['scores'][f'if_possible_{method}']=record['scores'][f'{accepted}_{method}']
                record['scores']['fpnet_merged']=data.scores(data.baseline,test)
                path.write_text(json.dumps(jsonable(record),indent=2,allow_nan=False)+'\n');records.append(record)
                print(f'fold study repeat {repeat+1}/4 fold {fold+1}/5 {rule}: {full_fold.status}, {len(full_fold.pairs)} stable pairs',flush=True)
    summary={}
    for rule in ['variance','hash']:
        chosen=[r for r in records if r['rule']==rule];per={}
        for method in chosen[0]['scores']:
            values={g['key']:[] for g in data.groups}
            for record in chosen:
                for key,value in record['scores'][method].items():values[key].append(value)
            assert all(len(v)==4 for v in values.values())
            per[method]={k:float(np.mean(v)) for k,v in values.items()}
        pairs=[('folded_v2','folded_forward'),('folded_forward','raw_forward'),('if_possible_v2','if_possible_forward'),
               ('folded_v2','raw_v2'),('if_possible_v2','fpnet_merged'),('folded_dense','raw_dense')]
        summary[rule]=dict(mrr={m:float(np.mean(list(v.values()))) for m,v in per.items()},
                           comparisons={f'{a} minus {b}':paired_interval(per[a],per[b]) for a,b in pairs},
                           pair_counts=[len(r['map']['pairs']) for r in chosen],
                           accepted_folds={m:sum(r['acceptance'][m]=='folded' for r in chosen) for m in METHODS+['dense']})
        (OUT/f'per-molecule-{rule}.json').write_text(json.dumps(per,indent=2)+'\n')
    result=dict(results=summary,elapsed_seconds=time.perf_counter()-started,fresh_holdout_opened=False,
                scope='Development-only. Reversible coordinates plus exact score-family quotient; no claimed dimension reduction from the rotation.')
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
