"""Frozen integrated adaptive policy study."""
from fractions import Fraction as F
from pathlib import Path
from time import perf_counter
import json
import random
import statistics
import subprocess
import sys

from method import HERE,STUDY,ACQ,PREV,Setup,Trajectory,matching_solver
sys.path.insert(0,str(STUDY))
import screens as SC
from common import sha

ADAPT=STUDY/"spin-adaptive-20261222"
CYCLE=STUDY/"permutation-cycle-20261222"
KERNEL=HERE/"kernel"
EXE=KERNEL/"target"/"release"/"integrated-spin-adaptive.exe"
REG="40dbf2b3f95d6805a2ec857154818a1571b77cb5"
ARMS=("all","full","cycle2","hybrid")
RUNGS=(2,4,6,8,10)


def load(path):return json.loads(Path(path).read_text(encoding="utf-8"))
def save(name,obj):
    with (HERE/name).open("x",encoding="utf-8",newline="\n") as f:
        json.dump(obj,f,indent=1,allow_nan=False);f.write("\n")


def prepare():
    runs=[]
    for cmd in (["cargo","test","--release","--locked","--offline","--quiet"],
                ["cargo","build","--release","--locked","--offline","--quiet"]):
        t=perf_counter();p=subprocess.run(cmd,cwd=KERNEL,capture_output=True,text=True)
        runs.append(dict(command=cmd,seconds=perf_counter()-t,returncode=p.returncode,
                         stdout=p.stdout,stderr=p.stderr.replace(str(KERNEL),"kernel")))
        if p.returncode:
            save("build-failure.json",runs);raise RuntimeError("offline build/test failed")
    save("build.json",dict(runs=runs,exe_sha256=sha(EXE),
         rustc=subprocess.check_output(["rustc","--version"],text=True).strip(),
         previous_sources={str(file.relative_to(STUDY)):sha(file) for file in
             (ACQ/"kernel/src/main.rs",CYCLE/"kernel/src/main.rs")}))


class Worker:
    def __init__(self):
        t=perf_counter()
        self.proc=subprocess.Popen([str(EXE)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE,text=True,bufsize=1)
        assert self.proc.stdout.readline().strip()=="READY"
        self.startup=perf_counter()-t
    def ask(self,request):
        t=perf_counter()
        self.proc.stdin.write(json.dumps(request,separators=(",",":"))+"\n");self.proc.stdin.flush()
        line=self.proc.stdout.readline()
        if not line:raise RuntimeError("native worker stopped: "+self.proc.stderr.read())
        r=json.loads(line);r["end_to_end_seconds"]=perf_counter()-t
        return r
    def close(self):
        if self.proc.poll() is None:
            self.proc.stdin.write('{"op":"quit"}\n');self.proc.stdin.flush();self.proc.wait(timeout=30)
        if self.proc.returncode:raise RuntimeError("native worker refused: "+self.proc.stderr.read())
        self.proc.stdin.close();self.proc.stdout.close();self.proc.stderr.close()


def gates():
    checks=0
    for case in load(ADAPT/"panel.json"):
        if case["n"]>8:continue
        old=load(ADAPT/(case["id"]+".json"))
        solve=matching_solver(case["n"],case["edges"])
        for s in range(case["n"]//2+1):
            p=case["n"]//2-s;match=solve((1<<case["n"])-1,p)[1]
            assert [list(x) for x in match]==old["seed_data"][f"s{s}"]["match"]
            checks+=1
    return dict(original=SC.controls(),archive_matches=checks)


def freeze():
    rng=random.Random(2026122205);rows=[]
    for n,count in ((6,8),(8,8),(10,8),(12,2)):
        pairs=sorted({tuple(sorted((i,(i+d)%n))) for i in range(n) for d in (1,2)})
        for c in range(count):
            rows.append(dict(id=f"integrated-n{n}-{c:02}",n=n,
                             edges=[[a,b,rng.choice([-3,-2,-1,1,2,3])] for a,b in pairs]))
    keys=[str(r["edges"]) for r in rows]
    old=sum((load(p/"panel.json") for p in (STUDY,ADAPT,ACQ,CYCLE)),[])
    assert len(set(keys))==26 and not set(keys)&{str(c["edges"]) for c in old}
    save("panel.json",rows);return rows


def policy(case,name,w):
    t=perf_counter();setup=Setup(case);seed_seconds=perf_counter()-t
    n=case["n"];k=n//2
    init=w.ask(dict(op="init",n=n,edges=case["edges"]))
    assert init["shift"]==setup.M
    traj=Trajectory(setup,case["edges"],w)
    order=sorted(setup.trials,key=lambda s:(setup.trials[s],s))
    active=set(order);holder=order[0];U=setup.trials[holder];u0=U
    available={};events=[];prefixes={};removed={};requests=[]
    acquire_seconds=0.;screen_seconds=0.
    def acquire(op,value):
        nonlocal acquire_seconds
        req={"op":op,"order":value} if op=="cycle" else {"op":op,"s":value}
        answer=w.ask(req);acquire_seconds+=answer["end_to_end_seconds"]
        if op=="cycle":
            for s in order:available[s]=max(available.get(s,0),value)
        else:available[value]=12
        events.append(dict(kind="acquire",request=req,response=answer))
    def screen():
        nonlocal screen_seconds
        if name=="all":return
        req=dict(op="screen",U_num=str(U.numerator),U_den=str(U.denominator),active=sorted(active))
        answer=w.ask(req);screen_seconds+=answer["end_to_end_seconds"]
        events.append(dict(kind="screen",request=req,response=answer))
        for key,ex in answer["exclusions"].items():
            s=int(key);assert s in active and s!=holder
            assert ex["order"]<=available[s]
            active.remove(s);removed[str(s)]=dict(U=str(U),**ex)
        assert active and holder in active
    def rivals():return [s for s in order if s in active and s!=holder and s!=k]
    if name=="full":
        for s in sorted(order):acquire("link",s)
    if name in ("cycle2","hybrid"):acquire("cycle",2)
    screen()
    for r in RUNGS:
        for s in order:
            if s not in active or s==k:continue
            row=traj.prefix(s,r);upper=row["upper"]
            if upper is not None and F(upper)<U:
                U=F(upper);holder=s
            row.update(U=str(U),holder=holder);requests.append(row)
            prefixes[str(s)]=r
            events.append(dict(kind="prefix",index=len(requests)-1))
            screen()
        if name=="hybrid":
            if r==2 and rivals():
                acquire("cycle",4);screen()
            if r in (4,6):
                for s in order:
                    if s in rivals() and available.get(s,0)<12:
                        acquire("link",s);screen()
    elapsed=perf_counter()-t
    return dict(name=name,seed_data=setup.rows,matching_states=setup.match_states,seed_seconds=seed_seconds,
                initial_U=str(u0),U=str(U),holder=holder,init=init,events=events,requests=requests,
                prefixes=prefixes,exclusions=removed,remaining=sorted(active),
                moment_seconds=acquire_seconds,screen_seconds=screen_seconds,
                numerical_seconds=sum(row["numeric_seconds"] for row in requests),
                projection_seconds=sum(row["projection_seconds"] for row in requests),
                workflow_seconds=elapsed,jobs=len(prefixes),evolved=sum(r-1 for r in prefixes.values()),
                matrix_proxy=sum(2*r*r for r in prefixes.values()),
                bond_exponentials=10*len(case["edges"])*sum(r-1 for r in prefixes.values()),
                cycle2=sum(x["kind"]=="acquire" and x["request"].get("order")==2 for x in events),
                cycle4=sum(x["kind"]=="acquire" and x["request"].get("order")==4 for x in events),
                link12=sum(x["kind"]=="acquire" and x["request"]["op"]=="link" for x in events))


def case_run(case,i,w):
    order=ARMS[i%len(ARMS):]+ARMS[:i%len(ARMS)]
    arms={name:policy(case,name,w) for name in order}
    for arm in arms.values():assert arm["seed_data"]==arms["all"]["seed_data"]
    methods=["sparse"] if case["n"]>10 else ["sparse","dense"]
    ground={m:[PREV.ground(case,m) for _ in range(3)] for m in methods}
    floor=ground["sparse"][0]["floor"]
    assert all(abs(r["floor"]-floor)<1e-8 for records in ground.values() for r in records)
    fastest=min(statistics.median(r["end_to_end_seconds"] for r in records) for records in ground.values())
    for p in arms.values():
        error=float(F(p["U"]))-floor;assert error>=-1e-8
        p.update(error=abs(error),correct=abs(error)<=.05)
    return dict(**case,arms=arms,arm_order=order,ground=ground,floor=floor,fastest_ground_seconds=fastest)


def combine(rows):
    fast=sum(r["fastest_ground_seconds"] for r in rows);out={}
    for name in ARMS:
        a=[r["arms"][name] for r in rows]
        keys=("jobs","evolved","matrix_proxy","bond_exponentials","cycle2","cycle4","link12","seed_seconds",
              "moment_seconds","screen_seconds","numerical_seconds","projection_seconds","workflow_seconds")
        res={k:sum(x[k] for x in a) for k in keys}
        res.update(correct=sum(x["correct"] for x in a),maximum_error=max(x["error"] for x in a),
                   exclusions=sum(len(x["exclusions"]) for x in a),
                   lost_correct_ids=[r["id"] for r in rows if r["arms"]["all"]["correct"] and not r["arms"][name]["correct"]])
        res["frontend_over_ground"]=(res["moment_seconds"]+res["screen_seconds"])/fast
        res["workflow_over_ground"]=res["workflow_seconds"]/fast
        out[name]=res
    for name in ARMS:out[name]["matrix_saved_fraction"]=1-out[name]["matrix_proxy"]/out["all"]["matrix_proxy"]
    return dict(cases=len(rows),fastest_ground_seconds=fast,arms=out)


def summary(rows):
    primary=combine(rows[:24]);groups={str(n):combine([r for r in rows if r["n"]==n]) for n in (6,8,10,12)}
    h=primary["arms"]["hybrid"];ten=groups["10"]["arms"]["hybrid"]
    return dict(primary=primary,by_size=groups,hybrid_resource_accuracy=h["matrix_saved_fraction"]>=.25 and not h["lost_correct_ids"],
                hybrid_frontend_gate=ten["frontend_over_ground"]<=1,hybrid_workflow_gate=ten["workflow_over_ground"]<=1)


def main():
    assert load(HERE/"build.json")["exe_sha256"]==sha(EXE)
    assert all(load(p/"verification.json")["passed"] for p in (ADAPT,ACQ,CYCLE))
    save("controls.json",gates());panel=freeze()
    print("Frozen panel",sha(HERE/"panel.json"),flush=True)
    w=Worker();rows=[]
    try:
        for i,case in enumerate(panel):
            t=perf_counter();r=case_run(case,i,w)
            save(case["id"]+".json",r);rows.append(r)
            print(case["id"],round(perf_counter()-t,3),"s",
                  {name:(p["matrix_proxy"],round(p["error"],6),round(p["workflow_seconds"],4)) for name,p in r["arms"].items()},
                  flush=True)
        report=dict(registration=REG,panel_sha256=sha(HERE/"panel.json"),exe_sha256=sha(EXE),
                    worker_startup_seconds=w.startup,summary=summary(rows))
        save("results.json",report);print(json.dumps(report,indent=2),flush=True)
    finally:w.close()


if __name__=="__main__":
    if sys.argv[1:]==["--prepare"]:prepare()
    else:main()
