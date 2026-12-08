"""Correct array-valued collision energies without rerunning any assignment search.

The original solver bank remains immutable. New artifacts retain raw energy
vectors and reuse byte-identical per-spectrum solver measurements.
"""
import os
os.environ['OMP_NUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
import argparse,hashlib,json,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
WORK=Path('C:/Users/nurdm/OneDrive/Documents/voracity-casmi26')
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26'
sys.path.insert(0,str(WORK));sys.path.insert(0,str(HERE))
import numpy as np
import pandas as pd
from casmi.fragment_graph import require_opened,baseline_rows
import features_v2
from features import B1_RICH_INDICES
METHODS=('greedy','voracity','milp','no_edges')
RESERVATION='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def read(path):return json.loads(Path(path).read_text())


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8');os.replace(tmp,path)


def metadata_value(value):
    if value is None:return ''
    if pd.isna(value):return ''
    return str(value)


def metadata_only():
    reservation=WORK/'evidence/bit-holdout/reservation.csv'
    if sha(reservation)!=RESERVATION:raise AssertionError('holdout seal changed')
    fresh=set(pd.read_csv(reservation).official_key)
    pilot=CACHE/'pilot-v1';groups=read(pilot/'groups.json');requested={g['key'] for g in groups}
    cohort=set(pd.read_csv(WORK/'evidence/fold-holdout/cohort.csv').official_key)
    require_opened(cohort,fresh,requested)
    ids=pd.read_parquet(pilot/'spectra.parquet',columns=['official_key'])
    require_opened(requested,fresh,ids.official_key)
    columns=['official_key','row_id','collision_energy_ev','adduct','ionization_mode','instrument_type','ingest_lib']
    metadata=pd.read_parquet(pilot/'spectra.parquet',columns=columns)
    rows={key:baseline_rows(frame) for key,frame in metadata.groupby('official_key',sort=False)}
    return groups,rows


def verify_controls():
    path=HERE/'feature-controls-v2.json';record=read(path)
    if not record.get('baseline_pass') or not record.get('restored_pass'):raise AssertionError('v2 intact/restored tests missing')
    if not record.get('mutants') or not all(r.get('killed') for r in record['mutants'].values()):raise AssertionError('v2 source controls did not all fail')
    for name,digest in record['sources'].items():
        if sha(HERE/name)!=digest:raise AssertionError('stale v2 controls: '+name)
    return sha(path)


def raw_energy_pack(raw_values):
    decoded=[features_v2.decode_energy(value) for value in raw_values]
    vectors=[np.asarray(record['raw_values'],float).reshape(-1) for record in decoded]
    offsets=np.r_[0,np.cumsum([len(v) for v in vectors])].astype(np.int64)
    flattened=np.concatenate(vectors) if vectors else np.empty(0,float)
    return decoded,flattened,offsets


def run(source_mode,output):
    start=time.perf_counter();controls_sha=verify_controls()
    oldfreeze=read(HERE/(source_mode+'-feature-freeze.json'))
    census=read(HERE/(source_mode+'-census.json'))
    if census['feature_freeze_sha256']!=sha(HERE/(source_mode+'-feature-freeze.json')):raise AssertionError('source census freeze mismatch')
    f2freeze=read(WORK/'evidence/fragment-f2/feature-freeze.json')
    if oldfreeze['inputs']!=f2freeze['inputs']:raise AssertionError('opened inputs changed from F2')
    for name,digest in oldfreeze['inputs'].items():
        path=Path(name) if Path(name).is_absolute() else WORK/name
        if sha(path)!=digest:raise AssertionError('opened source bytes changed: '+name)
    for name,digest in oldfreeze['source_files'].items():
        if sha(HERE/name)!=digest:raise AssertionError('original replay source changed: '+name)
    groups,rows=metadata_only()
    names=['reaggregate.py','features_v2.py','test_features_v2.py','controls_v2.py','ENERGY_AMENDMENT.md']
    source_files={**oldfreeze['source_files'],**{name:sha(HERE/name) for name in names}}
    newfreeze=dict(mode=source_mode,kappa=.5,methods=list(METHODS),schema=2,source_files=source_files,
                   inputs=oldfreeze['inputs'],reservation_sha256=RESERVATION,
                   original_solver_freeze_sha256=sha(HERE/(source_mode+'-feature-freeze.json')),
                   original_solver_census_sha256=sha(HERE/(source_mode+'-census.json')),
                   energy_control_sha256=controls_sha,
                   correction='array-valued energies retained; single distinct finite nonnegative energy only; strict known strata; no solver recomputation',
                   no_ranking_outcomes_used=True)
    output=Path(output);freeze_path=output/'full-feature-freeze.json'
    if freeze_path.exists():
        if read(freeze_path)!=newfreeze:raise AssertionError('v2 aggregate freeze changed')
    else:write(freeze_path,newfreeze)
    frozen=sha(freeze_path);records=[];status_counts={};eligible_queries=0;known_spectra=0;used_spectra=0
    for old in census['records']:
        qi=old['index'];group=groups[qi]
        if group['key']!=old['key']:raise AssertionError('cohort identity join changed')
        original=HERE/'cache'/source_mode/'queries'/f'{qi:04d}.npz'
        if sha(original)!=old['features_sha256']:raise AssertionError('solver bank bytes changed')
        source_rows=rows.get(group['key'],[])
        if len(source_rows)!=old['source_spectra']:raise AssertionError('source view selection changed')
        chosen=[source_rows[si] for si in old['common_indices']]
        raw_energies=[row['collision_energy_ev'] for row in chosen]
        expected_row_ids=np.array([metadata_value(row['row_id']) for row in chosen],dtype=str)
        expected_strata=np.array([tuple(metadata_value(row[name]) for name in ('adduct','ionization_mode','instrument_type','ingest_lib')) for row in chosen],dtype=str).reshape(len(chosen),4)
        decoded,raw_flat,raw_offsets=raw_energy_pack(raw_energies)
        for record in decoded:status_counts[record['status']]=status_counts.get(record['status'],0)+1
        values={}
        with np.load(original,allow_pickle=False) as source:
            np.testing.assert_array_equal(source['row_ids'],expected_row_ids)
            np.testing.assert_array_equal(source['strata'],expected_strata)
            np.testing.assert_array_equal(source['source_indices'],np.asarray(old['common_indices']))
            for method in METHODS:
                values[method+'_per_spectrum']=source[method+'_per_spectrum']
                values[method+'_mean']=source[method+'_mean']
                matrix=np.array([features_v2.aggregate(row,raw_energies,expected_strata.tolist()) for row in values[method+'_per_spectrum']])
                if not len(matrix):matrix=np.empty((0,38),float)
                np.testing.assert_allclose(matrix[:,:24],source[method][:,:24],rtol=1e-12,atol=1e-12)
                np.testing.assert_allclose(matrix[:,:8],source[method+'_mean'],rtol=1e-11,atol=1e-11)
                values[method]=matrix
            values['b1']=values['greedy'][:,B1_RICH_INDICES]
            values['b1_mean']=values['greedy_mean'][:,:4]
            for method in METHODS:np.testing.assert_allclose(values[method][:,B1_RICH_INDICES],values['b1'],rtol=1e-12,atol=1e-12)
            values.update(row_ids=source['row_ids'],strata=source['strata'],source_indices=source['source_indices'],
                          energies=np.asarray([record['scalar'] for record in decoded],float),
                          energy_status=np.asarray([record['status'] for record in decoded],dtype=str),
                          energy_input_type=np.asarray([record['input_type'] for record in decoded],dtype=str),
                          raw_energy_values=raw_flat,raw_energy_offsets=raw_offsets)
        diagnostic=features_v2.energy_diagnostics(raw_energies,expected_strata.tolist())
        known_spectra+=int(np.sum(diagnostic['known']));used_spectra+=int(np.sum(diagnostic['used']))
        eligible_queries+=int(np.any(diagnostic['used']))
        destination=output/'cache/full/queries'/f'{qi:04d}.npz';destination.parent.mkdir(parents=True,exist_ok=True)
        tmp=destination.with_name(destination.name+'.tmp')
        with tmp.open('wb') as stream:np.savez_compressed(stream,**values)
        os.replace(tmp,destination)
        record={**old,'features_sha256':sha(destination),'feature_freeze_sha256':frozen,
                'original_solver_features_sha256':old['features_sha256'],
                'original_solver_trace_path':str((HERE/'cache'/source_mode/'queries'/f'{qi:04d}.jsonl.gz').resolve()),
                'original_solver_freeze_sha256':old['feature_freeze_sha256'],
                'energy_known_spectra':int(np.sum(diagnostic['known'])),
                'energy_slope_used_spectra':int(np.sum(diagnostic['used']))}
        write(destination.with_suffix('.json'),record);records.append(record)
        if len(records)%100==0:print(f'F3 energy-v2 reaggregate {len(records)}/{census["queries"]}',flush=True)
    result={**census,'mode':source_mode,'feature_freeze_sha256':frozen,'records':records,
            'original_solver_census_sha256':sha(HERE/(source_mode+'-census.json')),
            'energy_status_counts':status_counts,'energy_known_spectra':known_spectra,
            'energy_slope_used_spectra':used_spectra,'energy_slope_eligible_queries':eligible_queries,
            'reaggregation_seconds':time.perf_counter()-start,'holdout_sealed':True,
            'source_freeze_path':'full-feature-freeze.json','solver_recomputed':False}
    write(output/'full-census.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--source-mode',choices=('smoke','full'),default='full')
    parser.add_argument('--output',type=Path,default=HERE/'energy-v2')
    args=parser.parse_args();run(args.source_mode,args.output.resolve())
