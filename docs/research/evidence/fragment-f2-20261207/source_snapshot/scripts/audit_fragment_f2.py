"""Replay F2 predictions from saved coefficients; no optimization or fresh data."""
import os,sys,json,hashlib
os.environ['OMP_NUM_THREADS']='2';os.environ['OPENBLAS_NUM_THREADS']='2'
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.run_fragment_f2 import load,offsets,OUT,sha,write,METHODS,KAPPAS,CACHE
from casmi.f2_fragment_rank import center_and_scale,choose
from casmi.rank_study import assert_partition
from casmi.evaluation import paired_interval


def replay(data,matrix,offset,train,external,available,model):
    x,scale=center_and_scale(data,matrix,train,available)
    np.testing.assert_array_equal(scale,np.array(model['scale']))
    target=data.rows(external);values=offset.copy()
    values[target]+=x[target]@np.array(model['coefficients'])
    assert hashlib.sha256(values[target].astype('<f8').tobytes()).hexdigest()==model['candidate_scores_sha256'],'candidate scores changed'
    assert data.scores(values,external)==model['rr'],'reciprocal ranks changed'
    assert abs(np.mean(list(model['rr'].values()))-model['mrr'])<1e-15
    assert set(model['training_ids'])<=set(train)
    if model['certificate'] is not None:assert model['certificate']['gap_bound']<=1e-10
    for i in external:
        if not available[i]:np.testing.assert_array_equal(values[data.starts[i]:data.starts[i+1]],offset[data.starts[i]:data.starts[i+1]])


def main():
    data,base,banks,available,fresh=load();methods=('b1',)+METHODS;cases=0;totals={m:{} for m in ('baseline',)+methods}
    freeze=json.loads((OUT/'feature-freeze.json').read_text())
    prior_freeze=json.loads((ROOT/'evidence/ranking-development-v2/freeze.json').read_text())
    assert sha(CACHE/'bits-v1/development/manifest.json')==prior_freeze['input_manifest'],'baseline input manifest changed'
    for name,expected in freeze['inputs'].items():
        path=Path(name)
        if not path.is_absolute():path=ROOT/path
        assert sha(path)==expected,('frozen input changed during computation',name)
    census=json.loads((OUT/'common-spectrum-census.json').read_text())
    for matrix in banks.values():assert np.isfinite(matrix).all(),'non-finite feature bank'
    for receipt in census['records']:
        assert receipt['common_spectra']==len(set(receipt['common_indices']))
        assert receipt['graphs_scored']==receipt['candidates']*receipt['common_spectra']
        assert receipt['oracle_certified']==3*receipt['graphs_scored']
    assert census['available_queries']==int(available.sum())
    assert census['oracle_certified']==sum(r['oracle_certified'] for r in census['records'])
    zero={m:0 for m in methods}
    for fold in range(5):
        result=json.loads((OUT/f'fold-{fold}.json').read_text());prior=json.loads((ROOT/f'evidence/ranking-development-v2/fold-{fold}.json').read_text())
        assert result['ranking_freeze_sha256']==sha(OUT/'ranking-freeze.json')
        train=result['training'];external=result['external'];hold=result['inner_validation'];fit=[i for i in train if i not in set(hold)]
        assert_partition({data.groups[i]['key'] for i in train},{data.groups[i]['key'] for i in external},
                         {data.groups[i]['key'] for i in hold},fresh)
        inner=offsets(data,base,prior['inner_stage'],fit,hold);outer=offsets(data,base,prior['outer_stage'],train,external)
        assert result['scores']['baseline']==data.scores(outer,external)
        for m in methods:
            for option in result['inner_options'][m]:
                if option['zero']:assert option['rr']==data.scores(inner,hold);continue
                matrix=banks[m] if m=='b1' else banks[m][KAPPAS.index(option['kappa'])]
                replay(data,matrix,inner,fit,hold,available,option);cases+=1
            chosen=choose(result['inner_options'][m]);choice={k:v for k,v in chosen.items() if k in ('zero','penalty','kappa','mrr')}
            assert choice==result['choices'][m]
            zero[m]+=bool(chosen['zero'])
            model=result['outer_models'][m]
            if chosen['zero']:assert model['zero'] and result['scores'][m]==result['scores']['baseline']
            else:
                matrix=banks[m] if m=='b1' else banks[m][KAPPAS.index(chosen['kappa'])]
                replay(data,matrix,outer,train,external,available,model);assert result['scores'][m]==model['rr'];cases+=1
        for m in totals:
            assert not totals[m].keys()&result['scores'][m].keys();totals[m].update(result['scores'][m])
    summary=json.loads((OUT/'results.json').read_text())
    assert summary['available_queries']==int(available.sum())
    assert summary['baseline_fallback_queries']==int((~available).sum())
    assert summary['zero_selections']==zero
    assert summary['reservation_sha256']==sha(ROOT/'evidence/bit-holdout/reservation.csv')
    for m,rr in totals.items():
        assert len(rr)==1280 and abs(np.mean(list(rr.values()))-summary['mrr'][m])<1e-15
        assert summary['top1'][m]==sum(x==1 for x in rr.values())
    for name,comparison in summary['comparisons'].items():
        first,second=name.split('_minus_');assert paired_interval(totals[first],totals[second])==comparison
    for m,passed in summary['representation_gate'].items():
        assert passed==all(summary['comparisons'][f'{m}_minus_{b}']['interval'][0]>0 for b in ('baseline','b1'))
    write(OUT/'audit.json',dict(candidate_score_vectors_replayed=cases,folds=5,molecules=1280,
                              all_saved_baselines_exact=True,all_coefficients_scales_predictions_replayed=True,
                              all_fallback_scores_exact=True,all_bootstrap_intervals_reproduced=True,
                              all_frozen_inputs_rehashed=True,baseline_input_manifest_unchanged=True,holdout_sealed=True))
    print(f'PASS: {cases} fitted score vectors replayed; all folds, baselines, fallbacks and intervals verified')


if __name__=='__main__':main()
