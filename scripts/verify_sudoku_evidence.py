"""Live field-level evidence contract before and after abrupt WAL restart."""
import argparse, hashlib, json, os, secrets, socket, subprocess, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--binary",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    binary=args.binary.resolve(); out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    secret=secrets.token_hex(24)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0)); port=sock.getsockname()[1]
    base=f"http://127.0.0.1:{port}"
    env={k:v for k,v in os.environ.items() if not k.startswith(("GIGI_","TIGRIS_","AWS_"))}
    env.update(PORT=str(port),GIGI_API_KEY=secret,GIGI_DATA_DIR=str(out/"database"))
    process=None; log=None; checks=[]
    receipts=(out/"http_receipts.jsonl").open("w",encoding="utf-8")
    def call(path,body=None,expected=200):
        req=Request(base+path,data=None if body is None else json.dumps(body).encode(),
                    headers={"Content-Type":"application/json","X-API-Key":secret})
        try:
            with urlopen(req,timeout=30) as r: status,data=r.status,json.load(r)
        except HTTPError as r: status,data=r.code,json.load(r)
        receipts.write(json.dumps(dict(path=path,request=body,status=status,response=data))+"\n")
        receipts.flush()
        assert status==expected,(path,status,data)
        return data
    def start():
        nonlocal process,log
        log=(out/"engine.log").open("a",encoding="utf-8")
        process=subprocess.Popen([str(binary)],cwd=out,env=env,stdout=log,stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
        deadline=time.monotonic()+90
        while time.monotonic()<deadline:
            assert process.poll() is None,"engine exited"
            try:
                with urlopen(base+"/v1/health",timeout=1) as r:
                    if r.status==200: return
            except (URLError,TimeoutError): pass
            time.sleep(.2)
        raise TimeoutError("engine readiness")
    def stop():
        if process and process.poll() is None: process.kill(); process.wait(timeout=15)
        if log: log.close()
    req={"constraints":[{"type":"field","field":"yield","op":"ge","value":1.,"hard":True},
                        {"type":"field","field":"leak","op":"le","value":.1,"hard":True}],
         "expansion":{"allowed":True,"max_constraint_relaxations":1}}
    fixtures={
      "unmeasured":[{"id":"missing","leak":0.},{"id":"null","yield":None,"leak":0.}],
      "failed":[{"id":"failed","yield":.2,"leak":0.}],
      "partial_failed":[{"id":"partial","yield":None,"leak":.5}],
      "mixed":[{"id":"good","yield":2.,"leak":0.},{"id":"unknown","yield":None,"leak":0.},
               {"id":"bad","yield":.2,"leak":0.}],
      "blocked":[{"id":"unknown","yield":None,"leak":0.},{"id":"bad","yield":.2,"leak":0.}]
    }
    def verify(stage):
        for name,rows in fixtures.items():
            r=call(f"/v1/bundles/evidence_{name}/brain/sudoku",req)
            verdict={"unmeasured":"unknown","failed":"unsat","partial_failed":"unsat",
                     "mixed":"sat","blocked":"unknown"}[name]
            assert r["verdict"]==verdict and r["coverage"]==1.,r
            evidence={c["record"]["id"]:c for c in r["evidence"]}
            assert len(evidence)==len(rows)
            for row in rows:
                actual=evidence[row["id"]]["record"]
                assert actual["leak"]==row["leak"] and actual.get("yield")==row.get("yield"),actual
                fields={f["field"]:f["status"] for f in evidence[row["id"]]["fields"]}
                y="unmeasured" if row.get("yield") is None else ("satisfied" if row["yield"]>=1 else "failed")
                l="satisfied" if row["leak"]<=.1 else "failed"
                assert fields=={"yield":y,"leak":l},fields
                state="failed" if "failed" in (y,l) else ("unmeasured" if "unmeasured" in (y,l) else "satisfied")
                assert evidence[row["id"]]["status"]==state
            solutions=[s["record"]["id"] for s in r["solutions"]]
            assert solutions==(["good"] if name=="mixed" else []),solutions
            for key in ("near_misses","pareto_near_misses"):
                assert all(c["record"]["id"] in ("bad","failed") for c in r[key]),r
            if name in ("unmeasured","partial_failed"):
                assert r["relaxations"]==[],r
            if name in ("unmeasured","blocked"):
                assert r.get("expanded") is None,r
            checks.append(dict(stage=stage,bundle=name,endpoint="sudoku",passed=True))
            intent=call(f"/v1/bundles/evidence_{name}/brain/intent_gate",req)
            assert intent["verdict"]==verdict and intent["coverage"]==1.,intent
            def field_evidence(response):
                return {c["record"]["id"]:(c["status"],c["fields"])
                        for c in response["evidence"]}
            assert field_evidence(intent)==field_evidence(r),intent
            assert [s["record"]["id"] for s in intent["solutions"]]==solutions,intent
            checks.append(dict(stage=stage,bundle=name,endpoint="intent_gate",passed=True))
    result={"passed":False,"binary_sha256":hashlib.sha256(binary.read_bytes()).hexdigest(),"checks":checks}
    try:
        start()
        for name,rows in fixtures.items():
            call("/v1/bundles",{"name":"evidence_"+name,"schema":{
                "fields":{"id":"text","yield":"float","leak":"float"},"keys":["id"]}},201)
            call(f"/v1/bundles/evidence_{name}/insert",{"records":rows})
        verify("before_restart")
        stop(); start(); verify("after_abrupt_restart")
        result["passed"]=True
    finally:
        stop(); receipts.close()
        (out/"verification.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
