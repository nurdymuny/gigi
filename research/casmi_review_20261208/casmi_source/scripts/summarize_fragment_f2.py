"""Descriptive post-fit diagnostics; no fitting, selection, or fresh measurements."""
import json,sys
from pathlib import Path
from collections import Counter
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.run_fragment_f2 import load,OUT,write,METHODS,KAPPAS


def main():
    assert (OUT/'audit.json').is_file(),'run the independent prediction audit first'
    data,base,banks,available,fresh=load()
    census=json.loads((OUT/'common-spectrum-census.json').read_text());records=census['records']
    changes={}
    for method in ('greedy_swap','voracity','milp','no_edges'):
        changes[method]={}
        for ki,kappa in enumerate(KAPPAS):
            delta=banks[method][ki,:,4:]-banks['greedy'][ki,:,4:]
            different=np.any(np.abs(delta)>1e-12,axis=1)
            changes[method][str(kappa)]=dict(candidate_entries=int(different.sum()),
                molecules=sum(bool(different[a:b].any()) for a,b in zip(data.starts[:-1],data.starts[1:])),
                max_absolute_feature_difference=float(np.max(np.abs(delta))))
    totals={m:{} for m in ('baseline','b1')+METHODS}
    for fold in range(5):
        result=json.loads((OUT/f'fold-{fold}.json').read_text())
        for m in totals:totals[m].update(result['scores'][m])
    ranks={}
    for method in ('b1',)+METHODS:
        for reference in ('baseline','b1','greedy','milp'):
            if method==reference:continue
            delta=np.array([totals[method][g['key']]-totals[reference][g['key']] for g in data.groups])
            ranks[f'{method}_minus_{reference}']=dict(better=int((delta>0).sum()),worse=int((delta<0).sum()),
                equal=int((delta==0).sum()),mean=float(delta.mean()),
                unavailable_changed=int(np.count_nonzero(delta[~available])))
    report=dict(scope='descriptive after-fit diagnostics only; no new model selection',
        first_failure_reason_counts=dict(Counter(reason for r in records for reason in r['reasons'].values())),
        metadata_common_spectra=sum(r['metadata_common'] for r in records),
        graph_checks_removed_spectra=sum(r['metadata_common']-r['common_spectra'] for r in records),
        aggregate_worker_seconds=sum(r['seconds'] for r in records),
        aggregate_solver_seconds={m:sum(r['timings'][m] for r in records) for m in METHODS},
        work_limit_exhaustions={m:sum(r['budget_exhaustions'][m] for r in records) for m in METHODS},
        averaged_relational_features_different_from_greedy=changes,reciprocal_rank_changes=ranks)
    write(OUT/'diagnostics.json',report)
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
