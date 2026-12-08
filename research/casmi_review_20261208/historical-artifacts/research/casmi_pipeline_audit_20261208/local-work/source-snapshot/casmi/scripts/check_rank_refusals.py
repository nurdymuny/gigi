"""Check the two captured development-only optimizer refusals under one solver."""
import os
os.environ['OPENBLAS_NUM_THREADS']='4'
import sys,json,hashlib,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from casmi.rank_certified import RankProblem,solve_support
from casmi.rank_voracity import RankProblem as Original
CACHE=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/rank-refusals'
OUT=ROOT/'evidence/rank-solver'


def main():
    OUT.mkdir(parents=True,exist_ok=True);records=[]
    for name in ['failed-fit','failed-fit-1']:
        path=CACHE/(name+'.npz');d=np.load(path);penalty=float(d['penalty'])
        args=(d['x'],d['offset'],d['starts'],d['truth'],penalty)
        old=Original(*args);p=RankProblem(*args)
        initial=p.evaluate(d['theta'],hessian=False)[0]
        np.testing.assert_allclose(initial,old.evaluate(d['theta'],hessian=False)[0],rtol=0,atol=1e-9)
        started=time.perf_counter();fit,certificate=solve_support(p,tuple(range(d['x'].shape[1])))
        assert certificate['gap_bound']<=1e-10
        records.append(dict(case=name,input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                            original=json.loads((CACHE/(name+'.json')).read_text()),
                            same_point_objective_discrepancy=abs(initial-old.evaluate(d['theta'],hessian=False)[0]),
                            new_loss=fit.loss,certificate=certificate,seconds=time.perf_counter()-started))
    (OUT/'real-refusals.json').write_text(json.dumps(records,indent=2)+'\n');print(json.dumps(records,indent=2))


if __name__=='__main__':main()
