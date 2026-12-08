"""New audit-only cache contract, mutation controls, encoder canary and submission parity.

No model fitting, submission execution, raw train or heldout input is reachable.
"""
import sys,os
sys.dont_write_bytecode=True
os.environ['OMP_NUM_THREADS']='2';os.environ['OPENBLAS_NUM_THREADS']='2'
import copy,hashlib,importlib,json,time,types
from pathlib import Path
import numpy as np
import pandas as pd
from upstream_audit import HERE,G,W,C,P,D,A,allowed,sha,read,write,source_module,selected_rows,independent_peaks

REQUIRED=('checkpoint_sha256','encoder_source_sha256','preprocessing_builder_sha256','spectra_sha256','prediction_sha256','view_order_sha256','views','logit_shape','element_shape','helper_source_sha256','fingerprint_bits_sha256')

def validate_cache_binding(actual,expected):
    """Fail-closed contract for a future opened-only cache reader; not wired into frozen code.

    The trusted expected record must be published by the cache producer before
    reuse. An audit-created binding cannot retroactively establish that history.
    """
    for field in REQUIRED:
        if field not in actual or field not in expected or actual[field]!=expected[field]:
            raise ValueError('encoder cache binding mismatch: '+field)
    n=actual['views']
    if actual['logit_shape']!=[n,10226] or actual['element_shape']!=[n,10]:
        raise ValueError('encoder cache array dimensions differ')
    return True

def collect_current_cache_binding():
    """Recompute actual binding from authorized IDs/metadata/file bytes, no z/e loads.

    Call validate_cache_binding(actual, a separately pinned expected manifest)
    before opening prediction arrays. The only parquet fields read here are
    opened identity, row ID, and polarity; reservation is exclusion-only.
    """
    import zipfile
    groups,_=allowed()
    metadata=pd.read_parquet(P/'spectra.parquet',columns=['official_key','row_id','ionization_mode'])
    rows=selected_rows(metadata);descriptors=[]
    for g in groups:
        rr=rows.get(g['key'],[])
        for r in rr:descriptors.append({'key':g['key'],'kind':'single','row_ids':[int(r['row_id'])]})
        for mode in sorted({r['ionization_mode'] for r in rr}):descriptors.append({'key':g['key'],'kind':'merged','mode':str(mode),'row_ids':[int(r['row_id']) for r in rr if r['ionization_mode']==mode]})
    shapes={}
    with zipfile.ZipFile(P/'fpnet-predictions.npz') as z:
        for name in ['z','e']:
            with z.open(name+'.npy') as stream:
                version=np.lib.format.read_magic(stream)
                if version==(1,0):shape,_,_=np.lib.format.read_array_header_1_0(stream)
                elif version==(2,0):shape,_,_=np.lib.format.read_array_header_2_0(stream)
                else:raise ValueError('unsupported npy header version')
                shapes[name]=list(shape)
    return {'checkpoint_sha256':sha(C/'baseline/fold-safe/fpnet_fold0.pt'),
            'encoder_source_sha256':sha(A/'casmi26-v3-models/code/casmi/fpnet.py'),
            'preprocessing_builder_sha256':sha(W/'scripts/build_rank_features.py'),
            'spectra_sha256':sha(P/'spectra.parquet'),'prediction_sha256':sha(P/'fpnet-predictions.npz'),
            'view_order_sha256':hashlib.sha256(json.dumps(descriptors,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
            'views':len(descriptors),'logit_shape':shapes['z'],'element_shape':shapes['e'],
            'helper_source_sha256':{name:sha(A/'casmi26-v3-models/code/casmi'/name) for name in ['chem.py','spectra.py','frag.py']},
            'fingerprint_bits_sha256':{'checkpoint':sha(C/'baseline/fold-safe/fp_bits.npy'),'candidate_pool':sha(A/'casmi26-v2-pool/fp_bits.npy')}}

def contracts():
    expected={k:'a'*64 for k in REQUIRED[:6]}
    expected.update(views=32,logit_shape=[32,10226],element_shape=[32,10])
    expected.update(helper_source_sha256={n:'a'*64 for n in ['chem.py','spectra.py','frag.py']},fingerprint_bits_sha256={'checkpoint':'a'*64,'candidate_pool':'a'*64})
    intact=validate_cache_binding(expected,expected);mutants=[]
    for field in REQUIRED:
        altered=copy.deepcopy(expected)
        if isinstance(altered[field],str):altered[field]='b'*64
        elif isinstance(altered[field],int):altered[field]=16
        elif isinstance(altered[field],dict):altered[field][next(iter(altered[field]))]='b'*64
        else:altered[field]=[16,altered[field][1]]
        refused=False
        try:validate_cache_binding(altered,expected)
        except ValueError:refused=True
        assert refused
        mutants.append({'field':field,'swapped_value_refused':True})
    # Deliberately remove the mechanism to show the same mutation gate goes red.
    def broken(actual,expected):return True
    mechanism_removed_detected=False
    try:
        wrong=copy.deepcopy(expected);wrong['checkpoint_sha256']='b'*64
        refused=False
        try:broken(wrong,expected)
        except ValueError:refused=True
        assert refused
    except AssertionError:mechanism_removed_detected=True
    assert intact and mechanism_removed_detected
    for field in ['helper_source_sha256','fingerprint_bits_sha256']:
        for dependency in expected[field]:
            altered=copy.deepcopy(expected);altered[field][dependency]='b'*64
            refused=False
            try:validate_cache_binding(altered,expected)
            except ValueError:refused=True
            assert refused
            mutants.append({'field':field+'.'+dependency,'swapped_value_refused':True})
    write('upstream_cache_contract_controls_v3.json',{'source_sha256':sha(__file__),'intact_pass':intact,'swaps':mutants,
          'guard_removed_gate_failed':mechanism_removed_detected,'scope':'new reviewable audit-only contract; frozen production cache loader unchanged'})

def strengthened_binding():
    expected=read(HERE/'upstream_cache_binding.json')
    # Independent expected helper/bit digests come from already pinned public
    # manifests, not from a digest of the same file under test.
    manifest=read(W/'outputs/public-baseline/assets-docs/MANIFEST.json')['files']
    model=read(C/'baseline/fold-safe/MODEL_INPUTS.json')
    expected['helper_source_sha256']={name:manifest['v3_models/code/casmi/'+name]['sha256'] for name in ['chem.py','spectra.py','frag.py']}
    expected['fingerprint_bits_sha256']={'checkpoint':model['fp_bits_sha256'],'candidate_pool':manifest['v2_pool/fp_bits.npy']['sha256']}
    actual=collect_current_cache_binding();passed=validate_cache_binding(actual,expected)
    assert expected['fingerprint_bits_sha256']['checkpoint']==expected['fingerprint_bits_sha256']['candidate_pool']
    expected['schema']=2
    expected['dependency_expectation_sources']={'public_assets_manifest_sha256':sha(W/'outputs/public-baseline/assets-docs/MANIFEST.json'),'model_inputs_sha256':sha(C/'baseline/fold-safe/MODEL_INPUTS.json')}
    write('upstream_cache_binding_v2.json',expected)
    write('upstream_cache_runtime_receipt_v2.json',{'actual_matches_pinned_expected':passed,'expected_manifest_sha256':sha(HERE/'upstream_cache_binding_v2.json'),'actual':actual,'source_sha256':sha(__file__)})
    print('manifest_sha256='+sha(HERE/'upstream_cache_binding_v2.json'),flush=True)

def notebook_and_heads():
    root=G/'research/casmi_submission_readiness_20261207/baseline-v1'
    head=read(root/'assets/baseline_heads.json');checks=[]
    for fi,item in enumerate(head['heads']):
        fold=read(W/f'evidence/ranking-development-v2/fold-{fi}.json');stage=fold['outer_stage']
        ext=[m for m,p in zip(stage['baseline']['models'],stage['baseline']['provenance']) if p['kind']=='external']
        checks.append({'fold':fi,'exact_saved_outer_external_head':len(ext)==1 and all(item[k]==ext[0][k] for k in ['coefficients','scale','beta'])})
    notebook=root/'notebook/voracity-casmi-spectrum-relationships.ipynb'
    if not notebook.exists():notebook=root/'voracity-casmi-spectrum-relationships.ipynb'
    nb=read(notebook);code='\n'.join(''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code')
    # AST parse to extract constants only; never execute notebook code.
    import ast
    tree=ast.parse(code);strings=[];dicts=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Constant) and isinstance(n.value,str):strings.append(n.value)
        if isinstance(n,ast.Dict):
            try:dicts.append(ast.literal_eval(n))
            except Exception:pass
    embedded={}
    for n in ast.walk(tree):
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FILES' for t in n.targets):
            if isinstance(n.value,ast.Call) and len(n.value.args)==1 and isinstance(n.value.args[0],ast.Constant):
                embedded.update(json.loads(n.value.args[0].value))
    for d in dicts:
        for k,v in d.items():
            if isinstance(k,str) and isinstance(v,str) and (k.endswith('.py') or k.endswith('.json')) and k not in embedded:embedded[k]=v
    sources={}
    for name in ['run_baseline.py','inference_adapter.py','baseline_head.py','runtime_assets.py']:
        content=(root/name).read_bytes().decode('utf-8');matches=[s for s in list(strings)+list(embedded.values()) if s==content]
        sources[name]={'disk_sha256':sha(root/name),'exact_embedded_string':bool(matches),'embedded_keys':[k for k,v in embedded.items() if v==content]}
    manifest=read(root/'asset-manifest.json');config=read(C/'baseline/fold-safe/MODEL_INPUTS.json')
    write('upstream_submission_receipt_v2.json',{'scope':'source/config/hash read only; no submission measurements or notebook execution; supersedes v1 naive nested-JSON/newline comparison',
        'manifest_sha256':sha(root/'asset-manifest.json'),'head_sha256':sha(root/'assets/baseline_heads.json'),'notebook_sha256':sha(notebook),
        'local_checkpoint_matches_submission':manifest['assets']['checkpoint']['sha256']==config['checkpoint_sha256'],
        'head_checks':checks,'source_embedding':sources,'ensemble':head['ensemble'],
        'local_evaluation':'one heldout outer head per query; crossfit B0 used as offset for corrections',
        'submission_evaluation':'arithmetic mean of five frozen outer heads; no fragment/joint additions',
        'notebook_embedded_files':sorted(embedded)})

def encoder():
    began=time.perf_counter();groups,_=allowed();spectra=pd.read_parquet(P/'spectra.parquet');rows=selected_rows(spectra)
    # Pure imports, no loader main and no compiled Numba routine is called.
    package=types.ModuleType('upstream_encoder_pinned');package.__path__=[str(A/'casmi26-v3-models/code/casmi')];sys.modules[package.__name__]=package
    chem=importlib.import_module(package.__name__+'.chem');fpnet=importlib.import_module(package.__name__+'.fpnet');spec=importlib.import_module(package.__name__+'.spectra')
    def energy(r):
        a=np.asarray([] if r['collision_energy_ev'] is None else r['collision_energy_ev'],float).ravel();return a[np.isfinite(a)]
    def item(row,mz=None,it=None,ce=None,count=None):
        ev=energy(row);ce=(float(ev.mean()) if len(ev) else np.nan) if ce is None else ce
        pm,pi=fpnet.prep_peaks(row['ms2_mzs'] if mz is None else mz,row['ms2_normalized_intensities'] if it is None else it,row['precursor_mz'])
        return dict(mz=pm,it=pi,prec=float(row['precursor_mz']),adduct_ix=chem.adduct_index(row['adduct']),ce=ce if np.isfinite(ce) else 0.,ce_known=float(np.isfinite(ce)),n_merged=min(max(1,len(ev)) if count is None else count,8),mode=1. if str(row['ionization_mode']).lower() in ['positive','pos','1'] else -1.)
    views=[];mixed_adduct_merges=[];mixed_precursor_merges=[]
    for g in groups:
        rr=rows.get(g['key'],[]);views.extend(item(r) for r in rr)
        for mode in sorted({r['ionization_mode'] for r in rr}):
            sr=[r for r in rr if r['ionization_mode']==mode];mz,it=spec.merge_spectra([(r['ms2_mzs'],r['ms2_normalized_intensities']) for r in sr]);ev=[v for r in sr for v in energy(r)]
            if len({r['adduct'] for r in sr})>1:mixed_adduct_merges.append({'key':g['key'],'mode':str(mode),'adducts':sorted({r['adduct'] for r in sr})})
            if len({float(r['precursor_mz']) for r in sr})>1:mixed_precursor_merges.append(g['key'])
            views.append(item(sr[0],mz,it,float(np.mean(ev)) if ev else np.nan,sum(max(1,len(energy(r))) for r in sr)))
    import torch
    torch.set_num_threads(2);torch.manual_seed(628431)
    config=read(C/'baseline/fold-safe/MODEL_INPUTS.json');checkpoint=C/'baseline/fold-safe/fpnet_fold0.pt';assert sha(checkpoint)==config['checkpoint_sha256']
    ck=torch.load(checkpoint,map_location='cpu',weights_only=True);model=fpnet.FPNet(ck['nbits'],d=ck['d'],layers=ck['layers'],heads=ck.get('heads',8));model.load_state_dict(ck['model'],strict=True)
    device='cuda' if torch.cuda.is_available() else 'cpu';dtype=fpnet.autocast_dtype(device);model=model.to(device).eval()
    cached=np.load(P/'fpnet-predictions.npz',allow_pickle=False);assert len(views)==len(cached['z'])
    starts=[0,16*200,16*400,16*(len(views)//16-1)];records=[]
    for start in starts:
        batch=views[start:start+16]
        with torch.inference_mode(),torch.autocast('cuda',dtype=dtype,enabled=device=='cuda'):
            zz,ee=model(*fpnet.collate(batch,device))
        actualz=zz.float().cpu().numpy();actuale=ee.float().cpu().numpy();expectedz=cached['z'][start:start+len(batch)];expectede=cached['e'][start:start+len(batch)]
        records.append({'start':start,'views':len(batch),'logits_exact':bool(np.array_equal(actualz,expectedz)),
            'elements_exact':bool(np.array_equal(actuale,expectede)),'max_logit_error':float(np.max(abs(actualz-expectedz))),
            'max_element_error':float(np.max(abs(actuale-expectede))),'mean_logit_error':float(np.mean(abs(actualz-expectedz)))})
        print(f'encoder canary {start}: {records[-1]}',flush=True)
    bit_equal=np.array_equal(np.load(C/'baseline/fold-safe/fp_bits.npy',allow_pickle=False),np.load(A/'casmi26-v2-pool/fp_bits.npy',allow_pickle=False))
    write('upstream_encoder_receipt.json',{'scope':'64 opened views in original 16-view global batch boundaries; no inference on heldout or raw data',
         'checkpoint_sha256':sha(checkpoint),'source_sha256':sha(A/'casmi26-v3-models/code/casmi/fpnet.py'),'torch':torch.__version__,'device':device,'dtype':str(dtype),
         'nbits':ck['nbits'],'d':ck['d'],'layers':ck['layers'],'heads':ck.get('heads',8),'fp_bit_order_exact':bool(bit_equal),
         'total_views_reconstructed':len(views),'canaries':records,'mixed_adduct_merge_count':len(mixed_adduct_merges),
         'mixed_adduct_merge_examples':mixed_adduct_merges[:20],'varying_precursor_merge_count':len(mixed_precursor_merges),
         'elapsed_seconds':time.perf_counter()-began})

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['contracts','submission','encoder','binding_v2']);args=p.parse_args()
    {'contracts':contracts,'submission':notebook_and_heads,'encoder':encoder,'binding_v2':strengthened_binding}[args.stage]()
