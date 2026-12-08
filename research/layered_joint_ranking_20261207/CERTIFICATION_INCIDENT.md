# A feasible assignment contradicted the first numerical certificate

The first full-bank attempt stopped before ranking was fitted. Query index 89,
candidate index 95 produced these independently replayed scores:

| Assignment | Joint score |
|---|---:|
| Greedy and joint Voracity | 1.052928951287365 |
| MILP reported optimum and bound, with presolve | 1.052922984826807 |

The better feasible witness exceeds the reported bound by 0.000005966460558.
It satisfies every row and bound of the actual MILP matrix exactly in the
diagnostic evaluation. An independently written raw-graph ledger reproduces the
scores. The error belongs to one component, not accumulated component rounding
or an invalid heuristic assignment.

On this installed solver and case, disabling presolve recovers the better
solution in about 0.06 seconds. Tighter feasibility tolerances or different
objective scaling also recovered it in diagnostic runs, but the implemented
repair changes only presolve: `PRESOLVE=False`. The objective, scaling, time/node
budget, score acceptance tolerance, candidate lists and ranking protocol stay
unchanged. No molecule ranking labels or ranking outcomes selected the repair.

`test_certificate_regression.py` requires the known feasible witness to be
dominated by both the returned incumbent and its claimed bound. An actual source
mutation re-enabling presolve reproduces the contradiction and fails the intended
assertion. [certificate-controls.json](certificate-controls.json) records intact,
mutated and restored results. This does not prove that every future numerical
certificate is exact; direct feasibility/score/bound checks remain active.

The failed full-v1 receipts, original frozen sources and unmodified private case
remain under ignored `local-work/certification-incident/`. The repaired run uses
new output directories and reruns the same pilot and full cohort. Competition
measurements are not embedded in tracked code. See the extraction script and its
metadata-only manifest for rebuilding the regression fixture from the already
verified cached source graphs.

## Numerical refusals must remain usable as refusals

The second full attempt, with presolve disabled, stopped at query 34, candidate 1
because a reported bound was below a feasible incumbent. Disabling presolve
therefore does not universally solve numerical certification. Both incomplete
attempts remain saved; neither was used to fit ranking heads.

The complete-run implementation treats specifically identified native numerical
inconsistencies as `numerical_refusal`, with `certified=False`. It retains a
canonical feasible assignment, an independently computed analytical upper bound
and the rejected solver diagnostics. It does not catch arbitrary programming or
data-shape errors. A claim contradicted by a valid greedy/Voracity witness is
refused by the same rule. These refusals are counted separately from timeouts.

The already-declared common-query rule then zeros the added score channel for
all candidates and methods in that query. Original candidates and common rich
features remain in ranking. No uncertain score is silently treated as an optimum,
and no difficult molecule is removed from the headline evaluation. The score
acceptance tolerance, objective and compute limits are unchanged. Planted invalid
bounds and real incident fixtures exercise this path; source-removal tests must
fail if an invalid certificate becomes usable.

## Analytic tie tolerance was not an upper bound

A read-only review during full-v3 found a separate implementation defect in the
analytic single-peak path. Exhaustive comparison treated positive score gains
below `1e-10` as ties, then reported the chosen score as the component's exact
upper bound. Those losses can accumulate across independent components beyond
the declared `1e-8` candidate tolerance. This was our comparison rule, not a
native MILP defect.

The independent diagnostic reused only normalized peak-weight vectors from the
opened query-34 fixture, planted valid mass residuals, and constructed 175
independent peaks. The old analytic path certified score/bound zero while a
feasible assignment scored `1.5750000013188447e-8`. This proves the normalized
input contract permits the defect; it does not assert that those planted
residuals occurred in the original query. See `audit_analytic_bound.py` and the
ignored `local-work/analytic-bound-incident/` receipts.

Full-v3 was stopped with 172 completed query receipts, before any ranking fit.
Its frozen source and incomplete bank are preserved. The correction accepts
every strictly greater enumerated score and applies canonical tie breaking only
to equal scores. Accumulated-tiny-gain and exact-tie tests, plus an actual source
mutation restoring the old tolerance, guard the correction. The objective,
certificate tolerance, candidate lists and budgets are unchanged. The final
fresh execution uses `pilot-v4`, `full-v4` and `ranking-v4`.
