# Joint ranking on layered candidate evidence

Bee Rosa Davis — 7 December 2026

## Question and scope

Can a candidate's full, sparse explanation layers improve molecule ranking when
they influence assignment decisions across spectra, rather than being reduced
to 14 post-assignment summaries? This is structured joint inference with a scalar
energy readout. It is not a new encoder, learned Riemannian metric or neural graph
network. A scalar molecule score is produced only AFTER joint optimization.

Use the same 1,280 repeatedly opened development queries, full candidate lists,
original F3 graph traces, corrected energy metadata and sealed identity admission
gate as `../candidate_evidence_fingerprint_20261207`. The fresh validation/test
measurements remain forbidden. The reservation manifest may be read for exclusion
only; its SHA-256 is
`a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d`.
No new spectra, partial-spectrum expansion, encoder inference, notebook changes
or Kaggle submission belong to this experiment. Old source/data files are inputs,
never edited. Freeze sources and inputs before each corresponding execution.

## Full-layer objective, fixed before new solves or ranking

Every explanation node remains a binary decision x, including unselected
alternatives. At most one node may explain each peak in each spectrum. Preserve
node-level parent edges, roots, mass residuals, peak weights, spectra, opaque
fragment/cut-history tokens, source provenance and measured conditions. Token
aggregates cannot replace the authoritative node/peak constraints.

For S common spectra and a candidate c, optimize

    F_c(x) = mean_s original_score_s(x_s)
           + 0.25 * mean_(s,t) in P sum_token min(A_s(token), A_t(token))
           + 0.25 * mean_(low,high) in Q sum_child
               min(A_high(child), sum_parent H[parent,child] A_low(parent)).

The original score retains kappa=lambda_m=0.5 and its peak-relative missing-parent
penalty. A_s(token) sums selected peak weights for that token. P contains all
unordered spectrum pairs with fully known equal adduct, polarity, instrument and
source. Q contains P pairs with distinct finite nonnegative SINGLE measured
energies, oriented low to high. Mixed energy is not averaged. H is the union of
allowed parent-token links in the two spectra, not only selected links.

An absent pair block contributes zero with explicit unavailability. P/Q
denominators depend on the measured query scope, never candidate-specific edge
counts. Each cross block lies in [0,1]. Same-token persistence and energy-oriented
co-occurrence are modeling assumptions; neither proves a physical ion trajectory.
Collision energy is not time. Tokens retain cut-history aliases.

This objective can be represented exactly by nonnegative min factors:
coefficient * min(left weighted selected mass, right weighted selected mass).
The original parent-support term is another such factor. MILP uses binary node
variables and nonnegative continuous z constrained z<=left and z<=right.
Positive maximization coefficients make this hypograph formulation exact.
Negative coupling weights are refused. Zero coupling is a valid control.

Exact connected-component decomposition includes peak-exclusivity constraints
and every min factor. Splitting merely by spectrum would delete the mechanism.
Analytic solution of truly separable components is allowed and must be verified.

## Search fairness and bounded computation

Greedy and Voracity see identical nodes, factors, coefficients, candidates,
conditions and work caps. Both begin empty; no method receives cached oracle
assignments as a privileged warm start. Greedy chooses singleton additions.
Voracity retains its shared greedy incumbent, then explores strict-improvement
single replacements and factor-derived pair/group replacements. All proposal
evaluations, including its greedy stage, count against the same 100,000-trial
cap. Report factor visits and elapsed time separately; equal trial counts do
not imply equal CPU work. Deterministic ties and explicit exhaustion are required.

The independent MILP reference has an aggregate per-candidate 2-second solve
budget and 100,000-node cap, summed across components. Graph construction is
timed separately. A certificate requires all components solved, a valid feasible
assignment, direct score replay, a valid bound and absolute gap <=1e-8.
MILP nodes and heuristic trials are different units. Never call a feasible
uncertified incumbent an optimum. No candidate is discarded because it is hard.

Before the full run, use a label-blind feasibility sample: the 16 lowest SHA-256
query-key hashes among old queries with compatible pairs and >=1 candidate;
within each, the first two candidate indices (or all if fewer). All spectra and
nodes of those candidates are retained. Freeze this selection before trace
reads. Pilot results concern runtime/certification and correctness, never MRR.
Keep the declared budget for the full run. Implementation defects may be fixed
with explicit receipts and rerun controls before the full source freeze; do not
select easy molecules, drop nodes or tune the objective from pilot outcomes.

## Common fallback and ranking

Evaluate all 1,280 queries with their original full candidate lists. Joint-score
availability is query-shared: old F3 availability, at least one compatible pair,
and certified joint MILP for EVERY candidate. If any candidate is unresolved,
zero the new scalar for every candidate and every method in that query. Retain
the common rich baseline there. A query without original F3 evidence keeps its
existing exact B0 fallback. Save all attempted bounds, exhaustion and refusal
counts; report overall and eligible coverage. An easy certified subset is not
the headline evaluation.

After the first uncertified candidate establishes a query's common fallback,
the full run may stop new solves for the remaining candidates in that query.
Mark them explicitly as not attempted, still verify their stored graph inputs,
and preserve every candidate in baseline ranking. This label-blind short circuit
cannot alter any reported score because the whole query's new channel is already
zero. The small feasibility pilot does not short circuit its selected cases.

Use the same 38-column MILP-rich feature matrix as a COMMON strong baseline.
Append one score from the newly optimized joint problem for each G/V/M pipeline.
The old 14 fingerprint summaries are not inputs to this new channel. Include
two strong ablations, each appended to the same common baseline:

- `separable`: zero cross-spectrum coupling, exact mean of the old certified
  per-spectrum MILP objectives, with original within-spectrum parents intact;
- `unlinked`: remove within-spectrum parents and all cross-spectrum relations,
  retaining original root flags and penalties; exact independent per-peak optimum.

These exact ablations are reference optima, not claims of equal search work.
The same common availability mask applies to all five added-score pipelines.
All use candidate centering, training-only scaling, identical original five
outer folds/inner splits, listwise fitting, penalties 0.1/1/10 and an explicit
zero B0 correction; inner MRR chooses, zero wins ties, then stronger penalty.
The common38 baseline must reproduce archived MILP-rich choices and reciprocal
ranks exactly. Do not reuse an outer-trained head to tune an inner correction.

Single primary: Voracity joint minus common38. A provisional representation gain
requires its paired interval lower bound >0. Relationship attribution additionally
requires positive lower bounds against both exact ablations. A Voracity search
advantage separately requires a positive interval against greedy joint; MILP is
the optimal joint-assignment reference, not a guaranteed best molecule ranker.
Report all methods and the previous 14-summary results without changing primary
after inspection. Intervals: 2,000 paired molecule bootstrap draws, seed628431,
descriptive95%, conditional on fitted models. Repeatedly opened development data
cannot provide fresh confirmation or forecast a Kaggle score.

## Tests that must detect removal

Write synthetic tests before implementation. Plant two spectra whose greedy
decoys score1.0, individual replacements score0.95, and the shared alternative
pair scores1.15. Voracity and MILP must recover the pair; deleting pair proposals
must restore the greedy failure; deleting cross-spectrum identity must restore
the1.0 optimum. A separate candidate comparison must reverse ranking when the
relationship is removed, so an optimizer-only gate is not mistaken for ranking.

Also require independent brute-force/MILP/direct-ledger parity, observed energy
orientation, same unary values with different relationship topology, retention of
peak alternatives/exclusivity, graph/token/spectrum relabel invariance, genuine
unknown metadata handling, correct global component normalization and accounting,
greedy retention, budget exhaustion, and planted uncertified-MILP common fallback.
Ranking controls must catch removed joint input, changed candidate universes,
external training leakage, non-training scaling and lost strong baseline/fallback.

Actually mutate isolated source copies and require the relevant assertion to
fail. Preserve intact/mutated/restored outputs and source hashes. Independently
audit real assignment scores, full-candidate score replay, original baseline
parity, training-only scales, numerical stationarity and bootstrap comparisons.
No green synthetic gate can substitute for a negative real-data ranking result.
