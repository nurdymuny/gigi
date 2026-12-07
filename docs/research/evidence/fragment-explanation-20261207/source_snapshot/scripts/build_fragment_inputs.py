"""F0 replay on the previously opened cohort; never loads raw training/test data.

The source generator mass census is full-cohort. Atom/cut graph feasibility is
reported separately for the label-blind F1 sample, not extrapolated to all pairs.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import argparse,hashlib,json,sys,time
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.build_rank_features import CACHE,POOL,OUT as PILOT,load_upstream,sha
from casmi.fragment_graph import require_opened,coverage,match_mask,baseline_rows
OUT=ROOT/'evidence/fragment-explanation'
LOCAL=CACHE/'fragment-explanation-v1'
RESERVATION='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'


def load_opened():
    reservation=ROOT/'evidence/bit-holdout/reservation.csv'
    if sha(reservation)!=RESERVATION:raise ValueError('sealed reservation changed')
    groups=json.loads((PILOT/'groups.json').read_text())
    cohort=set(pd.read_csv(ROOT/'evidence/fold-holdout/cohort.csv').official_key)
    fresh=set(pd.read_csv(reservation).official_key)
    requested={g['key'] for g in groups};require_opened(cohort,fresh,requested)
    # Read identity column and reject before loading any spectrum arrays.
    identities=pd.read_parquet(PILOT/'spectra.parquet',columns=['official_key'])
    require_opened(requested,fresh,identities.official_key)
    spectra=pd.read_parquet(PILOT/'spectra.parquet')
    chem,fpnet,_,frag=load_upstream()
    pool=pd.read_parquet(POOL/'pool_meta.parquet')
    masses=np.load(POOL/'pool_frag_mass.npy',mmap_mode='r');offset=np.load(POOL/'pool_frag_off.npy',mmap_mode='r')
    sources={str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p):sha(p) for p in
             [reservation,PILOT/'groups.json',PILOT/'spectra.parquet',PILOT/'features.npz',POOL/'pool_meta.parquet',POOL/'pool_frag_mass.npy',POOL/'pool_frag_off.npy']}
    return groups,spectra,pool,masses,offset,chem,fpnet,frag,sources


def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def run():
    start=time.perf_counter();OUT.mkdir(exist_ok=True,parents=True);LOCAL.mkdir(exist_ok=True,parents=True)
    groups,spectra,pool,masses,offset,chem,fpnet,frag,sources=load_opened()
    write(OUT/'input-manifest.json',dict(sources=sources,cohort=len(groups),spectra=len(spectra),
        candidates=sum(len(g['pids']) for g in groups),reservation_sha256=RESERVATION,
        label_use='identity joins only; no rank outcomes',fresh_measurements_loaded=False,
        config=dict(kappas=[.25,.5,1.],lambda_m=.5,seed=2026120701,graph_sample=200,work_limit=100000)))
    pids=sorted({pid for g in groups for pid in g['pids']});bad=[];complete=0
    # Hash-keyed resume receipts bind every source and the generator source.
    fingerprint=hashlib.sha256(json.dumps(sources,sort_keys=True).encode()).hexdigest()
    resume=LOCAL/'mass-parity.json';prior=json.loads(resume.read_text()) if resume.exists() else {}
    if prior and prior.get('input_hash')!=fingerprint:raise ValueError('mass census resume inputs changed')
    done=set(prior.get('checked',[]));bad=list(prior.get('mismatches',[]))
    for index,pid in enumerate(pids):
        if pid not in done:
            # max_out+1 detects the silent cap; these exact cached conventions
            # are separately checked against atom/cut provenance on every F1 graph.
            raw=frag.mol_graph(pool.iloc[pid].smiles)
            cached=masses[offset[pid]:offset[pid+1]]
            regen=frag.fragments_for_smiles(pool.iloc[pid].smiles,max_out=200001).astype(masses.dtype)
            if not np.array_equal(cached,regen):
                bad.append(dict(pid=int(pid),cached_count=len(cached),regenerated_count=len(regen)))
            done.add(pid)
        if (index+1)%2000==0:
            write(resume,dict(input_hash=fingerprint,checked=sorted(done),mismatches=bad))
            print(f'mass parity {index+1}/{len(pids)}; mismatches={len(bad)}',flush=True)
    write(resume,dict(input_hash=fingerprint,checked=sorted(done),mismatches=bad))
    write(OUT/'mass-parity.json',dict(checked=len(done),mismatches=bad,input_hash=fingerprint,seconds=time.perf_counter()-start))
    # Any mismatch blocks refined graph claims. Coverage replay still reports
    # the original baseline independently, without inventing provenance.
    features=np.load(PILOT/'features.npz');rows={k:baseline_rows(v) for k,v in spectra.groupby('official_key',sort=False)}
    replay=LOCAL/'coverage-replay.json';prior=json.loads(replay.read_text()) if replay.exists() else {}
    if prior and prior.get('input_hash')!=fingerprint:raise ValueError('coverage resume inputs changed')
    receipts=list(prior.get('queries',[]));finished={r['index'] for r in receipts}
    for qi,g in enumerate(groups):
        if qi in finished:continue
        peaks=[];invalid=0
        if len(rows.get(g['key'],[]))!=g['spectra']:raise ValueError('baseline spectrum selection/count mismatch')
        for r in rows.get(g['key'],[]):
            mz=np.asarray(r['ms2_mzs']);intensity=np.asarray(r['ms2_normalized_intensities'])
            if not np.isfinite(r['precursor_mz']) or r['precursor_mz']<=0 or not np.isfinite(mz).all() or not np.isfinite(intensity).all() or np.any(intensity<0):invalid+=1
            pm,pi=fpnet.prep_peaks(mz,intensity,r['precursor_mz']);peaks.append((pm,pi*pi,r['adduct']))
        discrepancies=[];mask_checks=0;max_error=0.
        for j,pid in enumerate(g['pids']):
            cached=masses[offset[pid]:offset[pid+1]]
            value,masks=coverage(cached,peaks,frag)
            expected=float(features[f'base_{qi}'][j,7]);err=abs(value-expected);max_error=max(max_error,err)
            if err>5e-7:discrepancies.append(dict(pid=int(pid),kind='stored_coverage',error=err))
            for (mz,it,adduct),mask in zip(peaks,masks):
                official=np.zeros(len(mz),bool)
                for delta in frag.ion_deltas(adduct):
                    official|=frag.explain_peaks(cached,np.asarray(mz,float),np.sqrt(np.asarray(it,float)),delta,2,.01,15.)
                mask_checks+=1
                if not np.array_equal(mask,official):discrepancies.append(dict(pid=int(pid),kind='match_mask'))
        receipts.append(dict(index=qi,candidates=len(g['pids']),spectra=len(peaks),mask_checks=mask_checks,
                             max_coverage_error=max_error,invalid_spectra=invalid,discrepancies=discrepancies))
        if (qi+1)%20==0:
            write(replay,dict(input_hash=fingerprint,queries=receipts));print(f'coverage replay {qi+1}/{len(groups)}',flush=True)
    write(replay,dict(input_hash=fingerprint,queries=receipts))
    errors=[e for r in receipts for e in r['discrepancies']]
    report=dict(stage='F0 baseline parity',complete=len(receipts)==len(groups),
        mass_candidates_checked=len(done),mass_mismatches=bad,queries=len(receipts),
        candidate_entries=sum(r['candidates'] for r in receipts),candidate_spectra=sum(r['mask_checks'] for r in receipts),
        max_coverage_error=max(r['max_coverage_error'] for r in receipts),discrepancies=errors,
        invalid_spectra=sum(r['invalid_spectra'] for r in receipts),
        baseline_parity_passed=not bad and not errors,seconds=time.perf_counter()-start,
        graph_feasibility='separate label-blind sample; full population graph census not yet performed',
        fresh_measurements_loaded=False,reservation_sha256=sha(ROOT/'evidence/bit-holdout/reservation.csv'))
    write(OUT/'f0-parity.json',report);print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':run()
