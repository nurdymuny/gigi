# Fragment ranking: a feature gain, without a demonstrated Voracity advantage

Bee Rosa Davis · 7 December 2026

The full-cohort ranking experiment improves molecule ranking over the saved eight-score
baseline. I cannot yet attribute that improvement to Voracity's search or to
the fragment relationships. The simpler non-relational features improve ranking
too, and the extra increments do not clear the gates I declared before fitting.

This is a useful change from the earlier result. The new features are selected
in every fold and improve the development comparison. It is still not evidence
that Voracity reliably beats greedy at identification.

## The result on all 1,280 opened molecules

Higher MRR@25 is better. A correct answer at rank one contributes 1, rank two
contributes 1/2, and an answer outside the first 25 contributes zero. Every
molecule remains in the denominator.

| Method | MRR@25 | Correct first choices | Folds selecting a correction |
| --- | ---: | ---: | ---: |
| Saved eight-score baseline, B0 | 0.855371 | 994 | — |
| Non-relational fragment features, B1 | 0.860754 | 1,007 | 5 / 5 |
| Greedy assignments | 0.862105 | 1,009 | 5 / 5 |
| Greedy + swaps | 0.862482 | 1,010 | 5 / 5 |
| Voracity assignment adapter | 0.862639 | 1,010 | 5 / 5 |
| Strict MILP assignments | 0.862104 | 1,009 | 5 / 5 |
| Observed parent edges removed | 0.861686 | 1,007 | 5 / 5 |

The [results receipt](evidence/fragment-f2-20261207/results.json) contains full precision.
The [baseline replay](evidence/fragment-f2-20261207/baseline-replay.json) reconstructs
all ten archived inner/outer stages and reproduces the old reciprocal ranks
exactly. Its input manifest is unchanged. The comparator was not weakened or
refitted to make this increment easier.

Voracity adds 16 first-place identifications over B0. Relative to greedy it
improves reciprocal rank on three molecules, worsens one, and is identical on
the other 1,276. Relative to B1 it improves 20, worsens 11, and leaves 1,249
unchanged. These counts are in the [descriptive diagnostics](evidence/fragment-f2-20261207/diagnostics.json).
Counts alone do not replace the size or uncertainty of the MRR difference.

## What the uncertainty permits

| Paired comparison | MRR difference | Descriptive 95% interval |
| --- | ---: | ---: |
| B1 minus B0 | +0.005383 | [+0.001822, +0.008981] |
| Voracity minus B0 | +0.007268 | [+0.003267, +0.011329] |
| Voracity minus B1 | +0.001886 | [−0.001169, +0.004911] |
| Voracity minus greedy | +0.000534 | [−0.00000868, +0.00149837] |
| Voracity minus greedy + swaps | +0.000157 | [0, +0.00043248] |
| Voracity minus MILP | +0.000535 | [0, +0.00146054] |
| Voracity minus no-edges diagnostic | +0.000953 | [−0.001070, +0.003113] |

These are 2,000 paired molecule-bootstrap draws, seed 628431. They condition
on the fitted models. They are development intervals, not fresh confirmation
after repeatedly working on this cohort. Zero endpoints are actual zero
endpoints, not small positive values rounded away.

The declared representation gate requires a lower bound above zero against
both B0 and B1. **None of the four relational methods passes it.** A distinct
Voracity search claim additionally needs an increment over both greedy and
swaps; that gate fails too. A numerically highest mean is not enough.

The no-edges method still gains +0.006316 over B0, with interval
[+0.002454, +0.010301]. The experiment therefore does not establish that observed
parent relationships are necessary for the gain. This deletion comparison is
a diagnostic; it is not a causal attribution study or a replacement for the
sixteen degree-preserving rewiring permutations deferred before fitting.

## Common-spectrum feasibility

The [complete census](evidence/fragment-f2-20261207/common-spectrum-census.json) records:

- 940 / 1,280 molecules with at least one spectrum usable for every candidate;
- 3,951 common spectra and 451,872 candidate–spectrum graphs;
- 1,355,616 certified graph/penalty MILP results;
- 340 molecules receiving exactly their unchanged baseline prediction.

The metadata checks admitted 3,956 spectra. Graph checks removed five more:
two exceeded the explanation-node limit and three had no usable peaks. Those
removals did not eliminate any additional molecule's entire common set.
Earlier exclusion witnesses were 2,405 unsupported-adduct spectra, 1,695
candidate/precursor inconsistencies and 18 spectra with no candidate list.
These are first recorded reasons, not an exhaustive inventory of all possible
failures on each spectrum. Two molecules had no retained source spectra.

The original 165,444 candidate entries are retained. No top-40 restriction,
baseline-error selection, true-candidate rescue or label-based availability
rule is used. One candidate's refusal removes that spectrum for everyone.
All scored graphs pass exact match-mask checks against the pinned coverage
implementation. The original full F0 coverage replay remains archived in the
[first-gate results](voracity-fragment-explanation-first-gates-2026-12-07.md).

The common-spectrum logic is in
[`calculate`](evidence/fragment-f2-20261207/source_snapshot/scripts/build_fragment_f2.py#L45). A missing relational
measurement is an unavailable correction, not a measured zero or a failed
identification. The [audit](evidence/fragment-f2-20261207/audit.json) verifies the
baseline scores are unchanged on all 340 fallback molecules.

## The mathematical comparison

For selected explanations A, the score remains

```text
S(A) = sum over selected i of w_i (1 − rho_i² / 2)
       − kappa * sum of w_i for selected explanations without support.
```

Support means precursor-root support or a selected compatible observed parent.
At most one explanation claims a peak. Weights are normalized square-root
intensities; kappa is chosen from {0.25, 0.5, 1}. A missing parent incurs a
heuristic penalty. It is not a claim that a chemically valid intermediate must
be observed, and the enumerated graph is not a measured reaction tree.

The [feature function](evidence/fragment-f2-20261207/source_snapshot/casmi/f2_fragment_rank.py#L7) gives B1 four quantities:
the best mass-aware unary score U, log mass count, log explanation count and
ambiguous matched weight. Each relational method adds the same four quantities:
S minus U, matched coverage forgone, supported selected weight and weighted
signed-ppm dispersion. The no-edges diagnostic retains matches and root flags
and has the same eight-feature capacity. B1 has four features; that capacity
difference is disclosed rather than hidden.

Features are averaged over the same common spectra, centered within each
candidate list and scaled using training molecules only. A dense listwise
correction is added to the saved baseline score. Every method gets the same
L2 grid {0.1, 1, 10} and an explicit zero-correction option. Inner validation
selects the correction; ties prefer zero, then stronger regularization and
smaller kappa. See [scaling and fitting](evidence/fragment-f2-20261207/source_snapshot/casmi/f2_fragment_rank.py#L24) and
the [frozen ranking runner](evidence/fragment-f2-20261207/source_snapshot/scripts/run_fragment_f2.py#L76).

The five saved outer folds each score 256 molecules. Each inner selection uses
819 fitting molecules and 205 validation molecules; the selected model is
refitted on the 1,024 outer-training molecules. No new encoder is trained and
no fresh holdout measurements are loaded.

## The search is doing something, but little of it changes identification

The compiled adapter preserves greedy retention, unary initialization,
backward deletion, single reassignment and pair proposals. Its
[implementation](evidence/fragment-f2-20261207/source_snapshot/casmi/f2_fragment_fast.py#L99) replays all 1,800 frozen F1
heuristic decisions and work counters. The indexed builder reproduces all
200 original F1 graphs and hashes.

Voracity's averaged relational features differ from greedy's on 26,117,
27,025 and 27,576 candidate entries at the three respective kappas. Those
differences span 814, 817 and 815 molecules. The mechanism has not simply
vanished before ranking. Nevertheless, after frozen selection and fitting,
only four molecules have different reciprocal ranks from greedy.

The exact assignment solver also produces almost the same MRR as greedy.
An optimum of S is not an optimum of molecular identification. These results
do not justify attributing the remaining identification errors to insufficient
search, or treating more search as the demonstrated remedy. They also do not
establish whether the eight summary features discard useful detailed graph
information; this experiment does not isolate that question.

## Computation and numerical checks

All three heuristics receive identical graphs and 100,000 distinct-assignment
evaluations, including rejected proposals and initialization. Voracity exhausts
that allowance on 32,971 of 1,355,616 runs; greedy and swaps have no exhaustions.
The MILP has a separate 60-second/100,000-node allowance and certifies every
case. Those are different work measures.

| Method | Sum of per-solver elapsed seconds across workers |
| --- | ---: |
| Greedy | 4,321.4 |
| Greedy + swaps | 4,732.3 |
| Voracity | 42,842.7 |
| MILP | 11,367.6 |
| No edges | 4,422.5 |

These are accumulated timings under concurrent execution, excluding shared
graph preparation. They are not wall-clock times, matched-work measurements
or native GIGI performance claims. The run provides no speed win for Voracity;
the MILP remains an important practical baseline.

The first expanded-cohort build exposed a false numerical certificate: the
original MILP was 4.17e-8 below a known feasible assignment despite reporting
zero gap. I preserved the [rejected freeze](evidence/fragment-f2-20261207/feature-freeze-rejected-initial.json)
and [failure](evidence/fragment-f2-20261207/failure-diagnosis.json). Before any ranking
fit, the [F2 oracle](evidence/fragment-f2-20261207/source_snapshot/casmi/f2_fragment_oracle.py#L10) was changed to scale
the objective by 1e6, request zero absolute/relative MIP gaps and 1e-9
feasibility tolerances, recompute the ledger independently and check against
all three heuristic incumbents. The corrected bank was rebuilt separately.
All 600 old F1 scores are [unchanged under replay](evidence/fragment-f2-20261207/strict-oracle-f1-replay.json).
These remain floating-point certificates, not interval-arithmetic proofs.

All 123 workbench tests pass. The twelve new
[executed source-removal controls](evidence/fragment-f2-20261207/controls/summary.json)
fail at their intended assertions and pass with intact/restored source.
Removing relationships or discarding relational features breaks the planted
fitted-ranking test. Restoring loose oracle settings breaks the numerical
regression. The earlier 27 F1 controls remain archived separately.

The [independent prediction audit](evidence/fragment-f2-20261207/source_snapshot/scripts/audit_fragment_f2.py#L27) replays
270 fitted score vectors, checks exact candidate-score hashes, selection,
baselines and fallbacks, reproduces all reported intervals, and rehashes the
frozen inputs. The fresh 4,096 test and 2,048 validation measurements remain
sealed. No submission or native GIGI deployment occurred.

I can defend an improvement from the new fragment-derived features in this
development comparison. I cannot yet defend a relationship-specific or
Voracity-specific identification advantage. The declared gate has not passed,
and I have not opened the fresh holdout to resolve it.

See the [frozen protocol](evidence/fragment-f2-20261207/FRAGMENT_F2_PROTOCOL.md) and
[complete reproduction instructions](evidence/fragment-f2-20261207/REPRODUCTION.md).
