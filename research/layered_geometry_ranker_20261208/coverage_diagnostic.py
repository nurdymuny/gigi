"""Descriptive coverage of opened-development baseline errors; no fitting.

This program deliberately never imports the neural trainer or reads neural
predictions. It reads the previously opened labels only to describe coverage,
and verifies the fresh reservation remains outside that admitted cohort.
"""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[name]='2'
import csv
import hashlib
import json
from pathlib import Path
import time
import numpy as np

HERE=Path(__file__).resolve().parent
CASMI=HERE.parents[2]/'voracity-casmi26'
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/bits-v1/development'
BANK=HERE/'local-work/tensor-bank-v2'
GROUPS_SHA='26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022'
RESERVATION_SHA='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
ARCHIVE_SHA='6dcc258859885a026f838c1c68c893c6ca92986e5ab4057d6d583b2beda3a1f4'
CORRECTED_SHA='88b8351236e84b87286759cf0a17f29433273838bb40a32c8e43e95f10dd90fe'
NAMES=('archived_b0','archived_common38','corrected_b0','corrected_common38')


def require(value,message):
    if not value:raise ValueError(message)


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))


def checked(path,expected):
    require(sha(path)==expected,'Input binding changed: '+str(path));return path


def ranks(groups,lengths,score):
    starts=np.r_[0,np.cumsum(lengths)];result=[]
    require(score.shape==(int(starts[-1]),) and np.isfinite(score).all(),'Complete finite score vector required')
    for g,a,b in zip(groups,starts[:-1],starts[1:]):
        values=score[a:b];candidates=g['candidates']
        require(len(candidates)==b-a,'Candidate score order differs')
        order=np.lexsort((np.array(candidates,dtype=str),-values))
        location=candidates.index(g['key']) if g['key'] in candidates else None
        result.append(int(np.flatnonzero(order==location)[0]+1) if location is not None else None)
    rr=np.array([1/r if r is not None and r<=25 else 0. for r in result])
    return result,rr


def coverage(rows,mask,rr):
    ids=np.flatnonzero(mask);n=len(ids)
    fields=('graph_available','assignment_available','truth_present','truth_nodes_available',
            'truth_relations_available','truth_cross_spectrum_relations_available','truth_identity_available',
            'truth_energy_available','truth_within_parent_available','empty_candidate_query')
    counts={key:sum(bool(rows[int(i)][key]) for i in ids) for key in fields}
    return dict(n=n,fraction_of_all_1280=n/1280,counts=counts,
        fractions_within_cohort={key:value/n if n else None for key,value in counts.items()},
        mrr_at25=float(np.mean(rr[ids])) if n else None)


def error_strata(rows,errors):
    names=('empty_candidate_query','truth_absent_nonempty','truth_present_no_graph',
        'truth_present_graph_no_explanation','truth_nodes_no_relations',
        'truth_relations_assignment_unknown','truth_relations_assignment_known')
    counts=dict.fromkeys(names,0)
    for row,error in zip(rows,errors):
        if not error:continue
        if row['empty_candidate_query']:name=names[0]
        elif not row['truth_present']:name=names[1]
        elif not row['graph_available']:name=names[2]
        elif not row['truth_nodes_available']:name=names[3]
        elif not row['truth_relations_available']:name=names[4]
        elif not row['assignment_available']:name=names[5]
        else:name=names[6]
        counts[name]+=1
    require(sum(counts.values())==sum(errors),'Error strata do not partition errors')
    return counts


def self_checks():
    groups=[dict(key='a',candidates=['b','a']),dict(key='z',candidates=['c']),dict(key='e',candidates=[])]
    rank,rr=ranks(groups,np.array([2,1,0]),np.array([1.,1.,0.]))
    require(rank==[1,None,None] and np.array_equal(rr,[1.,0.,0.]),'Lexical/missing-answer scoring control failed')
    require(rr.mean()==1/3,'Missing and empty queries left denominator')
    return dict(lexical_tie_correct=True,absent_truth_zero=True,empty_query_zero=True,all_queries_in_denominator=True)


def run():
    began=time.perf_counter();checks=self_checks()
    groups=read(checked(CACHE/'groups.json',GROUPS_SHA))
    with checked(CASMI/'evidence/bit-holdout/reservation.csv',RESERVATION_SHA).open(encoding='utf-8-sig',newline='') as stream:
        fresh={r['official_key'] for r in csv.DictReader(stream)}
    require(len(groups)==1280 and len({g['key'] for g in groups})==1280,'Opened cohort differs')
    require(not fresh&{g['key'] for g in groups},'Reserved identities are not permitted')
    census=read(BANK/'census.json');frozen=read(BANK/'freeze.json')
    require(census['freeze_sha256']==sha(BANK/'freeze.json') and census['holdout_sealed'] is True,'Bank binding/seal differs')
    require(census['queries']==len(census['records'])==1280 and frozen['opened_groups_sha256']==GROUPS_SHA,'Bank scope differs')
    require(frozen['query_keys']==[g['key'] for g in groups],'Bank query order differs')
    lengths=np.array([len(g['candidates']) for g in groups]);require(int(lengths.sum())==165444,'Candidate count differs')
    require(frozen['candidate_counts']==lengths.tolist(),'Bank candidate axes differ')
    archives=read(HERE/'archived-reference.json');corrected=read(HERE/'offset-summary.json')
    require(archives['npz_sha256']==ARCHIVE_SHA and corrected['external_npz_sha256']==CORRECTED_SHA,'Baseline manifest differs')
    with np.load(checked(HERE/'archived-reference.npz',ARCHIVE_SHA),allow_pickle=False) as raw:
        require(np.array_equal(raw['lengths'],lengths) and raw['query_keys'].tolist()==[g['key'] for g in groups],'Archived score axes differ')
        scores=dict(archived_b0=np.array(raw['baseline']),archived_common38=np.array(raw['common38']))
    with np.load(checked(HERE/'offset-external.npz',CORRECTED_SHA),allow_pickle=False) as raw:
        scores.update(corrected_b0=np.array(raw['baseline']),corrected_common38=np.array(raw['common38']))
    truth_rows=[];bindings=[]
    for qi,(g,rec) in enumerate(zip(groups,census['records'])):
        require(rec['index']==qi and rec['key']==g['key'] and rec['candidates']==lengths[qi],'Census query differs')
        path=BANK/'queries'/f'{qi:04d}.npz';receipt=path.with_suffix('.json')
        require(read(receipt)==rec and sha(path)==rec['tensor_sha256'],'Frozen query receipt/tensor differs')
        bindings.append(dict(index=qi,tensor_sha256=rec['tensor_sha256'],receipt_sha256=sha(receipt)))
        candidate=g['candidates'].index(g['key']) if g['key'] in g['candidates'] else None
        counts=dict(nodes=0,peaks=0,layers=0,factors=0,within_parent=0,identity=0,energy=0)
        if candidate is not None:
            # Zip members are decompressed individually. No full node features,
            # selection arrays, incidence matrices or neural outputs are loaded.
            with np.load(path,allow_pickle=False) as raw:
                for axis in ('node','peak','layer','factor'):
                    offsets=raw[axis+'_offsets'];require(offsets.shape==(lengths[qi]+1,),'Packed candidate offset axis differs')
                    a,b=map(int,offsets[candidate:candidate+2]);counts[{'node':'nodes','peak':'peaks','layer':'layers','factor':'factors'}[axis]]=b-a
                    if axis=='factor' and b>a:
                        kinds=raw['factor_type'][a:b]
                        require(np.isin(kinds,[0,1,2]).all(),'Unknown factor kind')
                        for kind,name in enumerate(('within_parent','identity','energy')):counts[name]=int(np.sum(kinds==kind))
        require(counts['factors']==counts['within_parent']+counts['identity']+counts['energy'],'Factor type census incomplete')
        truth_rows.append(dict(index=qi,key=g['key'],candidates=int(lengths[qi]),empty_candidate_query=bool(lengths[qi]==0),
            truth_present=candidate is not None,truth_candidate_index=candidate,graph_available=rec['graph_available'],
            assignment_available=rec['assignment_available'],true_candidate_counts=counts,
            truth_nodes_available=counts['nodes']>0,truth_relations_available=counts['factors']>0,
            truth_cross_spectrum_relations_available=counts['identity']+counts['energy']>0,
            truth_identity_available=counts['identity']>0,truth_energy_available=counts['energy']>0,
            truth_within_parent_available=counts['within_parent']>0))
        if (qi+1)%200==0:print(f'Coverage diagnostic inspected {qi+1}/1280 opened queries',flush=True)
    models={}
    for name in NAMES:
        rank,rr=ranks(groups,lengths,scores[name]);correct=np.array([r==1 for r in rank]);errors=~correct
        expected=archives['mrr']['baseline' if name.endswith('b0') else 'common38'] if name.startswith('archived') else corrected['mrr']['baseline' if name.endswith('b0') else 'common38']
        require(abs(rr.mean()-expected)<=1e-14,'Baseline MRR did not reproduce')
        model=dict(mrr_at25=float(rr.mean()),top1_correct=int(correct.sum()),top1_errors=int(errors.sum()),
            cohorts={key:coverage(truth_rows,mask,rr) for key,mask in dict(all=np.ones(1280,bool),
                top1_correct=correct,top1_error=errors,positive_rr_not_top1=(rr>0)&errors,rr_at25_zero=rr==0,
                graph_present=np.array([r['graph_available'] for r in truth_rows]),
                graph_absent=np.array([not r['graph_available'] for r in truth_rows])).items()},
            mutually_exclusive_error_strata=error_strata(truth_rows,errors))
        models[name]=model
        for row,r,v in zip(truth_rows,rank,rr):row.setdefault('baselines',{})[name]=dict(rank=r,rr_at25=float(v))
    paths=[HERE/'archived-reference.npz',HERE/'archived-reference.json',HERE/'offset-external.npz',HERE/'offset-summary.json',
        BANK/'census.json',BANK/'freeze.json',CACHE/'groups.json',CASMI/'evidence/bit-holdout/reservation.csv',Path(__file__)]
    result=dict(schema=1,scope='Descriptive already-opened development analysis only',queries=1280,candidate_entries=165444,
        models=models,query_rows=truth_rows,source_bindings={str(p):sha(p) for p in paths},tensor_bindings=bindings,controls=checks,
        seconds=time.perf_counter()-began,fresh_holdout_sealed=True,no_fitting=True,no_neural_results_read=True,
        interpretation=['Every metric denominator includes all admitted queries, including empty candidate lists and missing answers.',
            'Coverage by correctness is observational and may reflect spectrum count, acquisition conditions or query difficulty.',
            'A supplied graph, matching explanation or relation does not prove that it discriminates the correct molecule.',
            'A graph can affect scores even if the true candidate has no matched nodes; these are evidence-availability counts, not recoverability bounds.',
            'Unknown discrete assignments do not remove the full graph; selection-blind/full-geometry learning can still use it.',
            'No partial neural result, parameter selection, new experiment or causal benefit inference is used.'])
    (HERE/'coverage-diagnostic.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    lines=['# Where the opened baseline errors have graph evidence','',
        'This is a descriptive audit of the already opened 1,280 development molecules. It uses frozen conventional baseline scores, the tensor census and true-candidate graph offsets. No model was fitted, no neural results were read, and the fresh holdout remains sealed.','',
        'All 1,280 molecules remain in the overall denominators, including empty candidate lists and absent answers. Error-cohort percentages below explicitly use the number of top-1 errors as their denominator.','',
        '| Frozen reference | MRR@25 | Top-1 correct | Top-1 errors | Errors with graphs | Errors with common assignments | Errors whose true candidate has nodes | Errors whose true candidate has relations |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for name,m in models.items():
        c=m['cohorts']['top1_error']['counts'];n=m['top1_errors']
        def cell(key):return f"{c[key]} / {n} ({100*c[key]/n:.1f}%)" if n else '0 / 0'
        lines.append(f"| {name} | {m['mrr_at25']:.9f} | {m['top1_correct']} | {n} | {cell('graph_available')} | {cell('assignment_available')} | {cell('truth_nodes_available')} | {cell('truth_relations_available')} |")
    lines+=['','## Strongest archived reference: the error breakdown','',
        'The archived common38 baseline is retained as the strongest conventional reference, alongside the matched condition-corrected baseline. The following rows partition its top-1 errors without excluding difficult or unmeasured cases.','',
        '| Error stratum | Queries |','| --- | ---: |']
    for name,count in models['archived_common38']['mutually_exclusive_error_strata'].items():lines.append(f'| {name.replace("_"," ")} | {count} |')
    lines+=['','## Availability and correct versus incorrect cases','',
        '| Reference / cohort | Queries | Graph present | Common assignment present | True-candidate cross-spectrum relation present | Cohort MRR@25 |',
        '| --- | ---: | ---: | ---: | ---: | ---: |']
    for name in ('archived_common38','corrected_common38'):
        for cohort in ('all','top1_correct','top1_error','rr_at25_zero'):
            c=models[name]['cohorts'][cohort];counts=c['counts']
            lines.append(f"| {name} / {cohort} | {c['n']} | {counts['graph_available']} | {counts['assignment_available']} | {counts['truth_cross_spectrum_relations_available']} | {c['mrr_at25']:.9f} |")
    lines+=['','## What this can and cannot explain','',
        'Graph availability means that the measured spectrum graph can enter the neural representation. Common assignment availability means that G, V and MILP share a known selection channel. When that channel is unknown, the full supplied graph remains available. They are different coverage limits.','',
        'True-candidate node and relation counts describe whether the correct candidate has supplied fragment explanations and factor links. They do not measure whether those explanations distinguish it from competitors. A no-node true candidate can still be ranked differently through unmatched-peak evidence or evidence against other candidates, so these counts are not strict recoverability bounds.','',
        'An association between baseline error and missing evidence cannot establish causation. Spectrum count, conditions and molecular difficulty may affect both. These tables help separate evidence coverage limits from an inert computation, but only the separate frozen ranking comparison measures improvement.','',
        'The reader checks every tensor/receipt against the census, but loads only candidate offsets and factor-type arrays for this analysis; it does not reload node features or relation incidence matrices. `coverage-diagnostic.json` includes all per-query counts and ranks, the exact input hashes and four baseline cohorts.','',
        'Reproduce with `python -B coverage_diagnostic.py` from this directory.']
    (HERE/'coverage-diagnostic.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({name:dict(mrr=m['mrr_at25'],top1_errors=m['top1_errors'],error_coverage=m['cohorts']['top1_error']['counts'],error_strata=m['mutually_exclusive_error_strata']) for name,m in models.items()},indent=2))


if __name__=='__main__':run()
