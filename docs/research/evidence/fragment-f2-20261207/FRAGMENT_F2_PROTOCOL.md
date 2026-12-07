# F2: common-spectrum feasibility and molecule ranking

Bee Rosa Davis · 7 December 2026 · Frozen before any F2 fit

Use all 1,280 opened molecules and their original complete candidate lists.
Keep the 4,096 fresh test and 2,048 fresh validation identities sealed. Reuse
the five saved folds, their inner partitions, and their saved cross-fitted
eight-feature baseline offsets. Reconstruct those offsets exactly; do not
weaken or recalibrate the baseline to make an increment easier.

## Availability before labels

Retain the first eight spectra per ionization mode, in source-row order, as in
the original baseline. A spectrum is usable only if every candidate passes the
declared precursor, provenance, exact mass-match and graph-resource checks.
Unsupported adducts and a failure for any candidate remove that spectrum from
every candidate and method in the query. Store the first failure witnesses;
these are not an exhaustive count of every candidate that would also fail.
If none remains, return the unchanged baseline for that molecule and keep it
in all evaluation denominators. No true-candidate rescue, top-40 shortlist,
or outcome-based eligibility choice is permitted.

The original 160-peak, 2,048-node, 16,384-edge limits, graph admission rules,
relative penalties `{0.25, 0.5, 1.0}`, and 100,000-distinct-assignment budget stay
fixed. Each usable graph is shared by greedy, swaps, Voracity, and the MILP.
The MILP must certify its answer within its 60-second/100,000-node allowance;
failure blocks completion rather than silently changing its denominator.

The first expanded-cohort build exposed a default-tolerance false certificate:
an incumbent was 4.17e-8 below a known feasible assignment despite a reported
zero gap. Before any ranking fit, the F2 oracle was amended to scale the
objective by 1e6, set absolute MIP gap to zero and primal/dual/MIP feasibility
tolerances to 1e-9. Scores and bounds are converted back to original units.
A two-choice regression fixture must fail if loose numerics are restored.
Check the oracle against all three heuristic incumbents. The original failed
freeze and diagnosis are retained; the primary bank is rebuilt in a new cache.

## Execution parity

For tractability, index matching masses per candidate and use a compiled
execution of the frozen search. Before use, require exact graph/provenance
parity on all 200 F1 graphs and exact assignment/score/evaluation-count/exhaustion
parity on all 1,800 frozen heuristic runs. Cache-hit counters and debug traces
are not work allowances. No fast-math arithmetic is enabled. Use eight bounded
CPU workers, each writing one query's independent receipts and feature file.

## Models and selection

B0 is the unchanged saved baseline. B1 adds the four non-relational features
from the spec. R-G, R-GS, R-V and **R-MILP** each add those same four plus the
same four relational features, derived from their respective assignments.
The additional **R-no-edges** diagnostic uses the same eight-dimensional
feature and fitting recipe after deleting observed parent edges, preserving
matches, provenance alternatives, weights and root flags. It is a diagnostic,
not a candidate selected into a primary method.

This primary F2 run includes relationship deletion instead of executing the
historical sixteen rewiring permutations immediately. Those remain a separate
sensitivity study if a primary increment warrants follow-up. A deletion control
does not substitute for degree-preserving permutations or establish causality.
No claim that the entire previously proposed permutation study is complete is
permitted. This scope amendment is made before any F2 ranking outcome is seen.

Aggregate each feature by mean across the identical retained spectra. Center
within each candidate list. Fit RMS scales with equal weight per available
training molecule, then hold them fixed. Fit dense listwise corrections with
the stationarity-checked existing solver and L2 `{0.1, 1, 10}`. Include explicit
zero correction for every method. Select on the 205 inner-validation molecules;
ties prefer zero, then stronger L2, then smaller kappa. Refit on outer training
and score only its 256 outer molecules. B1 has four coefficients; relational
and no-edge methods have eight. Report that capacity difference.

Store every inner option, selected configuration, outer model, fit certificate,
candidate-score digest and per-molecule reciprocal rank. Report MRR@25 across
all 1,280 molecules, top-1 counts, available/fallback counts and paired molecule
bootstrap intervals (2,000 draws, seed 628431). Primary representation gates
require lower descriptive bounds above zero against both B0 and B1. A Voracity
search claim additionally requires an increment over both greedy and swaps;
comparison with MILP must be reported rather than hidden.

These are repeatedly developed models on opened data. Intervals condition on
the fitted models and are development evidence, not fresh confirmation. Never
open the fresh holdout to resolve a negative or ambiguous development result.

## Tests and retained receipts

Preserve the 27 F1 source-removal receipts. Add executed F2 source removals for
relationships reaching the fitted ranker, relational feature use, native parent
lookup and work accounting, wide assignment-key identity, common availability,
training-only scales, external-role separation, baseline fallback, and zero
selection. Require the intended assertion failure, not an import/compiler error.
The planted relation-removal test must distinguish the fitted predictions; real
MRR is not required to deteriorate when evidence is removed.

Run `check_fragment_f2_fast.py`, `check_fragment_f2_graph.py`, the full unit
suite, and `check_fragment_f2_controls.py` before `build_fragment_f2.py`.
Then run `run_fragment_f2.py`. Source, inputs, census, old folds and feature
hashes bind each phase. Derived feature arrays stay in the local cache. No
native GIGI deployment or Kaggle submission is part of this run.
