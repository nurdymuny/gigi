"""Independent read-only checks of the frozen opened-development neural run.

Writes only explicitly suffixed evaluation-review JSON/report files. No model fitting or inference,
fresh measurements, checkpoint modifications, worker restarts or retuning.
"""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import os
import re
import time
import numpy as np

HERE=Path(__file__).resolve().parent
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26'
CASMI=HERE.parents[2]/'voracity-casmi26'
GROUPS_PIN='26323348786ad683c088da000fb18f8cfc08bc6526a382092d7b87d4fb274022'
RESERVATION_PIN='a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d'
METHODS=('greedy','voracity','milp','selection_blind','unlinked')


def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def require(ok,message):
    if not bool(ok):raise AssertionError(message)
def write(path,value):
    path=Path(path);tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8');os.replace(tmp,path)


def query_metrics(groups,starts,score,ids):
    rr=[];ranks=[];orders=[]
    for qi in ids:
        a,b=map(int,starts[qi:qi+2]);candidates=groups[qi]['candidates']
        require(len(candidates)==b-a and np.isfinite(score[a:b]).all(),'Invalid candidate scores')
        order=sorted(range(b-a),key=lambda j:(-float(score[a+j]),candidates[j]))
        answer=groups[qi]['key']
        rank=order.index(candidates.index(answer))+1 if answer in candidates else None
        orders.append(order);ranks.append(rank);rr.append(1./rank if rank is not None and rank<=25 else 0.)
    return dict(ids=list(ids),rr=rr,ranks=ranks,orders=orders,mrr=float(np.mean(rr)))


def compare_metrics(actual,expected):
    for name in ('ids','rr','ranks','orders'):
        require(actual[name]==expected[name],'External metric mismatch: '+name)
    require(abs(actual['mrr']-expected['mrr'])<1e-15,'MRR mismatch')


def motion(groups,starts,before,after):
    ids=list(range(len(groups)))
    a=query_metrics(groups,starts,before,ids);b=query_metrics(groups,starts,after,ids)
    differences=np.asarray(b['rr'])-np.asarray(a['rr'])
    return dict(changed_score_queries=sum(bool(np.any(abs(before[x:y]-after[x:y])>1e-9)) for x,y in zip(starts[:-1],starts[1:])),
        changed_full_orders=sum(x!=y for x,y in zip(a['orders'],b['orders'])),
        changed_top25_orders=sum(x[:25]!=y[:25] for x,y in zip(a['orders'],b['orders'])),
        changed_true_ranks=sum(x!=y for x,y in zip(a['ranks'],b['ranks'])),
        better_rr=int(np.sum(differences>0)),worse_rr=int(np.sum(differences<0)),tied_rr=int(np.sum(differences==0)))


def finite_json(value,path=''):
    if isinstance(value,float):require(math.isfinite(value),'Nonfinite numerical log/checkpoint: '+path)
    elif isinstance(value,dict):
        for k,v in value.items():finite_json(v,path+'.'+k)
    elif isinstance(value,list):
        for i,v in enumerate(value):finite_json(v,path+f'[{i}]')


class Reviewer:
    def __init__(self,run_directory,log_a,log_b,output_suffix):
        self.run=Path(run_directory).resolve()
        require(self.run.parent==(HERE/'local-work').resolve() and self.run.name.startswith('neural-run-'),
                'Explicit run directory must be a local-work/neural-run-* folder')
        require(re.fullmatch(r'v[1-9][0-9]*',output_suffix) is not None,'Explicit v-number output suffix required')
        self.output_suffix=output_suffix
        self.log_paths=[Path(log_a).resolve(),Path(log_b).resolve()]
        require(len(set(self.log_paths))==2 and all(p.parent==HERE for p in self.log_paths),'Two distinct local worker logs required')
        self.freeze=read(self.run/'freeze.json');self.freeze_sha=sha(self.run/'freeze.json')
        require(tuple(self.freeze['methods'])==METHODS,'Unexpected methods')
        require(self.freeze['fresh_holdout_sealed'] and not self.freeze['live_gigi_engine'],'Invalid scope claims')
        self.groups_path=CACHE/'bits-v1/development/groups.json'
        require(sha(self.groups_path)==GROUPS_PIN,'Opened groups changed')
        self.groups=read(self.groups_path)
        reserve=CASMI/'evidence/bit-holdout/reservation.csv'
        require(sha(reserve)==RESERVATION_PIN,'Reservation identities changed')
        with reserve.open(encoding='utf-8-sig',newline='') as stream:fresh={r['official_key'] for r in csv.DictReader(stream)}
        require(len(self.groups)==1280 and not fresh&{g['key'] for g in self.groups},'Unadmitted query')
        self.starts=np.r_[0,np.cumsum([len(g['candidates']) for g in self.groups])]
        require(int(self.starts[-1])==165444,'Candidate count changed')
        require(all(len(g['candidates'])==len(set(g['candidates'])) for g in self.groups),'Duplicate candidates')
        self.fold_records=[read(HERE/f'offset-fold-{f}.json') for f in range(5)]
        external=[]
        for record in self.fold_records:
            inner=record['stages']['inner'];outer=record['stages']['outer']
            require(not set(inner['training_ids'])&set(inner['external_ids']),'Inner overlap')
            require(set(inner['training_ids'])|set(inner['external_ids'])==set(outer['training_ids']),'Inner partition changed')
            require(not set(outer['training_ids'])&set(outer['external_ids']),'Outer overlap')
            require(set(outer['training_ids'])|set(outer['external_ids'])==set(range(1280)),'Outer partition changed')
            external.extend(outer['external_ids'])
        require(len(external)==1280 and sorted(external)==list(range(1280)),'External coverage not exact')
        self.verified={};self.announced=set();self.log_positions={};self.hash_cache={}
        self.check_bindings()

    def check_bindings(self,full=False):
        require(sha(self.run/'freeze.json')==self.freeze_sha,'Run freeze changed during execution')
        for text,digest in self.freeze['bindings'].items():
            path=Path(text);stat=path.stat();stamp=(stat.st_size,stat.st_mtime_ns)
            if full or self.hash_cache.get(text)!=stamp:
                require(sha(path)==digest,'Frozen binding changed: '+text);self.hash_cache[text]=stamp

    def logs(self):
        events=[]
        for path in self.log_paths:
            name=path.name
            if not path.exists():continue
            text=path.read_text(encoding='utf-8',errors='replace')
            lines=text.splitlines();previous=self.log_positions.get(name,0)
            for line in lines[previous:]:
                require(not re.search(r'Traceback|(?:Value|Runtime|Assertion|Memory|Type|Key)Error:|\bnonfinite\b|\brefus(?:al|ed)\b',line,re.I),name+': '+line)
                if line.startswith('{'):
                    try:value=json.loads(line)
                    except json.JSONDecodeError:continue
                    finite_json(value,name)
                    if 'fold' in value or 'epoch' in value:events.append(dict(log=name,record=value))
            # A writer may still be appending the last line; examine it again.
            self.log_positions[name]=len(lines)-(bool(lines) and not text.endswith('\n'))
        return events

    def check_result(self,fold,method):
        folder=self.run/f'fold-{fold}'/method;path=folder/'result.json'
        if not path.exists():return None
        record=read(path);finite_json(record,'result')
        require(record['fold']==fold and record['method']==method,'Method/fold relabeling')
        require(record['freeze_sha256']==self.freeze_sha,'Result freeze mismatch')
        require(record['fresh_holdout_sealed'],'Result holdout claim changed')
        scorepath=folder/'external.npz';require(sha(scorepath)==record['external_sha256'],'External score hash changed')
        outer=self.fold_records[fold]['stages']['outer'];inner=self.fold_records[fold]['stages']['inner']
        ids=outer['external_ids'];require(record['outer_external_ids']==ids,'External role order mismatch')
        rows=np.concatenate([np.arange(self.starts[i],self.starts[i+1]) for i in ids])
        with np.load(scorepath,allow_pickle=False) as z:score=np.array(z['scores'])
        require(score.shape==(165444,),'Score shape changed')
        require(np.isfinite(score[rows]).all(),'External score missing/nonfinite')
        outside=np.ones(165444,bool);outside[rows]=False
        require(np.isnan(score[outside]).all(),'Nonexternal score rows unexpectedly filled')
        saved=read(folder/'inner-complete.json');finite_json(saved,'inner')
        require(saved['fold']==fold and saved['method']==method,'Inner method/fold changed')
        require(saved['freeze_sha256']==self.freeze_sha,'Inner freeze changed')
        require(saved['training_ids']==inner['training_ids'] and saved['validation_ids']==inner['external_ids'],'Inner roles changed')
        choices={int(k):v for k,v in saved['validation_mrr'].items()}
        require(set(choices)=={0,1,2,4},'Checkpoint options changed')
        selected=sorted(choices,key=lambda e:(-choices[e],e))[0]
        require(selected==saved['selected_epoch']==record['selected_epoch'],'Wrong selected checkpoint')
        require({int(k):v for k,v in record['inner_validation_mrr'].items()}==choices,'Validation scores changed')
        fallback=None
        if selected==0:
            with np.load(HERE/f'offset-fold-{fold}.npz',allow_pickle=False) as z:reference=z['outer_common_external'][rows]
            require(np.array_equal(score[rows],reference),'Zero correction did not preserve exact reference')
            fallback=True
        actual=query_metrics(self.groups,self.starts,score,ids);compare_metrics(actual,record['external_metrics'])
        value=dict(fold=fold,method=method,selected_epoch=selected,queries=len(ids),mrr=actual['mrr'],
                   exact_zero_fallback=fallback,external_sha256=record['external_sha256'],result_sha256=sha(path),
                   max_replay_error=max((r['max_two_pass_replay_error'] for r in record['inner_history']+record['outer_history']),default=0.))
        self.verified[(fold,method)]=(value,score,actual)
        return value

    def final(self):
        require(len(self.verified)==25,'Not all method/folds complete')
        path=HERE/'ranking-summary.json'
        if not path.exists():return None
        summary=read(path);finite_json(summary,'summary');self.check_bindings(full=True)
        require(summary['freeze_sha256']==self.freeze_sha,'Summary freeze mismatch')
        require(summary['queries']==1280 and summary['candidate_entries']==165444,'Summary universe changed')
        require(summary['fresh_holdout_sealed'] and not summary['live_gigi_engine'],'Summary scope changed')
        require(sha(self.run/'external-all.npz')==summary['external_sha256'],'Full external score hash changed')
        with np.load(self.run/'external-all.npz',allow_pickle=False) as z:merged={k:np.array(z[k]) for k in z.files}
        with np.load(HERE/'offset-external.npz',allow_pickle=False) as z:
            for actual,saved in (('corrected_b0','baseline'),('common38','common38')):
                require(np.array_equal(merged[actual],z[saved]),'Corrected comparator changed')
        with np.load(HERE/'archived-reference.npz',allow_pickle=False) as z:
            for actual,saved in (('archived_b0','baseline'),('archived_common38','common38')):
                require(np.array_equal(merged[actual],z[saved]),'Archived comparator changed')
        for method in METHODS:
            values=np.full(165444,np.nan);coverage=[];choices=[]
            for fold in range(5):
                record,score,metric=self.verified[(fold,method)]
                ids=self.fold_records[fold]['stages']['outer']['external_ids'];coverage.extend(ids)
                rows=np.concatenate([np.arange(self.starts[i],self.starts[i+1]) for i in ids]);values[rows]=score[rows]
                choices.append(record['selected_epoch'])
            require(sorted(coverage)==list(range(1280)) and len(coverage)==1280,'Method external coverage changed')
            require(np.array_equal(values,merged[method]),'Merged method scores differ from fold artifacts')
            require(choices==summary['selected_epochs'][method],'Reported selections changed')
        metrics={name:query_metrics(self.groups,self.starts,scores,list(range(1280))) for name,scores in merged.items()}
        reported=read(self.run/'external-metrics.json')
        for name,result in metrics.items():
            compare_metrics(result,reported[name]);require(abs(summary['mrr'][name]-result['mrr'])<1e-15,'Summary MRR arithmetic mismatch')
        comparisons={}
        for name,result in summary['comparisons'].items():
            first,second=name.split('_minus_')
            delta=np.asarray(metrics[first]['rr'])-np.asarray(metrics[second]['rr'])
            rng=np.random.default_rng(628431)
            draws=delta[rng.integers(1280,size=(2000,1280))].mean(axis=1)
            ci=np.quantile(draws,[.025,.975])
            require(abs(float(delta.mean())-result['mean'])<1e-15,'Paired mean mismatch')
            require(np.allclose(ci,result['ci95'],rtol=0,atol=1e-15),'Bootstrap interval mismatch')
            require(motion(self.groups,self.starts,merged[second],merged[first])==result['movement'],'Movement accounting mismatch')
            comparisons[name]=dict(mean=float(delta.mean()),ci95=ci.tolist())
        return dict(mrr={k:v['mrr'] for k,v in metrics.items()},comparisons=comparisons,
                    summary_sha256=sha(path),external_scores_sha256=summary['external_sha256'],sources_unchanged=True,
                    all_method_external_coverage_exact=True,all_metrics_and_intervals_replayed=True)

    def report(self,events,final=None,error=None):
        records=[v[0] for _,v in sorted(self.verified.items())]
        value=dict(status='failed' if error else 'complete_pass' if final else 'pending',
                   frozen_run_sha256=self.freeze_sha,checked_method_folds=len(records),expected_method_folds=25,
                   records=records,final=final,error=error,latest_events=events,
                   reviewer_source_sha256=sha(Path(__file__)),run_directory=str(self.run),worker_logs=[str(p) for p in self.log_paths],
                   output_suffix=self.output_suffix,no_fitting_or_inference=True,
                   opened_labels_used_for_metric_replay_only=True,fresh_holdout_sealed=True)
        write(HERE/f'evaluation-review-{self.output_suffix}.json',value)
        lines=['# Independent evaluation review','',f"Status: **{value['status']}**; {len(records)}/25 method/fold results verified.",'',
               'The checker reads the frozen opened-development artifacts only. It does not fit, infer, restart workers, alter models or access fresh measurements.',
               '',f'Frozen run SHA-256: `{self.freeze_sha}`.','',
               'Checks cover frozen source/input bindings, exact method/fold identity, nested roles and checkpoint choice, candidate axes, score hashes, external metrics and exact zero fallback. Final completion also requires all 1,280 external identities for every method and independent summary/interval/movement arithmetic.','']
        if error:lines+=['Failure: '+error,'']
        if records:
            lines+=['| Fold | Method | Epoch | Queries | MRR@25 |','|---|---|---:|---:|---:|']
            lines += [f"| {r['fold']} | {r['method']} | {r['selected_epoch']} | {r['queries']} | {r['mrr']:.9f} |" for r in records]
        if final:lines+=['','All frozen bindings and final arithmetic passed. These remain repeatedly opened development results, not a fresh-holdout or Kaggle evaluation.']
        (HERE/f'evaluation-review-{self.output_suffix}-report.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--watch',action='store_true');parser.add_argument('--interval',type=float,default=30.)
    parser.add_argument('--run-directory',required=True)
    parser.add_argument('--log-a',required=True);parser.add_argument('--log-b',required=True)
    parser.add_argument('--output-suffix',required=True)
    args=parser.parse_args();review=Reviewer(args.run_directory,args.log_a,args.log_b,args.output_suffix)
    while True:
        try:
            review.check_bindings();events=review.logs()
            for event in events:
                if 'fold' in event['record']:print(json.dumps(dict(kind='worker_checkpoint',**event)),flush=True)
            for fold in range(5):
                for method in METHODS:
                    record=review.check_result(fold,method)
                    if record and (fold,method) not in review.announced:
                        print(json.dumps(dict(kind='verified_completed_method_fold',**record)),flush=True);review.announced.add((fold,method))
            final=review.final() if len(review.verified)==25 else None
            review.report(events,final=final)
            if final:print(json.dumps(dict(kind='complete_pass',**final)),flush=True);return
            if not args.watch:print(json.dumps(dict(kind='pending',checked_method_folds=len(review.verified))),flush=True);return
        except Exception as exc:
            review.report([],error=f'{type(exc).__name__}: {exc}')
            print(json.dumps(dict(kind='review_failure',error=f'{type(exc).__name__}: {exc}')),flush=True);raise
        time.sleep(max(1.,min(args.interval,60.)))


if __name__=='__main__':main()
