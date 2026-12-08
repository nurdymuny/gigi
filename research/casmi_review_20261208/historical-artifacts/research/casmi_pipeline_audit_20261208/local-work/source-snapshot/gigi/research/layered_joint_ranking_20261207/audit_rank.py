"""Independent saved-head replay; no fitting, no fresh measurements.

The established F3 auditor independently reconstructs centering, training-only
scaling, scores and numerical stationarity. Added-score masking is checked
directly from the bank rather than assuming the new runner applied it correctly.
"""
import argparse
import os
# Match the frozen fitter before NumPy initializes its BLAS library.
# Setting this after importing NumPy cannot reconfigure an initialized pool.
for variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[variable]='2'
from pathlib import Path
import sys
import time
import numpy as np
import rank as run

AUDITOR_SHA='aee596eab2286c908f7899d615011a0b042a434a31bdc3e8e6ef60c57fe3f610'


def require(value,message):
    if not value:raise AssertionError(message)


def audit(bank,output):
    began=time.perf_counter()
    data,base,matrices,available,fresh,inputs=run.load_inputs(bank)
    frozen=run.read(output/'ranking-freeze.json')
    require(frozen['inputs']==inputs,'ranking inputs changed')
    require(frozen['config']['pipelines']==list(run.PIPELINES),'pipeline list changed')
    require(frozen['config']['penalties']==list(run.PENALTIES),'penalty grid changed')
    require(frozen['shared_numerics_sha256']==run.SHARED_SHA==run.sha(run.PRIOR/'ranking.py'),'shared fitter changed')
    require(frozen['rank_controls_sha256']==run.sha(run.HERE/'rank-controls.json'),'ranking controls changed')
    for name,digest in frozen['source_sha256'].items():require(run.sha(run.HERE/name)==digest,'frozen source changed: '+name)
    for name,digest in inputs['source_modules'].items():require(run.sha(run.WORK/name)==digest,'fitter/evaluator source changed')
    require(run.sha(run.F3/'audit_ranking.py')==AUDITOR_SHA,'independent historical auditor changed')
    sys.path.insert(0,str(run.F3))
    old=run.load_module('independent_layered_f3_auditor',run.F3/'audit_ranking.py')
    census=run.read(bank/'census.json')
    independent_mask=[];scalar_rows=0
    for qi,record in enumerate(census['records']):
        with np.load(bank/record['file'],allow_pickle=False) as arrays:
            mask=bool(available[qi] and record['pair_count']>0 and len(arrays['certified'])>0 and np.all(arrays['certified']))
            independent_mask.append(mask)
            start,end=data.starts[qi:qi+2]
            for scalar in run.SCALARS:
                name=scalar+'_joint' if scalar in run.METHODS else scalar
                matrix=matrices[name]
                require(matrix.shape==(int(data.starts[-1]),39),'joint matrix width changed')
                np.testing.assert_array_equal(matrix[start:end,:38],matrices['common_rich'][start:end])
                expected=arrays[scalar] if mask else np.zeros(end-start)
                np.testing.assert_array_equal(matrix[start:end,38],expected)
                scalar_rows+=end-start
    require(independent_mask==inputs['joint_available'],'joint availability mask changed')
    require(matrices['common_rich'].shape==(int(data.starts[-1]),38),'common baseline width changed')
    ranking_hash=run.sha(output/'ranking-freeze.json')
    index={g['key']:i for i,g in enumerate(data.groups)}
    all_rr={name:{} for name in ('baseline',)+run.PIPELINES}
    certificates=[];choices=replays=parity=0
    zero_counts={name:0 for name in run.PIPELINES}
    for fold in range(5):
        prior=run.read(run.WORK/f'evidence/ranking-development-v2/fold-{fold}.json')
        run.validate_partition(prior['train'],prior['test'],prior['inner_validation'],fresh)
        training=[index[k] for k in prior['train']];external=[index[k] for k in prior['test']]
        hold=[index[k] for k in prior['inner_validation']];fitting=[i for i in training if i not in set(hold)]
        inner=run.offsets(data,base,prior['inner_stage'],fitting,hold)
        outer=run.offsets(data,base,prior['outer_stage'],training,external)
        inner_rr=data.scores(inner,hold);outer_rr=data.scores(outer,external)
        result=run.read(output/f'fold-{fold}.json')
        require(result['ranking_freeze_sha256']==ranking_hash,'fold freeze changed')
        require((result['training'],result['external'],result['inner_validation'])==(training,external,hold),'fold partition changed')
        require(result['scores']['baseline']==outer_rr,'B0 scores changed')
        require(set(result['outer_models'])==set(result['inner_options'])==set(result['choices'])==set(run.PIPELINES),'pipeline output set changed')
        for name,matrix in matrices.items():
            options=result['inner_options'][name]
            require(len(options)==4,'unequal inner tuning budget')
            require(options[0]==dict(zero=True,mrr=float(np.mean(list(inner_rr.values()))),rr=inner_rr),'zero option changed')
            require([x['penalty'] for x in options[1:]]==list(run.PENALTIES),'penalty order changed')
            for model in options[1:]:
                cert=old.audit_model(data,matrix,inner,fitting,hold,available,model)
                if cert:certificates.append(dict(fold=fold,pipeline=name,stage='inner',**cert))
                replays+=1
            selected=max(options,key=lambda o:(o['mrr'],o['zero'],o.get('penalty',0)))
            expected={k:v for k,v in selected.items() if k in ('zero','penalty','kappa','mrr')}
            require(result['choices'][name]==expected,'inner selection changed')
            model=result['outer_models'][name]
            require(model['zero']==selected['zero'],'outer selection changed')
            if not model['zero']:require(model['penalty']==selected['penalty'],'outer penalty changed')
            cert=old.audit_model(data,matrix,outer,training,external,available,model)
            if cert:certificates.append(dict(fold=fold,pipeline=name,stage='outer',**cert))
            zero_counts[name]+=model['zero'];replays+=1;choices+=1
            require(result['scores'][name]==model['rr'],'saved outer ranks differ')
        archived=run.read(run.F3/f'energy-v2/evidence-replay-v2/fold-{fold}.json')
        require(result['scores']['baseline']==archived['scores']['baseline'],'archived B0 ranks differ')
        require(result['scores']['common_rich']==archived['scores']['milp_rich'],'archived common rich ranks differ')
        require(result['choices']['common_rich']==archived['choices']['milp_rich'],'archived common rich selection differs')
        parity+=1
        for name in all_rr:
            require(not all_rr[name].keys() & result['scores'][name].keys(),'outer query duplicated')
            all_rr[name].update(result['scores'][name])
    require(all(len(rr)==1280 for rr in all_rr.values()),'incomplete query evaluation')
    summary=run.read(output/'results.json')
    require(summary['ranking_freeze_sha256']==ranking_hash,'summary freeze changed')
    require(summary['molecules']==1280,'summary molecule count changed')
    require(summary['available_queries']==int(available.sum()),'original availability count changed')
    require(summary['baseline_fallback_queries']==int((~available).sum()),'B0 fallback count changed')
    require(summary['joint_available_queries']==sum(independent_mask),'joint availability count changed')
    require(summary['joint_scalar_masked_queries']==1280-sum(independent_mask),'joint scalar masked count changed')
    require(summary['zero_selections']==zero_counts,'zero selection count changed')
    require(set(summary['mrr'])==set(summary['top1'])==set(all_rr),'summary pipeline list changed')
    for name,rr in all_rr.items():
        require(summary['mrr'][name]==float(np.mean(list(rr.values()))),'MRR changed')
        require(summary['top1'][name]==sum(v==1 for v in rr.values()),'top1 count changed')
    pairs={(m+'_joint',ref) for m in run.METHODS for ref in ('baseline','common_rich','separable','unlinked')}
    pairs.update((('voracity_joint','greedy_joint'),('voracity_joint','milp_joint'),('separable','unlinked')))
    require(set(summary['comparisons'])=={a+'_minus_'+b for a,b in pairs},'comparison list changed')
    for a,b in pairs:require(summary['comparisons'][a+'_minus_'+b]==old.paired_report(all_rr[a],all_rr[b]),'paired interval changed')
    lower=lambda ref:summary['comparisons']['voracity_joint_minus_'+ref]['interval'][0]
    require(summary['representation_gate']==(lower('common_rich')>0),'primary gate changed')
    require(summary['relationship_gate']==all(lower(r)>0 for r in ('common_rich','separable','unlinked')),'relationship gate changed')
    require(summary['search_advantage_gate']==(lower('greedy_joint')>0),'search gate changed')
    require(run.sha(run.WORK/'evidence/bit-holdout/reservation.csv')==run.RESERVATION,'reservation seal changed')
    report=dict(pass_all=True,scope='independent saved-model replay; no fitting',
        score_vectors_replayed=replays,inner_choices_verified=choices,old_common_rich_comparators_exact=parity,
        stationarity_checks=len(certificates),max_stationarity_gap=max((c['recomputed_gap_bound'] for c in certificates),default=0.),
        paired_intervals_recomputed=len(pairs),candidate_entries=int(data.starts[-1]),molecules=1280,
        independently_checked_added_scalar_rows=int(scalar_rows),joint_available_queries=sum(independent_mask),
        common38_preserved_under_joint_mask=True,masked_joint_queries_do_not_promise_exact_old_rich_predictions=True,
        original_unavailable_B0_exact=True,holdout_sealed=True,reservation_sha256=run.RESERVATION,
        ranking_freeze_sha256=ranking_hash,results_sha256=run.sha(output/'results.json'),
        auditor_source_sha256=run.sha(Path(__file__)),historical_auditor_sha256=AUDITOR_SHA,
        fold_sha256={str(f):run.sha(output/f'fold-{f}.json') for f in range(5)},
        certificates=certificates,seconds=time.perf_counter()-began)
    run.write(output/'audit.json',report)
    print(run.json.dumps(run.jsonable({k:v for k,v in report.items() if k!='certificates'}),indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--bank',type=Path,default=run.HERE/'local-work/bank-v1')
    parser.add_argument('--output',type=Path,default=run.HERE/'local-work/ranking-v1')
    args=parser.parse_args();audit(args.bank.resolve(),args.output.resolve())
