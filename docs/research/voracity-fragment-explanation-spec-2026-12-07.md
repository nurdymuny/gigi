# Fragment explanation: implementation and evaluation specification

Bee Rosa Davis | Davis Geometric

7 December 2026 · v0.2 · First-gate implementation protocol

Amended before F0/F1 scoring: the missing-parent cost is now peak-relative,
`kappa * w_i`, with `kappa ∈ {0.25, 0.5, 1.0}`. The MILP census admits full-size
graphs within the existing resource limits; only direct enumeration retains
the small-instance cap. The original v0.1 algebra receipt is historical; its
absolute penalty `0.30` equals the new `0.5 * 0.6` on the planted child.

## 1. Starting point and decision

This specification follows the newly pushed [design review](voracity-fragment-relations-design-review-2026-12-07.md),
Git revision `10e43c986cb3628110860e15f0a8829e5cde6579`. I read that review before
specifying the implementation. It supplies the central question, the explanation
graph, the retained coverage baseline and the separation of representation from
search. The earlier [research reflection](voracity-what-the-representation-must-preserve-2026-12-07.md)
remains the record of how we reached this problem.

**Question:** do recorded relationships among candidate-fragment explanations
provide ranking evidence beyond the existing coverage feature and strong
eight-feature baseline? If so, does a new Voracity assignment adapter exploit
that evidence better than greedy and greedy-plus-swaps on the same graph,
objective and work allowance?

This is a candidate-specific explanation problem. It is not a signed spectral
unmixing model, a physical intensity predictor, or a claim that every peak is a
fragment of one uncontaminated precursor. A loss label is not another observed
peak. Missing intermediates are possible. RDKit bond cuts provide hypotheses;
they do not establish a fragmentation mechanism or its probability.

The implementation target is the local `voracity-casmi26` Python workbench,
starting from `61c4a8f`, with first gates implemented at `dba93f6`.
No native GIGI deployment is part of this specification. The fresh
4,096 test and 2,048 validation identities stay sealed throughout all stages.
Implementation, controls and source-only feasibility checks may proceed under
this document. A result must carry its actual implementation freeze; this prose
alone does not freeze code that has not been written.

## 2. Amendments to the pushed review

| Review item | Implementation decision |
| --- | --- |
| Greedy-only Stage A failure closes the representation question | It establishes only failure of that greedy-derived representation. A small, label-blind oracle audit runs before the large ranking stage; if greedy has gaps, a negative greedy result cannot rule out joint evidence. |
| Parent edge written child→parent, with ambiguous support test | Store edges **parent→child**. A selected child is supported by the precursor root or at least one selected compatible parent on a different observed peak. |
| Cost for a missing parent called an event cost | Call it a **missing observed parent penalty**. It is a declared heuristic to test, not a physical requirement that a parent ion appear. |
| Shifted masses preserve a candidate's mass distribution | A constant shift changes that distribution and boundary behavior. No mandatory shifted-mass subtraction is used in the primary model. Use matched non-relational features, count controls and frozen relationship permutations instead. |
| Shuffled relationships must make real-data gains vanish | Planted tests require a specific loss of the intended mechanism. Real-data permutations are sensitivity comparisons: gains need not vanish, and their persistence limits attribution rather than invalidating observed data. |
| Better results without a size-null prove size is responsible | That implication is invalid. Compare counts and relationship-free features directly; report residual confounding and extra model capacity. |
| “Contradiction residual” | Report **coverage forgone under the score**. A missing parent or penalized assignment is not an observed chemical contradiction. |
| Negative Stage A means non-informative features | Report no demonstrated incremental benefit for this representation, solver and protocol. Stop expansion, preserve receipts, and leave other models open. |
| Match cached masses to a regenerated generator | This is an outstanding parity gate. The mass cache alone cannot recover cut provenance. No provenance may be invented for a mass that cannot be reproduced. |

## 3. What the source inspection resolves

The following were checked against local source, not inferred from the review.
Exact paths, line anchors and SHA-256 values are recorded in the companion
[source audit](evidence/fragment-explanation-spec-20261207/sources.json).

| Item | Verified source behavior | Consequence |
| --- | --- | --- |
| Coverage | `scripts/candidate_features.py:74` uses index 1 of `frag_features`: **mean** covered square-root intensity over usable individual spectra | Do not substitute maximum coverage, total pooled intensity, or a merged spectrum. |
| Spectrum selection | `scripts/build_rank_features.py`: sort each molecule's spectra by `row_id`, then retain the first eight per `ionization_mode` | Replay this exact view selection before averaging. Using every archived spectrum failed parity during F0 implementation; no ranker was fitted with that loader. |
| Peak preprocessing | `fpnet.py:25`: retain positive m/z ≤ precursor m/z + 2; normalize by maximum intensity; floor at 0.001; keep the strongest 160; sort by m/z; return float32 m/z and square-root intensity | Reuse this exact function/version. It does not perform deisotoping or generally remove the precursor. Do not add either silently. |
| Weighting | The caller squares the returned square-root intensity; the fragment scorer takes its square root again and normalizes within each spectrum | Reproduce the actual casts and operations for legacy parity, not only a mathematically simplified formula. |
| Fragment candidates | `frag.py:74`: parent plus components after one or two bond removals, with implicit hydrogens from the original graph | Preserve disconnected-component and ring behavior. Three cuts are outside v0.1. |
| Stored mass precision | Neutral fragment masses rounded by `floor(1000*m+0.5)/1000`, sorted and deduplicated | Preserve this matching convention for the primary comparison. Record unrounded mass separately. A higher-precision matcher would be a separate amendment. |
| Tolerance | `max(0.01 Da, 15e-6 * observed_mz)` | It is **maximum**, not sum. Record absolute, ppm and tolerance-normalized errors. |
| Hydrogen shifts | Integers −2, −1, 0, 1, 2 | Retain these for matching; their presence does not validate every proposed pathway. |
| Ion forms | `frag.py:156` supplies protonated/deprotonated forms and particular additional carriers | Pin the helper. Unknown adducts currently fall back; the new relation layer must report unsupported input rather than silently inheriting a guessed physical interpretation. |
| FPNet | Shared peak attention, explicit precursor-minus-peak inputs and a shared output head | No claim that separate bit outputs imply independently processed peaks. |
| Development inputs | Prior audit recorded 10,678 spectra, with peak arrays, precursor and adduct fields; 1,449 collision-energy entries missing | Field presence is not validation of values. Preserve missingness and individual spectra. |
| Splits | Five saved folds: 1,024 outer training / 256 outer evaluation, with 205 inner validation and 819 inner-fit identities | Reuse IDs and saved baseline models exactly. Do not redraw folds. |

These checks were outstanding when v0.1 was written. The
[first-gate results](voracity-fragment-explanation-first-gates-2026-12-07.md)
now record full baseline replay and a sampled graph/oracle audit. Full-query
graph feasibility and the ranking stage remain outstanding.

## 4. Data boundary and immutable inputs

Allowed spectra are only the existing `pilot-v1/spectra.parquet` opened-cohort
records, joined through the saved development groups and view alignment. Load
only catalog candidates already listed in those groups. Do not expand a candidate
list using its answer, true formula or a new mass window. Keep original candidate
misses in the MRR denominator.

At startup verify the reservation SHA-256
`a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d` and assert
disjoint canonical identities before loading spectrum rows. Reading reservation
IDs for exclusion is permitted; loading their spectra, labels for fitting,
encoder outputs, validation outcomes or test outcomes is not. Bind raw peak
hashes, source-row IDs, candidate ordering, source-library labels and metadata.

The upstream fingerprint catalog can contain known structures from the reserved
cohort. Such a structure may already be a distractor for an opened query. This
closed-catalog exposure is not loading that identity's reserved experimental
measurements and must not be described as zero structural exposure.

The cached masses remain immutable. Regenerate provenance only for candidates
needed by opened queries, without target labels at the generator/solver interface.
Stage-specific labels may be used by the existing training/evaluation harness,
never by graph construction, capping, assignment tie-breaking or oracle sampling.

## 5. Two linked objects: legacy matches and relation hypotheses

Keep **legacy coverage** and **relationship eligibility** separate. A supported
legacy mass match is not automatically a physically supported pathway edge.

For each candidate and individual spectrum store:

1. A peak table: source index, preprocessed m/z, normalized weight `w_i`, raw
   pointer, precursor, adduct, polarity, collision energy and missingness.
2. A fragment provenance table: candidate ID, stable original atom IDs, atom
   subset, original elemental/H accounting, generating cut IDs, cut depth,
   unrounded mass, rounded matching mass and generator version. Store atom subsets
   and cut sets even when equivalent fragments have the same mass. A capped or
   failed enumeration is explicit, not an empty valid table.
3. An explanation node `e=(peak_id, fragment_provenance_id, carrier, h_shift)`:
   theoretical matching m/z, signed error and legacy admissibility. Include the
   uncut precursor fragment. Deduplicate only exact identical explanations;
   do not collapse equal-mass provenance alternatives.
4. A rooted relation graph: compatible parent→child explanation links, reasons
   for admitted/rejected links, and a non-observed precursor root.
5. A residual ledger: unmatched peaks, matched but unselected peaks, selected
   peaks, ambiguity, unsupported metadata and resource truncation. Never call
   all unexplained intensity noise or all unselected intensity chemically impossible.

### Matching and parity

Use the pinned legacy peak matcher, rounded masses, shifts and ion forms. For
each eligible candidate, regenerated sorted unique rounded masses must agree
with its cached mass list after accounting for its stored dtype; compare match
masks **exactly**, not merely aggregate coverage. Compare the final stored float32
mean-coverage feature within absolute `5e-7`, with no outcome-dependent tolerance.
Also retain pre-round float64 differences. Any unexplained mismatch blocks the
primary refinement claim; do not repair it by copying a mass with fabricated cuts.

Run this legacy replay on the original baseline's usable spectra **before**
relational eligibility filtering. After filtering, the zero-penalty relational
score equals coverage on that same supported subset; it need not equal the
original all-spectrum feature 8 if spectra were excluded. Preserve both values
and their denominators. The original full-spectrum feature stays in B0 unchanged.

The historical `max_out=200000` can omit entries. The new enumerator must detect
overflow rather than silently produce a partial valid graph. Cache equivalence
has to establish generation behavior; finding a similarly named helper is not
proof that every cached entry was produced by its present defaults.

### Relationship admission

The first version admits ordinary singly charged `[M+H]+` and `[M-H]-` spectra
for relational scoring. Other adducts keep their original baseline features but
receive explicit `unsupported_relation_adduct` status. Expansion requires a
separate pre-outcome amendment; a plus/minus suffix is insufficient.

For an edge from parent explanation `p` to child `e`, require all of:

- same candidate and spectrum, different observed peaks, same admitted charge
  carrier; no inferred charge migration;
- strict atom-subset inclusion `atoms(e) ⊂ atoms(p)`;
- `cuts(p) ⊂ cuts(e)` with one additional cut inside the parent component;
- nonnegative elemental difference, including the declared hydrogen shifts,
  and positive neutral loss; use unrounded composition for this check;
- compatibility with measured ion m/z ordering within the admitted tolerance.

The precursor root supports an uncut-parent explanation or a valid direct
one-cut explanation when the same accounting checks pass. Cut-depth increases
make the graph acyclic. A two-cut ring fragment can have no observed one-cut
parent; it remains a possible explanation with unsupported observed ancestry,
not an invalid molecule. Explicitly report outcomes by one-cut/two-cut and ring
cases, since this score can otherwise systematically penalize ring fragmentation.

Equivalent cut histories remain alternatives. A cut elsewhere in the molecule
that leaves a component unchanged cannot create a rewarding self-transition.
If multiple compatible parents exist, any one selected parent suffices; no
multiple-parent reward is added. An absent neutral species creates no node and
no extra intensity. Unobserved intermediates are not generated as free parent
credits in v0.1: that would make the penalty disappear without evidence.

These edges are **enumeration-supported hypotheses**, not observed reaction
events or proof of chemical kinetics. Relationships across collision energies
or spectra are deferred; solve each spectrum separately and then aggregate.

## 6. One objective, including an exact coverage limit

For explanation `e` at peak `i`, define

\[
w_i=\frac{\sqrt{I_i}}{\sum_j\sqrt{I_j}},\qquad
\rho_e=\frac{m_i-\widehat m_e}{\max(0.01,15\times10^{-6}m_i)},
\qquad u_e=w_i(1-\lambda_m\rho_e^2).
\]

Use the actual legacy-normalized intensities and casts when implementing this.
The normalized error is not a Gaussian z-score. We do not fit a mass calibration
offset from the scored candidate's selected peaks and then count the same fit
as independent evidence of its correctness.

Let `x_e` be binary selection, `r_e` indicate valid root support, and `P(e)` the
compatible observed parents. Require `sum_{e at i} x_e ≤ 1`. Define

\[
o_e=x_e\,\mathbf 1\{r_e=0\ \text{and}\ \sum_{p\in P(e)}x_p=0\},
\qquad
S(A)=\sum_e u_e x_e-\kappa\sum_e w_{i(e)}o_e.
\]

The empty assignment is allowed. No negative intensities or signed cancellation
coefficients are used. The penalty is relative to each unsupported selected peak;
splitting intensity across many peaks does not silently turn it into a hard
constraint. Its scale is explicit. It is a heuristic for
observed ancestry, not a charge-conservation law or a learned event probability.

At `lambda_m=kappa=0`, maximizing `S` gives exactly the legacy explained-weight
fraction on the same peak/explanation set. The full bookkeeping budget is one
explanation per peak, with **no extra fragment-count cap**. Otherwise the coverage
identity would fail merely because a search was permitted fewer peaks.

Fix `lambda_m=0.5` for the primary mass-aware score; report the exact `lambda_m=0`
coverage limit as an invariant, not another selected model. The tested relation
penalty grid is `kappa ∈ {0.25, 0.5, 1.0}`, plus the relationship-free control
`kappa=0`. Tuning occurs only inside the declared development training boundary.
Do not expand the grid after seeing outer outcomes. Boundary selections are reported.

### Exact oracle formulation

Use binary `x_e,o_e`. For a non-root-supported node impose

\[
o_e\ge x_e-\sum_{p\in P(e)}x_p,\quad o_e\le x_e,
\quad o_e\le1-x_p\quad\forall p\in P(e).
\]

For root-supported nodes set `o_e=0`. Together with the per-peak constraint,
these enforce the indicator exactly, including at `kappa=0`. Maximize the linear
objective above. An independent enumerator for tiny instances verifies the MILP
formulation, objective and assignments. A solver timeout or an integer incumbent
without a certified bound is not an exact answer.

## 7. Shared graph, feasible budget and computational budget

These are three different constraints and each belongs in the receipt.

**Graph:** all methods receive the same serialized node/edge table and hash.
No method may regenerate fragments, drop alternatives or see the candidate label.
**Feasible budget:** at most one explanation per observed peak, identical across
methods. **Work budget:** at most 100,000 distinct complete-assignment score
evaluations per candidate-spectrum per `kappa`, including initialization, reference
greedy, pair trials and polishing. Score evaluations use the same evaluator;
cache hits and actual work are logged separately. Equal evaluation ceilings are
not equal runtime; graph traversal, incremental updates, memory and wall time
must also be reported.

Initial resource limits, fixed before score inspection: at most 160 preprocessed
peaks, 2,048 explanation nodes and 16,384 relation edges per candidate-spectrum;
complete candidate fragment enumeration at the legacy 200,000-entry limit.
If a limit is exceeded, report `resource_unresolved`. Do not pick a privileged
subset of peaks/nodes for Voracity. Baseline coverage remains available.

If any candidate fails matching parity, input validity or graph limits for a
spectrum, omit that spectrum from **every candidate's relational aggregate** for
that query. Record the reason and the affected candidates. This deliberately
conservative rule prevents method-dependent observation coverage. If no spectrum
remains, every method returns the unchanged baseline for that query. Keep the
query in all denominators. This can limit applicability; report it rather than
concealing it as a zero penalty.

`kappa=0` has a separable exact solution: select the highest positive unary
explanation at each peak. It is a strong standard baseline requiring no search.

### Solvers

- **Greedy:** start empty; repeatedly take the feasible single addition with the
  largest strictly positive actual gain. Recompute the complete score because
  adding a parent can remove a child's penalty. Stop on no improvement or budget.
- **Greedy plus swaps:** run the same greedy path, then best-improvement single
  peak deletion/addition/reassignment passes until no strict improvement or budget.
- **Voracity assignment:** run and retain that same plain greedy reference;
  consider its single-reassignment refinement; separately initialize a feasible
  assignment with each peak's best positive unary explanation, prune by exact
  recomputed removal score, and polish. Then consider parent–child two-peak
  additions/reassignments and all two-peak reassignments when affordable. For
  every proposal, remove conflicting assignments before evaluation. Accept only
  a strict improvement on the full objective. Retain the best feasible incumbent.
- **Independent exact oracle:** the MILP above on the prespecified full-size-eligible
  census, with tiny enumeration cross-checks. It gets a separate certification
  budget and is not a purported equal-cost speed competitor.

Voracity's descending path stops when no removal improves the score; there is
no artificial `k=4` endpoint. Its original signed least-squares dual formula is
not valid for this objective. All three heuristic solvers have the same 100,000
ceiling, and each pays for its own greedy initialization. They need not consume
the same actual work. Return `budget_exhausted` plus the feasible incumbent.
Enumerate proposals in stable node-ID order; parent–child pairs precede other
two-peak proposals. Do not reorder trials using the answer or an external score.

Use stable canonical IDs for ties. First prefer score improvement greater than
`1e-10`, then fewer selected nodes and lexicographic IDs for equal-score reporting;
never accept an equal-score move in an iterative improvement loop. Labels and
input row arrival order cannot break ties. Any valid tie with a different
assignment is compared by score and independently checked feasibility.

The same-graph greedy-retention inequality is checked for each run. If greedy
itself exhausts its allowance, the retained reference is explicitly incomplete;
do not call it the fully completed greedy result. The primary ranking comparison
uses the returned budget-limited algorithms, with completeness rates reported.

## 8. Planted relationships that must make a difference

This is a solver fixture, not a claim that these four nodes describe a real
molecule. Two observed peaks have weights `0.4, 0.6`. At peak 1 there are root-
supported alternatives `p` and `d`; at peak 2 there are alternatives `c` and `a`.
Use `lambda_m=0.5`, relative `kappa=0.5`, and normalized mass errors:

| Explanation | Peak | rho | Root support / observed parent | Unary score |
| --- | ---: | ---: | --- | ---: |
| p | 1 | sqrt(0.5) | root | 0.30 |
| d | 1 | 0 | root | 0.40 |
| c | 2 | 0 | p only | 0.60 |
| a | 2 | sqrt(0.5) | root | 0.45 |

Greedy picks `a`, then `d`: score **0.85**. Neither single reassignment improves
it: `p,a` scores 0.75 and `d,c` scores 0.70. The joint assignment `p,c` scores
**0.90**. The exact oracle and Voracity's pair move must recover that score.
At `kappa=0`, `d,c` scores **1.00**. If the edge `p→c` is removed, the optimum
is **0.85**. Merely retaining mass matches cannot pass the relational gate.

The pair-removal test starts the **isolated pair stage** from `d,a`. The full
adapter might also reach `p,c` by polishing its different unary initializer;
that alternate route is not evidence that the pair stage ran. Record branch
traces and distinguish component necessity from end-to-end necessity. Any
end-to-end necessity claim needs a separate fixture where remaining routes
cannot recover the improvement.

Required separate fixtures include a graph where greedy is already optimal,
a harmful descending initializer requiring retention, tied-score alternatives,
and a branch that exhausts its work budget after a valid improvement. These
prevent always-refuse, always-add-pairs, and always-report-a-gap implementations.

### Actual source-removal campaign (required before any ranking result)

| Remove or corrupt | Assertion that must fail |
| --- | --- |
| Parent-edge lookup | Planted optimum 0.90 versus edge-deleted 0.85; assignments remain feasible |
| Missing-parent penalty | Planted greedy 0.85 and paired optimum 0.90; zero-penalty control must separately equal 1.00 |
| Joint proposals | The isolated pair stage starting from `d,a` remains at 0.85 instead of 0.90 |
| Descending initialization/refinement | Its separate planted route-specific fixture fails; other routes cannot stand in for the named route |
| Single-reassignment polishing | Its separate planted fixture misses the known strict improvement |
| Per-peak exclusivity | Two aliases cannot count the same observed intensity twice |
| Provenance distinction | Equal-mass fragments with different cut histories retain different admissible links |
| Proper subset / one additional cut check | An unchanged component or unrelated cut cannot act as a valid parent |
| Same carrier / composition check | A planted impossible loss or carrier transition is rejected |
| Neutral-loss observation prohibition | Adding a loss label changes neither peak count nor total observed weight |
| Full-objective recomputation | A proposal with attractive unary gain but worse full score is rejected |
| Greedy retention | A planted worse alternate path cannot replace the saved better greedy assignment |
| Shared graph binding | A solver receiving different nodes/edges is refused before its score is compared |
| Work accounting | Greedy reference and rejected pair trials count; the exact ceiling is never exceeded |
| Exact matching parity | Boundary peaks detect a max-versus-sum tolerance error and mass-rounding changes |
| Spectrum aggregation | Unequal spectrum intensities distinguish mean of fractions from pooled coverage |
| Unsupported-data handling | Unknown adduct and a no-usable-spectrum query stay unresolved/baseline, not “perfect fit” |
| Training boundary / reservation exclusion | Canary held-out IDs trigger a named refusal before loading their measurements |
| Oracle indicator constraints | An independently enumerated tiny case disagrees if unsupported flags can be cheated |

Each mutant runs in a disposable source copy. A compilation/import failure does
not count; require the intended executed assertion to fail. Intact and restored
suites pass. Archive the source diff, named test, stdout/stderr, exit status and
input hash. Real-data scores are never required to deteriorate on command.
The linked first-gate report records the implemented 27-mutant campaign;
future ranking-specific requirements are not claimed complete.
The tiny score table itself has been checked by independent enumeration of its
nine feasible assignments; the [design-check receipt](evidence/fragment-explanation-spec-20261207/design-check.json)
records that algebra-only verification and the alternative initialization route.

## 9. Features and fair comparison with coverage

Keep the frozen stronger baseline score `b_qc`, which already uses coverage.
Reconstruct its exact outer predictions from `ranking-development-v2` receipts.
Never replace it with a weaker FPNet-only baseline to manufacture an increment.

For each usable individual spectrum, let `U` be the exact `kappa=0` mass-aware
score and `C8` its legacy coverage. Primary non-relational features are `U`,
`log1p(number of unique rounded fragments)`, `log1p(number of admissible explanations)`,
and the intensity-weighted fraction of peaks with multiple provenance explanations.
Mean these over the identical usable spectra for each query/candidate.

The four relational features are:

1. `S(A)-U`: the consistency deficit under the common score;
2. `C8 - sum_selected w_i`: coverage forgone, not chemical contradiction;
3. total selected weight supported by root or selected parent (denominator is
   total observed weight, not a potentially zero selected weight);
4. weighted dispersion of selected signed ppm errors around their weighted
   mean, set to zero for fewer than two selected peaks and accompanied by the
   selected-weight feature. This is descriptive coherence, not a fitted calibration.

Second-best forced assignments and their cost are diagnostic-only in v0.1, not
additional selected ranking features. Retain ambiguity and raw component values
so later changes are reviewable rather than silently added.

Compare:

- **B0:** unchanged saved eight-feature baseline;
- **B1:** B0 plus the four non-relational features, with zero correction allowed;
- **R-G / R-GS / R-V:** B0 plus the same four non-relational and four relational
  features, derived respectively from greedy, greedy-plus-swaps and Voracity;
- **R-permuted:** the same feature dimension and fitting recipe after frozen
  within-graph parent permutations. This is a sensitivity comparator, not valid
  chemistry and not another model eligible for selection into the primary result.

B1 is the main increment comparator: it contains the same mass-aware matching,
counts and ambiguity without ancestry coupling. B0 remains mandatory because
an increment over a damaged B1 is insufficient. R-G/R-V have identical capacity;
B1 has fewer fitted coefficients. Report that difference and use the permuted
comparison to examine the extra-feature explanation.

Do not mandate a shifted-mass null subtraction. For graph permutations use
sixteen fixed seeds beginning `2026120701`, degree-preserving endpoint swaps
within depth/carrier strata, rejecting self-peak edges and cycles. Preserve
node matches and unary values exactly; destroy atom/cut correspondence only
in this explicitly marked diagnostic copy. If no nontrivial rewire is possible,
report `null_not_identifiable`; unchanged graphs are not sixteen successful nulls.
Do not force real performance to vanish or infer causality from a single null.

## 10. Stages and stopping rules

### F0 — provenance, parity and protected inputs

Implement the loader and generator; complete the adduct/value audit, coverage
parity and limits census. Validate positive finite precursor m/z, supported charge
and carrier, candidate mass consistency under the already-declared 10 ppm
candidate window, and finite nonnegative peak data. Do not use the true candidate
to rescue inconsistent metadata. No ranking labels are passed to this stage.

Before fitted scoring, freeze code, parameters, source hashes, candidates,
resource limits, graph hashes and five-fold assignments. If parity fails or
resource limits make the planned work infeasible, record a feasibility result
and a separately versioned amendment before any outer-score inspection. Do not
quietly loosen chemical/matching rules.

### F1 — relationship and search opportunity, without label-based selection

Pass the planted/control campaign for the implemented first gates. Then audit
eligible graphs within the stated 160-peak/2,048-node/16,384-edge limits, selecting at most 200 by
SHA-256 order of `(query, spectrum, candidate)` with seed `2026120701`. Do not
choose true candidates or known baseline errors preferentially. Run all three
heuristics and the exact oracle at each positive `kappa` on identical graphs.

The oracle allowance is 60 seconds and 100,000 branch-and-bound nodes per graph,
one thread, fixed solver version/options; store incumbent, bound, gap and status.
Certify optimal only when feasibility holds and absolute objective gap ≤1e-8.
Check the MILP against direct enumeration for graphs with at most ten peaks,
24 explanations, and product of `(alternatives per peak + 1)` ≤1,000,000.
No certificate means unresolved, not optimal.

Report graph counts, eligible-population coverage, solver objective gaps,
retention, runtime and failures. The eligibility-filtered sample is not a census
of all molecules. A practical search-opportunity gate is at least ten distinct
certified candidate-spectrum graphs with greedy gap >1e-6, with Voracity strictly
closing some gap on at least five. These are engineering continuation thresholds,
not significance tests or a chemical result; distinct graphs can share a molecule.

If this gate fails, do not run a large Voracity superiority study. A greedy
representation study may still proceed, explicitly separated from search. If
greedy-derived features later fail, this does not establish absence of relational
signal. If the oracle census itself is too small, report insufficient evidence
rather than changing its cap after examining scores. For bounded selection,
inspect at most the first 10,000 hash-ordered population proposals and choose
the first 200 eligible graphs. This proposal ceiling is fixed before scores.
The F1 sample audits individual graphs. It does not establish the full-query
common-spectrum availability required before F2. That population graph census
must be reported separately; full-cohort mass/coverage parity alone is insufficient.

### F2 — development ranking, all original candidates

Use the saved five outer folds and inner validation sets. Keep the original
baseline offsets/provenance from each inner/outer stage. Fit new feature scales
and listwise correction coefficients using only its permitted training molecules.
No outer outcome chooses kappa, penalty, geometry, peak rules or a solver.

The correction is dense over its declared four or eight columns, with the same
checked listwise solver (`rank_certified`) and L2 grid `{0.1,1.0,10.0}` plus an
explicit zero correction. Per-query candidate centering is allowed; RMS scales
are fit using equal training-molecule weights and then fixed. Solver failures
are explicit and block a completed comparison; they cannot be silently dropped.

Select inside each fold by greatest inner MRR. Ties prefer zero correction,
then larger L2 penalty, then smaller kappa. Each method receives the same grid.
Refit on the 1,024 outer-training identities and score its 256 outer queries.
Keep all 1,280 queries and original candidate misses in the aggregate. No top-40
shortlist or true-versus-one-wrong pair substitutes for full-list MRR@25.

Run B0, B1, R-G and R-GS. Run R-V only if F1's search-opportunity gate passes.
If it runs, retain comparisons at identical kappa as objective diagnostics as
well as the independently inner-selected pipelines. Report how often model
selection returns zero correction. R-permuted uses the declared matching
selection recipe and is reported only as a sensitivity distribution.

Representation gate: the selected relational pipeline must have positive
paired MRR difference with a lower descriptive 95% bound above zero versus
**both B0 and B1**. Search gate additionally requires R-V's lower bounds above
zero versus **both R-G and R-GS**, and a verified F1 objective advantage. A
representation benefit shared by greedy earns a representation result, not
a Voracity search result. If neither gate passes, stop expansion and retain
the negative/inconclusive result. Do not open the fresh holdout to adjudicate it.

Use the existing 2,000-draw molecule bootstrap, seed 628431. The intervals
condition on fitted, repeatedly developed models and omit full training and
adaptive-research uncertainty. The multiple comparisons are declared development
gates, not confirmatory discovery claims. Report all configurations and contrasts.

The old 272 baseline errors and 984 correct paired cases may be displayed as
diagnostic strata using their fixed definitions, never as a tuned training set.
Report separate rates and original-prevalence-weighted summaries. These pairs
exclude 24 queries and are not the complete 1,280-query denominator. For missing
collision energy, report molecule strata `all known`, `some missing`, `all missing`
and the underlying spectrum counts; do not bootstrap 1,449 spectra as independent
molecules or replace missing energy with zero physical energy.

## 11. Implementation boundaries, evidence and review

Proposed modules in the CASMI workbench:

| Module | Responsibility |
| --- | --- |
| `casmi/fragment_graph.py` | Provenance, immutable explanations, parent admission, graph hash |
| `casmi/fragment_score.py` | One scorer, feasibility and residual ledger |
| `casmi/fragment_search.py` | Greedy, swaps and assignment Voracity under common work accounting |
| `casmi/fragment_oracle.py` | Independent enumeration/MILP, bounds and refusals |
| `scripts/build_fragment_inputs.py` | Opened-cohort loader, parity and feasibility manifest |
| `scripts/run_fragment_study.py` | Frozen staged execution and original-fold ranking comparisons |
| `scripts/check_fragment_controls.py` | Source-removal campaign with named failed assertions |
| `scripts/audit_fragment_study.py` | Replay scores, graph identity, ownership, splits and reporting |

The first-gate modules now implement F0 and F1. The ranking responsibilities
in this table remain prospective. Use immutable JSON/NPZ reference artifacts
first. DHOOM or native engine execution can be
evaluated separately once a scientific advantage or useful capability exists.

Evidence must include raw input hashes without redistributing raw arrays,
generator/version/precision, graph sizes and rejection reasons, assignment
certificates, both unary and relational scores, per-query predictions, selection
receipts, control logs and all failure statuses. Separate matching, graph building,
search, fitting and serialization times. Store large derived graphs outside Git
in the existing local cache; commit small manifests and permitted code only.

For external review, code-only publication or a separately approved review export
must follow the existing third-party notices. This spec does not authorize
uploading cached spectra, weights, fingerprints or the fragment tables. Original
Kaggle and component terms still apply. There is no competition submission here.

The pushed review's bibliography remains a literature lead, not a verified
priority claim. This specification relies on inspected local code and its stated
scoring model; it makes no claim to invent fragmentation trees, MILP assignment
or mass matching. A later paper should verify and cite the primary methods it
actually compares.

**Current status:** F0 baseline parity and F1 search opportunity passed; see the
linked receipts and source snapshot. All 600 sampled graph/penalty problems
were certified. The MILP was faster and more complete than the Python Voracity
adapter. Full-query common-spectrum feasibility, F2 ranking increments, and
fresh-holdout evaluation remain unmeasured. No native deployment is claimed.
