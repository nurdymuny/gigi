"""Compile actual gigi-stream source mutants, score named C1 live gates, restore.
Requires a clean response.rs in an isolated engine worktree and a passing C1 baseline.
No compiler error, server crash, empty test selection or Python error counts as a kill.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

MUTANTS=[
 ("forcing","g[(i, n)] = f[i] / scale;","g[(i, n)] = 0.0;","test_affine_forcing"),
 ("phase_carry","let mut phase_state = state.clone();","let mut phase_state = initial.clone();","test_direct_cycles_and_noise"),
 ("real_clock","let seconds = (target - time) * req.time_unit.seconds();","let seconds = 0.5 * req.time_unit.seconds();","test_physical_clock"),
 ("independent_export","g[(n + 1, i)] = r[i];","g[(n + 1, i)] = 0.0;","test_independent_export"),
 ("mass_units","Self::Ug => 0.001,","Self::Ug => 1.0,","test_mass_units"),
 ("structural_ledger","if residual.abs() > 1e-12 * scale {","if false {","test_tiny_ledger_fault"),
 ("trace_product","let integral = (a + b + c) / 3.0;","let integral = (a + c) / 2.0;","test_trace_product"),
]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--biochar",type=Path,required=True)
    ap.add_argument("--baseline",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--target-dir",type=Path,required=True)
    args=ap.parse_args()
    root=Path(__file__).resolve().parents[1]; source=root/"src/response.rs"
    baseline=json.loads(args.baseline.read_text())
    assert baseline["passed"] and sum(s["tests_run"] for s in baseline["suites"])==23
    assert not subprocess.check_output(["git","diff","--","src/response.rs"],cwd=root),"Use a clean isolated response source"
    out=args.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    original=source.read_bytes(); text=original.decode()
    env=dict(os.environ,CARGO_TARGET_DIR=str(args.target_dir.resolve()),CARGO_BUILD_JOBS="2",CARGO_PROFILE_DEV_DEBUG="0")
    binary=args.target_dir.resolve()/"debug"/("gigi-stream.exe" if os.name=="nt" else "gigi-stream")
    report={"source_sha256":hashlib.sha256(original).hexdigest(),"baseline_binary_sha256":baseline["binary_sha256"],"mutants":[],"passed":False}
    def build(name):
        with (out/(name+"-build.log")).open("w",encoding="utf-8") as log:
            subprocess.run(["cargo","build","--locked","--features","kahler","--bin","gigi-stream"],
                           cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=1800)
        assert binary.is_file()
        return hashlib.sha256(binary.read_bytes()).hexdigest()
    try:
        for name,old,new,gate in MUTANTS:
            assert text.count(old)==1,(name,text.count(old))
            mutated=text.replace(old,new); source.write_bytes(mutated.encode())
            digest=build(name)
            run=out/name
            with (out/(name+"-console.log")).open("w",encoding="utf-8") as log:
                proc=subprocess.run([sys.executable,"-B","-m","experiments.cycle_screening_c1.run_c1",
                    "--binary",str(binary),"--output",str(run),"--gate","C1."+gate],
                    cwd=args.biochar,stdout=log,stderr=subprocess.STDOUT,timeout=300)
            receipt=json.loads((run/"results.json").read_text()) if (run/"results.json").exists() else {}
            suites=receipt.get("suites",[])
            caught=(proc.returncode==1 and len(suites)==1 and suites[0]["tests_run"]==1 and
                    suites[0]["failures"]==1 and suites[0]["errors"]==0 and receipt["binary_sha256"]==digest)
            http=[json.loads(line) for line in (run/"live/http_receipts.jsonl").read_text().splitlines()]
            refusal=any(r["status"]==422 for r in http)
            report["mutants"].append(dict(name=name,gate=gate,caught=caught,binary_sha256=digest,
                mutated_source_sha256=hashlib.sha256(mutated.encode()).hexdigest(),
                valid_request_refusal_observed=refusal and name!="structural_ledger",
                detection="assertion failure; see exact HTTP receipt"))
            (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
            print(name,"CAUGHT" if caught else "SURVIVED OR INVALID",flush=True)
            if not caught: raise RuntimeError(name+": compiled single-gate assertion failure required")
    finally:
        source.write_bytes(original)
        report["source_restored"]=source.read_bytes()==original
        (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    report["restored_binary_sha256"]=build("restored")
    with (out/"restored-console.log").open("w",encoding="utf-8") as log:
        proc=subprocess.run([sys.executable,"-B","-m","experiments.cycle_screening_c1.run_c1",
                             "--binary",str(binary),"--output",str(out/"restored")],
                            cwd=args.biochar,stdout=log,stderr=subprocess.STDOUT,timeout=600)
    restored=json.loads((out/"restored/results.json").read_text())
    report["restored_passed"]=proc.returncode==0 and restored["passed"]
    report["passed"]=report["source_restored"] and report["restored_passed"] and len(report["mutants"])==7 and all(m["caught"] for m in report["mutants"])
    (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("Restored full C1:",report["restored_passed"],flush=True)
    return 0 if report["passed"] else 1
if __name__=="__main__": raise SystemExit(main())
