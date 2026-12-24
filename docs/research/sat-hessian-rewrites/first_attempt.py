"""Local replay of the registered matched SAT panel. Run with python study.py OUTDIR."""
import itertools
import json
import os
import random
import sys
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np
import z3

def panel(f):
    rng = random.Random(731901 + f)
    order = list(range(1, 49))
    rng.shuffle(order)
    target = [i * rng.choice((-1, 1)) for i in range(1, 49)]
    base = []
    for start in range(0, 48, 6):
        block = [target[i-1] for i in order[start:start+6]]
        base.extend([(block[0], block[1]), (block[0], -block[1])])
        for j in range(1, 6):
            base.append((-block[rng.randrange(j)], block[j]))
    used = {tuple(sorted(map(abs,c))) for c in base}
    pairs = [p for p in itertools.combinations(range(1,49),2) if p not in used]
    rng.shuffle(pairs)
    slots = list(range(120))
    rng.shuffle(slots)
    variants = []
    for _ in range(12):
        clauses = base.copy()
        for i,j in pairs[:64]:
            x,y = target[i-1],target[j-1]
            clauses.append(rng.choice(((x,y),(x,-y),(-x,y))))
        variants.append([clauses[i] for i in slots])
    point = [rng.choice(range(-3,4)) for _ in range(49)]
    return dict(family=f, target=target, point_quarters=point, variants=variants)

def lift(clauses):
    return [(*c, z) for c in clauses for z in (49,-49)]

def verify(clauses, target, lifted):
    vars = [z3.Bool("v%d" % i) for i in range(1,50)]
    def lit(x):
        var = vars[abs(x)-1]
        return var if x>0 else z3.Not(var)
    solver = z3.Solver()
    solver.add(*(z3.Or(*map(lit,c)) for c in clauses))
    chosen = [lit(x) for x in target]
    for extra in ([49,-49] if lifted else [None]):
        assert solver.check(*chosen,*([lit(extra)] if extra else [])) == z3.sat
    solver.add(z3.Not(z3.And(*chosen)))
    assert solver.check() == z3.unsat

def dpll(clauses,n,first):
    work = attempts = conflicts = 0
    k = len(clauses[0])
    def search(a):
        nonlocal work,attempts,conflicts
        while True:
            done = True
            for clause in clauses:
                work += k
                if work>5000000:
                    raise RuntimeError("inspection cap")
                unknown = 0
                true = False
                for x in clause:
                    v = a[abs(x)]
                    if not v:
                        unknown += 1
                        last = x
                    elif (v>0)==(x>0):
                        true = True
                if true:
                    continue
                done = False
                if not unknown:
                    conflicts += 1
                    return None
                if unknown==1:
                    a[abs(last)] = 1 if last>0 else -1
                    break
            else:
                if done:
                    return a
                i = a.index(0,1)
                for value in (first,-first):
                    attempts += 1
                    child = a.copy()
                    child[i] = value
                    result = search(child)
                    if result is not None:
                        return result
                return None
    model = search([0]*(n+1))
    assert model is not None
    return model[1:], dict(work=work,attempts=attempts,conflicts=conflicts)

def kosaraju(clauses,target):
    nodes = [x for i in range(1,49) for x in (i,-i)]
    graph,reverse = ({x:[] for x in nodes} for _ in range(2))
    for a,b in clauses:
        for u,v in ((-a,b),(-b,a)):
            graph[u].append(v)
            reverse[v].append(u)
    scans = 0
    def visit(x,adj,seen,finished):
        nonlocal scans
        seen.add(x)
        for y in adj[x]:
            scans += 1
            if y not in seen:
                visit(y,adj,seen,finished)
        finished.append(x)
    order,seen = [],set()
    for x in nodes:
        if x not in seen:
            visit(x,graph,seen,order)
    labels,seen = {},set()
    for x in reversed(order):
        if x not in seen:
            members = []
            visit(x,reverse,seen,members)
            labels.update(dict.fromkeys(members,len(labels)))
    assert all(labels[x]>labels[-x] for x in target)
    assert scans==4*len(clauses)
    return scans

def matrix(clauses,s):
    # Product of squared factors. Diagonal and mixed derivatives use
    # different coefficients because the diagonal differentiates one square.
    t = np.asarray(clauses)
    ind,sign = abs(t)-1,np.sign(t)
    L = 1-sign*s[ind]
    H = np.zeros((len(s),len(s)))
    for i,j in itertools.product(range(t.shape[1]),repeat=2):
        weight = np.prod([L[:,r]**2 for r in range(t.shape[1]) if r not in (i,j)],axis=0)
        if i==j:
            weight *= 2
        else:
            weight *= 4*sign[:,i]*sign[:,j]*L[:,i]*L[:,j]
        np.add.at(H,(ind[:,i],ind[:,j]),weight)
    return H

def independent(clauses,s):
    H = np.zeros((len(s),len(s)))
    for c in clauses:
        factors = [(abs(x)-1, -1 if x>0 else 1) for x in c+c]
        for a,b in itertools.combinations(range(len(factors)),2):
            i,u = factors[a]
            j,v = factors[b]
            term = u*v
            for r,(index,sign) in enumerate(factors):
                if r!=a and r!=b:
                    term *= 1+sign*s[index]
            H[i,j] += term
            H[j,i] += term
    return H

def exact_origin(H):
    # Symmetric fraction-free elimination, including zero-pivot cases.
    A = H.astype(int).tolist()
    n,prev,negative = len(A),1,0
    for i in range(n):
        if not A[i][i]:
            j = next((j for j in range(i+1,n) if A[j][j]),None)
            if j is None:
                pair = next(((r,s) for r in range(i,n) for s in range(r+1,n) if A[r][s]),None)
                if pair is None:
                    return negative
                j,k = pair
                for r in range(i,n):
                    A[j][r] += A[k][r]
                for r in range(i,n):
                    A[r][j] += A[r][k]
            A[i],A[j] = A[j],A[i]
            for row in A:
                row[i],row[j] = row[j],row[i]
        pivot = A[i][i]
        negative += int(pivot*prev<0)
        for r in range(i+1,n):
            for t in range(r,n):
                q,rem = divmod(A[r][t]*pivot-A[r][i]*A[i][t],prev)
                assert not rem
                A[t][r] = A[r][t] = q
        prev = pivot
    return negative

def measure(c,s,check):
    H = matrix(c,s)
    diff = np.max(abs(H-independent(c,s)))
    assert diff<=1e-10 and np.array_equal(H,H.T)
    eig,V = np.linalg.eigh(H)
    resid = np.linalg.norm(H@V-V*eig)
    assert resid<=1e-8 and np.min(abs(eig+1e-9))>1e-10
    count = int(np.sum(eig < -1e-9))
    if check:
        assert count==exact_origin(H)
    return dict(negative=count,near=float(np.min(abs(eig))),residual=float(resid),
                matrix_error=float(diff)),H

def run(data):
    rows = []
    for family in data:
        f = family["family"]
        target = family["target"]
        for k in (2,3):
            n = 46+k
            point = np.array(family["point_quarters"][:n])/4
            support = None
            for j,binary in enumerate(family["variants"]):
                clauses = binary if k==2 else lift(binary)
                unsigned = [tuple(map(abs,c)) for c in clauses]
                if support is None:
                    support = unsigned
                assert unsigned==support and all(len(set(c))==k for c in unsigned)
                verify(clauses,target,k==3)
                a,_ = measure(clauses,point,False)
                b,H = measure(clauses,np.zeros(n),j==0)
                row = dict(family=f,variant=j,k=k,interior=a,origin=b,
                    positive=float(np.mean(np.asarray(clauses)>0)),
                    offdiag=int(np.sum(np.triu(H,1)**2)*2))
                if k==2:
                    row["arc_scans"] = kosaraju(clauses,target)
                for first,label in [(-1,"false"),(1,"true")]:
                    model,stats = dpll(clauses,n,first)
                    assert model[:48]==[1 if x>0 else -1 for x in target]
                    assert all(any(model[abs(x)-1]*(1 if x>0 else -1)==1 for x in c) for c in clauses)
                    row[label] = stats
                rows.append(row)
    return rows

def analyze(rows,k,order):
    n = 46+k
    subset = [r for r in rows if r["k"]==k]
    raw = np.array([[r["interior"]["negative"]/n,r["origin"]["negative"]/n,
                     r["positive"],r["offdiag"],r[order]["work"]] for r in subset]).reshape(72,12,5)
    centered = raw-raw.mean(axis=1,keepdims=True)
    y = centered[:,:,4]
    test = raw[24:]
    result = dict(work_varies=int(np.sum(np.ptp(test[:,:,4],axis=1)>0)),
                  index_varies=int(np.sum(np.ptp(test[:,:,0],axis=1)>0)),
                  collisions=sum(any(a[0]==b[0] and a[4]!=b[4] for a,b in itertools.combinations(g,2)) for g in test))
    den = np.sum(y[24:]**2,axis=1)
    models = dict(interior=[0],origin=[1],cheap=[2,3],combined=[2,3,0])
    errors = {}
    result["coefficients"] = {}
    for label,cols in models.items():
        X = centered[:,:,cols]
        coeff = np.linalg.lstsq(X[:24].reshape(-1,len(cols)),y[:24].ravel(),rcond=None)[0]
        result["coefficients"][label] = coeff.tolist()
        errors[label] = np.sum((X[24:]@coeff-y[24:])**2,axis=1)
        result[label] = float(1-errors[label].sum()/den.sum()) if den.sum() else None
    result["increment"] = result["combined"]-result["cheap"] if den.sum() else None
    if k==2 and order=="false" and den.sum():
        rng = random.Random(92341)
        samples = np.array([[rng.randrange(48) for _ in range(48)] for _ in range(10000)])
        denom = den[samples].sum(axis=1)
        assert np.all(denom>0)
        for name,diffs in [("interior",den-errors["interior"]),("increment",errors["cheap"]-errors["combined"])]:
            result[name+"_ci"] = np.percentile(diffs[samples].sum(axis=1)/denom,[2.5,97.5]).tolist()
        result["support"] = min(result["interior_ci"][0],result["increment_ci"][0])>0
    return result

def save(path,obj):
    with path.open("x",encoding="utf-8",newline="\n") as out:
        json.dump(obj,out,separators=(",",":"),sort_keys=True,allow_nan=False)
        out.write("\n")

def main():
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=False)
    data = [panel(f) for f in range(72)]
    save(folder/"panel.json",data)
    rows = run(data)
    save(folder/"rows.json",rows)
    scores = {str(k)+"_"+order:analyze(rows,k,order) for k in (2,3) for order in ("false","true")}
    save(folder/"scores.json",scores)
    print(json.dumps(scores,indent=2))

if __name__=="__main__":
    main()
