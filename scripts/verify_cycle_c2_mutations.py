"""Rebuild three actual SUDOKU removals; require C2 HTTP assertion failures, then restore."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
MUTANTS=[
 ("missing_is_failure",'None | Some(Value::Null) => (EvidenceState::Unmeasured, "no measurement supplied")',
 'None | Some(Value::Null) => (EvidenceState::Failed, "no measurement supplied")',"test_missing"),
 ("failure_precedence","if fields.iter().any(|f| f.status == EvidenceState::Failed)","if false","test_failure_precedence"),
 ("incomplete_counterfactuals","c.fields.iter().all(|f| f.status != EvidenceState::Unmeasured)","true","test_release_missing")
]
def main():
    ap=argparse.ArgumentParser()
    for name in ("biochar","baseline","output","target-dir"): ap.add_argument("--"+name,type=Path,required=True)
    args=ap.parse_args(); root=Path(__file__).resolve().parents[1]; source=root/"src/geometry/sudoku.rs"
    baseline=json.loads(args.baseline.read_text())
    assert baseline["passed"] and baseline["tests_run"]==12 and baseline["backend"]=="both"
    assert not subprocess.check_output(["git","diff","HEAD","--","src/geometry/sudoku.rs"],cwd=root)
    out=args.output.resolve(); out.mkdir(parents=True,exist_ok=False)
    original=source.read_bytes(); text=original.decode()
    env=dict(os.environ,CARGO_TARGET_DIR=str(args.target_dir.resolve()),CARGO_PROFILE_DEV_DEBUG="0",CARGO_BUILD_JOBS="2")
    binary=args.target_dir.resolve()/"debug"/("gigi-stream.exe" if os.name=="nt" else "gigi-stream")
    report=dict(passed=False,source_sha256=hashlib.sha256(original).hexdigest(),mutants=[])
    def build(name):
        with (out/(name+"-build.log")).open("w",encoding="utf-8") as log:
            subprocess.run(["cargo","build","--locked","--features","kahler","--bin","gigi-stream"],
                           cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=1800)
        return hashlib.sha256(binary.read_bytes()).hexdigest()
    try:
        for name,old,new,gate in MUTANTS:
            assert text.count(old)==1,(name,text.count(old))
            mutated=text.replace(old,new); source.write_bytes(mutated.encode())
            digest=build(name)
            with (out/(name+"-console.log")).open("w",encoding="utf-8") as log:
                p=subprocess.run([sys.executable,"-B","-m","experiments.cycle_screening_c2.run_c2","--binary",str(binary),
                    "--output",str(out/name),"--backend","gigi","--gate",gate],
                    cwd=args.biochar,stdout=log,stderr=subprocess.STDOUT,timeout=300)
            result=json.loads((out/name/"results.json").read_text())
            caught=p.returncode==1 and (result["tests_run"],result["failures"],result["errors"])==(1,1,0) and result["binary_sha256"]==digest
            report["mutants"].append(dict(name=name,gate=gate,caught=caught,binary_sha256=digest,
                                          mutated_source_sha256=hashlib.sha256(mutated.encode()).hexdigest()))
            (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
            print(name,"CAUGHT" if caught else "SURVIVED OR INVALID",flush=True)
            assert caught,name
    finally:
        source.write_bytes(original)
        report["source_restored"]=source.read_bytes()==original
        (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    report["restored_binary_sha256"]=build("restored")
    with (out/"restored-console.log").open("w",encoding="utf-8") as log:
        p=subprocess.run([sys.executable,"-B","-m","experiments.cycle_screening_c2.run_c2",
            "--binary",str(binary),"--output",str(out/"restored")],cwd=args.biochar,
            stdout=log,stderr=subprocess.STDOUT,timeout=300)
    restored=json.loads((out/"restored/results.json").read_text())
    report["passed"]=p.returncode==0 and restored["passed"] and len(report["mutants"])==3 and all(m["caught"] for m in report["mutants"])
    (out/"results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print("Restored C2:",report["passed"],flush=True)
    return 0 if report["passed"] else 1
if __name__=="__main__": raise SystemExit(main())
