# Ranking from full layered candidate fingerprints

This experiment lets relationships between measured spectra change which
fragment explanations are selected. The earlier fingerprint experiment reduced
already-selected explanations to 14 summaries. Here the complete supplied
node/peak/parent structure enters one joint assignment problem before anything
is reduced to a molecule score. Greedy, joint Voracity and a MILP reference solve
the same problem; the ranking comparison uses the same strong baseline for all
three.

**Status: full v4 execution and both independent audits complete.**

## Executed development result

These scores cover all 1,280 previously opened development molecules. They are not fresh-holdout or Kaggle results.

| Pipeline | Development MRR@25 | Top-1 molecules |
|---|---:|---:|
| Frozen B0 | 0.855370717 | 994 / 1280 |
| Common rich baseline | 0.864901967 | 1017 / 1280 |
| Joint greedy | 0.864069563 | 1015 / 1280 |
| Joint Voracity | 0.864069563 | 1015 / 1280 |
| Joint MILP | 0.865774362 | 1018 / 1280 |
| Separable control | 0.865383737 | 1017 / 1280 |
| All relationships removed | 0.865318633 | 1017 / 1280 |

Voracity minus the common rich baseline: **-0.000832**, paired descriptive 95% interval [-0.002148, +0.000130]. It improves the scored reciprocal rank for 2 queries, worsens it for 4, and leaves that metric unchanged for 1274.

Voracity minus greedy under identical joint evidence: **+0.000000**, interval [+0.000000, +0.000000]. Representation gate: **not passed**; relationship-attribution gate: **not passed**; search-advantage gate: **not passed**.

The added score was available for **741 / 1,280** queries (741 / 819 with compatible pairs). There were 9 numerical refusals and 69 other unresolved candidate problems. Every query and candidate remains in the headline evaluation.

On ranking-available queries, Voracity improved 21,456 of 87,779 candidate assignments over greedy, across 671 queries. Assignment improvement and ranking improvement are reported separately.

See [RESULTS.md](RESULTS.md) for all comparisons, coverage and interpretation; [evidence/manifest.json](evidence/manifest.json) for audit receipts; and [optimization-summary.json](optimization-summary.json) for objective gaps, moves, work counts and timings. The [comparison figure](ranking-comparisons.svg) is also available as [PDF](ranking-comparisons.pdf).

This tests a fixed structured score derived from the full explanation layers. It does not establish whether another geometric encoding or a learned paired representation would distinguish molecules better.

The preceding [14-summary experiment](../candidate_evidence_fingerprint_20261207/README.md)
did not pass its representation gate: Voracity's MRR changed from 0.863511 to
0.861290; greedy with summaries scored 0.865697 and MILP with summaries 0.865465.
Those pipelines used their respective rich features. The present experiment
gives every method the same MILP-rich 38-column baseline, so the new paired
comparisons, rather than differences between historical headlines, determine
the result.

## What is optimized

For one candidate, let \(x_{si}\in\{0,1\}\) select explanation node \(i\) in
spectrum \(s\). Each node retains its peak, normalized peak weight \(w_{si}\),
normalized mass error \(\rho_{si}\), root flag and allowed observed parents.
At most one explanation may be selected for each spectrum/peak. Unselected
alternatives remain available to every solver.

The original per-spectrum score is

\[
B_s(x_s)=\sum_i w_{si}x_{si}
\left(1-\lambda_m\rho_{si}^{2}
-\kappa\,\mathbf{1}[i\text{ is neither a root nor supported by a selected parent}]
\right),\qquad \kappa=\lambda_m=0.5.
\]

The parent penalty is relative to that peak's weight. A selected parent removes
the penalty; an absent parent does not manufacture a contradiction in the
measured chemistry. The empty assignment is feasible.

Let \(A_s(t)\) be the sum of selected peak weights assigned to fragment token
\(t\). The joint score adds two relationships:

\[
\begin{aligned}
F(x)={}&\frac{1}{S}\sum_s B_s(x_s)\\
&+\frac{0.25}{|P|}\sum_{(s,t)\in P}\sum_u
\min\{A_s(u),A_t(u)\}\\
&+\frac{0.25}{|Q|}\sum_{(\ell,h)\in Q}\sum_v
\min\left\{A_h(v),\sum_{u:H_{uv}=1}A_\ell(u)\right\}.
\end{aligned}
\]

An absent pair block contributes zero; it is recorded as unavailable rather
than treated as a measured absence of a relationship.

- \(P\) contains pairs with fully known, equal adduct, polarity, instrument and
  source. These denominators depend on measured query scope, not how many
  relationships a particular candidate happens to possess.
- \(Q\) contains those pairs with distinct finite, nonnegative, single measured
  collision energies, ordered low to high. Mixed or missing energy is not
  averaged, imputed or replaced by row order. Collision energy is not time.
- \(H\) is the union of allowed parent-to-child token links in the two spectra,
  including links whose nodes are not currently selected.

The same-token block rewards persistent explanations. The energy block rewards
compatible low-energy parent and high-energy child explanations. They can
change the selected explanations jointly. They are fixed heuristic chemistry
proxies, not evidence that an individual ion followed the proposed trajectory.
Tokens identify enumerated hypotheses, including cut-history aliases; chemically
equivalent fragments are not automatically canonicalized across histories.

[joint.py](joint.py) expresses the score as unary terms plus nonnegative factors
\(a\min(l^Tx,r^Tx)\). MILP introduces one continuous variable bounded above by
each side of a factor. With nonnegative maximizing coefficients this implements
the same mathematical objective. Components include all peak constraints and
all factors; splitting by spectrum would remove the cross-spectrum mechanism.
Genuinely separable single-peak components have an analytic solution.

The eventual scalar is **a readout after full joint optimization**. The ranking
head still receives one new score, appended to the common 38 features. This
tests whether relationships improve assignments and whether that objective is
useful for ranking. It does not test every possible learned tensor or graph
readout, and it does not claim that a scalar preserves every remaining detail.

## Same evidence, explicit compute limits

[search.py](search.py) implements shared forward greedy followed, for the joint
Voracity variant, by strict-improvement single deletions/reassignments and
factor-derived pair replacements. The greedy incumbent is retained. A pair can
enter when neither individual replacement helps. This is the joint variant
specified here, not byte-identical replay of the older F2 single-spectrum
search or the least-squares Voracity algorithm.

Both heuristics see identical nodes, factors, coefficients and candidates. They
start empty and receive no MILP warm start. Voracity is charged for its initial
greedy stage as well as refinement. Each has a cap of 100,000 objective trials;
factor visits and elapsed time are recorded separately. Equal trial limits do
not imply equal CPU cost. Incremental sparse calculations are checked against
the authoritative full ledger.

The MILP reference has a separate aggregate limit of 2 seconds and 100,000
branch-and-bound nodes per candidate, shared across its components. It is a
cooperative solver budget, not a process-kill wall-clock guarantee. Preparation
and native-call overhead remain observable. MILP nodes and heuristic trials are
different units; the oracle is an optimal-assignment reference when certified,
not a claim of equal work or of optimal molecule ranking.

A certificate requires feasible assignments, direct score agreement, consistent
bounds, every component certified and absolute gap no larger than \(10^{-8}\).
These are numerical checks, not exact-arithmetic proofs. Bounds are also checked
against available feasible heuristic scores and the cached separable lower
bound. Difficult candidates are never removed from evaluation.

## Numerical refusal and the analytic comparison repair

Two complete-bank attempts stopped before any ranking fitting because native
solver certificates contradicted feasible assignments. Their partial outputs
and frozen sources remain preserved; neither is a comparative ranking result.

| Incident | Feasible score | Native claimed bound |
|---|---:|---:|
| Query 89, candidate 95; whole candidate, presolve enabled | 1.052928951287365 | 1.052922984826807 |
| Query 34, candidate 1; affected component, presolve disabled | 0.019266734196473723 | 0.016184102371243906 |

Disabling presolve repaired the first case in this environment. An actual source
mutation re-enabling it makes the pinned regression fail. The second case shows
why that option alone is insufficient: an independent implementation enumerated
all 62,424 feasible assignments of its 47-node component and confirmed the higher
feasible score as the optimum.

The implementation explicitly refuses known native numerical inconsistencies:
contradicted bounds, inconsistent objectives, invalid or fractional incumbents,
and impossible infeasible/unbounded claims for this bounded, empty-feasible
model. It preserves the rejected diagnostics and returns a canonical feasible
assignment plus a conservative analytical upper bound with `certified=False`.
It does not catch arbitrary coding or data-shape errors. The objective,
acceptance tolerance, candidate lists and compute limits did not change.

See [CERTIFICATION_INCIDENT.md](CERTIFICATION_INCIDENT.md), the two metadata-only
fixture manifests and the certificate/refusal control receipts. Private raw
cases remain under ignored `local-work/`; no competition measurements are
embedded in the tracked regression source.

A third review found a separate defect in our analytic comparison rule: tiny
positive gains below `1e-10` were treated as ties, while the chosen value was
reported as the exact component bound. Independent components can accumulate
those lost gains past the unchanged `1e-8` candidate tolerance. A synthetic
normalized-peak diagnostic demonstrated the error; it is not a claim about
performance on an actual molecule. Full-v3 stopped before ranking fitting.

V4 accepts every strictly higher enumerated score and applies canonical tie
breaking only to exactly equal scores. A regression retains all 201 gains of
`5e-11`, whose sum exceeds `1e-8`; another verifies fewer-node and lexicographic
tie selection. Actual mutations restoring the approximate-tie cutoff or removing
canonical ties fail those assertions. The analytic defect was ours, distinct
from the native solver incidents, and its repair changes no scientific parameter.

## Shared availability and statistical comparison

The fresh identity reservation is checked for exclusion, while fresh validation
and test measurements remain sealed. Only the 1,280 already-opened development
queries and the original common-spectrum graph bank are admitted. This run adds
no spectra, candidate structures, encoder inference or competition submission.

The new channel is available for a query only if it has the original required
evidence, a compatible spectrum pair, and certified MILP results for **every**
candidate. One unresolved candidate, including a numerical refusal, zeros the
added channel for all candidates and all five added-score pipelines in that
query. The remaining candidates stay in ranking. Later solves in that query may
stop, with explicit `not attempted` status; their source inputs are still
verified. The pilot does not replace or skip its selected difficult cases.

The common 38 rich features remain available under this mask. Each ranking head
refits those shared coefficients, so a masked query need not have the same
prediction as the separately fitted 38-column model. Only queries lacking the
original F3 evidence retain the exact B0 fallback.

The two relationship controls use the same availability mask and common baseline:

- **Separable:** exact mean of the old certified per-spectrum MILP objectives,
  keeping within-spectrum parents but removing cross-spectrum coupling.
- **Unlinked:** exact per-peak optimum after removing within-spectrum parents
  and all cross-spectrum relationships, while retaining root flags and penalties.

These are exact reference ablations, not equal-compute claims. All six trained
pipelines use the original five outer folds and inner splits, candidate
centering, training-only scaling, the same listwise loss, penalties 0.1/1/10 and
an explicit zero B0 correction. Inner MRR selects; zero wins ties, followed by
stronger regularization. The common38 choices and reciprocal ranks must match
the archived MILP-rich reference exactly.

The predeclared primary is Voracity joint minus common38. Representation gain
requires a positive lower interval bound; relationship attribution additionally
requires positive lower bounds against both ablations. A Voracity search
advantage separately requires a positive lower bound against greedy joint.
All results are reported even if these gates fail. Intervals use 2,000 paired
molecule bootstrap draws, seed 628431, and are descriptive 95% intervals
conditional on fitted heads. They do not undo repeated use of this development
cohort or establish out-of-sample confirmation.

## Tests and independent replay

The combined suite currently passes **88 tests**. Isolated mutations of the
actual sources, including compiled search code, are caught in **57/57 controls**;
the intact and restored implementations pass.

| Layer | Tests | Source mutants caught | Receipt |
|---|---:|---:|---|
| Joint objective and components | 25 | 16 | [joint-controls.json](joint-controls.json) |
| Greedy and joint Voracity search | 16 | 9 | [search-controls.json](search-controls.json) |
| Admission, evidence parity and shared mask | 11 | 9 | [bank-controls.json](bank-controls.json) |
| Ranking and baseline preservation | 23 | 13 | [rank-controls.json](rank-controls.json) |
| First real certificate regression | 1 | 1 | [certificate-controls.json](certificate-controls.json) |
| Numerical refusals | 12 | 9 | [refusal-controls.json](refusal-controls.json) |

The planted joint fixture has greedy decoys scoring 1.0, individually
unhelpful replacements scoring 0.95, and a pair scoring 1.15. Removing pair
search restores the greedy failure; removing the relationship removes the
joint optimum. A separate candidate-ranking fixture reverses when relationships
are removed. Other controls catch missing alternatives, broken peak
exclusivity, wrong energy orientation, unknown-metadata pooling, component
normalization errors, unequal budgets, lost greedy retention, label leakage,
non-training scaling and false certificates becoming usable features.

[audit_joint.py](audit_joint.py) scans every bank array and solver receipt. It
independently recomputes raw-graph assignment scores for the immutable pilot's
16 query keys and first two candidates, retaining any unresolved or skipped
cells without replacement. [audit_rank.py](audit_rank.py) independently replays
saved ranking models, inner selections, historical baseline parity, feature
masks, numerical stationarity and paired comparisons. Their completed v4 counts
and outputs are linked in the results section above.

## Reproduce in the admitted workspace

This folder is a research harness with hash-pinned local dependencies, not a
standalone distribution of competition data. It requires the existing
`voracity-casmi26` checkout/environment, verified F3 graph traces and corrected
energy bank, prior fingerprint admission bank, frozen development features and
folds, and the reservation manifest used only for exclusion. Start with the
[F3 instructions](../fragment_f3_20261207/README.md) and
[fingerprint instructions](../candidate_evidence_fingerprint_20261207/README.md).
The scripts refuse changed inputs rather than silently substituting a different
dataset. Current absolute paths are intentional; moving the workspace requires
an explicitly documented new source freeze.

[environment.json](environment.json) records Python 3.12.10, NumPy 2.4.0,
SciPy 1.16.3, Numba 0.68.1 and pandas 3.0.1 on Windows. The v4 full bank uses eight
workers and the pilot uses four, with one numerical thread per worker; ranking
uses two numerical threads. Per-candidate work limits are unchanged.

The ranking auditor must set BLAS threads before importing NumPy. Its original
import order initialized NumPy at 16 threads, causing score differences no larger
than `3.55e-15` while leaving every reciprocal rank unchanged. Corrected startup
uses the declared two-thread configuration and restores byte-exact replay.
Models and result files are unchanged; the old auditor is preserved as a failing
regression in `local-work/`. See the aggregate replay regression receipt in the
completed evidence bundle.

From this directory, rebuild or verify the private real-case fixtures and run
the tests:

```powershell
$py = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
& $py -B extract_certificate_fixture.py
& $py -B extract_certificate_fixture.py --manifest numerical-refusal-fixture-manifest.json --output local-work/certification-incident-34-1/case.json
& $py -B -m unittest -v test_joint test_search test_bank test_rank test_certificate_regression test_numerical_refusal
```

Before a new reproduction freeze, run each controller in a separate reproduction
workspace. Do not overwrite the hash-bound control receipts of an existing run:

```powershell
& $py -B joint_controls.py
& $py -B search_controls.py
& $py -B bank_controls.py
& $py -B certificate_controls.py
& $py -B refusal_controls.py
& $py -B rank_controls.py
```

The v4 execution sequence is:

```powershell
& $py -B bank.py --select-only
& $py -B bank.py --mode pilot --output local-work/pilot-v4 --workers 4
& $py -B audit_joint.py --bank local-work/pilot-v4
& $py -B bank.py --mode full --output local-work/full-v4 --workers 8
& $py -B audit_joint.py --bank local-work/full-v4
& $py -B summarize_bank.py --bank local-work/full-v4
& $py -B rank.py --bank local-work/full-v4 --output local-work/ranking-v4
& $py -B rank.py --bank local-work/full-v4 --output local-work/ranking-v4 --run
& $py -B audit_rank.py --bank local-work/full-v4 --output local-work/ranking-v4
& $py -B finalize_report.py
& $py -B plot_results.py
```

The first ranking invocation freezes without fitting. Independent assignment
audits must pass before the `--run` stage. Preserve existing v4 outputs; use new
output directories for a fresh replay, with matching freezes and the same
immutable pilot selection. Auditors deliberately refuse to overwrite their
existing evidence. Mutation logs and elapsed times can change receipt hashes,
so controllers must run before, not during, the corresponding freeze.

The finite solve-time budget means a new assignment run on different hardware
or under different load can change which queries certify. Saved bank and model
replay are the way to reproduce this run's reported rankings exactly. A new
bank must report its own availability and hashes rather than claim byte-identical
timing-dependent execution. The reporting scripts use v4 paths; adapt only those
unfrozen report paths when publishing a separately named reproduction.

The authoritative working outputs are `full-v4/census.json`, per-query arrays
and assignment traces, `full-v4/independent-audit.json`, and
`ranking-v4/results.json`, `fold-*.json` and `audit.json`. They live under ignored
`local-work/`. `optimization-summary.json` is a descriptive optimization report,
not a ranking result. Stopped v1/v2/v3 runs and their incidents remain separate.
No favorable assignment score, small MILP gap or green test replaces the
development ranking comparison requested here.
