"""Independently check corrected energy metadata and untouched solver evidence."""
import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
import argparse,hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import numpy as np
from audit_bank import independent_summary
from reaggregate import metadata_only,sha,read,WORK,CACHE,METHODS,metadata_value


def main(bank):
    bank=Path(bank);census=read(bank/'full-census.json');freeze=read(bank/'full-feature-freeze.json')
    mode=census['mode'];oldcensus=read(HERE/(mode+'-census.json'))
    if len(census['records'])!=census['queries'] or len(oldcensus['records'])!=oldcensus['queries'] or census['queries']!=oldcensus['queries']:
        raise AssertionError('v2/source record count mismatch; no truncated zip audit allowed')
    if census['feature_freeze_sha256']!=sha(bank/'full-feature-freeze.json'):raise AssertionError('v2 freeze mismatch')
    if census['original_solver_census_sha256']!=sha(HERE/(mode+'-census.json')):raise AssertionError('source census mismatch')
    for name,digest in freeze['source_files'].items():
        if sha(HERE/name)!=digest:raise AssertionError('frozen v2 source changed: '+name)
    groups,metadata=metadata_only();vectors=0;known=used=eligible=unknown_used=0;max_error=0.;status_counts={}
    raw_roundtrips=0;method_array_roundtrips=0
    for position,(old,new) in enumerate(zip(oldcensus['records'],census['records'])):
        qi=old['index']
        if qi!=position:raise AssertionError('source records are not complete and in order')
        if new['index']!=qi or new['key']!=old['key'] or new['common_indices']!=old['common_indices']:raise AssertionError('v2 population changed')
        path=bank/'cache/full/queries'/f'{qi:04d}.npz';original=HERE/'cache'/mode/'queries'/f'{qi:04d}.npz'
        if sha(path)!=new['features_sha256'] or sha(original)!=old['features_sha256']:raise AssertionError('feature bytes changed')
        rows=metadata.get(groups[qi]['key'],[]);source=[rows[si] for si in old['common_indices']]
        with np.load(path,allow_pickle=False) as values,np.load(original,allow_pickle=False) as prior:
            strata=values['strata']
            np.testing.assert_array_equal(values['row_ids'],[metadata_value(row['row_id']) for row in source])
            scalar=[];complete=[]
            for j,row in enumerate(source):
                raw=np.asarray([] if row['collision_energy_ev'] is None else row['collision_energy_ev'],float).reshape(-1)
                segment=values['raw_energy_values'][values['raw_energy_offsets'][j]:values['raw_energy_offsets'][j+1]]
                np.testing.assert_array_equal(segment,raw);raw_roundtrips+=1
                finite=bool(len(raw) and np.isfinite(raw).all() and np.all(raw>=0))
                measured=float(raw[0]) if finite and np.all(raw==raw[0]) else np.nan
                scalar.append(measured)
                # Conservative comparison with a local, explicit metadata rule.
                bad={'','unknown','<unknown>','none','null','nan','na','n/a','<na>','unspecified','not available'}
                complete.append(all(str(v).strip().casefold() not in bad for v in strata[j]))
                status='missing' if not len(raw) else 'invalid' if not finite else 'single_energy' if np.isfinite(measured) else 'mixed_energy'
                if status!=values['energy_status'][j]:raise AssertionError('raw energy status mismatch')
                status_counts[status]=status_counts.get(status,0)+1
            scalar=np.asarray(scalar,float);complete=np.asarray(complete,bool)
            np.testing.assert_array_equal(values['energies'],scalar)
            strict=np.where(complete,scalar,np.nan)
            for method in METHODS:
                per_spectrum=values[method+'_per_spectrum'];rich=values[method]
                np.testing.assert_array_equal(per_spectrum,prior[method+'_per_spectrum']);method_array_roundtrips+=1
                np.testing.assert_array_equal(values[method+'_mean'],prior[method+'_mean'])
                np.testing.assert_array_equal(rich[:,:24],prior[method][:,:24])
                for ci,row in enumerate(per_spectrum):
                    expected,stats=independent_summary(row,strict,strata)
                    expected[36]=float(np.isfinite(scalar).mean()) if len(scalar) else 0.
                    np.testing.assert_allclose(rich[ci],expected,rtol=1e-10,atol=1e-10)
                    max_error=max(max_error,float(np.max(np.abs(rich[ci]-expected))));vectors+=1
                    if method=='greedy' and ci==0:
                        known+=int(np.isfinite(scalar).sum());used+=stats['used'];eligible+=int(stats['used']>0);unknown_used+=stats['used_unknown']
    if unknown_used:raise AssertionError('unknown condition contributes an energy slope')
    if known!=census['energy_known_spectra'] or used!=census['energy_slope_used_spectra'] or eligible!=census['energy_slope_eligible_queries']:raise AssertionError('energy census mismatch')
    if mode=='full':
        if census['queries']!=1280 or raw_roundtrips!=3951 or known!=2542 or used!=2458 or eligible!=734:raise AssertionError('declared full metadata census changed')
    report=dict(mode=mode,queries=census['queries'],raw_energy_vector_roundtrips=raw_roundtrips,
                unchanged_per_spectrum_arrays=method_array_roundtrips,independent_rich_vector_reconstructions=vectors,
                energy_known_spectra=known,energy_slope_used_spectra=used,energy_slope_eligible_queries=eligible,
                unknown_stratum_slope_samples=unknown_used,energy_status_counts=status_counts,
                max_independent_reconstruction_error=max_error,holdout_sealed=True,no_ranking_fit=True,
                freeze_sha256=sha(bank/'full-feature-freeze.json'),census_sha256=sha(bank/'full-census.json'),
                source_script_sha256=sha(Path(__file__)))
    (bank/'energy-audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--bank',type=Path,default=HERE/'energy-v2')
    args=parser.parse_args();main(args.bank.resolve())
