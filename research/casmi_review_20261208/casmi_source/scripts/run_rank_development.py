"""Frozen five-fold ranking development study. Workers write disjoint fold files."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4'
os.environ['OMP_NUM_THREADS']='4'
import argparse,json,time,sys
from pathlib import Path
from dataclasses import asdict,is_dataclass
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.run_bit_dense_gate import load,sha,CACHE
from casmi.strong_baseline import crossfit_baseline
from casmi.rank_bank import build_bank
from casmi.rank_development_pipeline import training_view,search_catalog,predict_catalog
from casmi.rank_certified import RankProblem,Fit
from casmi.rank_study import BankView,choose_option,assert_partition
from casmi.evaluation import paired_interval
OUT=ROOT/'evidence/ranking-development-v2'
METHODS=['forward','forward_swap','v2','dense']
PENALTIES=[.1,1.]


def jsonable(value):
    if is_dataclass(value):return jsonable(asdict(value))
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,dict):return {k:jsonable(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [jsonable(v) for v in value]
    return value


def frozen():
    paths=['docs/RANKING_DEVELOPMENT_PROTOCOL.md','scripts/run_rank_development.py','scripts/run_bit_dense_gate.py',
           'casmi/rank_study.py','casmi/rank_bank.py','casmi/rank_pipeline.py','casmi/rank_voracity.py',
           'casmi/strong_baseline.py','casmi/bit_fit.py','casmi/bit_experiment.py','casmi/ranking.py','casmi/evaluation.py',
           'casmi/rank_certified.py','casmi/rank_development_pipeline.py','docs/RANKING_SOLVER_AMENDMENT.md']
    return dict(sources={p:sha(ROOT/p) for p in paths},input_manifest=sha(CACHE/'manifest.json'),
                reservation=sha(ROOT/'evidence/bit-holdout/reservation.csv'),
                split_sources={f'variance-0-{i}.json':sha(ROOT/f'evidence/fold-experiment/variance-0-{i}.json') for i in range(5)},
                penalties=PENALTIES,budget=2,block_width=12,blocks=4,max_fits=192)


def require_freeze():
    expected=frozen();assert json.loads((OUT/'freeze.json').read_text())==expected,'frozen configuration changed'
    return expected


def stage(data,bits,base,train,external,label):
    print(label+': cross-fitting stronger baseline',flush=True)
    baseline=crossfit_baseline(data,base,train,external)
    x,b,starts,truth,available=training_view(data,bits,baseline.training_scores,train)
    print(label+': discovering full-catalog contrasts',flush=True)
    bank=build_bank(x,b,starts,truth,range(len(available)))
    rows=data.rows(external);outside=bits[rows];offset=baseline.external_scores[rows]
    baseline_rr=data.scores(baseline.external_scores,external)
    saved=dict(training_ids=train,external_ids=external,available_training_ids=available,
               baseline=dict(provenance=baseline.provenance,models=baseline.models,external_rr=baseline_rr),
               bank=dict(scale=bank.scale,priority=bank.priority,pairs=bank.pairs,
                         measured_training_ids=[available[i] for i in bank.measured_queries],catalog_size=len(bank.scale)))
    return dict(x=x,b=b,starts=starts,truth=truth,bank=bank,outside=outside,offset=offset,external=external,
                external_rows=rows,baseline_rr=baseline_rr,saved=saved)


def fit_option(data,st,representation,order,method,penalty):
    bank=BankView(st['bank'],representation,order);started=time.perf_counter()
    columns=list(dict.fromkeys(j for block in bank.blocks(10)[:4] for j in block))
    if method=='dense':
        p=RankProblem(bank.materialize(st['x'],columns),st['b'],st['starts'],st['truth'],penalty)
        fitted=p.fit(range(len(columns)))
        model=Fit(tuple(columns),fitted.coefficients,fitted.loss)
        details=dict(fit=model,visited_coordinates=columns,raw_bit_footprint=bank.footprint(model.support),
                     dense_capacity=len(columns),fits=1,complete=False)
    else:
        result=search_catalog(st['x'],st['b'],st['starts'],st['truth'],bank,budget=2,method=method,
                              penalty=penalty,block_width=12,max_blocks=4,max_fits=192)
        assert set(result.visited_coordinates)==set(columns)
        model=result.fit
        details=dict(fit=model,visited_coordinates=result.visited_coordinates,raw_bit_footprint=bank.footprint(model.support),
                     trace=result.trace,reference=result.reference,complete=result.complete,
                     blocks_visited=result.blocks_visited,blocks_total=result.blocks_total)
        assert all(t['work']['fits']<=192 for t in result.trace)
    scores=predict_catalog(bank,st['outside'],st['offset'],model);assert np.isfinite(scores).all()
    if model.support:
        check=RankProblem(bank.materialize(st['x'],model.support),st['b'],st['starts'],st['truth'],penalty)
        value,g=check.evaluate(model.coefficients,hessian=False)
        gap=float(g@g/(2*penalty));assert gap<=1e-10
        details['stationarity']=dict(gap_bound=gap,gradient_norm=float(np.linalg.norm(g)),penalty=penalty)
    full=np.full(len(data.baseline),np.nan);full[st['external_rows']]=scores
    rr=data.scores(full,st['external'])
    return dict(penalty=penalty,mrr=float(np.mean(list(rr.values()))),rr=rr,model=details,elapsed_seconds=time.perf_counter()-started)


def run_fold(fold):
    require_freeze();path=OUT/f'fold-{fold}.json'
    if path.exists():raise ValueError('completed fold exists; do not overwrite')
    began=time.perf_counter();data,matrices=load();bits=matrices['bits'];base=matrices['base8'];del matrices
    source=json.loads((ROOT/f'evidence/fold-experiment/variance-0-{fold}.json').read_text())
    fresh=set(pd.read_csv(ROOT/'evidence/bit-holdout/reservation.csv').official_key)
    assert_partition(set(source['train']),set(source['test']),set(source['inner_validation']),fresh)
    index={g['key']:i for i,g in enumerate(data.groups)}
    train=[index[k] for k in source['train']];external=[index[k] for k in source['test']]
    hold=[index[k] for k in source['inner_validation']];held=set(hold);fit=[i for i in train if i not in held]
    record=dict(fold=fold,train=source['train'],test=source['test'],inner_validation=source['inner_validation'],
                source_split_sha256=sha(ROOT/f'evidence/fold-experiment/variance-0-{fold}.json'),
                inner_options={},choices={},outer_models={},scores={},acceptance={})
    inner=stage(data,bits,base,fit,hold,f'fold {fold} inner')
    record['inner_stage']=inner['saved']
    zero=dict(penalty=None,mrr=float(np.mean(list(inner['baseline_rr'].values()))),rr=inner['baseline_rr'],model=dict(zero_correction=True))
    for order in ['gradient','hash']:
        for representation in ['raw','folded']:
            for method in METHODS:
                key=f'{order}_{representation}_{method}';options=[zero]
                for penalty in PENALTIES:
                    options.append(fit_option(data,inner,representation,order,method,penalty))
                    print(f'fold {fold} inner {key} penalty={penalty} complete',flush=True)
                record['inner_options'][key]=options
                choice=choose_option(options);record['choices'][key]=dict(penalty=choice['penalty'],inner_mrr=choice['mrr'])
    del inner
    full=stage(data,bits,base,train,external,f'fold {fold} outer')
    record['outer_stage']=full['saved'];record['scores']['strong_baseline']=full['baseline_rr']
    for order in ['gradient','hash']:
        for representation in ['raw','folded']:
            for method in METHODS:
                key=f'{order}_{representation}_{method}';choice=record['choices'][key]
                if choice['penalty'] is None:
                    record['outer_models'][key]=dict(zero_correction=True);record['scores'][key]=full['baseline_rr']
                else:
                    result=fit_option(data,full,representation,order,method,choice['penalty'])
                    record['outer_models'][key]=result['model'];record['scores'][key]=result['rr']
                print(f'fold {fold} outer {key} complete',flush=True)
        for method in METHODS:
            raw=record['choices'][f'{order}_raw_{method}']['inner_mrr']
            folded=record['choices'][f'{order}_folded_{method}']['inner_mrr']
            chosen='folded' if folded>raw else 'raw'
            key=f'{order}_if_possible_{method}';record['acceptance'][key]=chosen
            record['scores'][key]=record['scores'][f'{order}_{chosen}_{method}']
    record['elapsed_seconds']=time.perf_counter()-began
    record['fresh_holdout_opened']=False
    require_freeze();path.write_text(json.dumps(jsonable(record),indent=2,allow_nan=False)+'\n')
    print(f'fold {fold} finished and saved ({record["elapsed_seconds"]:.1f}s)',flush=True)


def summarize():
    require_freeze();records=[json.loads((OUT/f'fold-{i}.json').read_text()) for i in range(5)]
    per={};seen=set();all_ids={g['key'] for g in json.loads((CACHE/'groups.json').read_text())}
    for record in records:
        ids=set(record['test']);assert not ids&seen;seen.update(ids)
        for name,values in record['scores'].items():
            assert set(values)==ids
            per.setdefault(name,{}).update(values)
    assert seen==all_ids and len(seen)==1280
    comparisons={}
    for order in ['gradient','hash']:
        for a,b in [(f'{order}_folded_v2',f'{order}_folded_forward'),
                    (f'{order}_folded_forward',f'{order}_raw_forward'),
                    (f'{order}_folded_v2',f'{order}_folded_forward_swap'),
                    (f'{order}_if_possible_v2',f'{order}_if_possible_forward'),
                    (f'{order}_if_possible_v2','strong_baseline'),
                    (f'{order}_folded_v2',f'{order}_folded_dense')]:
            comparisons[f'{a} minus {b}']=paired_interval(per[a],per[b])
    result=dict(mrr={m:float(np.mean(list(v.values()))) for m,v in per.items()},comparisons=comparisons,
                fresh_holdout_opened=False,molecules=1280,folds=5,
                scope='Development CV only; four scheduled blocks per fit, not exhaustive catalog search.',
                zero_choices={key:sum(r['choices'][key]['penalty'] is None for r in records) for key in records[0]['choices']},
                folded_acceptances={key:sum(r['acceptance'][key]=='folded' for r in records) for key in records[0]['acceptance']})
    if (OUT/'results.json').exists():raise ValueError('completed summary exists; do not overwrite')
    (OUT/'per-molecule.json').write_text(json.dumps(per,indent=2)+'\n')
    (OUT/'results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--prepare',action='store_true');group.add_argument('--fold',type=int,choices=range(5));group.add_argument('--summarize',action='store_true')
    args=parser.parse_args()
    if args.prepare:
        OUT.mkdir(parents=True,exist_ok=True);target=OUT/'freeze.json';value=frozen()
        if target.exists():assert json.loads(target.read_text())==value
        else:target.write_text(json.dumps(value,indent=2)+'\n')
        print('Frozen sources, inputs, splits and policy; no models fitted')
    elif args.fold is not None:run_fold(args.fold)
    else:summarize()
