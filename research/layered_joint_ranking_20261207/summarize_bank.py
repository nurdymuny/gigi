"""Descriptive optimizer receipts after the frozen bank; never fits or selects."""
import argparse
import gzip
import json
from pathlib import Path
import numpy as np
from bank import read,sha,write,require

HERE=Path(__file__).resolve().parent

def summarize(bank):
    bank=Path(bank);census=read(bank/'census.json')
    require(census['mode']=='full' and census['queries']==1280,'complete full bank required')
    counts=dict(certified=0,voracity_better_greedy=0,voracity_equal_greedy=0,
                milp_better_voracity=0,voracity_at_milp=0,greedy_at_milp=0,
                group_moves=0,single_moves=0,unresolved=0,numerical_refusals=0,not_attempted=0)
    used=dict(candidate_entries=0,voracity_better_greedy=0,milp_better_voracity=0,
              voracity_at_milp=0,greedy_at_milp=0,queries_with_search_difference=0)
    times={m:[] for m in ('build','greedy','voracity','milp')};gaps={m:[] for m in ('greedy','voracity')}
    exhausted={m:0 for m in ('greedy','voracity')};work={m:0 for m in ('greedy','voracity')}
    method_visits={m:0 for m in ('greedy','voracity')};node_counts=[];factor_counts=[]
    for record in census['records']:
        path=bank/record['joint_trace_file'];require(sha(path)==record['joint_trace_sha256'],'trace changed')
        seen=0;query_search_difference=False
        with gzip.open(path,'rt',encoding='utf-8') as stream:
            for line in stream:
                row=json.loads(line);require(row['candidate_index']==seen,'candidate trace order changed');seen+=1
                if not row['attempted']:counts['not_attempted']+=1;continue
                times['build'].append(row['build_seconds']);times['milp'].append(row['milp']['elapsed_seconds'])
                node_counts.append(row['node_count']);factor_counts.append(row['factor_count'])
                if not row['certified']:
                    counts['unresolved']+=1
                    counts['numerical_refusals']+=int(row['milp']['status']=='numerical_refusal')
                    continue
                counts['certified']+=1
                g,v,m=(row[k]['score'] for k in ('greedy','voracity','milp'))
                require(v>=g-1e-9 and m>=v-1e-8,'optimizer ordering changed')
                counts['voracity_better_greedy']+=int(v>g+1e-8)
                counts['voracity_equal_greedy']+=int(abs(v-g)<=1e-8)
                counts['milp_better_voracity']+=int(m>v+1e-8)
                counts['voracity_at_milp']+=int(abs(m-v)<=1e-8)
                counts['greedy_at_milp']+=int(abs(m-g)<=1e-8)
                if record['joint_available']:
                    used['candidate_entries']+=1
                    used['voracity_better_greedy']+=int(v>g+1e-8)
                    used['milp_better_voracity']+=int(m>v+1e-8)
                    used['voracity_at_milp']+=int(abs(m-v)<=1e-8)
                    used['greedy_at_milp']+=int(abs(m-g)<=1e-8)
                    query_search_difference|=v>g+1e-8
                counts['group_moves']+=row['voracity']['accepted_pair_moves']
                counts['single_moves']+=row['voracity']['accepted_single_moves']
                for method in ('greedy','voracity'):
                    gaps[method].append(m-row[method]['score']);times[method].append(row[method]['seconds'])
                    exhausted[method]+=int(row[method]['exhausted']);work[method]+=row[method]['work']
                    method_visits[method]+=row[method]['factor_visits']
        require(seen==record['candidates'],'candidate trace count changed')
        used['queries_with_search_difference']+=int(query_search_difference)
    def describe(x):
        if not x:return dict(count=0)
        a=np.asarray(x);return dict(count=len(x),mean=float(a.mean()),median=float(np.median(a)),p95=float(np.quantile(a,.95)),maximum=float(a.max()),total=float(a.sum()))
    result=dict(scope='descriptive assignment quality, not molecule ranking',counts=counts,
        ranking_available_only=used,
        query_counts=dict(total=census['queries'],eligible=census['eligible_queries'],
            joint_available=census['joint_available_queries'],
            numerical_refusal=sum(bool(r['numerical_refusals']) for r in census['records']),
            other_unresolved=sum(bool(r['unresolved'] and not r['numerical_refusals']) for r in census['records'])),
        absolute_score_tolerance=1e-8,optimizer_gaps={k:describe(v) for k,v in gaps.items()},
        seconds={k:describe(v) for k,v in times.items()},budget_exhaustions=exhausted,
        objective_trial_totals=work,factor_visit_totals=method_visits,
        joint_nodes=describe(node_counts),joint_factors=describe(factor_counts),
        timing_caveat='Voracity includes shared greedy time; timings include machine load and are not isolated speed comparisons.',
        bank_census_sha256=sha(bank/'census.json'),source_sha256=sha(Path(__file__)),no_labels_used=True)
    write(HERE/'optimization-summary.json',result);print(json.dumps(result,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--bank',type=Path,default=HERE/'local-work/full-v4')
    summarize(parser.parse_args().bank)
