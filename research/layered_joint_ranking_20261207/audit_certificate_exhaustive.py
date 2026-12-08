"""Independently enumerate the preserved 47-node certificate counterexample."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import hashlib
import itertools
import json
import math
from pathlib import Path
import time
import numpy as np

HERE=Path(__file__).resolve().parent
DEST=HERE/'local-work/certification-incident-34-1'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    began=time.perf_counter()
    data=json.loads((DEST/'v2-reproduction.json').read_text())
    broken=[r for r in data['components'] if r['canonical_score']>-r['raw_bound']/1e6+1e-8]
    assert len(broken)==1
    item=broken[0];n=item['node_count'];factors=item['problem_factors']
    assert n==47 and len(factors)==39
    unary=np.array(item['problem_unary']);peaks=item['problem_peaks']
    groups={}
    for i,peak in enumerate(peaks):groups.setdefault(peak,[]).append(i)
    choices=[[-1]+ids for _,ids in sorted(groups.items())]
    expected=math.prod(map(len,choices));assert expected==62424
    left=np.zeros((n,len(factors)));right=np.zeros_like(left)
    coefficients=np.array([f['coefficient'] for f in factors])
    for fi,f in enumerate(factors):
        for i,w in zip(f['left_indices'],f['left_values']):left[i,fi]+=w
        for i,w in zip(f['right_indices'],f['right_values']):right[i,fi]+=w
    iterator=iter(itertools.product(*choices));best=-math.inf;best_assignment=None;count=0
    while True:
        batch=list(itertools.islice(iterator,2048))
        if not batch:break
        x=np.zeros((len(batch),n))
        for row,selection in enumerate(batch):
            for index in selection:
                if index>=0:x[row,index]=1.
        values=x@unary+np.minimum(x@left,x@right)@coefficients
        ix=int(np.argmax(values));score=float(values[ix]);assignment=sorted(i for i in batch[ix] if i>=0)
        if score>best:best=score;best_assignment=assignment
        count+=len(batch)
    assert count==expected
    chosen=set(best_assignment)
    direct=math.fsum(unary[i] for i in chosen)+math.fsum(
        f['coefficient']*min(math.fsum(w for i,w in zip(f['left_indices'],f['left_values']) if i in chosen),
                             math.fsum(w for i,w in zip(f['right_indices'],f['right_values']) if i in chosen)) for f in factors)
    assert abs(best-direct)<1e-14
    bound=-item['raw_bound']/1e6
    assert direct>bound+1e-8
    result=dict(pass_all=True,method='all one-or-zero-per-peak assignments, independent dense min-factor evaluation plus direct scalar replay',
        no_joint_or_search_imports=True,nodes=n,factors=len(factors),peak_groups=len(groups),
        peak_group_sizes=[len(ids) for _,ids in sorted(groups.items())],enumerated_assignments=count,
        optimum_score=direct,optimum_assignment=best_assignment,
        claimed_native_bound=bound,claimed_native_score=item['decoded_score'],canonical_feasible_score=item['canonical_score'],
        optimum_exceeds_claimed_bound=direct-bound,canonical_reaches_optimum=abs(direct-item['canonical_score'])<1e-12,
        native_status=item['raw_status'],native_gap=item['raw_gap'],native_message=item['raw_message'],
        source_sha256=sha(Path(__file__)),reproduction_sha256=sha(DEST/'v2-reproduction.json'),case_sha256=sha(DEST/'case.json'),
        no_labels_compared=True,no_fresh_measurements_read=True,no_frozen_sources_changed=True,seconds=time.perf_counter()-began)
    output=DEST/'independent-exhaustive-audit.json'
    if output.exists():raise ValueError('preserve previous incident proof')
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
