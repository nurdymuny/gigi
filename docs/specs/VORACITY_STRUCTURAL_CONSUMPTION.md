# Voracity structural-consumption contract
Date: 2026-12-06. Status: proposed architecture for review; not an implemented endpoint.
This incorporates the user's clarified requirement: retain the existing greedy
planner's capabilities and add recognition/decomposition of the structure of
the data and its sub-items. Biological analogies are not the formal contract.

## Scope and implemented boundary
The native next-measurement endpoint already implements cost-aware selection,
shared-state Bayesian updates, refusals and geometric singleton/pair lookahead.
It accepts prepared likelihood tables. It does not yet infer the hierarchy of
raw data, learn component representations or route decomposed input to processors.
Its existing 14-case benchmark is evidence about that selection component only.

Greedy is a family of local choice rules, not one universal algorithm. Here
compatibility refers to the declared greedy information-design policy: same
candidates, objective, costs, feasibility rules, update rule and stopping rule.
The generic interface can support other greedy policies only after those
contracts are supplied. No universal superiority over all greedy algorithms
is asserted.

## Required architecture
1. ORGANIZE: retain experimental-unit identity, time, condition, material,
   units, calibration, noise/correlation assumptions, source and evidence status.
   Construct typed relations, not an unlabeled bag of similar rows.
2. DECOMPOSE: identify supported components, local geometry and scale/hierarchy.
   Preserve overlapping membership and cross-component dependencies when needed.
   Correlation alone is insufficient; nonlinear and synergistic relations matter.
3. ROUTE: send components to appropriate processors, including calibration,
   physical response, model discrimination, noise assessment and unresolved-
   structure review. Each route carries its basis, uncertainty and provenance.
   There is no universal discard bin.
4. TRANSFORM: apply the operation appropriate to that component and its context.
   A shape transform, unit conversion, kinetic map and uncertainty update are
   different operators with different preconditions.
5. ASSIMILATE: update the native state with a reconstruction/preservation audit.
   New evidence may alter component membership or increase uncertainty.
6. SELECT: retain the greedy proposal and consider additional structure-informed
   proposals, including complementary blocks and outcome-dependent lookahead.

Basic parsing and unit identification are prerequisites to meaningful comparison.
They do not justify an arbitrary lossy transform before structural decomposition.
Where scale calibration is needed to define the metric, record it explicitly.

## Mathematical objects
Represent structural state as
S_t = (G_t, H_t, {B_k}, {T_k}, D_t, P_t, R_t):
G is a typed dependency graph; H a hierarchy of parts/scales; B_k local
representations; T_k admissible component transformations; D retained provenance/
observation ledger; P uncertainty over shared model states; R routed residuals.

A local linear decomposition may be
z = sum_k B_k a_k + r.
This equation does not require the components to be statistically independent.
If their spans overlap, fit/attribute them jointly and retain ambiguity.
Under an explicitly whitened metric and one fixed basis B, orthogonal projection
gives a = B^+ z, u = B a and r = z-u, with B^T r = 0. That is a checkable special
case, not proof that the inferred components correspond to chemical pools.

Nonlinear geometry may require local charts and multi-resolution dictionaries.
Neighborhood, metric, rank and scale choices must be declared and validated.
No manifold, physical meaning or field alignment is inferred merely because a
matrix factorization returns coordinates. The C0 label-swap counterexample
remains a refusal condition for incompatible latent-state compositions.

## Task relevance and preservation
Every run declares a task and downstream utility U: for example expected model
information, prediction loss for release, or decision loss for filter selection.
Preserving high-variance directions alone does not preserve task-relevant signal.

The ideal compressed/native representation C(D) preserves the JOINT predictive
distribution for every declared feasible future batch A:
P(Y_A | D) = P(Y_A | C(D)).
An approximate implementation declares a distortion and measures it on held-out
groups. The original source remains recoverable for changed tasks or models.
Retaining only current model probabilities is insufficient: a calibration can
change the meaning of later data without immediately separating model identities.

## Preserve greedy while adding capability
Let A_g be the baseline greedy proposal under the declared task and remaining
budget. Let A_struct contain additional proposals generated from the structural
state. Evaluate every candidate using the SAME declared utility and feasibility
contract:
A_star = argmax_{A in {A_g} union A_struct} U(A | S_t).

This gives U(A_star | S_t) >= U(A_g | S_t) when U is evaluated exactly on the
same state and candidate assumptions. It is a statement about predicted utility,
not a guarantee of higher true utility or accuracy on every realized outcome.
Geometry guides representation and proposals; it does not silently replace the
task's utility. In approximate/learned scoring, report uncertainty and retain
the baseline when the improvement cannot be established under the declared gate.
Count baseline generation, decomposition, fitting and search in compute costs.

Compatibility mode with structural additions disabled must reproduce the
baseline's choices, ties, constraints, updates and stops exactly.
Structural refusal or insufficient evidence must be visible. Falling back to
greedy must not be reported as a successfully inferred geometric decomposition.

The current Voracity-v0 Hellinger heuristic is not yet this whole contract.
It changes the selection objective and does not retain a baseline safeguard.
Its recorded loss to strong EIG design is preserved; the contract does not
retroactively change or relabel that result.

## Ordered implementation slices
V1: explicit typed structural representation and compartment routing, with
reconstruction and provenance; begin with calibrated linear/local affine
components and planted inputs. Do not infer chemical mechanisms from rank.
V2: shared-state retention and task-preserving transforms; calibrate physical
operators externally and test input-unit, clock and coordinate invariance.
V3: baseline-compatible selection plus structural block proposals under a
single utility, with an exact small-instance reference.
V4: adaptive structure revision and bounded lookahead over possible outcomes;
preserve unresolved alternatives instead of committing to one decomposition.
V5: measured external calibration and held-out real-data/laboratory validation.

These are engineering slices, not promises that each dataset supports every
layer. Current public biochar data can test ingestion/provenance and some
within-study predictions; they do not establish cyclic release mechanisms.

## Acceptance gates: remove the mechanism, fail the corresponding assertion
- Compatibility: switch off structural additions; every action matches greedy.
- Task-objective identity: an attractive geometric proposal with worse declared
  utility cannot displace the baseline.
- Decomposition: planted components plus residual reconstruct the normalized
  input; a wrong basis/metric breaks reconstruction or the planted attribution.
- Low-amplitude signal: large nuisance variance cannot hide a small component
  essential to the declared prediction. Removing task conditioning must fail.
- Joint dependence: nuisance calibration with zero marginal model information
  must remain available when it unlocks a later assay; independent remarginalizing
  or dropping that context must fail.
- Hierarchy: planted curved/mixed structure requires local components; flattening
  the hierarchy must worsen a preregistered held-out reconstruction/task score.
- Routing: a systematic omitted-process residual goes to unresolved-structure
  review; treating it as measurement noise must fail.
- Physics: real time, compatible units and P mass balance survive transformation.
  Removing the appropriate constraint must produce a specific wrong answer.
- Provenance: duplicate evidence is not assimilated twice; retraction/revision
  invalidates affected derived states; restart recovers committed state only.
- Bounded execution: insufficient evidence, search caps and unavailable operators
  produce named refusals or explicit compatibility fallback, never silent success.

Every test needs a planted answer, a positive counterpart and a real removal.
A random-data plausibility check or a passing no-op is not evidence.

## Fair comparisons
Retain uniform, plain greedy and strong standard experiment-design baselines.
For structural decomposition add appropriate geometric baselines, such as
orthogonal matching pursuit and geometric multi-resolution analysis, using the
same training data, dictionary/metric privileges, objective and compute budget.
Also include an exact small-case oracle where practical. Test generalization
with whole experimental units/conditions held out, not correlated rows.
Report prediction/decision quality, representation distortion, errors caught,
compute and memory. Do not credit GIGI for model quality supplied identically
by an external solver. Native state management and scientific prediction are
separate claims.

## Research grounding
- [Mallat and Zhang, Matching Pursuits](https://www.di.ens.fr/~mallat/papiers/MallatPursuit93.pdf):
  greedy decomposition can already exploit a signal dictionary's geometry.
- [Allard, Chen and Maggioni, GMRA](https://arxiv.org/abs/1105.4924):
  local geometric dictionaries across scales are a close structural precedent.
- [Ay et al., Information geometry and sufficient statistics](https://arxiv.org/abs/1207.6736):
  information preservation under transformations gives a principled audit target.
- [Tishby, Pereira and Bialek, Information Bottleneck](https://arxiv.org/abs/physics/0004057):
  compression must preserve a declared relevant target, not universal usefulness.

A targeted literature search found no established use of "geometric consumption"
matching this complete architecture. That does not establish novelty. Its parts
have substantial prior art; any new contribution must be demonstrated through
a specific composition, capability or result.
