"""Independent exact replay: full spectra, moment inputs, bounds and policy."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product,combinations
from pathlib import Path
from time import perf_counter
import json
import math
import random
import statistics
import sys

import numpy as np
import scipy.linalg as la
from scipy.sparse import csr_matrix
import sympy as sp

from method import HERE,STUDY,PREV
sys.path.insert(0,str(STUDY))
import screens as SC
sys.path.insert(0,str(STUDY/"spin-adaptive-20261222"))
from verify_previous import swap_matrix,charpoly,newton,sha

ARMS=("all","full","cycle2","hybrid")
RUNGS=(2,4,6,8,10)


def load(p):return json.loads(Path(p).read_text(encoding="utf-8"))
def ints(row):return [int(x) for x in row]


def strict_scaled(poly,T):
    t,q=T.numerator,T.denominator
    coeff=[int(x) for x in poly.all_coeffs()]
    p=[coeff[0]];qp=1
    for c in coeff[1:]:
        qp*=q
        new=[0]*(len(p)+1)
        for i,x in enumerate(p):
            new[i]+=t*x;new[i+1]+=x
        new[0]+=c*qp;p=new
    return all(c>0 for c in p)


def exact_moments(case):
    n=case["n"];k=n//2;M=3*sum(abs(j) for _,_,j in case["edges"])
    if n>10:
        r=PREV.kernel(case,"mag")
        return [ints(row) for row in r["spin_moments"]],None
    polys=[]
    for m in range(k+1):
        h,st=swap_matrix(n,case["edges"],k+m)
        polys.append(charpoly(M*np.eye(len(st),dtype=np.int64)-h))
    polys.append(sp.Poly(1,sp.Symbol("x"),domain=sp.ZZ))
    spin=[polys[s].exquo(polys[s+1]) for s in range(k+1)]
    return [newton(p) for p in spin],spin


def sparse_apply(a):
    coo=a.tocoo();v=coo.data.astype(object);i=coo.row;j=coo.col
    def apply(x):
        out=np.zeros(a.shape[0],dtype=object)
        np.add.at(out,i,v*x[j]);return out
    return apply


class Bounds:
    def __init__(self,row):
        self.n=row["n"];self.h,self.states=swap_matrix(self.n,row["edges"],self.n//2)
        self.h_apply=sparse_apply(csr_matrix(self.h))
        complete=[(a,b,1) for a,b in combinations(range(self.n),2)]
        h2,_=swap_matrix(self.n,complete,self.n//2)
        twice=h2+(3*self.n//2)*np.eye(len(self.h),dtype=np.int64)
        assert not np.any(twice%2)
        self.c=twice//2;self.c_apply=sparse_apply(csr_matrix(self.c))
        self.cache={};self.spans={};self.maxspan=0.;self.maxrq=0.
        self.seeds=row["arms"]["all"]["seed_data"]
        self.edges=row["edges"];self.M=3*sum(abs(j) for _,_,j in self.edges)
        self.lookup={b:i for i,b in enumerate(self.states)}
        self.check_seeds()
    def project(self,s,v):
        for j in range(self.n//2+1):
            if j!=s:v=self.c_apply(v)-j*(j+1)*v
        return v
    def exact(self,v,w=None):
        numerator=int(v@self.h_apply(v));den=int(v@v)
        if w is not None:numerator+=int(w@self.h_apply(w));den+=int(w@w)
        return F(numerator,den) if den else None
    def paired(self,pairs):
        v=np.zeros(len(self.states),dtype=object)
        left=sorted(set(range(self.n))-{x for p in pairs for x in p})
        for bits in product((0,1),repeat=len(pairs)):
            b=sum(1<<p[x] for p,x in zip(pairs,bits))
            for sub in combinations(left,len(left)//2):
                v[self.lookup[b|sum(1<<x for x in sub)]]=(-1)**sum(bits)
        return v
    def check_seeds(self):
        fixed=np.zeros(len(self.states),dtype=object);fixed[int(np.argmin(np.diag(self.h)))]=1
        gates=[]
        for p,q,j in self.edges:
            perm=np.array([self.lookup[b^((1<<p)|(1<<q))] if ((b>>p)^(b>>q))&1 else self.lookup[b] for b in self.states])
            t=j*math.pi/(10*self.M)
            gates.append((perm,(np.exp(-1j*t)+np.exp(3j*t))/2,(np.exp(-1j*t)-np.exp(3j*t))/2))
        for key,data in self.seeds.items():
            s=int(key)
            cand={"FIXED":self.paired(data["fixed"]),"MATCH":self.paired(data["match"]),"PROJECTED_CAT":self.project(s,fixed)}
            us={}
            for name,v in cand.items():
                if not np.any(v):continue
                assert np.array_equal(self.c_apply(v),s*(s+1)*v)
                us[name]=self.exact(v)
            assert {name:str(x) for name,x in us.items()}==data["quotients"]
            assert data["chosen"]==min(us,key=us.get) and F(data["trial"])==min(us.values())
            v=cand[data["chosen"]]
            assert data["support"]==int(np.count_nonzero(v))
            if s==self.n//2:continue
            w=np.array(v,dtype=complex);w/=la.norm(w);cols=[w]
            for _ in range(9):
                for __ in range(5):
                    for perm,a,b in gates+gates[::-1]:w=a*w+b*w[perm]
                cols.append(w)
            W=np.column_stack(cols)
            for r in RUNGS:
                q,d,_=la.svd(W[:,:r],full_matrices=False)
                self.spans[s,r]=q[:,d>1e-12*d[0]]
    def check(self,row):
        s=row["s"];r=row["r"];key=(s,r,tuple(row["real"]),tuple(row["imag"]))
        if key not in self.cache:
            a=[F(float.fromhex(x)) for x in row["real"]];b=[F(float.fromhex(x)) for x in row["imag"]]
            den=max(x.denominator for x in a+b)
            v=np.array([x.numerator*(den//x.denominator) for x in a],dtype=object)
            w=np.array([x.numerator*(den//x.denominator) for x in b],dtype=object)
            p=self.project(s,v);q=self.project(s,w)
            assert np.array_equal(self.c_apply(p),s*(s+1)*p)
            assert np.array_equal(self.c_apply(q),s*(s+1)*q)
            rq=self.exact(p,q)
            z=np.array([complex(float(x),float(y)) for x,y in zip(a,b)])
            basis=self.spans[s,r];err=float(la.norm(z-basis@(basis.conj().T@z))/la.norm(z))
            assert err<1e-7
            self.maxspan=max(self.maxspan,err);self.cache[key]=rq
        rq=self.cache[key]
        assert rq==(None if row["upper"] is None else F(row["upper"]))
        if rq is not None:
            assert rq==F(int(row["native_upper"]["upper_num"]),int(row["native_upper"]["upper_den"]))
            e=abs(float(rq)-row["energy"]);assert e<1e-8;self.maxrq=max(e,self.maxrq)
        return rq


def replay(row,expected,polys,bounds):
    n=row["n"];k=n//2;M=bounds.M
    @lru_cache(None)
    def certify(s,limit,U):
        T=F(M)-U
        for order in SC.LADDER:
            if order>limit:break
            if SC.power(expected[s],order,T):return dict(order=order,method="power")
            if SC.christoffel(expected[s],order,T)["excluded"]:return dict(order=order,method="atom_removal")
        return None
    total_checks=0;total_ex=0;total_bound=0;total_seq=0
    for name,rec in row["arms"].items():
        assert rec["seed_data"]==bounds.seeds
        trials={int(s):F(z["trial"]) for s,z in rec["seed_data"].items()}
        order=sorted(trials,key=lambda s:(trials[s],s));active=set(order);available={}
        holder=order[0];U=trials[holder];removed={};prefixes={};index=0
        events=iter(rec["events"])
        def acquire(op,value):
            nonlocal total_seq
            e=next(events)
            assert e["kind"]=="acquire"
            if op=="cycle":
                assert e["request"]==dict(op=op,order=value)
                moments=[ints(x) for x in e["response"]["spin_moments"]]
                assert moments==[x[:value+1] for x in expected]
                for s in order:available[s]=max(available.get(s,0),value)
                total_seq+=len(order)
            else:
                assert e["request"]==dict(op=op,s=value)
                assert ints(e["response"]["moments"])==expected[value]
                available[value]=12;total_seq+=1
        def screen():
            nonlocal total_checks,total_ex
            if name=="all":return
            event=next(events);assert event["kind"]=="screen"
            assert event["request"]==dict(op="screen",U_num=str(U.numerator),U_den=str(U.denominator),active=sorted(active))
            want={}
            for s in sorted(active):
                total_checks+=1
                got=certify(s,available.get(s,0),U)
                if got:
                    assert s!=holder
                    if polys is not None:assert strict_scaled(polys[s],F(M)-U)
                    want[str(s)]=got
            assert want==event["response"]["exclusions"]
            for s,z in want.items():
                active.remove(int(s));removed[s]=dict(U=str(U),**z);total_ex+=1
        def rivals():return [s for s in order if s in active and s!=holder and s!=k]
        if name=="full":
            for s in sorted(order):acquire("link",s)
        elif name in ("cycle2","hybrid"):acquire("cycle",2)
        assert F(rec["initial_U"])==U
        screen()
        for r in RUNGS:
            for s in order:
                if s not in active or s==k:continue
                event=next(events);assert event==dict(kind="prefix",index=index)
                rq=rec["requests"][index];index+=1
                assert (rq["s"],rq["r"])==(s,r)
                exact=bounds.check(rq);total_bound+=1
                if exact is not None and exact<U:U=exact;holder=s
                assert F(rq["U"])==U and rq["holder"]==holder
                prefixes[str(s)]=r;screen()
            if name=="hybrid":
                if r==2 and rivals():acquire("cycle",4);screen()
                if r in (4,6):
                    for s in order:
                        if s in rivals() and available.get(s,0)<12:acquire("link",s);screen()
        assert next(events,None) is None and index==len(rec["requests"])
        assert removed==rec["exclusions"] and rec["remaining"]==sorted(active)
        assert holder==rec["holder"] and F(rec["U"])==U
        assert prefixes==rec["prefixes"];assert rec["matrix_proxy"]==2*sum(r*r for r in prefixes.values())
        assert rec["jobs"]==len(prefixes) and rec["evolved"]==sum(r-1 for r in prefixes.values())
        assert rec["bond_exponentials"]==10*len(row["edges"])*rec["evolved"]
        assert rec["moment_seconds"]==sum(e["response"]["end_to_end_seconds"] for e in rec["events"] if e["kind"]=="acquire")
        assert rec["screen_seconds"]==sum(e["response"]["end_to_end_seconds"] for e in rec["events"] if e["kind"]=="screen")
        error=abs(float(U)-row["floor"])
        assert abs(error-rec["error"])<1e-8 and (error<=.05)==rec["correct"]
    return dict(screen_decisions=total_checks,exclusions=total_ex,prefix_bounds=total_bound,
                unique_bounds=len(bounds.cache),acquired_sequences=total_seq,replayed_screens=certify.cache_info().misses)


def check_totals(result,rows):
    groups=[(result["summary"]["primary"],rows[:24])]
    groups.extend((result["summary"]["by_size"][str(n)],[r for r in rows if r["n"]==n]) for n in (6,8,10,12))
    for report,rs in groups:
        fast=sum(r["fastest_ground_seconds"] for r in rs)
        assert report["fastest_ground_seconds"]==fast and report["cases"]==len(rs)
        for name,agg in report["arms"].items():
            a=[r["arms"][name] for r in rs]
            keys=("jobs","evolved","matrix_proxy","bond_exponentials","cycle2","cycle4","link12","seed_seconds",
                  "moment_seconds","screen_seconds","numerical_seconds","projection_seconds","workflow_seconds")
            for k in keys:assert agg[k]==sum(z[k] for z in a)
            assert agg["correct"]==sum(z["correct"] for z in a)
            assert agg["exclusions"]==sum(len(z["exclusions"]) for z in a)
            assert agg["maximum_error"]==max(z["error"] for z in a)
            assert agg["lost_correct_ids"]==[r["id"] for r in rs if r["arms"]["all"]["correct"] and not r["arms"][name]["correct"]]
            assert agg["matrix_saved_fraction"]==1-agg["matrix_proxy"]/report["arms"]["all"]["matrix_proxy"]
            assert agg["frontend_over_ground"]==(agg["moment_seconds"]+agg["screen_seconds"])/fast
            assert agg["workflow_over_ground"]==agg["workflow_seconds"]/fast
    r=result["summary"];h=r["primary"]["arms"]["hybrid"];ten=r["by_size"]["10"]["arms"]["hybrid"]
    assert r["hybrid_resource_accuracy"]==(h["matrix_saved_fraction"]>=.25 and not h["lost_correct_ids"])
    assert r["hybrid_frontend_gate"]==(ten["frontend_over_ground"]<=1)
    assert r["hybrid_workflow_gate"]==(ten["workflow_over_ground"]<=1)


def main():
    result=load(HERE/"results.json");panel=load(HERE/"panel.json")
    assert sha(HERE/"panel.json")==result["panel_sha256"] and len(panel)==26
    rng=random.Random(2026122205);rows=[];counts={};maxspan=0.;maxrq=0.;small=0
    old=sum((load(p/"panel.json") for p in (STUDY,STUDY/"spin-adaptive-20261222",STUDY/"exact-spin-moments-20261222",STUDY/"permutation-cycle-20261222")),[])
    assert len({str(p["edges"]) for p in panel})==26 and not {str(p["edges"]) for p in panel}&{str(p["edges"]) for p in old}
    for i,case in enumerate(panel):
        n=case["n"]
        pairs=sorted({tuple(sorted((a,(a+d)%n))) for a in range(n) for d in (1,2)})
        assert case["edges"]==[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in pairs]
        row=load(HERE/(case["id"]+".json"));rows.append(row)
        assert all(row[k]==v for k,v in case.items())
        assert row["arm_order"]==list(ARMS[i%4:]+ARMS[:i%4])
        expected,polys=exact_moments(case)
        b=Bounds(row);rs=replay(row,expected,polys,b)
        if polys is not None:
            assert abs(float(la.eigvalsh(b.h,subset_by_index=(0,0))[0])-row["floor"])<1e-8
            small+=1
        fast=min(statistics.median(r["end_to_end_seconds"] for r in z) for z in row["ground"].values())
        assert fast==row["fastest_ground_seconds"]
        for z in row["ground"].values():
            assert all(x["residual"]<1e-6 and abs(x["floor"]-row["floor"])<1e-8 for x in z)
        for key,v in rs.items():counts[key]=counts.get(key,0)+v
        maxspan=max(maxspan,b.maxspan);maxrq=max(maxrq,b.maxrq)
        print(case["id"],"verified",rs,flush=True)
    check_totals(result,rows)
    out=dict(passed=True,cases=len(rows),independent_spin_charpoly_cases=small,
             independent_exact_magnetization_cases=len(rows)-small,**counts,
             max_independent_span_residual=maxspan,max_rayleigh_difference=maxrq,
             timing_and_gate_arithmetic_checked=True,results_sha256=sha(HERE/"results.json"))
    with (HERE/"verification.json").open("x",encoding="utf-8",newline="\n") as f:
        json.dump(out,f,indent=1);f.write("\n")
    print(out,flush=True)


if __name__=="__main__":main()
