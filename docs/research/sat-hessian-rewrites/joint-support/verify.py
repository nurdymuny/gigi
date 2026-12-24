"""Independent literal-by-literal truth tables and cut verification."""
import json
from pathlib import Path
import random
import sys
from itertools import combinations
import numpy as np

def expected(row):
    name = row["name"]
    n = row["n"]
    if name.isdecimal():
        assert n==12
        rng = random.Random(int(name))
        return [[(v+1)*rng.choice([-1,1]) for v in sorted(rng.sample(range(12),3))]
                for _ in range(50)]
    if name=="mixed":
        assert n==3
        return sorted([i+1 if b>>i&1 else -i-1 for i in range(3)] for b in range(1,7))
    assert n==(18 if name.startswith("unused") else 16)
    left = [[i+1,-((i+1)%16+1),-((i+3)%16+1)] for i in range(16)]
    if name=="A":
        return left
    r = int(name[-1]) if name.startswith(("C","joint")) else 0
    right = []
    for i in range(16):
        rowvars = [(i+j)%16+1 for j in (0,4,9)]
        rowvars[(0,4,9).index(r)] *= -1
        right.append(rowvars)
    if name.startswith("C"):
        return right
    return (left+right)*(2 if name=="duplicate" else 1)

def verify(row):
    n,c = row["n"],row["clauses"]
    assert c==expected(row)
    vertices = np.arange(1<<n,dtype=np.int64)
    signs = 2*((vertices[:,None]>>np.arange(n))&1)-1
    truth = np.zeros((len(c),len(vertices)),dtype=bool)
    pairs = []
    for j,clause in enumerate(c):
        assert len(set(abs(i) for i in clause))==3
        for i in clause:
            truth[j] |= signs[:,abs(i)-1]==(1 if i>0 else -1)
        pairs.append({(min(abs(i),abs(k)), max(abs(i),abs(k))):i*k>0
                      for i,k in combinations(clause,2)})
    weights = [sum(all(pair not in other or other[pair]==sign for other in pairs)
                   for pair,sign in p.items()) for p in pairs]
    clean = [all(not p.keys()&other.keys() for k,other in enumerate(pairs) if k!=j)
             for j,p in enumerate(pairs)]
    assert weights==row["weights"] and clean==row["clean"]
    scores = {"B":np.sum(~truth,axis=0),"Bw":np.array(weights)@(~truth),
              "clean":3*np.array(clean,dtype=int)@(~truth)}
    solutions = np.flatnonzero(scores["B"]==0).tolist()
    assert len(solutions)==row["solutions"]
    if row["name"].isdecimal():
        if len(solutions)<2:
            assert "proofs" not in row
            return 0
        a,b = min(combinations(solutions,2),key=lambda v:(-(v[0]^v[1]).bit_count(),v))
    else:
        a,b = (1<<n)-1,65535 if row["name"]=="unused_only" else 0
    assert a in solutions and b in solutions and (a,b)==(row["start"],row["goal"])
    levels = np.sum(signs!=signs[a],axis=1)
    assert row["distance"]==levels[b]
    layer_min = [int(np.min(scores["B"][levels==d])) for d in range(row["distance"]+1)]
    assert layer_min==row["layers"] and max(layer_min)==row["shell"]
    assert set(row["proofs"])==set(scores)
    for label,score in scores.items():
        proof = row["proofs"][label]
        h,path = proof["peak"],proof["path"]
        assert path[0]==a and path[-1]==b
        assert all(0<=x<len(vertices) for x in path)
        assert all((x^y).bit_count()==1 for x,y in zip(path,path[1:]))
        assert max(score[path])==h
        if h==0:
            assert proof["cut"]==""
            continue
        cut = np.unpackbits(np.frombuffer(bytes.fromhex(proof["cut"]),np.uint8),bitorder="little")
        assert len(cut)==len(vertices) and cut[a] and not cut[b]
        mask = cut.astype(bool)
        assert np.all(score[mask]<h)
        for i in range(n):
            assert not np.any(mask & ~mask[vertices^(1<<i)] & (score[vertices^(1<<i)]<h))
    return 3

def main():
    rows = json.loads(Path(sys.argv[1]).read_bytes())
    byname = {r["name"]:r for r in rows}
    expected_names = {"A","C0","C4","C9","joint0","joint4","joint9","unused_both","unused_only",
                      "duplicate","mixed"}|{str(i) for i in range(631700,631712)}
    assert len(rows)==len(byname) and set(byname)==expected_names
    total = sum(verify(r) for r in rows)
    def peak(name,key="B"):
        return byname[name]["proofs"][key]["peak"]
    assert all(peak(x)==1 for x in ("A","C0","C4","C9"))
    assert all(peak("unused_both",k)==peak("joint0",k) for k in ("B","Bw"))
    assert peak("unused_only")==0
    assert peak("duplicate")==2*peak("joint0")
    assert peak("duplicate","clean")==0 and peak("duplicate","Bw")==3*peak("duplicate")
    assert peak("mixed")==1 and peak("mixed","Bw")==peak("mixed","clean")==0
    print("PASS:",len(rows),"formulas and",total,"path/cut certificates")
    joint = [peak("joint"+str(i)) for i in (0,4,9)]
    print("Predictions 2 and 3:",max(joint)>1,len(set(joint))>1)

if __name__=="__main__":
    main()
