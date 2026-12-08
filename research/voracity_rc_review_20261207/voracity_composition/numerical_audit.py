"""Inspect solver-dependent loss differences at extreme condition numbers."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import json
from itertools import combinations
from pathlib import Path
import numpy as np
from fixtures import new_cases
from algorithm import Solver
from benchmark import oracle
from rc import compose
out=[]
for c in new_cases():
    if c.family!='very_weak_direction':continue
    p=c.problem;s=Solver(p);best=s.fit(())
    for k in range(1,p.budget+1):
        for S in combinations(range(p.dictionary.shape[1]),k):
            trial=s.fit(S)
            if s.better(trial,best):best=trial
    rc=compose(p);ref=oracle(p)
    out.append(dict(case=c.name,numpy_exhaustive_support=best.support,numpy_exhaustive_loss=best.loss,rc_support=rc.fit.support,rc_loss=rc.fit.loss,gelsy_support=ref.fit.support,gelsy_loss=ref.fit.loss,rc_minus_numpy=rc.fit.loss-best.loss,rc_minus_gelsy=rc.fit.loss-ref.fit.loss))
Path('results/numerical_audit.json').write_text(json.dumps(out,indent=2));print('maximum same-solver RC/exhaustive loss discrepancy',max(abs(x['rc_minus_numpy']) for x in out));print('maximum independent solver discrepancy',max(abs(x['rc_minus_gelsy']) for x in out))
