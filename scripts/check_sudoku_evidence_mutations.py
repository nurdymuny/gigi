"""Compile real SUDOKU source mutants and require named assertion failures.
Run only in an isolated worktree with no concurrent Cargo processes.
Restores exact original bytes even on failure; never touches a user's engine.
"""
import argparse, hashlib, json, os
from pathlib import Path
import subprocess

MUTANTS=[
 ("missing_is_failure",
  'None | Some(Value::Null) => (EvidenceState::Unmeasured, "no measurement supplied")',
  'None | Some(Value::Null) => (EvidenceState::Failed, "no measurement supplied")',
  "missing_evidence_cannot_be_failure_solution_or_relaxation"),
 ("incomplete_counterfactuals",
  "c.fields.iter().all(|f| f.status != EvidenceState::Unmeasured)", "true",
  "missing_evidence_cannot_be_failure_solution_or_relaxation"),
 ("global_unknown",
  "evidence.iter().any(|c| c.status == EvidenceState::Unmeasured)", "false",
  "unresolved_candidate_blocks_global_unsat_and_expansion"),
 ("failure_precedence",
  "if fields.iter().any(|f| f.status == EvidenceState::Failed)",
  "if false",
  "known_failure_dominates_unknown_but_cannot_be_relaxed_into_solution"),
]
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--target-dir",type=Path,required=True)
    args=p.parse_args()
    root=Path(__file__).resolve().parents[1]
    source=root/"src/geometry/sudoku.rs"
    original=source.read_bytes()
    text=original.decode()
    args.output.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,CARGO_TARGET_DIR=str(args.target_dir.resolve()),
             CARGO_PROFILE_DEV_DEBUG="0",CARGO_BUILD_JOBS="2")
    report={"original_sha256":hashlib.sha256(original).hexdigest(),"mutants":[]}
    def run(name,gate=None):
        command=["cargo","test","--locked","--features","kahler","--test","sudoku_evidence"]
        if gate: command += [gate,"--","--exact"]
        with (args.output/(name+".log")).open("w",encoding="utf-8") as log:
            proc=subprocess.run(command,cwd=root,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=1200)
        output=(args.output/(name+".log")).read_text(encoding="utf-8")
        return proc.returncode,output
    try:
        code,output=run("baseline")
        assert code==0 and "4 passed" in output, "baseline must run all four gates"
        for name,old,new,gate in MUTANTS:
            assert text.count(old)==1,(name,text.count(old))
            mutated=text.replace(old,new)
            source.write_bytes(mutated.encode())
            code,output=run(name,gate)
            caught=code!=0 and "error[E" not in output and "could not compile" not in output and (
                "test "+gate+" ... FAILED" in output) and ("assertion" in output)
            report["mutants"].append(dict(name=name,gate=gate,caught=caught,
                mutated_sha256=hashlib.sha256(mutated.encode()).hexdigest()))
            print(name,"caught" if caught else "SURVIVED OR INVALID",flush=True)
    finally:
        source.write_bytes(original)
        report["restored"]=hashlib.sha256(source.read_bytes()).hexdigest()==report["original_sha256"]
        (args.output/"mutations.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    code,output=run("restored")
    report["restored_tests_pass"]=code==0 and "4 passed" in output
    report["passed"]=report["restored"] and report["restored_tests_pass"] and len(report["mutants"])==4 and all(m["caught"] for m in report["mutants"])
    (args.output/"mutations.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return 0 if report["passed"] else 1
if __name__=="__main__": raise SystemExit(main())
