"""Independent counter and scoring checks. python verify.py [completed]"""
from pathlib import Path
import json
import sys
import numpy as np

root = Path(sys.argv[1] if len(sys.argv)>1 else "completed")
panel,rows,scores = [json.loads((root/(name+".json")).read_text()) for name in ("panel","rows","scores")]

def count(clauses,first):
    def bit(lit):
        return 1<<(abs(lit)-1)
    masks = [(sum(bit(x) for x in c if x>0),sum(bit(x) for x in c if x<0)) for c in clauses]
    full = (1<<48)-1
    stops = 0
    def dfs(t,f):
        nonlocal stops
        work = calls = conflicts = 0
        while True:
            remaining = full ^ (t|f)
            for j,(p,n) in enumerate(masks,1):
                if (p&t)|(n&f):
                    continue
                u = (p|n)&remaining
                if not u:
                    stops += 1
                    return False,work+j,calls,conflicts+1
                if not (u&(u-1)):
                    stops += 1
                    work += j
                    t |= u&p
                    f |= u&n
                    break
            else:
                work += len(masks)
                if not remaining:
                    return True,work,calls,conflicts
                v = remaining&-remaining
                for val in (first,not first):
                    success,w,c,b = dfs(t|v if val else t,f if val else f|v)
                    work += w
                    calls += c+1
                    conflicts += b
                    if success:
                        return True,work,calls,conflicts
                return False,work,calls,conflicts
    success,w,c,b = dfs(0,0)
    assert success
    return dict(work=2*w,attempts=c,conflicts=b),stops

assert len(rows)==1728 and len(panel)==72
for index,r in enumerate(rows):
    f,j,k = r["family"],r["variant"],r["k"]
    assert index==24*f+12*(k-2)+j
    binary = panel[f]["variants"][j]
    for label in ("false","true"):
        stats,stops = count(binary,label=="true")
        if k==3:
            # Each binary clause costs six literals except when a scan
            # stops at its first copy. With 49 false, each unit or
            # conflict saves the last three.
            stats["work"] = 720+3*stats["work"]
            if label=="false":
                stats["work"] -= 3*stops
            stats["attempts"] += 1
        assert stats==r[label],(index,label,stats,r[label])
for k in (2,3):
    group = [r for r in rows if r["k"]==k]
    for label in ("false","true"):
        record = scores[str(k)+"_"+label]
        data = np.array([[r["interior"]["negative"]/(46+k),r["origin"]["negative"]/(46+k),
                          r["positive"],r["offdiag"],r[label]["work"]] for r in group])
        centered = data.reshape(72,12,5)
        centered = (centered-centered.mean(axis=1,keepdims=True)).reshape(-1,5)
        y = centered[:,4]
        for name,cols in dict(interior=[0],origin=[1],cheap=[2,3],combined=[2,3,0]).items():
            X = centered[:,cols]
            beta = np.array(record["coefficients"][name])
            residual = y-X@beta
            assert np.allclose(X[:288].T@residual[:288],0,atol=1e-5)
            predicted = 1-np.linalg.norm(residual[288:])**2/np.linalg.norm(y[288:])**2
            assert np.isclose(predicted,record[name],atol=1e-12)
print("PASS: 3456 solver counters, 16 fits and held-out scores")
