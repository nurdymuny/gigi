# Fragment explanation: the first real search gap, and the stronger exact baseline

Bee Rosa Davis · 7 December 2026

The first gates passed. Fragment relationships create an optimization problem
where Voracity can improve on greedy on real, already-opened mass spectra.
That is a different result from the earlier learned-geometry experiment, where
exhaustive search found nothing better for the selector to find.

There is a qualification I do not want to bury: the standard MILP solved every
sampled problem to a certificate, and it was faster than my Python Voracity
adapter. This establishes search opportunity and a heuristic improvement over
greedy. It does not establish superiority over the exact solver, a chemistry
discovery, or better molecule identification.

## What ran

I implemented the peak-relative version of the specification. For each observed
peak i, an explanation receives `w_i (1 - 0.5 rho²)` and pays `kappa * w_i` if
neither the precursor root nor a selected compatible observed parent supports
it. Kappa is fixed to the grid `{0.25, 0.5, 1.0}`. At most one explanation claims
each peak. Equal-mass fragments retain their distinct atom and cut histories.
An absent neutral-loss species never becomes another observed peak.

The graph is an enumeration-supported hypothesis, not a measured reaction tree.
The missing-parent cost is a testable scoring choice, not a physical requirement
that an intermediate ion must appear in the spectrum.

The [graph builder](evidence/fragment-explanation-20261207/source_snapshot/casmi/fragment_graph.py), [common scorer](evidence/fragment-explanation-20261207/source_snapshot/casmi/fragment_score.py),
[search adapter](evidence/fragment-explanation-20261207/source_snapshot/casmi/fragment_search.py), and [independent oracle](evidence/fragment-explanation-20261207/source_snapshot/casmi/fragment_oracle.py)
are separate modules. This assignment adapter uses greedy retention, a unary
initializer, backward deletion, single reassignment, and pair proposals. It does
not reuse the signed least-squares dual formula for a different objective.

All three heuristics receive the identical immutable graph and a ceiling of
100,000 distinct complete-assignment evaluations, including initialization and
rejected trials. The MILP has a separate 60-second/100,000-node certification
allowance, one thread, SciPy 1.16.3 and HiGHS 1.8.0. It is an exact reference,
not an equal-work heuristic competitor.

## F0: preserve the actual coverage baseline

The completed replay checked:

- 1,280 opened molecules and 165,444 candidate entries;
- all 124,426 distinct candidates' regenerated cached-precision mass lists;
- 1,085,229 candidate–spectrum match masks against the pinned reference;
- the stored mean-coverage feature for every candidate entry.

There were **zero mass-list mismatches, zero mask discrepancies, and exactly
zero stored coverage error**. See the [F0 receipt](evidence/fragment-explanation-20261207/f0-parity.json).
This verifies the coverage feature. It is not a new ranking comparison against
the saved eight-feature ranker, which remains unchanged.

F0 caught a loader mistake before the search study. My first replay averaged all
archived spectra, while the frozen baseline sorts by source row and keeps the
first eight spectra per ionization mode. The masks agreed; the averages did not.
After 640 queries, that rejected replay had 12,011 candidate coverage mismatches
and a maximum error of 0.216723. I kept the [failed-check receipt](evidence/fragment-explanation-20261207/rejected-loader-audit.json),
corrected the loader to reproduce the original rule, and added an executed
spectrum-cap removal control. The corrected replay starts fresh for coverage.
Two molecules with no retained spectra remain in the denominator.

The full mass census uses the pinned fast generator. The independent atom/cut
enumerator is checked on fixtures and every F1 candidate. This is not a claim
that all 124,426 full provenance graphs were constructed.

## F1: equal graphs and budgets, with an independent optimum

The fixed hash-order rule selected 200 eligible graphs from 348 proposals:
137 were refused for unsupported relation adducts and 11 for precursor
inconsistency. The selected graphs span 170 molecules. They are not 200
independent chemical studies. Six have no explanations; those remain included.
Of the 200 graphs, 123 contain observed parent edges.

The old small-instance restriction would have excluded **196 of the 200**.
With the amended rule, the MILP certified all 600 graph/penalty combinations.
The 12 eligible tiny combinations also agreed with direct enumeration.

| Method | Within 1e-6 of certified optimum | Total search/solve time | Work-limit exhaustions |
| --- | ---: | ---: | ---: |
| Greedy | 535 / 600 | 7.22 s | 0 |
| Greedy + swaps | 564 / 600 | 8.86 s | 0 |
| Voracity assignment adapter | 591 / 600 | 160.23 s | 15 |
| MILP reference | 600 / 600 certified | 2.87 s | 0 |

These are measured solver times in this run, excluding shared graph preparation.
The implementations and work measures differ; this is not a hardware-normalized
algorithmic speed theorem. The MILP's practical performance is nevertheless a
reason to retain it as a serious baseline, not merely a verification tool.

| Relative kappa | Graphs where greedy leaves a gap | Voracity improves on greedy | Voracity improves on greedy + swaps |
| --- | ---: | ---: | ---: |
| 0.25 | 21 | 21 | 7 |
| 0.50 | 21 | 21 | 8 |
| 1.00 | 23 | 22 | 19 |

Across the three settings, there are **29 distinct graphs** with a greedy gap.
Voracity closes some gap on all 29 at least once, and improves on swaps on
**20 distinct graphs**. It never scores worse than greedy or swaps here, but it
does not reach the optimum in every case. At kappa 1, its largest remaining
objective gap is 0.012527; greedy's is 0.129473.

The continuation criterion was ten distinct certified greedy-gap graphs and
five where Voracity closes some gap. It passes. The relative grid also does
not collapse to identical assignments: Voracity chooses different assignments
across kappa on 187 graphs. That is an objective diagnostic, not evidence of
better chemical calibration.

The [summary](evidence/fragment-explanation-20261207/f1-summary.json),
[replayed audit](evidence/fragment-explanation-20261207/audit.json),
[per-graph receipts](evidence/fragment-explanation-20261207/f1-graphs/), and
[implementation freeze](evidence/fragment-explanation-20261207/implementation-freeze.json)
record the scores, assignments, bounds, timing, hashes and incomplete searches.

## Tests that can actually fail

All **113 workbench tests** pass, including 22 fragment tests. All **27 source
mutants** fail at their intended executed assertions; import failures do not
count. The intact and restored suites pass. The
[control manifest](evidence/fragment-explanation-20261207/controls/summary.json) includes
source hashes, and the directory contains each diff and failure log.

The controls cover relationship lookup, weighted penalties, pair moves,
backward deletion, single reassignment, retention, per-peak exclusivity, shared
graph identity, work limits, tolerance, rounding, provenance, loss composition,
internal cuts, oracle indicator constraints, resource limits, spectrum
aggregation and selection, common availability, and sealed-identity refusal.

The tiny pair fixture stays at 0.85 under single reassignment and reaches 0.90
with its joint move; removing its parent edge lowers the optimum to 0.85. The
pair-removal test isolates that stage. Another initializer can solve the same
fixture, so I do not present it as proof of end-to-end pair-stage necessity.

## What is still unanswered

I have not shown that a more internally consistent explanation ranks the true
molecule higher. No listwise model was fitted, no new MRR was computed, and no
fresh holdout measurements were loaded. The reservation hash is unchanged.

Before F2, full-query common-spectrum feasibility still needs measurement:
all candidates in a query must use the same admissible spectra. The F1 sample
only audits individual graphs. The later ranking comparison must retain the
strong saved baseline, the non-relational mass/count/ambiguity comparator, and
equal feature capacity across search methods. Relationship permutations remain
a later sensitivity analysis; no real-data gain is ordered to disappear.

The defensible result now is narrower and useful: **real fragment graphs contain
search gaps that the new Voracity adapter often repairs, while a standard exact
solver is currently the strongest and fastest reference on this sample.** Whether
any of those repairs help identify molecules is the next unresolved question.

See [reproduction instructions](evidence/fragment-explanation-20261207/REPRODUCTION.md). F0 elapsed
time includes checkpoint reuse and should not be interpreted as cold preparation
time. F1 was scored under one frozen implementation. Raw spectra and derived
graphs remain in the local cache, outside Git. This is not a native GIGI deployment.
