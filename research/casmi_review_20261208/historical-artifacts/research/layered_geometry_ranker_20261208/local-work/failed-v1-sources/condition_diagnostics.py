"""Independent condition/identity checks and descriptive change census, no ranking."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='2'
from pathlib import Path
import collections
import hashlib
import json
import numpy as np
import pandas as pd
from scipy import sparse
from condition_views import admission,HERE,P,D,read,sha,public_modules


def main():
    groups=admission();plan=read(HERE/'condition-view-plan.json');manifest=read(HERE/'condition-feature-manifest.json')
    assert sha(HERE/'condition-features.npz')==manifest['feature_sha256']
    frame=pd.read_parquet(P/'spectra.parquet');by_id={int(r['row_id']):r for r in frame.to_dict('records')}
    chem=public_modules()['chem'];rejected=[];merge_rows=0;states=collections.Counter();unknowns=0;changes=[]
    mode={'positive':1,'pos':1,'1':1,'negative':-1,'neg':-1,'-1':-1}
    for g,q in zip(groups,plan['queries']):
        assert g['key']==q['key']
        selected=set(q['selected_row_ids']);kept=[i for v in q['singles'] for i in v['row_ids']];bad=[v['row_id'] for v in q['rejected']]
        assert not set(kept)&set(bad) and set(kept)|set(bad)==selected and len(kept)==len(set(kept))
        for i in kept:
            r=by_id[i];assert r['official_key']==g['key']
            assert mode[str(r['ionization_mode']).strip().casefold()]==chem.ADDUCTS[str(r['adduct']).strip()][3]
        for v in q['singles']:
            states[v['condition']['energy_state']]+=1
            unknowns+=int(v['condition']['instrument'] is None or v['condition']['source'] is None)
        for merge in q['merges']:
            rr=[by_id[i] for i in merge['row_ids']];assert len(rr)>1 and set(merge['row_ids'])<=set(kept)
            for field in ('adduct','ionization_mode','instrument_type','ingest_lib'):
                vals={str(r[field]).strip().casefold() for r in rr}
                assert len(vals)==1 and not vals&{'','unknown','<unknown>','none','nan','n/a','null','<na>'},(g['key'],field)
            energies=[np.asarray(r['collision_energy_ev'],float).ravel() for r in rr]
            assert all(len(x)>0 and np.isfinite(x).all() and (x>=0).all() for x in energies)
            assert len(np.unique(np.concatenate(energies)))==1
            precursors=[float(r['precursor_mz']) for r in rr]
            assert max(precursors)-min(precursors)<=min(precursors)*1e-5
            merge_rows+=len(rr)
        rejected.extend(dict(key=g['key'],**v) for v in q['rejected'])
    assert {x['row_id'] for x in rejected}=={1489290,2335962,2335963,2335964,2335965,1551566,1551567,1551568}
    with np.load(HERE/'condition-features.npz',allow_pickle=False) as f:
        raw=f['raw8'];base=f['base8'];baseline=f['baseline'];lengths=f['lengths'];available=f['available']
    oldbase=sparse.load_npz(D/'base8.npz').toarray()
    with np.load(D/'layout.npz',allow_pickle=False) as old:oldoffset=old['baseline'];assert np.array_equal(lengths,old['lengths'])
    starts=np.r_[0,np.cumsum(lengths)];maximum=np.max(np.abs(base-oldbase),axis=0)
    for qi,g in enumerate(groups):
        a,b=starts[qi:qi+2];rows=raw[a:b]
        if b>a:
            scale=rows.std(0);expected=(rows-rows.mean(0))/np.where(scale>1e-12,scale,1.)
            np.testing.assert_array_equal(base[a:b],expected)
            denom=float(rows[:,3].std());denom=denom if denom>1e-12 else 1.
            np.testing.assert_array_equal(baseline[a:b],rows[:,3]/denom)
        assert bool(available[qi])==bool(plan['queries'][qi]['singles'])
        changes.append(dict(index=qi,key=g['key'],candidates=int(b-a),available=bool(available[qi]),
            max_feature_change=float(np.max(abs(base[a:b]-oldbase[a:b]))) if b>a else 0.,
            max_merged_offset_change=float(np.max(abs(baseline[a:b]-oldoffset[a:b]))) if b>a else 0.))
    record=dict(pass_all=True,scope='all opened conditions and candidate layouts; no ranking or fresh labels',counts=plan['counts'],
        safe_merge_rows=merge_rows,energy_states=dict(states),unknown_instrument_or_source_single_views=unknowns,rejected=rejected,
        changed_feature_queries=sum(x['max_feature_change']>1e-10 for x in changes),max_standardized_feature_changes=maximum.tolist(),
        queries=changes,source_sha256={n:sha(HERE/n) for n in ('condition_views.py','condition_diagnostics.py')},
        manifest_sha256=sha(HERE/'condition-feature-manifest.json'),fresh_holdout_sealed=True,
        interpretation='Input/encoding changes only. No claim of improved rank; downstream heads must be fit on training folds.')
    (HERE/'condition-diagnostics.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in record.items() if k not in ('queries','rejected')},indent=2))

if __name__=='__main__':main()
