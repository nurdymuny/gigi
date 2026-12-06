# SUDOKU: missing measurements are not failed constraints

Build with `--features kahler`. This change is additive on the REST response
and changes the meaning of missing evidence. It applies to
`POST /v1/bundles/{name}/brain/sudoku` and the SUDOKU half of `brain/intent_gate`.
The Rust entry point is still `solve_constraints`.

Each response has an exhaustive `evidence` array, independent of the
`max_options` and `max_near_misses` display caps. Each entry includes its
`record`, candidate `status`, and `fields` with constraint index, field name,
status and reason. Status is `satisfied`, `failed`, or `unmeasured`.

| Field input | Evidence |
|---|---|
| Present value satisfying the predicate | satisfied |
| Present usable value failing the predicate | failed |
| Absent or JSON null | unmeasured |
| Non-finite numeric value, or nonnumeric value for an ordered numeric predicate | unmeasured, with an unusable-evidence reason |
| Numeric zero | A real measurement; evaluate the predicate normally |

A candidate with any known failed predicate is failed, even if other fields
are unmeasured; those missing fields remain visible. A candidate with no
known failure and at least one missing measurement is unmeasured. All measured
predicates passing makes it satisfied.

Global verdict is sat when a complete matching record exists, even if
max_options=0 suppresses its display. With none, an otherwise viable
unmeasured candidate makes the verdict unknown, even at coverage=1.0.
If every candidate has a known failure, the verdict is unsat. Empty searches
remain unknown. Contradictory predicates can still establish pre-flight unsat
without visiting records: evidence is then empty and the existing reason is set.

Incomplete candidates are excluded from near-misses, Pareto suggestions,
counterfactual gains, normalization statistics and relaxation proposals.
Their records still count in total considered records and prior-mass
denominators. Selectivity and the Gamma diagnostic use complete cases only;
Gamma is absent when there are no complete cases. This conservative rule
does not claim that measuring a missing field would fail, or that relaxing
a threshold could replace a measurement. Expansion is not attempted on unknown.

Example body:

```json
{
  "constraints": [
    {"type":"field","field":"yield","op":"ge","value":1.0,"hard":true},
    {"type":"field","field":"leak","op":"le","value":0.1,"hard":true}
  ]
}
```

`{"yield":null,"leak":0.0}` is unmeasured, not a near-miss.
`{"yield":2.0,"leak":0.0}` is satisfied.
`{"yield":null,"leak":0.5}` is failed on measured leak, with yield still unmeasured.

**Producer contract:** write absent measurements as null or omit the field.
Do not impute zero or another numeric default. Once a missing value has been
replaced by a plausible number upstream, this solver cannot recover its
measurement provenance. Schema defaults, detection-limit censoring and fitted
uncertainty are not automatically interpreted. A supplied measurement is not
proof of laboratory quality. Categorical null predicates also remain unmeasured;
use an explicitly observed category for a measured absence.

Verification in an isolated worktree (PowerShell):

```powershell
$env:CARGO_TARGET_DIR = [IO.Path]::GetFullPath('../target')
$env:CARGO_PROFILE_DEV_DEBUG = '0'
$env:CARGO_BUILD_JOBS = '2'
cargo test --locked --all-targets
cargo test --locked --features kahler --all-targets
python scripts/check_sudoku_evidence_mutations.py --target-dir ../target --output ../evidence/mutations
cargo build --locked --features kahler --bin gigi-stream --target-dir ../target
python scripts/verify_sudoku_evidence.py --binary ../target/debug/gigi-stream.exe --output ../evidence/live
```

The mutation runner edits the core source temporarily, compiles and executes
four named gates, then restores exact bytes and reruns the clean gates. Do not
run other Cargo commands in that worktree concurrently. Compile failures do
not count as detections. The live runner starts its own isolated engine on
127.0.0.1, checks planted decisions and field evidence, abruptly stops it,
then repeats the checks after WAL replay. It never stops a user's engine.
