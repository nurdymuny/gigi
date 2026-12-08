"""Independently replay saved scores/objectives without refitting any model."""
import json,sys
from pathlib import Path
import numpy as np
from scipy import sparse
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.run_bit_dense_gate import load,sha,CACHE
from casmi.bit_fit import predict
from casmi.strong_baseline import validate_provenance
from casmi.rank_bank import ContrastBank
from casmi.rank_pipeline import training_view,predict_catalog
from casmi.rank_voracity import Fit
from casmi.bit_experiment import listwise_value_gradient
OUT=ROOT/'evidence/rank-integration-v1'


def main():
    freeze=json.loads((OUT/'freeze.json').read_text());r=json.loads((OUT/'results.json').read_text())
    for name,digest in freeze['sources'].items():assert sha(ROOT/name)==digest,name
    assert sha(ROOT/'evidence/bit-holdout/reservation.csv')==freeze['reservation']
    assert sha(CACHE/'manifest.json')==freeze['inputs'] and not r['fresh_holdout_opened']
    data,matrices=load();bits=matrices['bits'];base=matrices['base8'];del matrices
    index={g['key']:i for i,g in enumerate(data.groups)}
    train=[index[k] for k in freeze['training']];external=[index[k] for k in freeze['external']]
    validate_provenance(r['baseline_provenance'],set(train),set(external))
    training=np.full(len(data.baseline),np.nan);outside=training.copy()
    for meta,model in zip(r['baseline_provenance'],r['baseline_models']):
        assert not set(meta['tuning_fit'])&set(meta['tuning_validation'])
        assert set(meta['tuning_fit'])|set(meta['tuning_validation'])==set(meta['fit_ids'])
        assert model['penalty']==max(meta['trials'],key=lambda v:(v[0],v[1]))[1]
        model['coefficients']=np.array(model['coefficients']);model['scale']=np.array(model['scale'])
        rows=data.rows(meta['predicted_ids']);values=predict(model,base[rows],data.baseline[rows])
        (training if meta['kind']=='oof' else outside)[rows]=values
    x,b,starts,truth,available=training_view(data,bits,training,train)
    info=r['bank'];assert set(info['measured_training_query_indices'])<=set(train)
    bank=ContrastBank(np.array(info['scale']),info['pairs'],np.array(info['priority']),tuple(range(info['catalog_size'])),[])
    assert sorted(j for block in bank.blocks(10) for j in block)==list(range(10226))
    rows=data.rows(external);baseline=outside[rows]
    score=np.zeros(len(data.baseline));score[rows]=baseline
    assert data.scores(score,external)==r['external_reciprocal_ranks']['strong_baseline']
    residuals={};visited=None
    for name,model in r['models'].items():
        fit=Fit(tuple(model['fit']['support']),np.array(model['fit']['coefficients']),model['fit']['loss'])
        z=bank.materialize(x,fit.support)
        actual=listwise_value_gradient(fit.coefficients,sparse.csr_matrix(z),b,starts,truth,.1)[0]
        residuals[name]=abs(actual-fit.loss);np.testing.assert_allclose(actual,fit.loss,rtol=0,atol=1e-10)
        values=predict_catalog(bank,bits[rows],baseline,fit);score[rows]=values
        rr=data.scores(score,external);assert rr==r['external_reciprocal_ranks'][name]
        assert float(np.mean(list(rr.values())))==r['engineering_mrr'][name]
        if name!='dense_reference':
            assert model['blocks_visited']==2 and model['blocks_total']==len(bank.blocks(10)) and not model['complete']
            if visited is None:visited=model['visited_coordinates']
            assert visited==model['visited_coordinates']
            losses=[t['loss'] for t in model['trace']];assert all(b<=a+1e-10 for a,b in zip(losses,losses[1:]))
            for t in model['trace']:
                assert len(t['columns'])<=12 and t['work']['fits']<=192
                assert set(t['selected'])<=set(t['columns']) and len(t['selected'])<=2
    audit=dict(fresh_holdout_opened=False,source_hashes_match=True,baseline_crossfit_provenance_valid=True,
               saved_scores_reproduced=True,saved_objective_errors=residuals,all_10226_coordinates_retained=True,
               common_visited_coordinates=len(visited),unvisited_coordinates=10226-len(visited),
               partial_search_reported=True,new_model_fits=0)
    reference=r['models']['v2']['reference']
    assert reference['greedy_fit']==r['models']['forward']['fit']
    assert r['models']['v2']['fit']['loss']<=reference['greedy_fit']['loss']+1e-10
    for trace in r['models']['v2']['trace']:
        assert trace['work']['fits']==trace['work']['reference_fits']+trace['work']['search_fits']
    audit['whole_catalog_greedy_retained_and_charged']=True
    (OUT/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
