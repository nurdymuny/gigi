# Independent graph, assignment and search audit

The audited graph-to-objective pipeline is active: relations change assignments and scores, and independent reconstruction agrees with the sampled archived certified optima. This does **not** establish a full measured-fingerprint architecture or a ranking gain. The implemented joint channel is one fixed scalar energy over a restricted, normalized fragment explanation graph. A pair-search heuristic can miss a three-layer coordinated improvement; an exhausted greedy stage prevents all subsequent Voracity refinement. These are demonstrated limitations, not an explanation by themselves of tied molecule MRR.

All new code and outputs are in this directory, with `graph_` prefixes. The frozen study and datasets were not changed. No encoder inference, native GIGI call, raw spectrum-cache read, label-driven selection, fresh holdout read, new ranking fit or tuning experiment was performed.

## Executed evidence and reproducibility

Run from the GIGI repository:

```powershell
& C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe -B research/casmi_pipeline_audit_20261208/graph_audit.py
```

Artifacts:

- `graph_reference.py`: standalone reconstruction with no production CASMI, joint or search imports. It independently validates raw graphs, builds the node universe, evaluates the original node formula, compiles min factors, enumerates small cases, solves a **monolithic, unscaled** SciPy MILP, and finds components with breadth-first traversal.
- `graph_audit.py`: deterministic selection, production comparisons, independent fixtures, in-memory source-removal mutants, graph-generation checks and archived replay. Importing production modules here is only for comparison; they are never used inside the independent reference.
- `graph_selection.json`: label-blind sample selected from archived status/search receipts **before** the original raw graph cells are read. Selection is the first archived query/candidate for each declared behavior, not a sample optimized for a desired conclusion.
- `graph_receipt.json`: source hashes, complete assignments, direct ledgers, test receipts and real-case comparisons. Each execution replaces only these new audit outputs. Earlier failed development attempts are not represented as successful tests.

The final run passed 40 independently generated small layered cases against exhaustive enumeration, independent MILP and production certification. Maximum objective disagreement was `2.220446049250313e-16`. Six production-source mechanism removals were killed. It checked 250 synthetic measured peaks in both ion polarities, producing 168 explanation matches with exact direct/indexed/brute-force agreement; 1,250 parent-loss predicate cases; and independent bond-cut component enumeration on methane, ethanol, cyclopropane, isobutane and benzene.

Six substantive real candidates contain 26 original spectrum graphs, 7,285 explanation nodes and 7,192 compiled factors. Their graphs, original single-layer assignments for all four methods, joint ledgers, exclusivity, graph hashes, sqrt-intensity normalization, min factors, component partitions and objective bounds were checked. The unlinked score was additionally checked against independent per-peak closed-form maxima; selected G/V/M/separable/unlinked array cells matched their source ledgers. Three more graphs were checked for the incompatible-layer case; the missing case has no graph. This is **selected mathematical replay**, not an independent re-optimization of all 451,872 graph cells. The separate upstream audit owns the full-bank identity/alignment/hash census.

| Archived query/candidate | Layers / nodes | Greedy | Voracity | Independent optimum | Observed interpretation |
|---|---:|---:|---:|---:|---|
| 0 / 0 | 4 / 800 | 0.504137828541 | 0.504783617202 | 0.504783617202 | Voracity improves and reaches the optimum. |
| 0 / 1 | 4 / 155 | 0.372119718377 | 0.372119718377 | 0.372121416478 | Unexhausted G=V can still be suboptimal. |
| 0 / 6 | 4 / 808 | 0.394671094433 | 0.403716626670 | 0.403716626670 | Archived accepted pair escape is real. |
| 9 / 4 | 7 / 3,003 | 0.402152284880 | 0.402152284880 | 0.845258650171 | Greedy consumes the full proposal budget; no refinement runs. |
| 34 / 1 | 3 / 100 | unavailable | unavailable | 0.097811345335 | Archived numerical refusal has a valid feasible score; fresh diagnostic reference now certifies that score. |
| 47 / 157 | 4 / 2,419 | unavailable | unavailable | 0.588824083050 | Archived unresolved incumbent is feasible; diagnostic reference now certifies that score. |
| 3 / 0 | 0 / 0 | unavailable | unavailable | refused | No original common evidence; both builders reject an empty observation scope. |
| 1 / 0 | 3 / — | unavailable | unavailable | not optimized | Graphs exist, but no comparable layer pairs. |

The first three candidates also reproduced production G/V scores and **exact work counters**: `(35213,37673)`, `(8627,8831)` and `(31765,45454)`. The larger cases were checked from their archived assignments and independently optimized; their large search runs were not replayed. Later certification of a previously unresolved case does not retroactively change its archived availability. The reference uses a diagnostic 12-second cap for these cases and a different MILP construction; it is not substituted into the historical two-second bank.

## What the architecture actually retains

The original prepared peak list supplies normalized `sqrt(intensity)` weights. Each explanation keeps `(observed peak, fragment enumeration index, H shift)`, a root flag, a normalized mass residual, observed parents and an opaque graph-provenance hash. Within each candidate, the fragment index is shared across spectra, so exact token matching is legitimate there; it is not a chemically canonical identifier across candidates or across arbitrary re-enumerations.

The joint objective is the mean original single-spectrum score, plus fixed `.25` mean identity overlap and `.25` mean ordered-parent overlap. All cached explanation alternatives remain decision variables and peak exclusivity is retained. This is materially richer than a post-hoc 14-number summary, but the following information is discarded, collapsed or never represented:

- Absolute intensity is removed by per-spectrum sqrt normalization; all common spectra receive equal weight regardless of acquisition quality or total signal.
- Exact m/z and residual sign affect upstream matching, but `joint.build` then consumes only `rho**2`. The `prepared_mz` and `prepared_intensity` fields passed by `bank.calculate` are unused by the joint compiler.
- Fragment atom/cut/composition data produce upstream edges and hashes but are not explicit joint variables. Only one/two-bond-cut fragments and H shifts in `[-2,2]` exist in this graph. Root/edge bookkeeping is a conservative explanatory construction, not measured reaction trajectories.
- Parent support is binary “at least one selected observed parent.” Selecting two parents does not double the child-support reward. No learned edge strength, ion-current conservation, reaction-rate law or exhaustive chemical fragmentation model is present.
- Identity uses sums of selected peak weights for exact fragment/H-shift tokens, then a minimum. Cut-history aliases stay separate; chemically equivalent aliases are not unified. Conversely, multiple observed peaks sharing a token pool their weights before cross-layer comparison.
- Energy magnitude and units do not enter the objective beyond the supplied metadata. Only a known, nonnegative, single-valued raw energy and its low/high ordering matter. Changing 20 to 20,000 while preserving order leaves the synthetic score unchanged. Mixed energies disable the ordered pair instead of being averaged.
- Strata are four exact strings: adduct, polarity, instrument and source. Unknown values disable cross-layer comparisons. `_known` strips/case-folds only to identify unknown markers; actual stratum equality is exact, so differing capitalization/whitespace of otherwise equivalent known metadata can split a stratum.
- Spectrum identity and source index are not scoring coordinates: layer list position provides node prefixes. They remain upstream alignment/provenance metadata. A consistent layer permutation preserves the objective, but finite-budget search can depend on list order.
- The output to the downstream ranker is **one scalar per candidate per method**, not the graph, per-layer residuals, alternate solutions, objective decomposition, uncertainty interval or complete molecular fingerprint.

Thus “all supplied explanation nodes are optimized jointly” is supported. “The complete measured fingerprint survives into molecule ranking” is not supported by this implementation. Most of the information reduction is deliberate and specified in the protocol, not an accidental no-op.

## Planted mechanisms, negative controls and limitations

The independently created fixtures were not copied from the frozen test suite. A two-layer identity trap uses `beta=.3` and alternative residual `sqrt(.3)`: greedy scores `1.00`, the single replacements lose, and coordinated pair selection scores `1.15`. Deleting pair proposals or deleting identity restores `1.00`. An ancestry fixture drops `1.00→.70` when its support term is removed. An energy fixture with unchanged unary/root/weight data drops `1.20→1.00` when its sole relation is removed or energy order is reversed.

| Removed mechanism | Failure observed |
|---|---|
| Within-spectrum parent term | Planted optimum falls from 1.00 to .70. |
| Cross-layer identity term | Planted optimum falls from 1.15 to 1.00. |
| Ordered energy term | Planted optimum falls from 1.20 to 1.00. |
| Search pair phase | Voracity remains at greedy 1.00 instead of 1.15. |
| Assignment exclusivity check | Mutant accepts two explanations of the same peak; intact ledger refuses. |
| Identity edges in component union | One coupled component becomes two; intact restriction rejects a factor split. |

The mutant source exists only in memory. Each receipt records the exact replacement. Inputs and intact code were retained. Removing a mechanism demonstrably breaks the intended assertion; the controls do not merely assert that two outcomes are both acceptable.

Two newly planted adversarial findings constrain interpretation:

1. **Pair search is not general joint optimization.** Three layers each have a better local decoy and a shared alternative. Every single/pair reassignment loses, but changing all three scores `1.05` instead of `1.00`. Greedy and Voracity both stop at `1.00` without exhausting their budgets. This is expected from the neighborhood implemented in `search._refine`, despite the broad “pair/group” wording in the protocol. It proposes pairs, never arbitrary groups.
2. **Finite-budget ordering is not invariant.** On an asymmetric two-layer fixture, budget 2 yields `.50` in the original layer order and `.40` when layers are reversed; exact optimum remains `1.20`. `_pack` sorts IDs whose leading prefix is the input layer index, and `_greedy` may commit the best candidate seen in a partial scan. Determinism for a fixed input is supported; invariance under layer relabeling at any cap is not. The new exact reference is order-invariant to tolerance and makes no heuristic invariance claim.

This audit found no sampled wrong-score, missing-active-factor, duplicated-peak, false-certified-optimum or graph-hash defect in the final full-v4 graph bank. It does find meaningful architectural restrictions and reproducibility caveats. It is not a proof that unexamined candidates or numerical paths are defect-free.

## Function-by-function: `joint.py`

Line numbers below refer to the unchanged `research/layered_joint_ranking_20261207/joint.py` recorded in the receipt.

| Function / location | Audit and information flow |
|---|---|
| `Factor.__post_init__`, 43 | Requires finite nonnegative coefficient, aligned nonempty unique integer coordinates and positive finite weights. This validates the hypograph formulation's nonnegative-reward premise. Zero coefficient is allowed. |
| `JointProblem.__init__`, 59 | Validates aligned unique node IDs, integer peak IDs, finite unary values and factor bounds; copies and marks NumPy arrays read-only. Metadata remains a mutable dictionary, so this is defensive immutability, not a fully immutable Python object. Production records/checks its digest around solvers. |
| `JointProblem.score`, 74 | Rejects duplicate indices and duplicate peaks; sums unary plus each coefficient times the minimum of the two selected masses. Direct raw-node and independent factor ledgers agreed on tested assignments. |
| `JointProblem.digest`, 90 | Hashes full IDs, peak IDs, unary, factors and metadata. This is byte/representation identity, not graph-isomorphism identity; permuting layers changes it even when objective values are invariant. |
| `_energy`, 96 | Accepts repeated equal numbers as one energy; rejects missing, negative, nonfinite or unequal arrays. Strings convertible to float are accepted. No units or physical calibration model. |
| `_known`, 104 | Exactly four string fields and no unknown sentinel. Known labels are compared byte-for-byte afterward. |
| `_token`, 108 | Parses peak:fragment:shift code; verifies peak coordinate, nonnegative fragment and shift code 0–4. Does not independently recover chemistry; token validity depends on frozen graph provenance. |
| `build`, 116 | All supplied graphs required; revalidates `Graph`; concatenates all node alternatives and disjoint peak coordinates; mean-normalizes unary and support terms; constructs query metadata-based P/Q denominators. Independent reconstruction matched every compiled factor on selected and generated cases. |
| nested `add`, 148 | Omits nonpositive or empty factors; retains per-node coordinates and weights. Since coefficients are nonnegative, omission of zero terms preserves objective. |
| `components`, 169; nested `find`/`union` | Unions both peak exclusivity and all positive factors, then returns deterministic components. Independent BFS partitions matched. Removing identity unions was detected; splitting by spectrum would be wrong. |
| `restrict`, 191 | Reindexes a component, refuses cutting an active factor, drops zero factors and metadata. Correct for components returned by `components`; it is not a general safe graph slicer because it does not separately reject splitting an exclusivity group. Production only calls it with actual components. |
| `exhaustive`, 203 | Enumerates none-or-one per peak, refuses too many products, chooses exact objective and deterministic shorter/lexicographic ties. Independent exhaustive routine uses the raw-node ledger instead. |
| `_unary_incumbent`, 219 | One positive best unary per peak, ties by original index. Feasible but ignores relationship rewards in its selection; used as a safe fallback, not an optimum. |
| `upper_bound`, 229; nested `mass` | Sums separate per-peak unary maxima and independently maximized factor-side capacities. Feasible coupling conflicts are relaxed, so this can be loose; factor-side exclusivity is respected. All tested exact optima were below it. |
| `_diagnostic_value`, 240 | Converts arrays/NumPy scalars and encodes nonfinite floats as diagnostic strings, preventing invalid JSON. No scientific signal is computed here. |
| `numerical_refusal`, 249 | Discards native output, returns canonical feasible unary incumbent plus independent analytic bound, always uncertified. A zero gap here deliberately does not become certification. |
| `_milp_component`, 264; nested `row` | Binary explanations, continuous min auxiliaries, peak packing constraints, two hypograph bounds per factor; objective scaled by 1e6. Presolve disabled after historical incident. Checks status, primal shape/finiteness, integrality, exclusivity, direct score vs native objective, bounds/constraints and primal-vs-dual consistency. A solver's self-consistent wrong certificate still requires independent witnesses; these checks alone are not an external proof. |
| `certify`, 331 | Exact single-peak analytic components; shared cooperative time/node budget for remaining components; combines assignments and bounds, certifies only if all components certify and global gap ≤1e-8. It includes solver overhead, can exceed two wall-clock seconds, and is not a hard timeout. The reference deliberately uses a monolithic matrix and separate ledger to avoid replaying this decomposition. |

## Function-by-function: `search.py`

| Function / location | Audit and information flow |
|---|---|
| `_pack`, 14 | Sorts by string node ID, compresses peak IDs, builds weighted factor adjacency plus opposite-side node lists. Preserves all factor masses and exclusivity. Canonical ordering depends on input-derived IDs; string order also places prefix `10:` before `2:`. No chemistry-based ordering or learned heuristic is used. |
| `_delta`, 43 | Computes singleton/pair insertion/replacement/deletion gain using affected unary values and minima; stamped scratch arrays avoid full rescoring. Factor visits are counted separately. Independent direct ledgers validate accepted states. |
| `_commit`, 64 | Removes old nodes, adds new ones, updates selected/peak tables and factor-side masses. Paired same-peak proposals are excluded by caller. Reinserting an already selected member nets to zero for that member. |
| `_greedy`, 74 | Repeatedly scans unfilled peaks for the best positive singleton addition. Every evaluated proposal charges budget. On a partial scan it can commit its current best, then stop. At the default parameters the objective is nonnegative-monotone under feasible additions, but assigning an explanation can block a superior future one. |
| `_refine`, 93 | Strict improvements only: deletions/replacements, then cross-side pairs from positive factors. Deduplicates evaluated pairs per pass. No plateau, worsening, arbitrary-group or multi-seed escape. Default deletion scans rarely help because default unary and factors are nonnegative, but still consume work. The independent three-layer trap exposes the neighborhood limit. |
| `_result`, 150 | Recomputes authoritative score, checks incremental ledger and retention of shared greedy incumbent; returns work/stage/factor visits and exhaustion. It does not claim or test optimality. Direct verification overhead is outside proposal-count accounting. |
| `_execute`, 166 | Validates budget, allocates state, charges initial empty assignment, runs greedy once. Refinement runs only if greedy did not set exhaustion. Thus at budget exhaustion G and V are forced equal, as observed at 9/4. |
| `solve_both`, 187 | Shared greedy incumbent/work accounting; no independent privileged seed for V. Reproduced archived scores/work on three meaningful real cases. |
| `solve`, 192 | Selects G or V and rejects unknown method names. Does not introduce a separate objective or native engine. |

## Function-by-function: `bank.py`

No bank-writing entry point was run against the frozen directory. These functions were source-audited; pure availability functions and real saved results were exercised. Full-bank I/O integrity is additionally covered by the upstream audit.

| Function / location | Audit and information flow |
|---|---|
| `require`, 24 | Raises assertion on violated artifact/contract conditions. |
| `sha`, 27 | Streaming SHA-256 of bytes; not semantic graph equivalence. |
| `read`, 30 | JSON decode only. |
| `native`, 32 | Recursively converts NumPy values for JSON, retaining values. |
| `write`, 39 | Same-directory temporary then atomic replace. This mutates bank output and was not invoked by this audit. |
| `verify_digest`, 45 | Exact expected-byte check. |
| `legacy`, 48 | Checks earlier fingerprint freeze and its sources, dynamically imports prior admission module. Code dependency is real even though old 14-dimensional fingerprint values are not joint features. |
| `preflight`, 56 | Reuses prior sealed/opened admission, validates earlier pair census and 1,280 aligned query/candidate records. It does not regenerate graph chemistry. |
| `common_available`, 66 | Requires certificate shape, certified⇒attempted, prefix attempts, and no continued solves after first failure in full mode; entire query available only if every candidate certified. Independently tested intact/all-pass, valid failure prefix and malformed prefixes/rescue. |
| `validate_outputs`, 77 | Requires all five scores plus flags, full candidate shape and finite scores. Does not itself validate score semantics or availability; those are separate guards. |
| `reconcile_certificate`, 82 | Uses both search scores and old separable optimum as feasible witnesses. If either exceeds a claimed certificate, replaces it with numerical refusal and retains diagnostics. It does not validate an uncertified native bound against external witnesses, because uncertified data are masked downstream. |
| `select_pilot`, 104 | Fixed first 16 SHA-256-sorted eligible query keys and first two candidates. Label-blind but not representative uncertainty sampling. |
| `selection_only`, 109 | Freezes/compares pilot selection and input/protocol hashes before traces. |
| `controls`, 119 | Requires prior intact/restored/mutant-killed receipts and their source hashes. Does not rerun those controls; this audit supplied new independent controls. |
| `freeze`, 128 | Records fixed parameters, budgets, sources, earlier evidence, worker count, fallback and mode; refuses mismatched existing freeze. Selection and controls are immutable inputs here. |
| `calculate`, 144 | Resume checks output/trace hashes; validates original graph/energy bytes; checks header and every original graph; compiles all common layer observations; computes exact old separable/unlinked scores; jointly certifies candidate, then searches only when certified; reconciles independent feasible witnesses; short-circuits new solves after first failed candidate. Remaining graphs are still read/verified and all candidate slots retained. Saved zero placeholders are unavailable data, not inferred zero-quality candidates. Availability governs later use. |
| `run`, 245 | Enforces destination under experiment, freezes config, builds full/pilot tasks, uses spawn workers, sorts final query records, checks source hashes and aggregates receipts. Process scheduling/load affects a cooperative timeout and hence availability; candidate scope and objective do not change. |
| CLI block, 275 | Select-only/freeze-only/pilot/full dispatch; worker range 1–8. It is orchestration, not another estimator. |

## Upstream graph generation and matching

Sources are `C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/fragment_graph.py`, `f2_fragment_graph.py`, `fragment_score.py`, and the frozen public `chem.py`/`frag.py` paths recorded in the receipt.

| Function / location | Audit finding |
|---|---|
| `Fragment`, `fragment_graph.py:19` | Keeps atom set, cut history, composition, exact mass and rounded matching mass. These are upstream provenance, not explicit joint features. |
| `enumerate_fragments`, 27; nested `add` | Parent plus components after each one/two bond deletion, all cut aliases retained; implicit H from original molecule; millidalton rounding when molecule has bonds. Refuses enumeration limit instead of silently truncating. Independent BFS and mass/composition checks passed five distinct molecular topologies including ring two-cut behavior. |
| `unique_masses`, 51 | Deduplicates rounded masses only for coverage, deliberately losing provenance aliases. Joint graph builder instead retains aliases. |
| `match_mask`, 55 | Sorted-mass binary-search coverage at tolerance `max(.01 Da,15 ppm)` with shifts −2…2. Contract assumes sorted masses; graph build uses float32 retained masses. Independent quadratic match comparisons covered exact/boundary/nextafter/outside cases. |
| `coverage`, 70 | Weighted coverage fraction per nonempty positive spectrum, equal average across those spectra, float32 scalar. It is not an ancestry score. |
| `valid_loss`, 79 | Requires strict atom subset, strict cut subset with exactly one added bond cut inside parent, nonnegative remaining composition after H shifts, and strictly decreasing unrounded shifted mass. Tested 1,250 synthetic combinations. It does not prove a chemical pathway or bond energetics. |
| `build_graph`, 91 | Retains every legacy tolerance match, even impossible-H matches; H chemistry blocks support, not coverage. Builds roots and observed parent edges, refuses peak/node/edge limits. Mass residual/weights and graph bytes matched indexed implementation on the planted matching cases. |
| `require_opened`, 133 | Refuses reserved/unopened identities before loading measurements. Admission-only guard, not numerical algorithm. |
| `common_usable`, 138 | One spectrum mask across every candidate's status; no favorable per-method rescue. A difficult candidate can eliminate a layer for the whole query. |
| `baseline_rows`, 143 | Sorts by source row ID and retains first eight per ion mode; “all layers” later means all **already selected, common** layers, not every measurement originally available. |
| `IndexedGraph.digest`, `f2_fragment_graph.py:13` | Memoizes immutable graph digest without changing serialization. |
| `precursor_consistent`, 17 | Every candidate mass must be within 10 ppm of inferred precursor neutral mass; tested accepted/rejected planted values. |
| `invalidate_spectrum`, 21 | Sets shared mask false and clears that spectrum for current/prior candidates; future generation must honor common mask. No candidate-specific denominator rescue. |
| `Prepared.__init__`, 27 | Maps each float32 rounded mass to all fragment aliases, precomputes roots using exact provenance, retains JSON inputs for digest compatibility. |
| `build_indexed`, 38 | Searchsorted inclusive window with one-neighbor guard, then same subtraction test as direct enumeration; all aliases retained. Root, edge, weight and digest equivalence passed both-polarity fixtures. An explanation cap triggers refusal, never top-K sampling. |
| `Node`, `fragment_score.py:9` | Immutable node data record. |
| `Graph.__post_init__`, 23 | Checks weights, canonical unique IDs, residual range, parent existence/different peak and acyclicity. It is not a chemistry oracle. The new reference additionally refuses duplicate parent coordinates and nonboolean roots; no such defect was observed in sampled cache cells. |
| `Graph.digest`, 45 | Canonical JSON digest of graph including opaque upstream provenance. |
| `Problem.__init__`, 50 | Optional expected graph hash and scoring-parameter bounds. |
| `Problem.unary`, 58 | `weight*(1-lambda_m*rho²)`, discarding residual sign. |
| `Problem.score`, 61 | One explanation per peak; selected nonroot node pays missing-parent penalty unless any selected parent supports it. Replayed all four original assignments in each of 26 real layers, clearing parents for the no-edges method. |
| `Problem.ledger`, 75 | Reduces assignment into score and selected/supported/unmatched/forgone weights. These are diagnostic summaries, not the complete measurement. |

## Numerical environment and remaining boundaries

An initial development run called the independent SciPy MILP with its default thread count before production's fixed `threads=1` call. HiGHS uses a process-global scheduler; production then returned native status 4 / “Not Set,” correctly converted to numerical refusal. The new reference explicitly sets one thread too, resolving that audit-harness interaction. This is an environment integration constraint, not a newly found wrong-score result in the original bank. Reference construction remains independent, but both MILP paths use SciPy/HiGHS; exhaustive enumeration supplies solver-independent validation on the small cases.

The recorded source-level review covers every active top-level function and class method in joint/search/bank and the relevant upstream graph/matching modules. It does not claim runtime coverage of every exception/resume/multiprocessing branch. No full new solver bank, downstream coefficient refit or holdout evaluation was run. Those would be new experiments, whereas this task reconstructs and checks the existing computational contract.
