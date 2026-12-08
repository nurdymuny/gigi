"""Independent, read-only opened1280 lineage checks. Never loads raw/full/fresh data.

Outputs are new upstream_* receipts beside this script. No source pipeline loader
or execution entry point is called. Public candidate assets are used only for
candidate rows already present in the admitted opened groups.
"""
import os
os.environ['OMP_NUM_THREADS']='2'
os.environ['OPENBLAS_NUM_THREADS']='2'
os.environ['MKL_NUM_THREADS']='2'
import sys
sys.dont_write_bytecode=True
import argparse, collections, csv, gzip, hashlib, importlib.util, json, re, time, types
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from scipy import sparse

HERE=Path(__file__).resolve().parent
G=HERE.parents[1]
W=G.parent/'voracity-casmi26'
C=Path('C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26')
P=C/'pilot-v1'; D=C/'bits-v1/development'; A=C/'baseline/assets'
F=G/'research/fragment_f3_20261207'; J=G/'research/layered_joint_ranking_20261207'
R='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
checks=collections.Counter(); failures=[]; hashes={}

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(name,obj):
    path=HERE/name
    assert path.name.startswith('upstream_') and not path.exists(), str(path)
    path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def check(name,ok,detail=None):
    checks[name]+=1
    if not bool(ok):failures.append({'check':name,'detail':detail})
def hashed(p,expected=None):
    value=sha(p); hashes[str(p)]=value
    if expected is not None:check('pinned_sha256',value==expected,str(p))
    return value
def allowed():
    reservation=W/'evidence/bit-holdout/reservation.csv'
    assert sha(reservation)==R
    with reservation.open(newline='',encoding='utf-8') as f:reserved={r['official_key'] for r in csv.DictReader(f)}
    with (W/'evidence/fold-holdout/cohort.csv').open(newline='',encoding='utf-8') as f:opened={r['official_key'] for r in csv.DictReader(f)}
    groups=read(P/'groups.json'); keys=[g['key'] for g in groups]
    assert len(keys)==len(set(keys))==1280 and set(keys)==opened and not set(keys)&reserved
    assert read(D/'groups.json')==groups
    identities=pd.read_parquet(P/'spectra.parquet',columns=['official_key'])
    assert set(identities.official_key)<=opened and not set(identities.official_key)&reserved
    return groups,reserved
def source_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def chem_only():return source_module('upstream_audit_chem',A/'casmi26-v3-models/code/casmi/chem.py')
def selected_rows(spectra):
    return {key:frame.sort_values('row_id').groupby('ionization_mode',sort=True).head(8).to_dict('records')
            for key,frame in spectra.groupby('official_key',sort=False)}
def independent_peaks(row):
    mz=np.asarray(row['ms2_mzs'],np.float64); it=np.asarray(row['ms2_normalized_intensities'],np.float64)
    keep=(mz<=row['precursor_mz']+2.)&(mz>0);mz,it=mz[keep],it[keep]
    if not len(mz) or it.max()<=0:return np.zeros(0,np.float32),np.zeros(0,np.float32)
    it=it/it.max();keep=it>=1e-3;mz,it=mz[keep],it[keep]
    if len(mz)>160:
        sel=np.argsort(-it)[:160];mz,it=mz[sel],it[sel]
    order=np.argsort(mz);return mz[order].astype(np.float32),np.sqrt(it[order]).astype(np.float32)
def independent_coverage(masses,peaks,chem):
    ratios=[]
    for mz,it,adduct in peaks:
        if not len(mz):continue
        # This is the public coverage convention, not inferred chemistry.
        sign=chem.ADDUCTS.get(adduct,chem.ADDUCTS['[M+H]+' if adduct.endswith('+') else '[M-H]-'])[3]
        if sign>0:
            deltas=[chem.PROTON]
            for token,delta in [('Na',chem.MASS['Na']-chem.ELECTRON),('K',chem.MASS['K']-chem.ELECTRON),('NH4',chem.MASS['N']+4*chem.MASS['H']-chem.ELECTRON)]:
                if token in adduct:deltas.append(delta)
        else:
            deltas=[-chem.PROTON]
            if 'Cl' in adduct:deltas.append(chem.MASS['Cl']+chem.ELECTRON)
            if 'CH2O2' in adduct or 'HCOO' in adduct:deltas.append(chem.MASS['C']+2*chem.MASS['H']+2*chem.MASS['O']-chem.PROTON)
        mz=np.asarray(mz,float);weights=np.sqrt(np.asarray(it,float));ok=np.zeros(len(mz),bool)
        for delta in deltas:
            for shift in range(-2,3):
                target=mz-delta-shift*chem.MASS['H'];tol=np.maximum(.01,15e-6*mz)
                ix=np.searchsorted(masses,target)
                for step in [0,-1]:
                    jj=ix+step;valid=(jj>=0)&(jj<len(masses))
                    ok[valid]|=np.abs(masses[jj[valid]].astype(float)-target[valid])<=tol[valid]
        if weights.sum()>0:ratios.append(float(weights[ok].sum()/weights.sum()))
    return float(np.float32(np.mean(ratios))) if len(masses) and ratios else 0.

def core():
    began=time.perf_counter();groups,reserved=allowed();manifest=read(D/'manifest.json')
    for name in ['groups.json','layout.npz','base8.npz','view-alignment.json']:hashed(D/name,manifest['files'][name])
    old=read(W/'evidence/fold-holdout/feature-build.json');peak=read(W/'evidence/fold-holdout/peak-overlap-audit.json')
    hashed(P/'groups.json',old['groups_sha256']);hashed(P/'features.npz',old['features_sha256'])
    hashed(P/'spectra.parquet',peak['spectra_sha256']);hashed(P/'fpnet-predictions.npz',manifest['source_logits_sha256'])
    model_inputs=read(C/'baseline/fold-safe/MODEL_INPUTS.json')
    hashed(C/'baseline/fold-safe/fpnet_fold0.pt',model_inputs['checkpoint_sha256'])
    hashed(C/'baseline/fold-safe/fp_bits.npy',model_inputs['fp_bits_sha256'])
    poolroot=A/'casmi26-v2-pool';assets=read(W/'outputs/public-baseline/assets-docs/MANIFEST.json')['files']
    for name in ['pool_meta.parquet','pool_fp.npy','pool_frag_mass.npy','pool_frag_off.npy']:
        hashed(poolroot/name,assets['v2_pool/'+name]['sha256'])
    # Public candidate catalog metadata, no source-label or heldout measurement table.
    pool=pd.read_parquet(poolroot/'pool_meta.parquet',columns=['mass','formula','smiles'])
    allmass=pool.mass.to_numpy(float);check('pool_sorted',np.all(np.diff(allmass)>=0))
    packed=np.load(poolroot/'pool_fp.npy',mmap_mode='r',allow_pickle=False)
    fragmass=np.load(poolroot/'pool_frag_mass.npy',mmap_mode='r',allow_pickle=False)
    fragoff=np.load(poolroot/'pool_frag_off.npy',mmap_mode='r',allow_pickle=False)
    spectra=pd.read_parquet(P/'spectra.parquet');rows=selected_rows(spectra)
    check('unique_source_row_ids',spectra.row_id.is_unique)
    with np.load(P/'fpnet-predictions.npz',allow_pickle=False) as zfile:
        check('prediction_input_hash',zfile['view_hash'].item()==hashes[str(P/'spectra.parquet')]);z=zfile['z'];e=zfile['e']
    layout=np.load(D/'layout.npz',allow_pickle=False);base=sparse.load_npz(D/'base8.npz');alignment=read(D/'view-alignment.json')
    chem=chem_only();start=0;candidate_start=0;max_raw_error=np.zeros(8);max_scaled_error=np.zeros(8);max_base_error=0.;max_baseline_error=0.
    queryrows=[];modes=collections.Counter();adducts=collections.Counter();unknown_modes=0;polarity_mismatches=0;raw_energy_status=collections.Counter()
    view_descriptors=[];candidate_counts=[]
    with np.load(P/'features.npz',allow_pickle=False) as stored:
        for qi,g in enumerate(groups):
            rr=rows.get(g['key'],[]);pids=np.asarray(g['pids'],int);nc=len(pids);ns=len(rr);nm=len({r['ionization_mode'] for r in rr})
            check('candidate_unique',len(g['candidates'])==len(set(g['candidates']))==nc,qi)
            check('candidate_pid_unique',len(set(pids))==nc,qi)
            check('candidate_length',layout['lengths'][qi]==nc,qi)
            check('view_alignment',alignment[qi]['key']==g['key'] and alignment[qi]['start']==start and alignment[qi]['singles']==ns and alignment[qi]['merges']==nm,qi)
            check('selected_spectra_count',g['spectra']==ns,qi)
            for r in rr:
                modes[str(r['ionization_mode'])]+=1;adducts[str(r['adduct'])]+=1
                mode=str(r['ionization_mode']).lower();unknown_modes+=int(mode not in ['positive','pos','1','negative','neg','-1'])
                if r['adduct'] in chem.ADDUCTS:polarity_mismatches+=int((1 if mode in ['positive','pos','1'] else -1)!=chem.ADDUCTS[r['adduct']][3])
                vv=np.asarray([] if r['collision_energy_ev'] is None else r['collision_energy_ev'],float).ravel()
                status='missing' if not len(vv) else 'invalid' if not np.isfinite(vv).all() or (vv<0).any() else 'single' if len(np.unique(vv))==1 else 'mixed'
                raw_energy_status[status]+=1
                view_descriptors.append({'key':g['key'],'kind':'single','row_ids':[int(r['row_id'])]})
            for mode in sorted({r['ionization_mode'] for r in rr}):view_descriptors.append({'key':g['key'],'kind':'merged','mode':str(mode),'row_ids':[int(r['row_id']) for r in rr if r['ionization_mode']==mode]})
            obs=chem.neutral_mass([r['precursor_mz'] for r in rr],[r['adduct'] for r in rr]);finite=obs[np.isfinite(obs)&(obs>0)]
            check('candidate_mass_admitted',all(any(abs(allmass[pid]-m)/m*1e6<=10.0000001 for m in finite) for pid in pids),qi)
            raw=np.zeros((nc,8));fps=np.unpackbits(packed[pids],axis=1)[:,:z.shape[1]].astype(float)
            if nc and ns:
                zz=z[start:start+ns].astype(float);ze=e[start:start+ns].astype(float);zm=z[start+ns:start+ns+nm].astype(float)
                dot=fps@zz.T;raw[:,0]=dot.mean(1);raw[:,1]=dot.max(1);raw[:,2]=dot.min(1);raw[:,3]=(fps@zm.T).mean(1)
                prob=1/(1+np.exp(-np.clip(zz.mean(0),-60,60)));inter=fps@prob
                raw[:,4]=inter/np.maximum(1e-12,fps.sum(1)+prob.sum()-inter)
                peaks=[]
                for r in rr:
                    mz,sqrt=independent_peaks(r);peaks.append((mz,sqrt*sqrt,r['adduct']))
                for ci,pid in enumerate(pids):
                    formula=chem.parse_formula(pool.iloc[pid].formula) or {};counts=np.log1p([formula.get(el,0) for el in ['C','H','N','O','P','S','F','Cl','Br','I']])
                    raw[ci,5]=-np.abs(ze-counts).mean();raw[ci,6]=-np.min(np.abs((allmass[pid]-finite)/finite*1e6))
                    raw[ci,7]=independent_coverage(fragmass[fragoff[pid]:fragoff[pid+1]],peaks,chem)
            expected=stored[f'base_{qi}'];error=np.max(abs(raw-expected),axis=0) if nc else np.zeros(8);max_raw_error=np.maximum(max_raw_error,error)
            check('independent_raw8_reconstruction',np.allclose(raw,expected,rtol=1e-10,atol=1e-8),{'query':qi,'max_error':error.tolist()})
            sd=raw.std(0) if nc else np.ones(8);scaled=(raw-raw.mean(0))/np.where(sd>1e-12,sd,1.) if nc else raw
            x=stored[f'x_{qi}'][:,:8];se=np.max(abs(scaled-x),axis=0) if nc else np.zeros(8);max_scaled_error=np.maximum(max_scaled_error,se)
            check('independent_scaled8_reconstruction',np.allclose(scaled,x,rtol=1e-8,atol=1e-8),{'query':qi,'max_error':se.tolist()})
            actual=base[candidate_start:candidate_start+nc].toarray();max_base_error=max(max_base_error,float(np.max(abs(actual-x))) if nc else 0.)
            check('flattened_base8_row_alignment',np.array_equal(actual,x),qi)
            denom=float(np.std(raw[:,3])) if nc else 1.;denom=denom if denom>1e-12 else 1.
            if nc:max_baseline_error=max(max_baseline_error,float(np.max(abs(raw[:,3]/denom-layout['baseline'][candidate_start:candidate_start+nc]))))
            check('merged_offset_alignment',np.allclose(raw[:,3]/denom,layout['baseline'][candidate_start:candidate_start+nc],rtol=1e-10,atol=1e-9),qi)
            candidate_counts.append(nc);queryrows.append({'index':qi,'key':g['key'],'candidate_start':candidate_start,'candidates':nc,'source_row_ids':[int(r['row_id']) for r in rr],'view_start':start,'singles':ns,'merges':nm})
            candidate_start+=nc;start+=ns+nm
            if (qi+1)%100==0:print(f'upstream base8 {qi+1}/1280 elapsed={time.perf_counter()-began:.1f}',flush=True)
    check('total_views',start==len(z)==len(e));check('total_rows',candidate_start==len(layout['baseline'])==base.shape[0])
    folds=[];outer_seen=set()
    for fi in range(5):
        p=W/f'evidence/ranking-development-v2/fold-{fi}.json';fold=read(p);hashed(p)
        train=set(fold['train']);test=set(fold['test']);inner=set(fold['inner_validation'])
        check('fold_identity_roles',not train&test and inner<=train and not (train|test|inner)&reserved,fi)
        check('fold_unique_outer',not outer_seen&test,fi);outer_seen|=test
        for stage_name in ['inner_stage','outer_stage']:
            st=fold[stage_name];tr=set(st['training_ids']);ex=set(st['external_ids']);oof=set();outside=set()
            check('stage_model_count',len(st['baseline']['models'])==len(st['baseline']['provenance']),[fi,stage_name])
            for model,pr in zip(st['baseline']['models'],st['baseline']['provenance']):
                fit=set(pr['fit_ids']);pred=set(pr['predicted_ids']);target=oof if pr['kind']=='oof' else outside
                check('baseline_model_roles',fit<=tr and not fit&pred and not pred&target,[fi,stage_name]);target|=pred
                check('baseline_tuning_roles',set(pr['tuning_fit'])|set(pr['tuning_validation'])==fit and not set(pr['tuning_fit'])&set(pr['tuning_validation']),[fi,stage_name])
                check('baseline_dimensions',len(model['coefficients'])==len(model['scale'])==8 and np.isfinite(model['coefficients']).all() and np.all(np.asarray(model['scale'])>0),[fi,stage_name])
            check('baseline_coverage',oof==tr and outside==ex,[fi,stage_name])
        folds.append({'fold':fi,'train':len(train),'external':len(test),'inner_validation':len(inner)})
    check('complete_outer_partition',outer_seen=={g['key'] for g in groups})
    binding={'schema':1,'checkpoint_sha256':model_inputs['checkpoint_sha256'],'checkpoint_source':model_inputs['checkpoint_source'],
             'encoder_source_sha256':sha(A/'casmi26-v3-models/code/casmi/fpnet.py'),'preprocessing_builder_sha256':sha(W/'scripts/build_rank_features.py'),
             'spectra_sha256':hashes[str(P/'spectra.parquet')],'prediction_sha256':hashes[str(P/'fpnet-predictions.npz')],
             'view_order_sha256':hashlib.sha256(json.dumps(view_descriptors,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
             'views':start,'logit_shape':list(z.shape),'element_shape':list(e.shape),'scope':'audit-derived current binding, not proof of historical producer execution'}
    write('upstream_cache_binding.json',binding)
    write('upstream_query_alignment.json',queryrows)
    write('upstream_core_receipt.json',{'scope':'opened1280 only; public catalog; fresh exclusion identities only','checks':dict(checks),'failures':failures,'hashes':hashes,
       'counts':{'queries':len(groups),'candidate_rows':candidate_start,'spectra_in_opened_parquet':len(spectra),'selected_spectra':sum(x['singles'] for x in queryrows),'views':start,'truth_absent_queries':sum(g['key'] not in g['candidates'] for g in groups)},
       'max_raw8_error':max_raw_error.tolist(),'max_scaled8_error':max_scaled_error.tolist(),'max_base8_alignment_error':max_base_error,'max_merged_offset_error':max_baseline_error,
       'mode_counts':dict(modes),'adduct_counts':dict(adducts),'unknown_modes':unknown_modes,'polarity_mismatches':polarity_mismatches,'selected_raw_energy_status':dict(raw_energy_status),
       'folds':folds,'elapsed_seconds':time.perf_counter()-began})
    print(json.dumps({'stage':'core','failures':len(failures),'elapsed':time.perf_counter()-began}),flush=True)

def graph_one(args):
    qi,g,old,energy,joint,source_rows=args;local=[]
    def need(ok,name):
        if not bool(ok):local.append(name)
    trace=F/'cache/full/queries'/f'{qi:04d}.jsonl.gz';ep=F/'energy-v2/cache/full/queries'/f'{qi:04d}.npz';jp=J/'local-work/full-v4'/joint['file']
    th=sha(trace);eh=sha(ep);jh=sha(jp)
    need(th==old['trace_sha256'],'original_trace_sha256');need(eh==energy['features_sha256'],'energy_npz_sha256');need(jh==joint['features_sha256'],'joint_npz_sha256')
    need(old['key']==energy['key']==joint['key']==g['key'],'query_key');need(old['candidates']==energy['candidates']==joint['candidates']==len(g['pids']),'candidate_count')
    need(joint['candidate_indices']==list(range(len(g['pids']))),'joint_candidate_order')
    chosen=[source_rows[i] for i in old['common_indices']];ns=len(chosen);statuses=collections.Counter()
    with np.load(ep,allow_pickle=False) as arr:
        need(arr['row_ids'].tolist()==[str(r['row_id']) for r in chosen],'energy_source_row_ids')
        strata=[[str(r[k]) if r[k] is not None and not pd.isna(r[k]) else '' for k in ['adduct','ionization_mode','instrument_type','ingest_lib']] for r in chosen]
        need(arr['strata'].tolist()==strata,'energy_strata');need(arr['source_indices'].tolist()==old['common_indices'],'energy_source_index')
        off=arr['raw_energy_offsets'];ev=arr['raw_energy_values']
        need(len(off)==ns+1 and off[0]==0 and off[-1]==len(ev),'energy_offsets')
        for sj,r in enumerate(chosen):
            raw=np.asarray([] if r['collision_energy_ev'] is None else r['collision_energy_ev'],float).ravel()
            need(np.array_equal(raw,ev[off[sj]:off[sj+1]],equal_nan=True),'raw_energy_roundtrip')
            status='missing' if not len(raw) else 'invalid' if not np.isfinite(raw).all() or (raw<0).any() else 'single_energy' if len(np.unique(raw))==1 else 'mixed_energy'
            statuses[status]+=1;need(arr['energy_status'][sj]==status,'energy_status')
        for method in ['greedy','voracity','milp','no_edges']:need(arr[method].shape==(len(g['pids']),38) and arr[method+'_per_spectrum'].shape==(len(g['pids']),ns,12),'energy_shape_'+method)
    with np.load(jp,allow_pickle=False) as arr:
        for name in arr.files:need(arr[name].shape==(len(g['pids']),),'joint_shape_'+name)
        need(joint['joint_available']==bool(ns>0 and joint['pair_count']>0 and arr['certified'].all()),'joint_mask')
    sequence=hashlib.sha256();cells=0;all_prepared=True
    with gzip.open(trace,'rt',encoding='utf-8') as stream:
        head=json.loads(next(stream));need(head['index']==qi and head['key']==g['key'],'header_identity');need(head['pids']==g['pids'],'header_pids')
        need(head['row_ids']==[str(r['row_id']) for r in chosen],'header_row_ids');need(head['source_indices']==old['common_indices'],'header_source_index')
        need(head['strata']==strata,'header_strata')
        for peak,r in zip(head['spectra'],chosen):
            mz,root=independent_peaks(r);all_prepared&=bool(np.array_equal(peak['mz'],mz) and np.array_equal(peak['intensity'],root*root))
        need(all_prepared,'independent_peak_preparation')
        for ci,pid in enumerate(g['pids']):
            for si in old['common_indices']:
                # Parse every cell identity/digest; do not claim scientific objective recomputation here.
                line=next(stream,None)
                if line is None:local.append('missing_graph_cell');break
                cell=json.loads(line);cells+=1
                need((cell['candidate_index'],cell['pid'],cell['source_index'])==(ci,pid,si),'graph_cell_alignment')
                sequence.update(cell['graph_sha256'].encode())
        need(not any(line.strip() for line in stream),'no_extra_graph_cells')
    need(cells==old['graphs_scored']==len(g['pids'])*ns,'graph_count');need(sequence.hexdigest()==old['graph_sequence_sha256'],'graph_sequence')
    return {'index':qi,'failures':local,'graphs':cells,'spectra':ns,'energy_status':dict(statuses),'trace_sha256':th,'energy_sha256':eh,'joint_sha256':jh,'trace_bytes':trace.stat().st_size}

def graphs():
    began=time.perf_counter();groups,_=allowed();spectra=pd.read_parquet(P/'spectra.parquet');source=selected_rows(spectra)
    original=read(F/'full-census.json')['records'];energy=read(F/'energy-v2/full-census.json')['records'];joint=read(J/'local-work/full-v4/census.json')['records']
    tasks=[(qi,g,original[qi],energy[qi],joint[qi],source.get(g['key'],[])) for qi,g in enumerate(groups)];records=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for r in pool.map(graph_one,tasks):
            records.append(r)
            if len(records)%100==0:print(f'upstream graphs {len(records)}/1280 elapsed={time.perf_counter()-began:.1f}',flush=True)
    reasons=collections.Counter();affected=collections.Counter();oldf2=read(W/'evidence/fragment-f2/common-spectrum-census.json')
    for r in oldf2['records']:
        reasons.update(r['reasons'].values());affected.update(set(r['reasons'].values()))
    status=collections.Counter()
    for r in records:status.update(r['energy_status'])
    write('upstream_graph_alignment.json',{'records':records,'queries':len(records),'graph_cells':sum(r['graphs'] for r in records),
       'common_spectra':sum(r['spectra'] for r in records),'trace_bytes':sum(r['trace_bytes'] for r in records),'failed_queries':sum(bool(r['failures']) for r in records),
       'original_refusal_spectrum_counts':dict(reasons),'original_refusal_query_counts':dict(affected),'energy_status':dict(status),
       'elapsed_seconds':time.perf_counter()-began,'scope':'all graph file hashes and cell identities checked; scientific graph score recomputation delegated separately; opened data only'})
    print(json.dumps({'stage':'graphs','failures':sum(bool(r['failures']) for r in records),'elapsed':time.perf_counter()-began}),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['core','graphs']);args=p.parse_args()
    (core if args.stage=='core' else graphs)()
