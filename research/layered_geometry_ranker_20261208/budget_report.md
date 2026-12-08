# Search budget repair

8 December 2026. Local numerical prototype; no live GIGI engine is called.

The old scheduler allowed greedy to consume all 100,000 objective proposals,
then skipped Voracity refinement. The replacement gives each method the same
total cap but reserves refinement work within Voracity's allocation. Original
objective, graph, candidate universe and frozen results are unchanged.

## Execution contract

`budget_search.solve_both(problem, work_limit=100000)` returns `(greedy, voracity)`.
`solve(problem, method='greedy'|'voracity', work_limit=100000)` runs one method.
Inputs implement the audited `JointProblem` interface. Returned assignment
indices refer to the original input node order, not the packed kernel order.

- Greedy independently receives the full proposal cap.
- Voracity's initial greedy seed receives at most half the cap, including the
  initial empty assignment. If it finishes early, unused allowance goes to
  refinement.
- The remaining allowance is split between singleton and linked-pair proposals.
  Refinement alternates one singleton sweep and one pair sweep. Neither phase
  can spend the other's quota. Singleton improvements therefore cannot prevent
  the first eligible pair proposal from being evaluated.
- Every singleton/pair candidate evaluation is charged. A separate counter
  incremented inside the delta kernel checks the stage-accounting total. The
  initial empty assignment costs one. Full objective replay used for output
  verification and graph packing overhead are outside proposal accounting;
  elapsed time and affected-factor visits are separately disclosed.
- Only strict positive gains are committed. A final safeguard retains the
  best witnessed budgeted seed if a refinement regresses or erases it.
- A minimum cap of four is required so both refinement types can receive work.
  Empty graphs remain valid and use one evaluation.

**The comparison does not claim Voracity dominates full-budget greedy.** It
retains its own, smaller-budget seed. Giving it the full greedy answer for free
would exceed its declared computational allowance. `dominates_full_budget_greedy_claim`
is explicitly false in receipts.

The result includes `stage_limits`, `stage_work`, `measured_delta_calls`,
`seed_assignment`, `seed_score`, `seed_exhausted`, per-phase quota exhaustion,
accepted single/pair moves, factor visits, elapsed seconds and final direct-ledger
score. Work never exceeds the total cap. Equal proposals do not imply equal CPU
time because different proposals visit different numbers of factors.

## Tests and removal controls

The initial missing-implementation failure is recorded in `budget-initial-red.txt`.
Fourteen tests cover a planted pair escape, actual candidate-score reversal,
geometry removal, exhausted seed and singleton quotas, independent counters,
seed retention, full-budget greedy fairness, exclusivity, invalid budgets,
empty graphs, random factor overlaps and a known three-way limitation.

`budget_controls.py` mutates isolated source copies and requires the target
assertion to fail. It never changes the original files. Six removals are tested:

| Removal | Required failure |
|---|---|
| Seed reservation | Exhausted seed consumes all work; refinement witness fails. |
| Pair reservation | Singleton work exhausts all remaining allocation; pair-stage witness fails. |
| Pair proposal loop | Planted two-alternative escape remains at score 1.00 instead of 1.15. |
| Pair charging | Independent delta-call and stage-total accounting disagree. |
| Incumbent safeguard | An injected regressing refinement erases a valid .80 seed. |
| Greedy's full budget | The comparison no longer has equal method caps. |

The intact and restored suite and all mutant outputs/source hashes are in
`budget-controls.json`. Mutation execution disables JIT for inspectable source
substitutions; the normal suite and real witness replay also run the compiled
Numba kernels.

## Real opened-data witnesses

`budget_replay.py` checks opened identity admission against the sealed reservation
before any graph measurements. It replays four previously selected audit cases,
checks source hashes, and compares assignments against the independent graph
ledger and monolithic MILP. It reads no fresh holdout measurements or labels,
fits no molecule ranker and does not select a new objective from the outcomes.

| Query/candidate | Greedy (full cap) | Reserved-budget Voracity | Independent optimum |
|---|---:|---:|---:|
| 0/0 | 0.504137828541 | 0.504783617202 | 0.504783617202 |
| 0/1 | 0.372119718377 | 0.372119718377 | 0.372121416478 |
| 0/6 | 0.394671094433 | 0.403716626670 | 0.403716626670 |
| 9/4 | 0.402152284880 | 0.402152284880 | 0.845258650171 |

Full-budget greedy reproduces the old score, assignment and evaluation count
exactly on all four. The independent MILP uses a diagnostic 12-second cap,
not the historical bank's two-second cap; its result is a reference, not a
budget-matched speed comparison.

For 9/4, Voracity now spends **50,000 seed + 25,000 singleton + 25,000 pair**
evaluations. Previously it spent 100,000 on greedy and zero on refinement.
Its final objective is nevertheless unchanged. Thus the starvation mechanism
is fixed, but this witness is not evidence of improved assignment quality.
The new scheduler makes the opportunity observable and testable; it cannot
make a truncated pair neighborhood complete.

## Remaining limitations

The proposal ordering and partial-scan behavior remain deterministic but not
invariant to arbitrary relabeling under a tight budget. Pair search still cannot
escape every multiway trap: a planted three-layer problem has G=V=1.00 and exact
three-way optimum 1.05. No arbitrary group proposals, worsening moves or beam
search were added. The half/quarter/quarter allocation is a declared engineering
rule, not a scientifically optimized ratio. It was not tuned on rank outcomes.

## Reproduce

From this directory, use the existing CASMI virtual environment:

```powershell
$budgetPython = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
& $budgetPython -B -m unittest -v test_budget_search
& $budgetPython -B budget_controls.py
& $budgetPython -B budget_replay.py
```

`budget-real-replay.json` contains full assignments, counters, reference optima
and input/source hashes. The sparse numerical kernels derive from the previously
audited `search.py` with SHA-256
`82078b017686d198fb452f5b5468a94e456ddb74f1bd19ccf3eeff535b529cbc`;
only the new file is modified.
