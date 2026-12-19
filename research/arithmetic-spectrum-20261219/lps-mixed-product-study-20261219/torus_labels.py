"""Independent conventional names for the new PGL table, no spectrum data."""
import json
import math
from pathlib import Path
import sympy as sp
from flint import fmpq_poly as P,fmpq
from sector_core import Root,frac,fq,compose,mul,normalize,detsign,point

OUT=Path(__file__).resolve().parent/"receipts"
q=17
I=(1,0,0,1)
t=sp.Symbol("t")


def power_list(g):
    out=[I];a=g
    while a!=I:
        assert len(out)<=q+1
        out.append(a);a=mul(a,g,q)
    return out


def main():
    a=json.loads((OUT/"class-table-17.json").read_text())
    label={tuple(g):i for i,K in enumerate(a["class_members"]) for g in K}
    reps=list(map(tuple,a["class_representatives"]));n=len(reps)
    split=next(normalize((g,0,0,1),q) for g in range(2,q) if sp.n_order(g,q)==q-1)
    delta=next(g for g in range(2,q) if pow(g,(q-1)//2,q)==q-1)
    torus=sorted({normalize((x,delta*y,y,x),q) for x in range(q) for y in range(q) if x or y})
    assert len(torus)==q+1
    anisotropic=next(g for g in torus if len(power_list(g))==q+1)
    st=power_list(split);nt=power_list(anisotropic)
    sc={label[g]:min(j,q-1-j) for j,g in enumerate(st) if j}
    nc={label[g]:min(j,q+1-j) for j,g in enumerate(nt) if j}
    ident=label[I];uni=label[(1,1,0,1)]
    assert len({ident,uni,*sc,*nc})==n
    L=math.lcm(q-1,q+1)
    phi=sp.Poly(sp.cyclotomic_poly(L,t),t);d=phi.degree()//2
    C=[P([2]),P([0,1])]
    for _ in range(2,d+1):C.append(P([0,1])*C[-1]-C[-2])
    f=P([int(phi.nth(d))])+sum((int(phi.nth(d+k))*C[k] for k in range(1,d+1)),P([0]))
    F=sp.Poly(sum(int(v)*t**i for i,v in enumerate(f)),t)
    assert F.is_irreducible
    iv=F.intervals(eps=sp.Rational(1,2**100));assert len(iv)==d
    root=Root(f,d,iv[-1][0])
    C=[P([2]),P([0,1])]
    for _ in range(2,L+1):C.append((P([0,1])*C[-1]-C[-2])%f)
    def cyc(m,k):return C[(L//m*k)%L]
    sign=[detsign(g,q) for g in reps]
    line=[sum(point(g,x,q)==x for x in range(q+1))-1 for g in reps]
    rows=[(name,[P([v]) for v in values]) for name,values in
          [("trivial",[1]*n),("sign",sign),("Steinberg",line),
           ("Steinberg-twist",[x*y for x,y in zip(sign,line)])]]
    for k in range(1,(q-1)//2):
        rows.append((f"principal-{k}",[P([q+1]) if i==ident else P([1]) if i==uni else
                     cyc(q-1,k*sc[i]) if i in sc else P([0]) for i in range(n)]))
    for k in range(1,(q+1)//2):
        rows.append((f"cuspidal-{k}",[P([q-1]) if i==ident else P([-1]) if i==uni else
                     -cyc(q+1,k*nc[i]) if i in nc else P([0]) for i in range(n)]))
    pol=lambda z:P([fmpq(v) for v in z])
    matches={}
    for name,chi in rows:
        dim=int(chi[ident][0])
        alpha=(sum((w*s*c for w,s,c in zip(a["central_weights"],a["class_sizes"],chi)),P([0]))/dim)%f
        cats=[b for b in a["factors"] if not compose(pol(b["f"]),alpha,f)]
        assert len(cats)==1
        b=cats[0];assert dim==b["dimension"]
        assert all(compose(pol(x),alpha,f)==y for x,y in zip(b["characters"],chi))
        intervals=[[frac(x) for x in z] for z in b["root_intervals"]]
        separators=[(x[1]+y[0])/2 for x,y in zip(intervals,intervals[1:])]
        ordinal=1+sum(root.sign((alpha-P([fq(x)]))%f)>0 for x in separators)
        labelname=f'{b["id"]}.{ordinal}'
        assert labelname not in matches;matches[labelname]=name
    assert len(rows)==len(matches)==n
    result={"q":q,"split_generator":split,"nonsplit_generator":anisotropic,
            "nonsquare":delta,"class_entries_verified":n*n,"labels":matches,
            "source":"Rafael Plaza, Representation Theory Methods in Extremal Combinatorics (2016), section 2.4, Table 2.1"}
    (OUT/"torus-labels-17.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print("PASS",n*n,"exact character entries",json.dumps(matches,sort_keys=True),flush=True)


if __name__=="__main__":main()
