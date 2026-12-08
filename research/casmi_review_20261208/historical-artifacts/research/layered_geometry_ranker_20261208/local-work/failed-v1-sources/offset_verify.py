"""Independent saved-head replay and paired opened-development diagnostics."""
import os
for variable in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[variable]='2'
import json
from pathlib import Path
import numpy as np
from scipy import sparse
import strong_offsets as s
from casmi.strong_baseline import validate_provenance


def main():
    cache=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/bits-v1/development'
    manifest=s.read(s.HERE/'condition-feature-manifest.json')
    assert s.sha(cache/'groups.json')==manifest['groups_sha256']
    groups=s.read(cache/'groups.json')
    assert s.sha(s.HERE/'condition-features.npz')==s.CONDITION_SHA
    with np.load(s.HERE/'condition-features.npz',allow_pickle=False) as x:
        data=s.Dataset(groups,x['lengths'],x['baseline']);base=sparse.csr_matrix(x['base8'])
    with np.load(s.HERE/'offset-common38.npz',allow_pickle=False) as x:
        centered=x['centered'];available=x['available']
    checks=[];models=0
    for fold in range(5):
        rec=s.read(s.HERE/f'offset-fold-{fold}.json')
        assert s.sha(s.HERE/f'offset-fold-{fold}.npz')==rec['npz_sha256']
        assert s.sha(s.HERE/'offset-common38.npz')==rec['common38']['common_array_sha256']
        with np.load(s.HERE/f'offset-fold-{fold}.npz',allow_pickle=False) as arrays:
            for stage in ('inner','outer'):
                r=rec['stages'][stage];actual=arrays[stage+'_baseline'];expected=np.full(len(actual),np.nan)
                validate_provenance(r['provenance'],set(r['available_training_ids']),set(r['available_external_ids']))
                for p,m in zip(r['provenance'],r['models']):
                    rows=s.row_ids(data,p['predicted_ids'])
                    expected[rows]=m['beta']*data.baseline[rows]+base[rows]@(np.array(m['coefficients'])/np.array(m['scale']))
                    fit=[i for i in p['fit_ids'] if groups[i]['key'] in groups[i]['candidates']]
                    second=np.array([np.asarray(base[data.starts[i]:data.starts[i+1]].power(2).mean(axis=0)).ravel() for i in fit])
                    scale=np.maximum(np.sqrt(np.mean(second,axis=0)),1e-6)
                    np.testing.assert_allclose(scale,m['scale'],rtol=1e-13,atol=1e-13);models+=1
                assert not len(s.row_ids(data,r['fallback_training_ids']+r['fallback_external_ids']))
                np.testing.assert_allclose(expected,actual,equal_nan=True,rtol=0,atol=1e-13)
                assert s.reference.evaluate(data,actual,r['external_ids'])[0]==r['external_rr']
                m=rec['common38']['inner_selected' if stage=='inner' else 'outer_model']
                np.testing.assert_array_equal(s.fit_scale(data,centered,r['training_ids'],available),m['scale'])
                predicted=s.apply_common(data,centered,actual,r['external_ids'],m);rows=s.row_ids(data,r['external_ids'])
                difference=float(np.max(np.abs(predicted[rows]-arrays[stage+'_common_external'][rows])))
                np.testing.assert_allclose(predicted[rows],arrays[stage+'_common_external'][rows],rtol=1e-13,atol=1e-13)
                assert s.reference.evaluate(data,predicted,r['external_ids'])[0]==m['rr']
                checks.append(dict(fold=fold,stage=stage,exact_external_ranks=True,
                    baseline_max_error=float(np.nanmax(abs(expected-actual))),common38_max_error=difference,
                    common38_scores_exact=difference==0,training_only_scales=True))
    summary=s.read(s.HERE/'offset-summary.json');keys=sorted(summary['rr']['baseline']);rng=np.random.default_rng(628431)
    ix=rng.integers(0,len(keys),(2000,len(keys)));comparisons={}
    for a,b in [('baseline','old_baseline'),('common38','baseline'),('common38','old_baseline')]:
        d=np.array([summary['rr'][a][k]-summary['rr'][b][k] for k in keys]);boot=d[ix].mean(axis=1)
        comparisons[a+'_minus_'+b]=dict(mean=float(d.mean()),percentile95=np.quantile(boot,[.025,.975]).tolist(),
            better=int(np.sum(d>0)),worse=int(np.sum(d<0)),tied=int(np.sum(d==0)))
    s.write(s.HERE/'offset-validation.json',dict(baseline_models_replayed=models,stage_checks=checks,
        comparisons=comparisons,bootstrap='2000 paired molecule resamples, seed 628431; opened development only',
        source_sha256=s.sha(__file__),freeze_sha256=s.sha(s.HERE/'offset-freeze.json'),fresh_holdout_sealed=True))
    print(json.dumps(dict(models=models,stages=len(checks),comparisons=comparisons),indent=2))


if __name__=='__main__':main()
