"""Frozen bounded engineering check on opened development data; not a new trial."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4'
os.environ['OMP_NUM_THREADS']='4'
import json,sys,time
from dataclasses import asdict,is_dataclass
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.run_bit_dense_gate import load,sha,CACHE
from casmi.strong_baseline import crossfit_baseline
from casmi.rank_bank import build_bank
from casmi.rank_pipeline import training_view,search_catalog,predict_catalog
from casmi.rank_voracity import RankProblem,Fit
from casmi.bit_experiment import listwise_value_gradient
from scipy import sparse
OUT=ROOT/'evidence/rank-integration-v1'


def jsonable(value):
    if is_dataclass(value):return jsonable(asdict(value))
    if isinstance(value,np.ndarray):return value.tolist()
    if isinstance(value,np.generic):return value.item()
    if isinstance(value,dict):return {k:jsonable(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)):return [jsonable(v) for v in value]
    return value


def main():
    start=time.perf_counter();data,matrices=load();bits=matrices['bits'];base=matrices['base8'];del matrices
    source=json.loads((ROOT/'evidence/fold-experiment/variance-0-0.json').read_text())
    index={g['key']:i for i,g in enumerate(data.groups)}
    training=[index[k] for k in source['train'][:128]];external=[index[k] for k in source['test'][:32]]
    assert not set(training)&set(external)
    OUT.mkdir(parents=True,exist_ok=True)
    if (OUT/'results.json').exists():raise ValueError('completed integration check exists; preserve it')
    files=['casmi/rank_voracity.py','casmi/rank_bank.py','casmi/rank_pipeline.py','casmi/strong_baseline.py',
           'casmi/bit_fit.py','casmi/bit_experiment.py','scripts/check_rank_integration.py','docs/RANKING_AWARE_PROTOCOL.md','docs/RANKING_CATALOG_GUARD.md']
    freeze=dict(sources={p:sha(ROOT/p) for p in files},training=source['train'][:128],external=source['test'][:32],
                inputs=sha(CACHE/'manifest.json'),reservation=sha(ROOT/'evidence/bit-holdout/reservation.csv'))
    path=OUT/'freeze.json'
    if path.exists() and json.loads(path.read_text())!=freeze:raise ValueError('frozen engineering configuration changed')
    path.write_text(json.dumps(freeze,indent=2)+'\n')
    print('Fitting cross-fitted eight-feature baseline on 128 opened training molecules',flush=True)
    baseline=crossfit_baseline(data,base,training,external)
    x,b,starts,truth,available=training_view(data,bits,baseline.training_scores,training)
    print('Discovering contrasts across all 10226 bits before working blocks',flush=True)
    bank=build_bank(x,b,starts,truth,range(len(available)))
    scheduled=bank.blocks(10);common=list(dict.fromkeys(j for block in scheduled[:2] for j in block))
    # Audit the whole global map in bounded paired blocks, never densifying all bits.
    maximum=0.
    for block in bank.blocks(64):
        measured=x if set(block)&set(common) else x[:8]
        z=bank.materialize(measured,block);raw=measured[:,block].toarray()/bank.scale[block];restored=z.copy();position={j:i for i,j in enumerate(block)}
        for pair in bank.pairs:
            a,c=pair['columns'];s=pair['sign']
            if a in position:
                i,j=position[a],position[c]
                restored[:,i]=(z[:,i]+z[:,j])/np.sqrt(2);restored[:,j]=s*(z[:,i]-z[:,j])/np.sqrt(2)
        np.testing.assert_allclose(restored,raw,rtol=1e-11,atol=1e-11)
        maximum=max(maximum,float(np.max(abs(restored-raw))))
    external_rows=data.rows(external);external_bits=bits[external_rows];offset=baseline.external_scores[external_rows]
    np.testing.assert_array_equal(predict_catalog(bank,external_bits,offset,Fit((),np.zeros(0),0.)),offset)
    models={}
    def metrics(values):
        full=np.zeros(len(data.baseline));full[external_rows]=values
        return data.scores(full,external)
    scores={'strong_baseline':metrics(offset)}
    for method in ['forward','forward_swap','v2']:
        print('Checking ranking selector '+method,flush=True)
        result=search_catalog(x,b,starts,truth,bank,budget=2,method=method,penalty=.1,block_width=12,max_blocks=2,max_fits=192)
        assert set(result.visited_coordinates)==set(common)
        values=predict_catalog(bank,external_bits,offset,result.fit);assert np.isfinite(values).all()
        z=bank.materialize(x,result.fit.support)
        actual=listwise_value_gradient(result.fit.coefficients,sparse.csr_matrix(z),b,starts,truth,.1)[0]
        np.testing.assert_allclose(actual,result.fit.loss,atol=1e-10)
        scores[method]=metrics(values)
        models[method]=dict(fit=jsonable(result.fit),trace=result.trace,blocks_total=result.blocks_total,
                            blocks_visited=result.blocks_visited,complete=result.complete,visited_coordinates=result.visited_coordinates,
                            raw_bit_footprint=bank.footprint(result.fit.support),reference=jsonable(result.reference))
    p=RankProblem(bank.materialize(x,common),b,starts,truth,.1)
    dense=p.fit(range(len(common)));dense_global=Fit(tuple(common),dense.coefficients,dense.loss)
    scores['dense_reference']=metrics(predict_catalog(bank,external_bits,offset,dense_global))
    models['dense_reference']=dict(fit=jsonable(dense_global),capacity=len(common))
    assert all(set(v)==set(freeze['external']) for v in scores.values())
    report=dict(scope='Engineering check only; 128 opened training and 32 opened external development queries; no accuracy claim.',
                fresh_holdout_opened=False,baseline_provenance=baseline.provenance,baseline_models=jsonable(baseline.models),
                available_correction_queries=len(available),bank=dict(pairs=bank.pairs,scale=bank.scale.tolist(),priority=bank.priority.tolist(),
                measured_training_query_indices=[available[i] for i in bank.measured_queries],catalog_size=len(bank.scale),blocks_total=len(scheduled)),
                models=models,external_reciprocal_ranks=scores,engineering_mrr={m:float(np.mean(list(v.values()))) for m,v in scores.items()},
                reconstruction_maximum_error=maximum,elapsed_seconds=time.perf_counter()-start)
    (OUT/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(engineering_mrr=report['engineering_mrr'],pairs=len(bank.pairs),catalog=len(bank.scale),
                         visited_coordinates=len(common),elapsed_seconds=report['elapsed_seconds']),indent=2))


if __name__=='__main__':main()
