import os
os.environ['OPENBLAS_NUM_THREADS']='4'
import sys,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.run_rank_development import stage,fit_option,load
import casmi.rank_voracity as numerical
OUT=Path(os.environ['LOCALAPPDATA'])/'DavisGeometric/voracity-casmi26/rank-refusals'
OUT.mkdir(parents=True,exist_ok=True)
FOLD=int(sys.argv[1]) if len(sys.argv)>1 else 2
METHOD='dense' if FOLD==1 else 'forward_swap'
PENALTY=.1 if FOLD==1 else 1.
original=numerical.minimize
def capture(fun,*args,**kwargs):
    result=original(fun,*args,**kwargs)
    if not result.success:
        cells=[c.cell_contents for c in fun.__closure__]
        problem=next(v for v in cells if isinstance(v,numerical.RankProblem));support=next(v for v in cells if isinstance(v,tuple))
        value,g,h=problem.evaluate(result.x,support)
        np.savez_compressed(OUT/f'failed-fit-{FOLD}.npz',x=problem.x[:,support],offset=problem.offset,starts=problem.starts,truth=problem.truth,
                            penalty=problem.penalty,theta=result.x)
        info=dict(message=str(result.message),iterations=int(result.nit),support=list(support),loss=value,gradient_norm=float(np.linalg.norm(g)),
                  strong_convexity_gap_bound=float(g@g/(2*problem.penalty)),condition=float(np.linalg.cond(h)),
                  column_max=np.max(abs(problem.x[:,support]),axis=0).tolist())
        (OUT/f'failed-fit-{FOLD}.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=2),flush=True)
    return result
numerical.minimize=capture
data,matrices=load();r=json.loads((ROOT/f'evidence/fold-experiment/variance-0-{FOLD}.json').read_text());idx={g['key']:i for i,g in enumerate(data.groups)}
train=[idx[k] for k in r['train']];hold=[idx[k] for k in r['inner_validation']];fit=[i for i in train if i not in set(hold)]
prepared=stage(data,matrices['bits'],matrices['base8'],fit,hold,'refusal probe')
fit_option(data,prepared,'raw','hash',METHOD,PENALTY)
