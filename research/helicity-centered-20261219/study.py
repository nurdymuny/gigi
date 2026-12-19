"""Registered centered helicity comparison on real periodic cochains."""
from collections import defaultdict
from functools import lru_cache
from itertools import product
from math import cos, fsum, pi, prod, sin
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "helicity-pairing-20261219"
REGISTRATION = "435be572c783996f37de94be4cc755c6e146ec41"
SOURCE = "ff87d8e484c922050f43a896e669f83d010c9db4"
spec = importlib.util.spec_from_file_location("prior", PRIOR / "study.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

STENCILS = {
    "C8": ((-1, 1), (0, 1)),
    "C64": ((-2, -1), (-1, 9), (0, 9), (1, -1)),
}
DEN = {name: sum(w for _, w in coeffs)**3 for name, coeffs in STENCILS.items()}
WAVES = {
    "oblique": ((1, 2, 3), (2, -1, 0), (3, 6, -5), -70),
    "no-head-phase": ((1, 3, -4), (3, -1, 0), (-4, -12, -10), -260),
}


def near(a, b, scale=None):
    return abs(a-b) <= 1e-9 * max(1, abs(b) if scale is None else scale)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def prior_reproduction():
    subprocess.run([sys.executable, "-B", str(PRIOR / "verify_receipts.py")],
                   check=True)
    root = HERE.parent.parent
    subprocess.run(["git", "diff", "--exit-code", SOURCE, "--",
                    "src/helicity.rs", "tests/helicity_basic.rs"], cwd=root, check=True)
    saved = json.loads((PRIOR / "receipts/study.json").read_text(encoding="utf-8"))
    details = []
    for case in [saved["planted"], *saved["dense"]]:
        l = case["L"]
        a, phi = old.integer_fixture(l, case["name"] == "planted")
        g = old.gradient(phi, l)
        for phase, field in (("base", a), ("gauge", old.add(a, g))):
            values = old.all_pairs(field, old.curl(field,l), l, True)
            details.append({"name":case["name"], "L":l, "phase":phase,
                            "values":values, "pass":values == case[phase]})
    for case in saved["smooth"]["rows"]:
        l = case["L"]
        a, phi = old.oblique(l)
        g = old.gradient(phi,l)
        for phase, field in (("base",a), ("gauge",old.add(a,g))):
            values = old.all_pairs(field,old.curl(field,l),l,False)
            details.append({"name":"oblique","L":l,"phase":phase,"values":values,
                            "pass":all(near(x,case[phase][k]) for k,x in values.items())})
    return {"rows":details, "pass":all(r["pass"] for r in details)}


@lru_cache(maxsize=3)
def geometry(l):
    vs = old.sites(l)
    shifts = {}
    for i in range(3):
        for t in (-2,-1,0,1,2):
            shifts[i,t] = [((q[0]+(t if i==0 else 0))%l*l
                            +(q[1]+(t if i==1 else 0))%l)*l
                           +(q[2]+(t if i==2 else 0))%l for q in vs]
    return vs, shifts


def centered_numerator(a, omega, l, name, exact):
    """Filter along each axis before reading the face at the edge head."""
    vs, shifts = geometry(l)
    coeffs = STENCILS[name]
    totals = []
    for i in range(3):
        column = [omega[old.key(s,i)] for s in vs]
        for axis in range(3):
            maps = [(shifts[axis,t],weight) for t,weight in coeffs]
            if len(maps) == 2:
                left, right = maps[0][0], maps[1][0]
                column = [column[j]+column[k] for j,k in zip(left,right)]
            else:
                p,q,r,s = [m for m,_ in maps]
                column = [-column[j]+9*column[k]+9*column[m]-column[n]
                          for j,k,m,n in zip(p,q,r,s)]
        terms = (a[old.key(s,i)]*column[shifts[i,1][n]] for n,s in enumerate(vs))
        totals.append(sum(terms) if exact else fsum(terms))
    return sum(totals) if exact else fsum(totals)


def placement(vs, l, name, mutant=False):
    """Independent tensor-product matrix, accumulating duplicate periodic faces."""
    ids = {old.key(s,i):3*n+i for n,s in enumerate(vs) for i in range(3)}
    rows = []
    for s in vs:
        for i in range(3):
            row = defaultdict(int)
            if name == "original":
                row[ids[old.key(s,i)]] = 1
            else:
                for entries in product(STENCILS[name],repeat=3):
                    t = tuple(q[0] for q in entries)
                    w = prod(q[1] for q in entries)
                    v = tuple((s[j]+t[j]+int(i==j))%l for j in range(3))
                    if mutant and i==0 and t==(0,0,0):
                        v = s
                    old.sparse_add(row,ids[old.key(v,i)],w)
            rows.append(dict(row))
    return rows


def residual(g,c,p):
    out = defaultdict(int)
    for e, row in enumerate(p):
        for f, weight in row.items():
            for edge, sign in c[f].items():
                for vertex, d in g[e].items():
                    old.sparse_add(out,(vertex,edge),weight*sign*d)
    return out


def integer_case(l):
    vs, _, g, c = old.incidence(l)
    a, phi = old.integer_fixture(l,l==3)
    ag = old.add(a,old.gradient(phi,l))
    labels = [old.key(s,i) for s in vs for i in range(3)]
    cg = defaultdict(int)
    for f,row in enumerate(c):
        for edge,sign in row.items():
            for v,d in g[edge].items():
                old.sparse_add(cg,(f,v),sign*d)
    matrices = {name:placement(vs,l,name) for name in ("original",*STENCILS)}
    matrices["mutant"] = placement(vs,l,"C8",True)
    counts = {k:len(residual(g,c,p)) for k,p in matrices.items()}
    checks = [not cg, counts["original"]>0, counts["mutant"]>0,
              counts["C8"]==counts["C64"]==0]
    base_faces = old.curl(a,l)
    checks.append(old.apply(g,phi)==[ag[k]-a[k] for k in labels])
    row = {"L":l,"name":"planted" if l==3 else "dense-integer",
           "CG_nonzero":len(cg),"residual_nonzero":counts}
    for phase, field in (("base",a),("gauge",ag)):
        omega = old.curl(field,l)
        vec = [field[k] for k in labels]
        mf = old.apply(c,vec)
        checks.append(omega==base_faces and mf==[omega[k] for k in labels])
        record = old.all_pairs(field,omega,l,True)
        for name in STENCILS:
            n = centered_numerator(field,omega,l,name,True)
            ref = sum(x*y for x,y in zip(vec,old.apply(matrices[name],mf)))
            checks.append(n==ref)
            record[name+"_numerator"] = n
        record["mutant_numerator"] = sum(x*y for x,y in zip(vec,old.apply(matrices["mutant"],mf)))
        row[phase]=record
    changes = {k:row["gauge"][k]-v for k,v in row["base"].items()}
    checks.extend(changes[k+"_numerator"]==0 for k in STENCILS)
    if l==3:
        checks.extend([changes["mutant_numerator"]==-1, changes["original"]==-1])
    row.update(changes=changes,pass_checks=checks,denominators=DEN,passed=all(checks))
    return row


def wave(l,name):
    if name=="oblique":
        return old.oblique(l)
    ks,aa,bb,_=WAVES[name]
    h=2*pi/l
    a,phi={},{}
    for s in old.sites(l):
        theta=h*sum(x*y for x,y in zip(ks,s))
        phi[s]=sin(theta)
        for i,k in enumerate(ks):
            end=theta+k*h
            a[old.key(s,i)]=(aa[i]*(sin(end)-sin(theta))+bb[i]*(cos(theta)-cos(end)))/k
    return a,phi


def formula(l,name):
    ks,_,_,density=WAVES[name]
    theta=[pi*k/l for k in ks]
    sinc=lambda t:sin(t)/t if t else 1.
    continuum=density*(2*pi)**3
    # Evaluate the analytic wave factor independently of the face filter.
    values=dict(shifted=continuum*prod(sinc(t) for t in theta)*cos(sum(theta)),
                C8=continuum*prod(sinc(2*t) for t in theta),
                C64=continuum*prod(sinc(t)*(9*cos(t)-cos(3*t))/8 for t in theta))
    return continuum,values


def smooth_row(l,name):
    a,phi=wave(l,name)
    ag=old.add(a,old.gradient(phi,l))
    f,fg=old.curl(a,l),old.curl(ag,l)
    target, prediction=formula(l,name)
    row={"L":l,"name":name,"continuum":target,"formula":prediction,
         "max_face_change":max(abs(f[k]-fg[k]) for k in f)}
    for phase,field,omega in (("base",a,f),("gauge",ag,fg)):
        vals=old.all_pairs(field,omega,l,False)
        vals.update({s:centered_numerator(field,omega,l,s,False)/DEN[s] for s in STENCILS})
        row[phase]=vals
    row["changes"]={k:row["gauge"][k]-v for k,v in row["base"].items()}
    row["relative_errors"]={k:abs(v-target)/abs(target) for k,v in row["base"].items()}
    row["retained_fraction"]={k:v/target for k,v in row["base"].items()}
    row["checks"]={
        "faces":row["max_face_change"]<=1e-12,
        "gauge":all(abs(row["changes"][s])<=1e-10*max(1,abs(row["base"][s])) for s in STENCILS),
        "formula":all(near(row["base"][s],prediction[s],abs(target)) for s in prediction),
        "sign":all(row["retained_fraction"][s]>0 for s in STENCILS)}
    row["pass"]=all(row["checks"].values())
    return row


def main():
    out=HERE/"receipts/study.json"
    require(not out.exists(),"preserve existing receipt")
    result={"registration":REGISTRATION,"source":SOURCE,"denominators":DEN}
    result["C0"]=prior_reproduction()
    require(result["C0"]["pass"],"C0 replay did not pass")
    result["integers"]=[integer_case(l) for l in (3,4,5)]
    result["C1"]=all(r["passed"] for r in result["integers"])
    print(f"C1 exact: {result['C1']}",flush=True)
    for name in WAVES:
        rows=[]
        for l in (12,24,48):
            row=smooth_row(l,name)
            rows.append(row)
            print(name,l,{s:row["retained_fraction"][s] for s in STENCILS},flush=True)
        result[name]=rows
    rows=result["oblique"]
    reductions={s:[rows[i]["relative_errors"][s]/rows[i+1]["relative_errors"][s]
                   for i in range(2)] for s in STENCILS}
    result["C2_reductions"]=reductions
    result["C2"]=all(r["pass"] for r in rows) and all(
        rows[0]["retained_fraction"][s]>=cut and rows[-1]["relative_errors"][s]<.1
        and min(reductions[s])>=1.5 for s,cut in (("C8",.45),("C64",.65)))
    rows=result["no-head-phase"]
    result["C3"]=all(r["pass"] for r in rows) and rows[0]["retained_fraction"]["shifted"]>0 and all(
        rows[0]["relative_errors"]["shifted"]<rows[0]["relative_errors"][s] for s in STENCILS)
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(f"C0={result['C0']['pass']} C1={result['C1']} C2={result['C2']} C3={result['C3']}")
    return 0 if all(result[s] for s in ("C1","C2","C3")) else 1


if __name__=="__main__":
    sys.exit(main())
