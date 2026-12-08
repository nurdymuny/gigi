"""Compare solver settings on the archived incident, without editing core."""
import json
from pathlib import Path
import time
from unittest.mock import patch
import numpy as np
from scipy.optimize import Bounds
import joint
import bank

HERE=Path(__file__).resolve().parent
DEST=HERE/'local-work/certification-incident'


def main():
    case=bank.read(DEST/'case.json');replay=bank.read(DEST/'v1-reproduction.json')
    problem=joint.build(case['observations']);bad=replay['violating_components'][0]
    sub,_=joint.restrict(problem,bad['global_indices']);chosen=bad['assignments']['greedy'];n=len(sub.node_ids)
    x=np.zeros(n);x[chosen]=1.
    z=np.array([min(sum(w*x[i] for i,w in zip(f.left_indices,f.left_values)),sum(w*x[i] for i,w in zip(f.right_indices,f.right_values))) for f in sub.factors])
    witness=np.r_[x,z];direct=sub.score(chosen)
    original=joint.milp;results=[];default_scale=joint.SCALE
    variants=[('default',{},1e6,False),('presolve_off',{'presolve':False},1e6,False),
              ('tighter',dict(mip_feasibility_tolerance=1e-10,primal_feasibility_tolerance=1e-10,dual_feasibility_tolerance=1e-10),1e6,False),
              ('scale_1000',{},1000.,False),('scale_1',{},1.,False),('fix_known_feasible',{},1e6,True)]
    try:
        for name,overrides,scale,fixed in variants:
            captured={};joint.SCALE=scale
            def invoke(c,**kwargs):
                kwargs['options'].update(overrides)
                constraints=kwargs['constraints'];activity=constraints.A@witness
                captured.update(witness_objective=float(-c@witness/scale),witness_score=direct,
                    max_constraint_violation=float(max(0.,np.max(activity-constraints.ub),np.max(constraints.lb-activity))),
                    max_bound_violation=float(max(0.,np.max(witness-kwargs['bounds'].ub),np.max(kwargs['bounds'].lb-witness))))
                if fixed:
                    lb=kwargs['bounds'].lb.copy();ub=kwargs['bounds'].ub.copy();lb[:n]=x;ub[:n]=x;kwargs['bounds']=Bounds(lb,ub)
                raw=original(c,**kwargs)
                captured.update(raw_status=int(raw.status),raw_message=str(raw.message),raw_fun=float(raw.fun) if raw.fun is not None else None,
                    raw_dual_bound=float(raw.mip_dual_bound) if getattr(raw,'mip_dual_bound',None) is not None else None,
                    raw_gap=float(raw.mip_gap) if getattr(raw,'mip_gap',None) is not None else None)
                return raw
            began=time.perf_counter()
            with patch('joint.milp',side_effect=invoke):
                try:r=joint._milp_component(sub,2.,100000);outcome={k:v for k,v in r.items() if k!='assignment'}
                except Exception as exc:outcome=dict(error=type(exc).__name__+': '+str(exc))
            results.append(dict(variant=name,scale=scale,overrides=overrides,fixed_assignment=fixed,seconds=time.perf_counter()-began,**captured,**outcome))
    finally:joint.SCALE=default_scale
    output=dict(case_sha256=bank.sha(DEST/'case.json'),core_source_sha256=bank.sha(HERE/'joint.py'),variants=results,
        no_core_file_modified=True,no_labels_compared=True)
    destination=DEST/'solver-variants.json'
    if destination.exists():raise ValueError('preserve existing variant evidence')
    destination.write_text(json.dumps(bank.native(output),indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps(output,indent=2))


if __name__=='__main__':main()
