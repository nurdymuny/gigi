"""Clean opened-only ranking entry point; no production numeric imports.

This reads the pinned development bank through rebuild_inputs and executes the
independent reference arithmetic. It does not run the original ranker or refit
heads. Run with the CASMI virtualenv Python and -B.
"""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='2'
import hashlib
import json
from pathlib import Path
import sys
import time
sys.dont_write_bytecode=True
import numpy as np
import rebuild_inputs as reader
from ranking_reference import center, scales, offsets, predict, evaluate, rows, digest, plain

HERE=Path(__file__).resolve().parent
NAMES=('common_rich','greedy_joint','voracity_joint','milp_joint','separable','unlinked')
IMPORTED_SOURCE_SHA256={str(Path(path).resolve()):reader.sha(path) for path in
    (__file__,reader.__file__,center.__code__.co_filename)}


def require(condition,message):
    if not condition:raise AssertionError(message)


def compose_design(common,scalar,row_mask):
    """Make the added scalar explicit so removal/misrouting has a direct gate."""
    return reader.project_joint(common,scalar,row_mask)


def score_head(data,matrix,offset,external,available,model):
    """Only independent transforms and saved-head arithmetic execute here."""
    normalized_input=center(data,matrix,available)
    return predict(data,normalized_input,offset,external,model)


def local_layout(data,query):
    a,b=data.starts[query:query+2]
    return reader.Layout([data.groups[query]],np.array([b-a]),np.array([0,b-a]),data.baseline[a:b].copy())


def actual_injection(data,common,raw,available,joint,fold_for_query,models,baseline,scores):
    """A counterfactual feature injection, with the actual saved offset/head."""
    _,ranks,_=evaluate(data,scores,list(range(len(data.groups))))
    qi=next(i for i in range(len(data.groups)) if joint[i] and ranks[i] is not None and ranks[i]>1)
    a,b=data.starts[qi:qi+2]; small=local_layout(data,qi); n=b-a
    model=models[fold_for_query[qi]]['voracity_joint'];theta=float(model['coefficients'][38]);scale=float(model['scale'][38])
    require(abs(theta)>1e-10,'Planted actual-query control needs a nonzero scalar coefficient')
    target=data.groups[qi]['candidates'].index(data.groups[qi]['key'])
    design=compose_design(common[a:b],raw[a:b],np.ones(n,bool))
    original=score_head(small,design,baseline[a:b],[0],np.array([available[qi]]),model)
    np.testing.assert_allclose(original,scores[a:b],atol=1e-12,rtol=1e-12)
    delta=(float(np.max(original)-original[target])+1.)*scale/theta
    changed=raw[a:b].copy();changed[target]+=delta
    injected=score_head(small,compose_design(common[a:b],changed,np.ones(n,bool)),baseline[a:b],[0],np.array([True]),model)
    expected=original+((np.arange(n)==target)-1./n)*delta*theta/scale
    np.testing.assert_allclose(injected,expected,atol=1e-11,rtol=1e-12)
    rr,after,_=evaluate(small,injected,[0]);require(after[0]==1,'Injected true candidate did not reach rank one')
    # Deleting the feature must remove the planted effect, not merely change bytes.
    erased=score_head(small,compose_design(common[a:b],raw[a:b],np.ones(n,bool)),baseline[a:b],[0],np.array([True]),model)
    require(evaluate(small,erased,[0])[1][0]==ranks[qi]>1,'Removed injection control was not red')
    return dict(query_index=qi,query_key=data.groups[qi]['key'],fold=fold_for_query[qi],candidates=n,
        truth_rank_before=ranks[qi],truth_rank_after=after[0],raw_scalar_injection=delta,
        scalar_coefficient=theta,scalar_scale=scale,expected_score_max_error=float(np.max(np.abs(injected-expected))),
        actual_saved_offset=True,removing_injection_removes_rank_flip=True,posthoc_counterfactual_not_refit=True)


def movement(data,raw,designs,available,joint,scores):
    """Measure every candidate permutation and the exact directed truth margins."""
    _,granks,gorders=evaluate(data,scores['greedy_joint'],list(range(len(data.groups))))
    _,vranks,vorders=evaluate(data,scores['voracity_joint'],list(range(len(data.groups))))
    gc=center(data,designs['greedy_joint'],available)
    vc=center(data,designs['voracity_joint'],available)
    records=[];boundaries=[]
    for qi,g in enumerate(data.groups):
        a,b=data.starts[qi:qi+2]; n=b-a;gs=scores['greedy_joint'][a:b];vs=scores['voracity_joint'][a:b]
        raw_delta=raw['voracity'][a:b]-raw['greedy'][a:b]
        masked_delta=designs['voracity_joint'][a:b,38]-designs['greedy_joint'][a:b,38]
        centered_delta=vc[a:b,38]-gc[a:b,38]
        go=gorders[qi];vo=vorders[qi];gp=np.empty(n,int);vp=np.empty(n,int);gp[go]=np.arange(n);vp[vo]=np.arange(n)
        rec=dict(index=qi,key=g['key'],candidates=n,original_available=bool(available[qi]),joint_available=bool(joint[qi]),
            raw_different_rows=int(np.count_nonzero(raw_delta)),masked_different_rows=int(np.count_nonzero(masked_delta)),
            centered_difference=bool(np.any(centered_delta!=0)),raw_max_abs_difference=float(np.max(np.abs(raw_delta))) if n else 0.,
            score_max_abs_difference=float(np.max(np.abs(vs-gs))) if n else 0.,scores_equal=bool(np.array_equal(gs,vs)),
            full_order_equal=bool(np.array_equal(go,vo)),top25_order_equal=bool(np.array_equal(go[:25],vo[:25])),
            candidate_positions_changed=int(np.count_nonzero(gp-vp)),greedy_truth_rank=granks[qi],voracity_truth_rank=vranks[qi],
            greedy_ties=n-len(np.unique(gs)),voracity_ties=n-len(np.unique(vs)))
        if g['key'] in g['candidates']:
            truth=g['candidates'].index(g['key']);other=np.array([i for i in range(n) if i!=truth],dtype=int)
            margins=gs[truth]-gs[other];direction=(vs[truth]-vs[other])-margins
            crossings=(gp[other]<gp[truth])!=(vp[other]<vp[truth])
            possible=(margins*direction)<0
            threshold=-margins[possible]/direction[possible]
            rec.update(truth_pair_crossings=int(crossings.sum()),min_absolute_truth_margin=float(np.min(np.abs(margins))) if len(other) else None,
                max_truth_margin_perturbation=float(np.max(np.abs(direction))) if len(other) else 0.,
                min_directed_truth_crossing_multiplier=float(np.min(threshold)) if len(threshold) else None)
            if len(threshold):
                k=int(np.argmin(threshold));alpha=float(threshold[k]);competitor=int(other[possible][k])
                boundaries.append((alpha,qi,competitor))
        records.append(rec)
    boundary=None
    if boundaries:
        alpha,qi,competitor=min(boundaries);a,b=data.starts[qi:qi+2];small=local_layout(data,qi)
        gs=scores['greedy_joint'][a:b];delta=scores['voracity_joint'][a:b]-gs
        before=evaluate(small,gs+alpha*(1.-1e-7)*delta,[0])[1][0]
        after=evaluate(small,gs+alpha*(1.+1e-7)*delta,[0])[1][0]
        require(before!=after,'Directed boundary did not cause the predicted rank crossing')
        boundary=dict(query_index=qi,query_key=data.groups[qi]['key'],competitor_key=data.groups[qi]['candidates'][competitor],
            multiplier=alpha,rank_just_before=before,rank_just_after=after,actual_multiplier=1.,actual_truth_rank=granks[qi],
            posthoc_sensitivity_not_model_tuning=True)
    return dict(raw_different_rows=sum(r['raw_different_rows'] for r in records),
        raw_different_queries=sum(r['raw_different_rows']>0 for r in records),
        raw_different_queries_masked=sum(r['raw_different_rows']>0 and not r['joint_available'] for r in records),
        masked_different_queries=sum(r['masked_different_rows']>0 for r in records),
        centered_different_queries=sum(r['centered_difference'] for r in records),
        score_different_queries=sum(not r['scores_equal'] for r in records),
        full_order_changed_queries=sum(not r['full_order_equal'] for r in records),
        top25_order_changed_queries=sum(not r['top25_order_equal'] for r in records),
        candidate_positions_changed=sum(r['candidate_positions_changed'] for r in records),
        truth_rank_changed_queries=sum(r['greedy_truth_rank']!=r['voracity_truth_rank'] for r in records),
        truth_pair_crossings=sum(r.get('truth_pair_crossings',0) for r in records),
        exact_score_ties=sum(r['greedy_ties']+r['voracity_ties'] for r in records),
        first_directed_truth_boundary=boundary),records


def main():
    began=time.perf_counter()
    data,base,loaded,available,joint,raw=reader.load()
    require(base.format=='csr','Sparse baseline must preserve frozen CSR arithmetic')
    common=loaded['common_rich']; row_mask=np.repeat(joint,data.lengths)
    designs={'common_rich':common}
    for method,scalar in raw.items():
        name=method+'_joint' if method in ('greedy','voracity','milp') else method
        designs[name]=compose_design(common,scalar,row_mask)
    require(set(designs)==set(NAMES),'Pipeline set differs')
    for name in NAMES:np.testing.assert_array_equal(designs[name],loaded[name])
    centered={name:center(data,x,available) for name,x in designs.items()}
    scores={name:np.full(len(data.baseline),np.nan) for name in ('baseline',)+NAMES}
    index={g['key']:i for i,g in enumerate(data.groups)};seen=set();fold_for_query={};models={};replays=[];hashes={}
    for fold in range(5):
        prior_path=reader.CASMI/('evidence/ranking-development-v2/fold-%d.json'%fold)
        model_path=reader.OLD/('local-work/ranking-v4/fold-%d.json'%fold)
        prior=reader.read(prior_path);saved=reader.read(model_path)
        frozen=reader.read(reader.OLD/'local-work/ranking-v4/ranking-freeze.json')
        reader.checked(prior_path,frozen['inputs']['old_inputs']['prior_folds'][str(fold)])
        train=[index[k] for k in prior['train']];external=[index[k] for k in prior['test']]
        require(saved['training']==train and saved['external']==external,'Saved stage roles differ')
        require(not seen&set(external),'External query predicted twice');seen.update(external)
        fold_for_query.update({i:fold for i in external});models[fold]=saved['outer_models']
        offset=offsets(data,base,prior['outer_stage'],train,external);r=rows(data,external)
        require(evaluate(data,offset,external)[0]==saved['scores']['baseline'],'Baseline output changed')
        scores['baseline'][r]=offset[r]
        for name in NAMES:
            model=saved['outer_models'][name]
            if not model['zero']:
                scale=scales(data,centered[name],train,available)
                np.testing.assert_array_equal(scale,np.array(model['scale']))
            prediction=score_head(data,designs[name],offset,external,available,model)
            actual_hash=digest(prediction[r]);require(actual_hash==model['candidate_scores_sha256'],'Saved score bytes changed: '+name)
            rr,ranks,_=evaluate(data,prediction,external)
            require(rr==model['rr']==saved['scores'][name],'Saved reciprocal ranks changed: '+name)
            for qi in external:
                if not available[qi]:
                    a,b=data.starts[qi:qi+2];require(np.array_equal(prediction[a:b],offset[a:b]),'Original-unavailable baseline fallback changed')
            scores[name][r]=prediction[r]
            replays.append(dict(fold=fold,pipeline=name,external_queries=len(external),candidate_entries=len(r),
                score_sha256=actual_hash,score_hash_exact=True,rr_exact=True,training_scale_exact=not model['zero'],
                zero=bool(model['zero']),penalty=model.get('penalty')))
        hashes[str(prior_path)]=reader.sha(prior_path);hashes[str(model_path)]=reader.sha(model_path)
        print('Clean independent saved-head replay fold',fold,flush=True)
    require(seen==set(range(1280)),'External coverage is incomplete')
    metrics={}
    for name,score in scores.items():
        rr,ranks,_=evaluate(data,score,list(range(1280)))
        metrics[name]=dict(mrr_at25=float(np.mean(list(rr.values()))),untruncated_mrr=float(np.mean([1./r if r else 0. for r in ranks.values()])),
            top1=sum(v==1 for v in rr.values()),missing_truth=sum(r is None for r in ranks.values()),truth_beyond25=sum(r is not None and r>25 for r in ranks.values()))
    funnel,per_query=movement(data,raw,designs,available,joint,scores)
    injection=actual_injection(data,common,raw['voracity'],available,joint,fold_for_query,models,scores['baseline'],scores['voracity_joint'])
    forbidden=[name for name in sys.modules if name in ('casmi','scripts') or name.startswith(('casmi.','scripts.','layered_joint_rank','joint_rank_'))]
    require(not forbidden,'Production implementation imported: '+repr(forbidden))
    for path,expected in IMPORTED_SOURCE_SHA256.items():
        require(reader.sha(path)==expected,'Executable source changed during this run: '+path)
    for filename in ('rebuild_inputs.py','ranking_reference.py','rebuild_pipeline.py','source-inventory.json'):
        path=reader.HERE/filename;hashes[str(path)]=reader.sha(path)
    query_path=reader.HERE/'rebuilt-pipeline-queries.json'
    query_path.write_text(json.dumps(plain(per_query),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    stages=[
        dict(stage='identity and frozen-input admission',queries=1280,mechanism='independent reader; sealed reservation exclusion before measurement reads'),
        dict(stage='opened candidate inputs',candidate_entries=len(data.baseline),base8_storage=base.format,common_width=38,original_available=int(available.sum())),
        dict(stage='whole-query scalar projection',joint_available=int(joint.sum()),masked_queries=int((~joint).sum()),method_scalars=len(raw)),
        dict(stage='independent saved-head execution',outer_models=len(replays),score_hashes_exact=sum(r['score_hash_exact'] for r in replays),refits_performed=0),
        dict(stage='full-candidate evaluation',**funnel),
        dict(stage='actual-query planted injection',**injection)]
    summary=dict(scope='all1280 opened development; fresh holdout measurements sealed',molecules=1280,candidate_entries=len(data.baseline),
        no_production_numeric_imports=True,forbidden_imports=forbidden,independent_reader=True,holdout_sealed=True,
        reservation_sha256=reader.RESERVATION,refits_performed=0,outer_score_hashes_exact=sum(r['score_hash_exact'] for r in replays),
        outer_rr_exact=sum(r['rr_exact'] for r in replays),funnel=funnel,metrics=metrics,actual_query_injection=injection,
        stages=stages,replays=replays,source_and_input_sha256=hashes,imported_source_sha256=IMPORTED_SOURCE_SHA256,
        executable_sources_unchanged_during_run=True,query_diagnostics=dict(file=query_path.name,sha256=reader.sha(query_path)),
        wall_seconds=time.perf_counter()-began)
    (reader.HERE/'rebuilt-pipeline.json').write_text(json.dumps(plain(summary),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    ledger=['# Clean rebuilt pipeline execution','',
        'This entry point reads the frozen opened-development bank through an independent reader and executes independent numerical functions. No production numeric modules or fresh holdout measurements are used. No heads are refitted.','',
        '| Stage | Observed output |','|---|---|',
        '| Admission | 1,280 opened query identities; reserved identities excluded before measurement reads |',
        f'| Candidate inputs | {len(data.baseline):,} candidate rows; CSR base8; 38 common features |',
        f'| Scalar projection | {int(joint.sum())} joint-available queries; five scalar variants |',
        f'| Saved-head replay | {len(replays)} / {len(replays)} exact score SHA256 and RR matches |',
        f'| Full rankings | {funnel["full_order_changed_queries"]} G/V changed permutations; {funnel["truth_rank_changed_queries"]} changed truth ranks |',
        f'| Directed truth boundary | First crossing at {funnel["first_directed_truth_boundary"]["multiplier"]:.9f} times the actual G-to-V score perturbation |',
        f'| Planted feature injection | Actual query {injection["query_index"]}: truth rank {injection["truth_rank_before"]} to {injection["truth_rank_after"]} |','',
        'Exact counts, hashes, offsets/refit scope, per-head receipts and boundary diagnostics: [rebuilt-pipeline.json](rebuilt-pipeline.json). All-query movement records: [rebuilt-pipeline-queries.json](rebuilt-pipeline-queries.json).']
    (reader.HERE/'rebuilt-pipeline-ledger.md').write_text('\n'.join(ledger)+'\n',encoding='utf-8')
    print(json.dumps(plain({k:summary[k] for k in ('molecules','candidate_entries','outer_score_hashes_exact','outer_rr_exact','no_production_numeric_imports','funnel','actual_query_injection','wall_seconds')}),indent=2),flush=True)
    return summary


if __name__=='__main__':main()
