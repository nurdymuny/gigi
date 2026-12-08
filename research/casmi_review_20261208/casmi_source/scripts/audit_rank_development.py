"""Replay all saved development models without optimizing any coefficients."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4'
import json,sys
from pathlib import Path
import numpy as np
from scipy import sparse
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.run_bit_dense_gate import load,sha
from scripts.run_rank_development import require_freeze,OUT,METHODS
from casmi.strong_baseline import validate_provenance
from casmi.rank_bank import ContrastBank,build_bank
from casmi.rank_study import BankView,assert_partition,choose_option
from casmi.rank_pipeline import training_view
from casmi.bit_experiment import listwise_value_gradient
from casmi.rank_certified import RankProblem
from casmi.evaluation import paired_interval


def main():
    freeze=require_freeze();data,matrices=load();bits=matrices['bits'];base=matrices['base8'];del matrices
    assert (ROOT/'casmi/rank_development_pipeline.py').read_text()==(ROOT/'casmi/rank_pipeline.py').read_text().replace('from .rank_voracity import RankProblem,Fit,rank_search,accept_move','from .rank_certified import RankProblem,Fit,rank_search,accept_move')
    index={g['key']:i for i,g in enumerate(data.groups)};all_keys=set(index)
    fresh=set(pd.read_csv(ROOT/'evidence/bit-holdout/reservation.csv').official_key)
    summary=json.loads((OUT/'results.json').read_text());per=json.loads((OUT/'per-molecule.json').read_text())
    aggregate={};seen=set();count=0;retention=0;bank_count=0;max_error=0.;baseline_checks=0;dense_basis_checks=0
    for fold in range(5):
        r=json.loads((OUT/f'fold-{fold}.json').read_text())
        source=json.loads((ROOT/f'evidence/fold-experiment/variance-0-{fold}.json').read_text())
        assert r['source_split_sha256']==freeze['split_sources'][f'variance-0-{fold}.json']
        for key in ['train','test','inner_validation']:assert r[key]==source[key]
        assert_partition(set(r['train']),set(r['test']),set(r['inner_validation']),fresh)
        assert not set(r['test'])&seen;seen.update(r['test'])
        assert set(r['train'])|set(r['test'])==all_keys and not r['fresh_holdout_opened']
        train=[index[k] for k in r['train']];hold=[index[k] for k in r['inner_validation']]
        external=[index[k] for k in r['test']];fit=[i for i in train if i not in set(hold)]
        for stage_name,training,testing in [('inner',fit,hold),('outer',train,external)]:
            info=r[stage_name+'_stage'];assert info['training_ids']==training and info['external_ids']==testing
            binfo=info['baseline'];validate_provenance(binfo['provenance'],set(training),set(testing))
            oof=np.full(len(data.baseline),np.nan);outside=oof.copy()
            assert len(binfo['provenance'])==len(binfo['models'])==4
            for meta,model in zip(binfo['provenance'],binfo['models']):
                assert not set(meta['tuning_fit'])&set(meta['tuning_validation'])
                assert set(meta['tuning_fit'])|set(meta['tuning_validation'])==set(meta['fit_ids'])
                assert model['penalty']==max(meta['trials'],key=lambda v:(v[0],v[1]))[1]
                rows=data.rows(meta['predicted_ids'])
                values=model['beta']*data.baseline[rows]+base[rows]@(np.array(model['coefficients'])/np.array(model['scale']))
                (oof if meta['kind']=='oof' else outside)[rows]=values;baseline_checks+=1
            assert data.scores(outside,testing)==binfo['external_rr']
            x,b,starts,truth,available=training_view(data,bits,oof,training)
            assert available==info['available_training_ids']
            saved=info['bank'];bank=ContrastBank(np.array(saved['scale']),saved['pairs'],np.array(saved['priority']),tuple(range(saved['catalog_size'])),[])
            rebuilt=build_bank(x,b,starts,truth,range(len(available)))
            assert rebuilt.pairs==bank.pairs
            np.testing.assert_array_equal(rebuilt.scale,bank.scale);np.testing.assert_array_equal(rebuilt.priority,bank.priority)
            assert saved['measured_training_ids']==[available[i] for i in rebuilt.measured_queries];bank_count+=1
            rows=data.rows(testing);offset=outside[rows];test_x=bits[rows]
            def check_model(model,penalty,representation,order,method,expected_rr):
                nonlocal count,retention,max_error
                view=BankView(bank,representation,order)
                if model.get('zero_correction'):
                    assert expected_rr==binfo['external_rr'];return
                common=set(j for block in view.blocks(10)[:4] for j in block)
                assert set(model['visited_coordinates'])==common
                fitted=model['fit'];support=fitted['support'];coefficients=np.array(fitted['coefficients'])
                assert len(support)==len(set(support)) and set(support)<=common
                assert model['raw_bit_footprint']==view.footprint(support)
                z=view.materialize(x,support)
                value=listwise_value_gradient(coefficients,sparse.csr_matrix(z),b,starts,truth,penalty)[0]
                error=abs(value-fitted['loss']);max_error=max(max_error,error)
                np.testing.assert_allclose(value,fitted['loss'],rtol=0,atol=1e-9)
                if support:
                    check=RankProblem(z,b,starts,truth,penalty);_,g=check.evaluate(coefficients,hessian=False)
                    gap=float(g@g/(2*penalty));assert gap<=1e-10
                    assert model['stationarity']['gap_bound']==gap
                scores=outside.copy();scores[rows]=offset+view.materialize(test_x,support)@coefficients
                assert data.scores(scores,testing)==expected_rr
                if method!='dense':
                    assert len(support)<=2 and model['blocks_visited']==4 and not model['complete']
                    assert model['blocks_total']==len(view.blocks(10))
                    for t in model['trace']:
                        assert t['work']['fits']<=192 and len(t['columns'])<=12
                    if method=='v2' and 'greedy_fit' in model['reference']:
                        reference=model['reference']['greedy_fit'];rz=view.materialize(x,reference['support'])
                        rv=listwise_value_gradient(np.array(reference['coefficients']),sparse.csr_matrix(rz),b,starts,truth,penalty)[0]
                        np.testing.assert_allclose(rv,reference['loss'],rtol=0,atol=1e-9)
                        assert value<=rv+1e-9
                        for t in model['trace']:assert t['work']['fits']==t['work']['reference_fits']+t['work']['search_fits']
                        retention+=1
                count+=1
            for order in ['gradient','hash']:
                assert BankView(bank,'raw',order).blocks(10)==BankView(bank,'folded',order).blocks(10)
                for representation in ['raw','folded']:
                    for method in METHODS:
                        key=f'{order}_{representation}_{method}'
                        if stage_name=='inner':
                            options=r['inner_options'][key];assert [o['penalty'] for o in options]==[None,.1,1.]
                            for option in options:
                                check_model(option['model'],option['penalty'],representation,order,method,option['rr'])
                                np.testing.assert_allclose(option['mrr'],np.mean(list(option['rr'].values())),rtol=0,atol=1e-15)
                            chosen=choose_option(options);assert r['choices'][key]==dict(penalty=chosen['penalty'],inner_mrr=chosen['mrr'])
                        else:check_model(r['outer_models'][key],r['choices'][key]['penalty'],representation,order,method,r['scores'][key])
                    if stage_name=='inner':
                        for option_index in [1,2]:
                            by_method={m:r['inner_options'][f'{order}_{representation}_{m}'][option_index]['model'] for m in METHODS}
                            reference=by_method['v2']['reference']
                            if 'greedy_fit' in reference:assert reference['greedy_fit']==by_method['forward']['fit']
                            for method in ['forward','forward_swap','v2']:
                                assert by_method['dense']['fit']['loss']<=by_method[method]['fit']['loss']+1e-7
                if stage_name=='inner':
                    # With complete pairs and L2 regularization, dense folding is
                    # an orthogonal basis change, not extra model capacity.
                    for option_index in [1,2]:
                        raw=r['inner_options'][f'{order}_raw_dense'][option_index]
                        folded=r['inner_options'][f'{order}_folded_dense'][option_index]
                        a=raw['model'];c=folded['model'];penalty=raw['penalty']
                        ac=dict(zip(a['fit']['support'],a['fit']['coefficients']))
                        cc=dict(zip(c['fit']['support'],c['fit']['coefficients']))
                        assert set(ac)==set(cc)
                        for pair in bank.pairs:
                            j,k=pair['columns']
                            if j not in cc and k not in cc:continue
                            assert j in cc and k in cc
                            shared,contrast=cc[j],cc[k]
                            cc[j]=(shared+contrast)/np.sqrt(2)
                            cc[k]=pair['sign']*(shared-contrast)/np.sqrt(2)
                        gap_a=a['stationarity']['gap_bound'];gap_c=c['stationarity']['gap_bound']
                        allowance=np.sqrt(2*gap_a/penalty)+np.sqrt(2*gap_c/penalty)+1e-8
                        assert np.linalg.norm([ac[j]-cc[j] for j in ac])<=allowance
                        assert abs(a['fit']['loss']-c['fit']['loss'])<=max(gap_a,gap_c)+1e-9
                        dense_basis_checks+=1
            del x,test_x
        assert r['scores']['strong_baseline']==r['outer_stage']['baseline']['external_rr']
        for key,chosen in r['acceptance'].items():
            # Method names may themselves contain an underscore.
            order,method=key.split('_if_possible_')
            raw=r['choices'][f'{order}_raw_{method}']['inner_mrr'];folded=r['choices'][f'{order}_folded_{method}']['inner_mrr']
            assert chosen==('folded' if folded>raw else 'raw')
            assert r['scores'][key]==r['scores'][f'{order}_{chosen}_{method}']
        for name,values in r['scores'].items():
            assert set(values)==set(r['test']);aggregate.setdefault(name,{}).update(values)
        print(f'audited fold {fold}',flush=True)
    assert seen==all_keys and aggregate==per
    for name,values in per.items():np.testing.assert_allclose(summary['mrr'][name],np.mean(list(values.values())),atol=1e-14,rtol=0)
    for name,value in summary['comparisons'].items():
        a,b=name.split(' minus ');assert value==paired_interval(per[a],per[b])
    removal_checks=0
    for filename in ['rank-controls','rank-study-controls','rank-solver']:
        controls=json.loads((ROOT/f'evidence/{filename}/summary.json').read_text())
        for path,digest in controls['sources_sha256'].items():assert sha(ROOT/path)==digest
        assert controls['records'][0]['name']=='intact' and controls['records'][-1]['name']=='restored'
        for result in controls['records']:
            if result['name'] in ['intact','restored']:assert result['exit_code']==0
            else:
                assert result['exit_code']!=0 and result['assertion_failed'];removal_checks+=1
    initial=ROOT/'evidence/ranking-development'
    for path,digest in json.loads((initial/'freeze.json').read_text())['sources'].items():
        assert sha(initial/'source_snapshot'/path)==digest
    report=dict(fresh_holdout_opened=False,outer_molecules=len(seen),baseline_provenance_checks=baseline_checks,
                catalogs_rebuilt_from_training_only=bank_count,nonzero_models_replayed=count,greedy_retention_replays=retention,
                maximum_objective_error=max_error,all_scores_and_intervals_reproduced=True,new_coefficient_fits=0,
                membership_choices_work_and_access_verified=True,source_removal_checks_verified=removal_checks,
                original_attempt_source_snapshot_verified=True,dense_basis_equivalence_checks=dense_basis_checks)
    (OUT/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
