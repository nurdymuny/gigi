"""Audit sealed membership, transforms, acceptance and exact objective preservation."""
import json,os,sys
from pathlib import Path
import numpy as np
from scipy import sparse
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.run_bit_dense_gate import load,sha,CACHE
from casmi.folding import Fold,choose_representation
from casmi.observable_fold import prepare_quotient_training,quotient_value_gradient,prediction_quotient,predict_quotient
from casmi.bit_experiment import listwise_value_gradient
from casmi.evaluation import paired_interval
OUT=ROOT/'evidence/fold-experiment'
DEPS=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric'


def main():
    frozen=json.loads((OUT/'freeze.json').read_text())
    for name,digest in frozen['sources'].items():assert sha(ROOT/name)==digest,name
    for name,digest in frozen['source_folds'].items():assert sha(ROOT/'evidence/bit-working-sets'/name)==digest,name
    assert sha(CACHE/'manifest.json')==frozen['input_manifest']
    assert sha(DEPS/'gigi-voracity-runtime/target/release/gigi-stream.exe')==frozen['engine_sha256']
    assert sha(DEPS/'biochar-next-measurement/source/experiments/voracity_dual/algorithm.py')==frozen['reference_sha256']
    assert sha(ROOT/'evidence/bit-holdout/reservation.csv')==frozen['reservation']
    data,matrices=load();bits=matrices['bits']; del matrices
    all_ids={g['key'] for g in data.groups}; fresh=set(pd.read_csv(ROOT/'evidence/bit-holdout/reservation.csv').official_key)
    assert not all_ids&fresh
    key_index={g['key']:i for i,g in enumerate(data.groups)}
    summary=json.loads((OUT/'results.json').read_text())
    assert summary['fresh_holdout_opened'] is False
    count=0;retention=0;acceptance=0;paired_groups=[];quotient_checks=[]
    for rule in ['variance','hash']:
        files=sorted(OUT.glob(f'{rule}-*-*.json')); assert len(files)==20
        seen={}; predictions={}
        for path in files:
            record=json.loads(path.read_text());train=set(record['train']);test=set(record['test']);inner=set(record['inner_validation'])
            source=json.loads((ROOT/'evidence/bit-working-sets'/path.name).read_text())
            assert record['source_fold_sha256']==frozen['source_folds'][path.name]
            for key in ['train','test','inner_validation']:assert record[key]==source[key]
            assert record['map']['columns']==source['columns'] and record['inner_map']['columns']==source['inner_columns']
            assert train|test==all_ids and not train&test and inner<train
            assert len(test)==256 and not (train|test)&fresh
            prior=seen.setdefault(record['repeat'],set());assert not prior&test;prior.update(test)
            for name,values in record['scores'].items():
                assert set(values)==test,name
                by_id=predictions.setdefault(name,{key:[] for key in all_ids})
                for key,value in values.items():
                    assert np.isfinite(value) and 0.<=value<=1.
                    by_id[key].append(value)
            for info in [record['map'],record['inner_map']]:
                rotation=np.array(info['rotation']);np.testing.assert_allclose(rotation.T@rotation,np.eye(len(rotation)),atol=1e-12)
                for pair in info['pairs']:
                    c=np.array(pair['correlations']);assert np.all(abs(c)>=.5) and np.all(np.sign(c)==pair['sign'])
            paired_groups.append(len(record['map']['pairs']))
            for rep in ['raw','folded']:
                proposals=record['representations'][rep]['native_proposals']
                for budget in [1,2,4]:
                    assert proposals[f'v2:{budget}']['loss']<=proposals[f'forward:{budget}']['loss']+1e-7
                    retention+=1
            for method,chosen in record['acceptance'].items():
                for rep in ['raw','folded']:
                    choice=record['representations'][rep]['choices'][method]
                    expected=min(choice['validation'],key=lambda v:(-v['mrr'],v['budget'],-(v['penalty'] or 0.)))
                    assert choice['selected']==expected
                a=record['representations']['raw']['choices'][method]['selected']['mrr']
                b=record['representations']['folded']['choices'][method]['selected']['mrr']
                assert chosen==choose_representation(a,b)
                assert record['scores'][f'if_possible_{method}']==record['scores'][f'{chosen}_{method}']
                acceptance+=1
            receipt=DEPS/f'voracity-casmi26/fold-v1/native/{rule}-{record["repeat"]}-{record["fold"]}/receipts.json'
            assert sha(receipt)==record['receipt_sha256']
            assert json.loads(receipt.read_text())['binary_sha256']==frozen['engine_sha256']
            count+=1
        assert len(seen)==4 and all(v==all_ids for v in seen.values())
        archived=json.loads((OUT/f'per-molecule-{rule}.json').read_text())
        assert set(archived)==set(predictions)
        for name,by_id in predictions.items():
            assert all(len(v)==4 for v in by_id.values())
            expected={key:float(np.mean(values)) for key,values in by_id.items()}
            assert expected==archived[name]
            np.testing.assert_allclose(np.mean(list(expected.values())),summary['results'][rule]['mrr'][name],atol=1e-14,rtol=0)
        for name,contrast in summary['results'][rule]['comparisons'].items():
            first,second=name.split(' minus ')
            assert contrast==paired_interval(archived[first],archived[second])
        # Independent full-versus-quotient objective checks on real data, not only toy inputs.
        record=json.loads(files[0].read_text());info=record['map']
        transform=Fold(np.array(info['scale']),np.array(info['rotation']),info['pairs'],info['status'],tuple(info['columns']))
        matrix=transform.transform(bits[:,info['columns']].tocsr(),info['columns'])
        ids=[key_index[k] for k in record['train']]
        training,q=prepare_quotient_training(data,matrix,ids)
        theta=np.random.default_rng(714).normal(size=matrix.shape[1])*.01
        grouped,g=quotient_value_gradient(theta,training.x,training.offset,training.starts,training.truth,.1,q.multiplicity)
        ids=training.ids;lengths=data.lengths[ids];starts=np.r_[0,np.cumsum(lengths)[:-1]];rows=data.rows(ids)
        truth=np.array([start+data.groups[i]['candidates'].index(data.groups[i]['key']) for start,i in zip(starts,ids)])
        full_matrix=matrix[rows].multiply(1./training.scale).tocsr()
        full,fg=listwise_value_gradient(theta,full_matrix,training.beta*data.baseline[rows],starts,truth,.1)
        np.testing.assert_allclose(grouped,full,rtol=1e-12,atol=1e-12);np.testing.assert_allclose(g,fg,rtol=1e-10,atol=1e-10)
        inference=prediction_quotient(data,matrix);model=dict(beta=training.beta,scale=training.scale,coefficients=theta)
        np.testing.assert_allclose(predict_quotient(model,inference),training.beta*data.baseline+matrix@(theta/training.scale),rtol=1e-12,atol=1e-12)
        quotient_checks.append(dict(rule=rule,original_rows=len(q.inverse),representatives=len(q.baseline),objective_error=abs(grouped-full),gradient_max_error=float(np.max(abs(g-fg)))))
    prior=json.loads((ROOT/'evidence/bit-rust-controls/summary.json').read_text())
    for name,digest in prior['sources'].items():assert sha(DEPS/'gigi-voracity-runtime/source'/name)==digest
    report=dict(outer_reports=count,fresh_overlap=0,fresh_holdout_opened=False,
                native_retention_checks=retention,inner_acceptance_checks=acceptance,
                aggregate_scores_and_intervals_recomputed=True,
                pair_range=[min(paired_groups),max(paired_groups)],real_quotient_checks=quotient_checks,
                pinned_engine_and_rust_sources_unchanged=True)
    (OUT/'audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
