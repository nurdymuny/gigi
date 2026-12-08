"""Opened-only condition-safe FPNet views and aligned candidate evidence.

No raw extraction, candidate generation, training or holdout measurement path.
Mixed or missing energies are retained as metadata and never supplied as a mean.
"""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='2'
import argparse
import collections
import csv
import hashlib
import importlib
import json
from pathlib import Path
import sys
import time
import types
import numpy as np

HERE=Path(__file__).resolve().parent
G=HERE.parents[1];W=G.parent/'voracity-casmi26'
C=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26'
P=C/'pilot-v1';D=C/'bits-v1/development';A=C/'baseline/assets'
AUDIT=G/'research/casmi_pipeline_audit_20261208'
RESERVATION='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
GROUPS='26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022'
SPECTRA='35c97b3840c0361886d86c59b4665aeb74e0be8926265ed252a1642d06df5d88'
UNKNOWN={'','unknown','<unknown>','none','null','nan','na','n/a','<na>','unspecified','not available'}
CONFIG={'schema':1,'selected_rows':'original first8 per literal mode by row_id before condition checks',
 'precursor_merge_ppm':10.,'merge_conditions':['adduct','mode','charge','instrument','source','exact_scalar_energy'],
 'mixed_missing_energy':'retain raw; ce_known=0; no merge','unknown_stratum':'single only',
 'contradictions':'exclude row with named reason; retain query/candidate universe',
 'pool':'one merged replica per known condition cluster; all unmerged singles remain',
 'inference_batch':16,'seed':628431}

def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def write(name,value):
    assert name.startswith('condition-')
    (HERE/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def known_label(value):
    label=str(value).strip().casefold() if value is not None else ''
    return None if label in UNKNOWN else label

def validate_condition(row,adduct_table):
    adduct=str(row.get('adduct','')).strip(); mode=known_label(row.get('ionization_mode'))
    mode={'positive':1,'pos':1,'1':1,'negative':-1,'neg':-1,'-1':-1}.get(mode)
    reasons=[];entry=adduct_table.get(adduct);charge=None
    if entry is None:reasons.append('unknown_adduct')
    else:
        charge=int(entry[1])
        if mode is not None and mode!=entry[3]:reasons.append('polarity_adduct_conflict')
        explicit=row.get('charge',row.get('precursor_charge'))
        if explicit is not None:
            try:
                v=float(explicit)
                if not np.isfinite(v) or abs(v)!=charge or (v<0 and entry[3]>0):reasons.append('charge_adduct_conflict')
            except (TypeError,ValueError):reasons.append('invalid_charge')
    if mode is None:reasons.append('unknown_mode')
    try:precursor=float(row.get('precursor_mz'))
    except (TypeError,ValueError):precursor=float('nan')
    if not np.isfinite(precursor) or precursor<=0:reasons.append('invalid_precursor')
    try:values=np.asarray([] if row.get('collision_energy_ev') is None else row['collision_energy_ev'],dtype=float).ravel()
    except (TypeError,ValueError):values=np.array([np.nan])
    state='missing' if not len(values) else 'invalid' if not np.isfinite(values).all() or (values<0).any() else 'known' if len(np.unique(values))==1 else 'mixed'
    energy=float(values[0]) if state=='known' else None
    if state=='invalid':reasons.append('invalid_energy')
    raw_energy=[float(v) if np.isfinite(v) else str(v) for v in values]
    return dict(valid=not reasons,reasons=reasons,adduct=adduct,mode=mode,charge=charge,
        precursor=precursor if np.isfinite(precursor) else None,
        instrument=known_label(row.get('instrument_type')),source=known_label(row.get('ingest_lib')),
        energy_state=state,energy=energy,raw_energy=raw_energy)

def model_metadata(condition):
    return dict(ce=float(condition['energy']) if condition['energy_state']=='known' else 0.,
                ce_known=float(condition['energy_state']=='known'),mode=float(condition['mode']))

def merge_key(condition):
    if condition['instrument'] is None or condition['source'] is None or condition['energy_state']!='known':return None
    return tuple(condition[k] for k in ('adduct','mode','charge','instrument','source','energy'))

def plan_views(rows,adduct_table):
    singles=[];rejected=[];bins=collections.defaultdict(list)
    for row in sorted(rows,key=lambda x:int(x['row_id'])):
        condition=validate_condition(row,adduct_table)
        if not condition['valid']:
            rejected.append(dict(row_id=int(row['row_id']),condition=condition));continue
        view=dict(kind='single',row_ids=[int(row['row_id'])],condition=condition)
        singles.append(view);key=merge_key(condition)
        if key is not None:bins[key].append(view)
    merges=[];merged_ids=set()
    for key in sorted(bins):
        clusters=[]
        for view in bins[key]:
            precursor=view['condition']['precursor'];target=None
            for cluster in clusters:
                values=[x['condition']['precursor'] for x in cluster]+[precursor]
                if max(values)-min(values)<=min(values)*CONFIG['precursor_merge_ppm']*1e-6:
                    target=cluster;break
            if target is None:clusters.append([view])
            else:target.append(view)
        for cluster in clusters:
            if len(cluster)<2:continue
            ids=[v['row_ids'][0] for v in cluster];merged_ids.update(ids)
            condition=dict(cluster[0]['condition']);condition['precursor']=float(np.mean([v['condition']['precursor'] for v in cluster]))
            merges.append(dict(kind='merged',row_ids=ids,condition=condition,precursors=[v['condition']['precursor'] for v in cluster]))
    merges.sort(key=lambda v:v['row_ids'])
    return dict(singles=singles,merges=merges,pooled=[dict(kind='single',single_index=i) for i,v in enumerate(singles) if v['row_ids'][0] not in merged_ids]+[dict(kind='merged',merge_index=i) for i in range(len(merges))],rejected=rejected)

def validate_binding(actual,expected):
    if actual!=expected:raise ValueError('condition cache binding mismatch')
    return True

def admission():
    import pandas as pd
    assert sha(W/'evidence/bit-holdout/reservation.csv')==RESERVATION
    with (W/'evidence/bit-holdout/reservation.csv').open(encoding='utf-8-sig',newline='') as f:reserved={r['official_key'] for r in csv.DictReader(f)}
    assert sha(P/'groups.json')==GROUPS and sha(D/'groups.json')==GROUPS
    groups=read(P/'groups.json');keys={g['key'] for g in groups}
    assert len(keys)==len(groups)==1280 and not keys&reserved
    assert sha(P/'spectra.parquet')==SPECTRA
    identities=pd.read_parquet(P/'spectra.parquet',columns=['official_key'])
    assert set(identities.official_key)<=keys and not set(identities.official_key)&reserved
    return groups

def public_modules():
    package=types.ModuleType('condition_fpnet_public');package.__path__=[str(A/'casmi26-v3-models/code/casmi')];sys.modules[package.__name__]=package
    modules={n:importlib.import_module(package.__name__+'.'+n) for n in ('chem','fpnet','spectra','frag')}
    return modules

def pinned_inputs():
    expected=read(AUDIT/'upstream_cache_binding_v2.json')
    checkpoint=C/'baseline/fold-safe/fpnet_fold0.pt';assert sha(checkpoint)==expected['checkpoint_sha256']
    code=A/'casmi26-v3-models/code/casmi'
    for name,d in dict(expected['helper_source_sha256'],**{'fpnet.py':expected['encoder_source_sha256']}).items():assert sha(code/name)==d
    for p,d in [(C/'baseline/fold-safe/fp_bits.npy',expected['fingerprint_bits_sha256']['checkpoint']),
                (A/'casmi26-v2-pool/fp_bits.npy',expected['fingerprint_bits_sha256']['candidate_pool'])]:assert sha(p)==d
    return dict(checkpoint=expected['checkpoint_sha256'],helpers={n:sha(code/n) for n in ('chem.py','fpnet.py','spectra.py','frag.py')},
        bit_order=expected['fingerprint_bits_sha256'],groups=GROUPS,spectra=SPECTRA,reservation=RESERVATION,source=sha(__file__),config=CONFIG)

def prepare():
    import pandas as pd
    groups=admission();inputs=pinned_inputs();mods=public_modules()
    frame=pd.read_parquet(P/'spectra.parquet')
    chosen={key:part.sort_values('row_id').groupby('ionization_mode',sort=True).head(8).to_dict('records') for key,part in frame.groupby('official_key',sort=False)}
    records=[];cursor=0
    for qi,g in enumerate(groups):
        rows=chosen.get(g['key'],[]);plan=plan_views(rows,mods['chem'].ADDUCTS)
        record=dict(index=qi,key=g['key'],candidate_count=len(g['candidates']),selected_row_ids=[int(r['row_id']) for r in rows],view_start=cursor,**plan)
        cursor+=len(plan['singles'])+len(plan['merges']);records.append(record)
    document=dict(schema=1,inputs=inputs,queries=records,views=cursor,
        counts=dict(queries=len(groups),candidate_entries=sum(len(g['candidates']) for g in groups),original_selected_rows=sum(len(r['selected_row_ids']) for r in records),
        valid_singles=sum(len(r['singles']) for r in records),safe_merges=sum(len(r['merges']) for r in records),rejected_rows=sum(len(r['rejected']) for r in records),
        unavailable_queries=sum(not r['singles'] for r in records)),fresh_holdout_sealed=True)
    path=HERE/'condition-view-plan.json'
    if path.exists():validate_binding(read(path),document)
    else:write(path.name,document)
    return groups,chosen,document,mods

def item(view,lookup,mods):
    condition=view['condition'];rows=[lookup[i] for i in view['row_ids']]
    if view['kind']=='merged':
        mz,intensity=mods['spectra'].merge_spectra([(r['ms2_mzs'],r['ms2_normalized_intensities']) for r in rows])
    else:mz,intensity=rows[0]['ms2_mzs'],rows[0]['ms2_normalized_intensities']
    mz,it=mods['fpnet'].prep_peaks(mz,intensity,condition['precursor'])
    return dict(mz=mz,it=it,prec=condition['precursor'],adduct_ix=mods['chem'].adduct_index(condition['adduct']),
                n_merged=min(sum(max(1,len(np.asarray([] if r.get('collision_energy_ev') is None else r['collision_energy_ev']).ravel())) for r in rows),8),**model_metadata(condition))

def infer():
    groups,chosen,plan,mods=prepare();began=time.perf_counter()
    manifest_path=HERE/'condition-encoder-manifest.json';pred_path=HERE/'condition-encoder.npz'
    binding=dict(schema=1,inputs=plan['inputs'],plan_sha256=sha(HERE/'condition-view-plan.json'))
    if pred_path.exists() or manifest_path.exists():
        if not pred_path.exists() or not manifest_path.exists():raise ValueError('incomplete condition encoder cache')
        previous=read(manifest_path);validate_binding(previous['binding'],binding)
        assert sha(pred_path)==previous['prediction_sha256'];return previous
    import torch
    torch.set_num_threads(2);torch.manual_seed(CONFIG['seed'])
    checkpoint=torch.load(C/'baseline/fold-safe/fpnet_fold0.pt',map_location='cpu',weights_only=True)
    model=mods['fpnet'].FPNet(checkpoint['nbits'],d=checkpoint['d'],layers=checkpoint['layers'],heads=checkpoint.get('heads',8))
    model.load_state_dict(checkpoint['model'],strict=True)
    device='cuda' if torch.cuda.is_available() else 'cpu';dtype=mods['fpnet'].autocast_dtype(device);model=model.to(device).eval()
    items=[]
    for query in plan['queries']:
        lookup={int(r['row_id']):r for r in chosen.get(query['key'],[])}
        items.extend(item(v,lookup,mods) for v in query['singles']+query['merges'])
    zs=[];es=[]
    with torch.inference_mode():
        for start in range(0,len(items),CONFIG['inference_batch']):
            with torch.autocast('cuda',dtype=dtype,enabled=device=='cuda'):
                z,e=model(*mods['fpnet'].collate(items[start:start+CONFIG['inference_batch']],device))
            zs.append(z.float().cpu().numpy());es.append(e.float().cpu().numpy())
            if start%1024==0:print(f'condition encoder {start}/{len(items)} elapsed={time.perf_counter()-began:.1f}s',flush=True)
    z=np.concatenate(zs);e=np.concatenate(es)
    assert z.shape==(plan['views'],10226) and e.shape==(plan['views'],10) and np.isfinite(z).all() and np.isfinite(e).all()
    np.savez_compressed(pred_path,z=z,e=e)
    result=dict(binding=binding,prediction_sha256=sha(pred_path),z_shape=list(z.shape),e_shape=list(e.shape),
        device=device,dtype=str(dtype),torch=torch.__version__,seconds=time.perf_counter()-began,counts=plan['counts'],fresh_holdout_sealed=True)
    write(manifest_path.name,result);print(json.dumps(result,indent=2),flush=True)
    return result

def features():
    import pandas as pd
    began=time.perf_counter();groups,chosen,plan,mods=prepare()
    manifest=read(HERE/'condition-encoder-manifest.json');validate_binding(manifest['binding'],dict(schema=1,inputs=plan['inputs'],plan_sha256=sha(HERE/'condition-view-plan.json')))
    assert sha(HERE/'condition-encoder.npz')==manifest['prediction_sha256']
    with np.load(HERE/'condition-encoder.npz',allow_pickle=False) as data:z=data['z'];e=data['e']
    poolroot=A/'casmi26-v2-pool';asset=read(W/'outputs/public-baseline/assets-docs/MANIFEST.json')['files']
    for name in ('pool_meta.parquet','pool_fp.npy','pool_frag_mass.npy','pool_frag_off.npy'):assert sha(poolroot/name)==asset['v2_pool/'+name]['sha256']
    pool=pd.read_parquet(poolroot/'pool_meta.parquet',columns=['mass','formula'])
    packed=np.load(poolroot/'pool_fp.npy',mmap_mode='r',allow_pickle=False)
    fragmass=np.load(poolroot/'pool_frag_mass.npy',mmap_mode='r',allow_pickle=False);fragoff=np.load(poolroot/'pool_frag_off.npy',mmap_mode='r',allow_pickle=False)
    raw_rows=[];scaled_rows=[];baseline_rows=[];available=[];per_query=[]
    for qi,(g,q) in enumerate(zip(groups,plan['queries'])):
        assert g['key']==q['key'];pids=np.asarray(g['pids'],int);nc=len(pids);ns=len(q['singles']);lo=q['view_start']
        raw=np.zeros((nc,8));available.append(ns>0)
        if nc and ns:
            fps=np.unpackbits(packed[pids],axis=1)[:,:10226].astype(float);zz=z[lo:lo+ns].astype(float);ze=e[lo:lo+ns].astype(float)
            pooled=[lo+v['single_index'] if v['kind']=='single' else lo+ns+v['merge_index'] for v in q['pooled']]
            assert pooled;zm=z[pooled].astype(float);dot=fps@zz.T
            raw[:,0]=dot.mean(1);raw[:,1]=dot.max(1);raw[:,2]=dot.min(1);raw[:,3]=(fps@zm.T).mean(1)
            prob=1/(1+np.exp(-np.clip(zz.mean(0),-60,60)));inter=fps@prob
            raw[:,4]=inter/np.maximum(1e-12,fps.sum(1)+prob.sum()-inter)
            lookup={int(r['row_id']):r for r in chosen[g['key']]};peaks=[];validrows=[]
            for view in q['singles']:
                r=lookup[view['row_ids'][0]];validrows.append(r);prepared=item(view,lookup,mods)
                peaks.append((prepared['mz'],prepared['it']**2,view['condition']['adduct']))
            obs=mods['chem'].neutral_mass([r['precursor_mz'] for r in validrows],[str(r['adduct']).strip() for r in validrows]);finite=obs[np.isfinite(obs)&(obs>0)]
            assert len(finite)>0
            for ci,pid in enumerate(pids):
                formula=mods['chem'].parse_formula(pool.iloc[pid].formula) or {};counts=np.log1p([formula.get(a,0) for a in ['C','H','N','O','P','S','F','Cl','Br','I']])
                raw[ci,5]=-np.abs(ze-counts).mean();raw[ci,6]=-np.min(abs((float(pool.iloc[pid]['mass'])-finite)/finite*1e6))
                raw[ci,7]=float(mods['frag'].frag_features(fragmass[fragoff[pid]:fragoff[pid+1]],peaks)[1])
        sd=raw.std(0) if nc else np.ones(8);scaled=(raw-raw.mean(0))/np.where(sd>1e-12,sd,1.) if nc else raw
        denom=float(np.std(raw[:,3])) if nc else 1.;denom=denom if denom>1e-12 else 1.
        raw_rows.append(raw);scaled_rows.append(scaled);baseline_rows.append(raw[:,3]/denom)
        per_query.append(dict(index=qi,key=g['key'],candidates=nc,singles=ns,merges=len(q['merges']),pooled=len(q['pooled']),available=ns>0))
        if (qi+1)%100==0:print(f'condition candidate features {qi+1}/1280 elapsed={time.perf_counter()-began:.1f}s',flush=True)
    raw8=np.concatenate(raw_rows);base8=np.concatenate(scaled_rows);baseline=np.concatenate(baseline_rows)
    assert raw8.shape==base8.shape==(165444,8) and np.isfinite(raw8).all() and np.isfinite(base8).all()
    path=HERE/'condition-features.npz'
    np.savez_compressed(path,raw8=raw8,base8=base8,baseline=baseline,lengths=np.array([len(g['candidates']) for g in groups]),available=np.array(available,bool))
    result=dict(schema=1,shape=list(base8.shape),feature_names=['fp_mean','fp_max','fp_min','fp_condition_pool','soft_tanimoto','elements','precursor_ppm','fragment_coverage'],
        plan_sha256=sha(HERE/'condition-view-plan.json'),encoder_manifest_sha256=sha(HERE/'condition-encoder-manifest.json'),feature_sha256=sha(path),source_sha256=sha(__file__),
        groups_sha256=GROUPS,candidate_universe_unchanged=True,queries=per_query,counts=plan['counts'],seconds=time.perf_counter()-began,fresh_holdout_sealed=True,
        fallback='No valid singles yields zero condition features and unavailable flag; ranker must retain declared strong baseline')
    write('condition-feature-manifest.json',result);print(json.dumps({k:v for k,v in result.items() if k!='queries'},indent=2),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['plan','infer','features']);args=parser.parse_args()
    if args.stage=='plan':print(json.dumps(prepare()[2]['counts'],indent=2))
    elif args.stage=='infer':infer()
    else:features()
