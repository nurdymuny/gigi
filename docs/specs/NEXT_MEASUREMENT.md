# GIGI Voracity and next-measurement design

Status: bounded native REST measurement-selection component; finite-model engineering validation.
This is a prototype component of Voracity. Raw-data transformation, geometric
decomposition into assimilated/context/residual components, and audited waste
classification are not implemented by this endpoint.
The [structural-consumption contract](VORACITY_STRUCTURAL_CONSUMPTION.md)
specifies the broader agreed architecture and baseline-compatibility requirement.
GET /v1/design describes the API. POST /v1/design/next-measurement computes a
recommendation. Authentication is the same X-API-Key policy as other routes.
See [example request](NEXT_MEASUREMENT.request.json) and the machine-readable
NextMeasurementRequest schema in /v1/openapi.json.

## What Voracity consumes
A later clarification defines consumption as transformation, decomposition and
assimilation into a native state. This endpoint starts with prepared likelihoods
and therefore assumes much of that digestion has already happened. Its current
role is observation assimilation and choosing the next acquisition.
A measurement rules out, weakens or strengthens possible explanations.
Voracity incorporates the observed outcome into a shared weighted collection
of model/parameter states, rebuilds the geometry of their predicted responses,
and chooses the next affordable singleton or complementary pair. It consumes
uncertainty about MODEL IDENTITY, not rows for their own sake.

This is an explicit geometry in probability space. It is not an assertion of
physical curvature, a discovered sorption manifold, or a SU(2) holonomy.
The particle index represents the same complete parameter/nuisance state in
every experiment. Noise is independent only conditional on that complete state.
A candidate table that redraws a shared calibration variable independently
for each experiment violates the contract.

## Request
Required strings: evidence_revision (your immutable calibration/data revision),
state_definition (what each shared particle means), cost_unit.
Labels must be nonempty and at most 512 UTF-8 bytes.

- particles: 2..128 objects {id, model_id, weight}; unique IDs, nonnegative
  finite weights with positive finite sum. Weights are normalized.
  There must be 2..16 model identities.
- experiments: up to 24 objects {id, description, measurement_unit, cost,
  available, unavailable_reason, outcomes, likelihoods}. Each cost is an
  integer 1..1000000. Units and outcome labels are explicit; no unit conversion.
  Supply 2..8 distinct outcome labels. likelihoods is particle-by-outcome:
  every row is nonnegative, finite, <=1 and sums to one within 1e-10.
  A null table is missing predictive evidence, never zero probability.
  An unavailable experiment must have a nonempty unavailable_reason.
- observations: up to 24 {experiment_id, outcome} records in acquisition order.
  IDs must be distinct and outcomes declared. Repeats require distinct
  experimental-unit IDs with justified conditional noise assumptions.
  Historical observations may refer to a now-unavailable experiment.
- budget: total authorized cost, INCLUDING supplied observations, 0..1000000.
- max_batch_size: 1..4 unobserved experiments.
- min_information_bits: practical model-information floor, 0..16.
- resolution_probability: threshold in (0.5,1]; not an unconditional accuracy.
- min_predictive_probability: surprise floor in (0,1).
- strategy: optional exhaustive_information (default), or voracity.
  geometry_greedy remains an alias matching the geometry protocol's draft name.
Unknown keys and strategy names are refused. Request revision labels are
caller assertions; a label does not verify the underlying calibration.

## Shared observation update
For each accepted outcome k of experiment e:
w_p <- w_p L_e(p,k) / sum_q w_q L_e(q,k).
Costs are debited and observed actions removed. If predictive outcome mass is
below min_predictive_probability, return unsupported_observation without
assimilating that outcome or declaring resolution. Earlier observations remain
accepted. The spent cost includes the flagged acquisition.
This detects only declared low-probability outcomes, not all misspecification.

Each request supplies the full prior and observation ledger. No server session
silently remembers previous calls. Do not supply an already-updated posterior
AND the same old observations: that double-counts evidence. Either replay the
original prior/ledger or supply a new documented prior with only new observations
and a correspondingly adjusted budget. Persistence is the caller's explicit
recording step. Replanning is online on receipt of measurements; this is not a
hard real-time controller or an optimal contingent policy.

## Geometric calculation and selection
For batch S, first form each particle's JOINT likelihood, then integrate
particles within each model to get q_m(y_S). With current model probabilities
pi_m, embed q_m as sqrt(q_m) on the positive unit sphere.

G(S) = 1 - ||sum_m pi_m sqrt(q_m)||^2
     = 2 sum_(m<n) pi_m pi_n H^2(q_m,q_n)
H^2(q,r) = 1 - sum_y sqrt(q(y) r(y)).

Voracity greedily extends its current batch by the affordable singleton OR pair
with largest marginal G per added cost. It recomputes this for the joint batch
at every step. It stops at marginal rate <=1e-12 (comparisons use 1e-12 tolerance)
or the budget/batch cap. Rate ties prefer lower added cost, then sorted IDs.
The response records considered extensions and their spreads/costs in
geometry.steps. Square-root coordinates, nuisance integration and posterior
updates affect the actual selection; they are not post-hoc decorations.

This is a Hellinger-spread heuristic with pair lookahead, not a global optimizer.
It can lose to ordinary information-gain design. The experimental report keeps
such losses. Pair lookahead and Bayesian updates are established techniques.
The algorithm name is Voracity; no priority claim attaches to the mathematics.

The default exhaustive_information strategy instead enumerates affordable
batches and maximizes I(model; joint outcomes) in bits (weighted
Jensen-Shannon divergence), with ties within 1e-12 preferring lower cost and then
ID-sorted traversal. This is the exact finite-menu information optimum.
Both strategies apply the same information floor and resolution guard.

## Response and refusals
Responses include strategy, request SHA-256, evidence revision, posterior model
and particle probabilities, observation audit, spent/remaining budget,
recommended_batch, recommended_cost, expected_model_information_bits, geometry,
excluded actions and search work. The digest hashes the Rust-serialized typed
request (including defaults), not the raw HTTP JSON bytes.

- recommended: selected batch exceeds the information floor.
- unresolved: no supported affordable batch, or the selected search found no
  batch over the floor. Voracity unresolved is NOT proof that no informative
  design exists.
- resolved_within_family: current probability exceeds the requested threshold;
  this may come from the prior. It does not certify the true mechanism.
- unsupported_observation: review the named surprising acquisition.

best_available_batch means the returned search candidate. Only exhaustive mode
certifies that it is the global information optimum. expected information and
geometry.spread describe that candidate even when the practical floor suppresses
the recommended batch. Check status and recommended_cost before acting.
Excluded actions distinguish already_observed, unavailable and
predictive_evidence_unmeasured. Affordable status remains a budget calculation.

Validation and search-limit refusals are HTTP 422 with a named requirement.
The search caps are 4096 evaluated batches and 4000000 particle-outcome work
units; exceeding either returns NO partial answer. Reduce the menu, ensemble,
outcome count or batch cap. Voracity caches joint spreads and charges
conservatively for its extra information evaluation.
There are two concurrent calculation slots shared with physics handlers;
429 requests may be retried after another calculation completes. Work runs
off the async HTTP executor. HTTP 500 is a worker failure, not a valid design.

## Verify and reproduce
Build with cargo build --locked --features kahler --bin gigi-stream.
Use 127.0.0.1 and an isolated GIGI_DATA_DIR. Rebuild/restart after source changes.
Run cargo test --locked --features kahler --all-targets.
The focused integration target is cargo test --locked --features kahler
--test experiment_design --test openapi_route_coverage.

The paired harness, frozen protocols, all 14 cases and NumPy/SciPy reference
are in [gigi-biochar](https://github.com/nurdymuny/gigi-biochar/tree/feat/measurement-design-benchmark/experiments/measurement_design).
The native source-removal runner is scripts/verify_measurement_design_mutations.py.
Its --help lists paths; every mutant must rebuild, execute HTTP 200 calculations
and fail an actual named assertion with no test errors. It restores exact source,
rebuilds, and reruns the clean benchmark even after an audit failure.

## What the biochar example establishes
The release cases use planted one-rate/two-rate models, not new fits to C2.
The current public measurements do not calibrate history-dependent release.
Before laboratory recommendations, supply independently calibrated predictive
distributions, measurement noise, shared-state meaning and actual assay costs.
Validate frozen recommendations on independent columns. Matching a reference
or beating uniform sampling on planted cases does not establish lab savings.

Expected-information model discrimination is established prior art:
[Vanlier et al. 2014](https://doi.org/10.1186/1752-0509-8-20).
Our categorical exact sums differ from that paper's density estimator.
The implemented geometric objective is the probability-weighted Hellinger
criterion in [Bingham and Chipman, section 2.1](https://uwaterloo.ca/business-and-industrial-statistics-research-group/sites/default/files/uploads/documents/rr-02-03.pdf).
It is not a new geometric consumption theorem. The full mathematical review and
proposed digestion contract are in the biochar experiment's MATH_REVIEW.md.
