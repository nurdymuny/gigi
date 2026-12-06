"""Compile actual planner removals, test live decisions, and restore exact bytes."""
import argparse,hashlib,json,os,subprocess,sys,traceback
from pathlib import Path
MUTANTS=[
 ("joint_search","if plan.len() >= self.r.max_batch_size","if plan.len() >= 1",["test_joint_search"]),
 ("model_not_nuisance","out.entry(p.model_id.clone())","out.entry(p.id.clone())",["test_model_not_nuisance"]),
 ("budget","if cost + e.cost > self.remaining","if false",["test_budget"]),
 ("availability","else if !e.available","else if false",["test_availability"]),
 ("posterior","*w = *w * likelihoods[p][k] / mass;","*w = *w;",["test_posterior","test_geometry_online"]),
 ("floor","search.gain > r.min_information_bits","search.gain > 0.0",["test_floor"]),
 ("surprise","if mass < r.min_predictive_probability","if false",["test_surprise"]),
 ("geometry_pair","blocks.push(vec![*i, *j]);","// pair lookahead removed",["test_geometry_joint"]),
 ("geometry_coordinates","(model_joint[model] / prior).sqrt()","(model_joint[model] / prior)",["test_geometry_objective"]),
 ("shared_nuisance","let probability = e.likelihoods.as_ref().unwrap()[p][outcome];",
  "let probability = r.particles.iter().enumerate().filter(|(_,q)| q.model_id == r.particles[p].model_id).map(|(k,_)| w[k]*e.likelihoods.as_ref().unwrap()[k][outcome]).sum::<f64>() / priors[&r.particles[p].model_id];",
  ["test_geometry_joint"]),
]
def sha(b): return hashlib.sha256(b).hexdigest()
def main():
    ap=argparse.ArgumentParser()
    for name in ("biochar","baseline","output","target-dir"): ap.add_argument("--"+name,type=Path,required=True)
    args=ap.parse_args(); root=Path(__file__).resolve().parents[1]; source=root/"src/experiment_design.rs"
    baseline=json.loads(args.baseline.read_text()); original=source.read_bytes(); text=original.decode()
    assert baseline["passed"] and baseline["tests_run"]==15
    assert baseline["engine_source_sha256"]==sha(original)
    out=args.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    env=dict(os.environ,CARGO_TARGET_DIR=str(args.target_dir.resolve()),CARGO_PROFILE_DEV_DEBUG="0",CARGO_BUILD_JOBS="2")
    binary=args.target_dir.resolve()/"debug"/("gigi-stream.exe" if os.name=="nt" else "gigi-stream")
    report=dict(passed=False,source_sha256=sha(original),mutants=[])
    def save(): (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    def build(name):
        with (out/(name+"-build.log")).open("w",encoding="utf-8") as log:
            subprocess.run(["cargo","build","--locked","--features","kahler","--bin","gigi-stream"],
                cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=1800)
        return sha(binary.read_bytes())
    def run(name,gate=None):
        cmd=[sys.executable,"-B","-m","experiments.measurement_design.run","--binary",str(binary),
             "--engine-source",str(source),"--output",str(out/name)]
        if gate: cmd+=["--gate",gate]
        with (out/(name+"-console.log")).open("w",encoding="utf-8") as log:
            p=subprocess.run(cmd,cwd=args.biochar,stdout=log,stderr=subprocess.STDOUT,timeout=300)
        return p.returncode,json.loads((out/name/"results.json").read_text())
    try:
        for name,old,new,gates in MUTANTS:
            assert text.count(old)==1,(name,text.count(old))
            mutated=text.replace(old,new); source.write_bytes(mutated.encode())
            digest=build(name); tests=[]
            for gate in gates:
                run_name=name+"-"+gate; code,result=run(run_name,gate)
                receipts=[json.loads(s) for s in (out/run_name/"live/http_receipts.jsonl").read_text().splitlines()]
                executed=all(r["status"]==200 and "error" not in r["response"] for r in receipts)
                caught=code==1 and (result["tests_run"],result["failures"],result["errors"])==(1,1,0)
                caught=caught and result["binary_sha256"]==digest and executed
                tests.append(dict(gate=gate,caught=caught,run=run_name))
                print(name,gate,"CAUGHT" if caught else "SURVIVED OR INVALID",flush=True)
            report["mutants"].append(dict(name=name,tests=tests,binary_sha256=digest,
                mutated_source_sha256=sha(mutated.encode())))
            save(); assert all(t["caught"] for t in tests),name
    except Exception:
        report["audit_error"]=traceback.format_exc()
        print(report["audit_error"],flush=True)
    finally:
        source.write_bytes(original); report["source_restored"]=source.read_bytes()==original; save()
        report["restored_binary_sha256"]=build("restored")
        code,result=run("restored")
        report["restored_passed"]=code==0 and result["passed"]
        report["passed"]=report["restored_passed"] and len(report["mutants"])==10 and all(
            t["caught"] for m in report["mutants"] for t in m["tests"])
        save()
    print("Restored full benchmark:",report["restored_passed"],"Complete mutation audit:",report["passed"],flush=True)
    return 0 if report["passed"] else 1
if __name__=="__main__": raise SystemExit(main())
