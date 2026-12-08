"""Replay the archived baseline before F2 fitting; no new model or fresh data."""
import os
os.environ['OMP_NUM_THREADS']='2';os.environ['OPENBLAS_NUM_THREADS']='2'
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from scipy import sparse
from scripts.run_fragment_f2 import CACHE,OUT,sha,write,offsets,Dataset


def main():
    root=CACHE/'bits-v1/development'
    freeze=json.loads((ROOT/'evidence/ranking-development-v2/freeze.json').read_text())
    assert sha(root/'manifest.json')==freeze['input_manifest']
    manifest=json.loads((root/'manifest.json').read_text())
    for name in ('groups.json','layout.npz','base8.npz'):assert sha(root/name)==manifest['files'][name]
    groups=json.loads((root/'groups.json').read_text())
    fresh=set(pd.read_csv(ROOT/'evidence/bit-holdout/reservation.csv').official_key)
    assert not fresh&{g['key'] for g in groups}
    layout=np.load(root/'layout.npz');data=Dataset(groups,layout['lengths'],layout['baseline'])
    base=sparse.load_npz(root/'base8.npz');index={g['key']:i for i,g in enumerate(groups)};scores={}
    for fold in range(5):
        prior=json.loads((ROOT/f'evidence/ranking-development-v2/fold-{fold}.json').read_text())
        train=[index[k] for k in prior['train']];external=[index[k] for k in prior['test']]
        hold=[index[k] for k in prior['inner_validation']];fit=[i for i in train if i not in set(hold)]
        offsets(data,base,prior['inner_stage'],fit,hold)
        values=offsets(data,base,prior['outer_stage'],train,external)
        rr=data.scores(values,external);assert not scores.keys()&rr.keys();scores.update(rr)
    assert len(scores)==1280
    report=dict(folds=5,stages_replayed=10,molecules=1280,all_archived_reciprocal_ranks_exact=True,
                mrr=float(np.mean(list(scores.values()))),top1=sum(v==1 for v in scores.values()),
                input_manifest_sha256=sha(root/'manifest.json'),holdout_sealed=True)
    write(OUT/'baseline-replay.json',report);print(json.dumps(report,indent=2))


if __name__=='__main__':main()
