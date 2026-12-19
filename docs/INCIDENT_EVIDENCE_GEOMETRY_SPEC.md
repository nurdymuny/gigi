# GIGI | Incident evidence geometry

Bee Rosa Davis · 19 December 2026 · Design specification v0.1

**Status: design only. Implementation hold.** The work describes a prospective defensive incident-response capability using authorized evidence exports. It is not registered, implemented or benchmarked in GIGI. Do not build, provision, collect data, run experiments or allocate development resources for this specification until a signed engagement and explicit implementation approval are in place. No production system changes, active network probing, autonomous containment or client data access are authorized by this document. No facility or active incident is assumed.

**Repository source pin:** `ff87d8e484c922050f43a896e669f83d010c9db4`. The [worked mathematical model](INCIDENT_EVIDENCE_GEOMETRY_MODEL.md) is part of this specification. Its arithmetic is derived on paper from invented examples, not obtained from a new run. The existing engine is not changed by these documents.

## 1. The problem worth solving

An analyst starts with five failed logins, a later successful login, a privilege change, a remote connection and an unusually large transfer. Individually, each may be entirely legitimate. The difficult question is whether they describe one coherent episode, several unrelated episodes, or a story that cannot be reconstructed because the sources disagree or are missing.

GIGI should answer three distinct questions:

1. What actually changed, relative to a known reference?
2. Which observed events can belong to the same episode, and what evidence makes that relationship possible or necessary?
3. What does the evidence not let us conclude?

The opportunity is to make evidence relationships and their uncertainty native to the database, not merely to attach a different anomaly score to each row. The design uses the structural comparison idea from Shadow Clone Jutsu (SCJ); conventional exact log rules remain a separate baseline. No component is a substitute for a SIEM, endpoint acquisition, counsel, or clinical incident command.

## 2. Existing implementation to reuse, and gaps

| Existing surface | Reuse | Gap that matters here |
| --- | --- | --- |
| `SCAN`, `src/ml/scan.rs`, `/scan/fit` | Existing unsupervised lenses, score attribution, candidate budgets | Retrospective scores fitted to the population being scanned; fixed flag budget can flag an ordinary row. Need frozen references, coverage gates and held-out calibration; not an incident verdict. Separate local feasibility checks are not part of this specification and are not release or accuracy evidence. |
| `TEXTURE`, `PRECEDENCE`, `CADENCE`, `src/ml/{texture,precedence,cadence}.rs` | Candidate order/shape and cadence diagnostics | TEXTURE/PRECEDENCE use record order, not elapsed time; CADENCE uses timestamps. None proves causality, establishes which clocks agree, or describes missing-sensor coverage. |
| `EPISODIC`, `src/geometry/memory.rs` | Value-cluster/gap diagnostics | Current implementation sorts values before finding gaps. This does not locate chronological changes: permuting a sequence preserves those gaps. Do not repurpose it as a temporal change-point detector. |
| `DEFINE PATTERN` / `HUNT`, `src/parser.rs`, `src/patterns/http.rs` | Pattern registry, predicate evaluation, top-N, evidence/refusal conventions | Existing row-pattern machinery and feature-gating; source has v0.1/v0.2 execution paths, although stability documentation still describes an incomplete research surface. Verify intended build before relying on either. This spec needs typed multi-event constraints, temporal witnesses, and independent verification, not a new row-query syntax. |
| `PULLBACK` / REST joins, adjacency graph primitives | Straightforward indexed joins and graph representations | Equality of strings is not entity identity. IP address, username and logon/session ID need namespace, validity interval and evidence; current graph operations do not enforce these. |
| `src/sheaf/laplacian.rs`, `SheafEdge` | Anchored scalar restriction maps and least-squares/Schur complement machinery | Need typed, possibly unequal vector spaces, explicit overlap maps, rank/nullspace, provenance per residual, bounded exact constraints and no inferred measurements promoted to evidence. |
| Bundle health field coverage, `field_coverage` | Detect missing fields in populated bundles | Does not establish that an entire sensor or time interval was observed. Log coverage, loss, lag and source silence need their own semantics. |

These are current local source observations, not a promise that every feature is deployed. Preserve existing routes and results. Implement new work behind an additive `incident_evidence` feature or a separate library initially; no changes to the numerical research work or its existing receipts.

## 3. Proposed verb catalog and build order

Names are proposals; none of the example syntax is executable today. Begin with REST and a library kernel; add GQL only after behavioral parity is established. Reuse existing `HUNT` and `SCAN` vocabulary, without silently changing legacy semantics.

| Priority | Verb or extension | Intended job |
| --- | --- | --- |
| P0 | `VISIBILITY` | Show which sources, event classes and time intervals are demonstrably covered; separate observed zero from unknown. Explicit log-lag and data-loss handling. |
| P0 | `TRACE` | Return typed, temporally feasible chains explaining how observations relate, with the original witness records, alternate chains and uncertain edges. |
| P1 | `BASELINE` / `SCAN AGAINST` | Freeze an approved historical reference; compare a new interval by cohort, exposure, geometry and calibration, without looking ahead. |
| P1 | `HUNT` temporal motif extension | Apply SCJ's structural idea to activities rather than code: find potentially similar episodes across renamed entities, then verify the actual event/time constraints. |
| P2 | `RECONCILE` | Identify incompatible claims across sources and localize the evidence disagreement; optionally use anchored sheaf geometry as a diagnostic. |
| P2 | `REGIME` | Locate chronological changes in event rates and behavior using declared coverage-aware windows and calibrated change scores. |

The six operations share one evidence model. Build TRACE and VISIBILITY first, **after approval**; the other operations depend on their semantics. A standalone provenance ledger and immutable case-snapshot manifest are prerequisite database capabilities, not statistical verbs. CVE enrichment (Section 10.1) starts as an exact revision-pinned join rather than a separate geometric verb. Do not implement a parallel full SIEM, packet collector, vulnerability scanner, or automatic containment engine inside GIGI.

## 4. Evidence substrate, required before the verbs

### 4.0 The mathematical object

Model a case at immutable revision $r$ and knowledge time $a$ as

$$\mathcal C_{r,a}=(O_{r,a},E_{r,a},K_{r,a},\Omega_{r,a},P_{r,a}).$$

$O$ is the finite set of observations, $E$ comprises typed relationships with recorded or candidate support, $K$ is the set of declared identity, clock, and temporal constraints, $\Omega$ is the observation/coverage relation, and $P$ is the provenance relation from every observation and edge to an immutable evidence reference. The knowledge cutoff selects only records and relationship versions whose authorized availability is known at $a$; a later observation about an earlier time is not a member of the earlier case. In particular, $\Omega$ is not deduced from $O$ by assuming absent rows are zero.

The object is geometric in a precise but conditional sense. The entity/time base is discrete and typed; observations provide local fibers of measurements or claims attached to that base. Overlapping sensors can be related through explicit, semantics-preserving maps, not by assuming they measure the same vector. The linear overlap portion admits the sheaf construction of Section 9; categorical and temporal constraints use their own exact logic. The full case need not be a smooth manifold, a bundle with globally constant fiber dimension, an exact sheaf, or a Markov process. A graph link, rank score and verified claim are different mathematical objects.

The [worked model](INCIDENT_EVIDENCE_GEOMETRY_MODEL.md) derives the exact timing, coverage, ordered features, residuals, and statistical examples that fix the intended meanings of the verbs before any implementation.

### 4.1 Record contract

Treat a case as a finite collection of **observations** plus source-verified relationships and separately labeled hypotheses. An observation carries:

- `case_id`, `sensor_instance_id`, `channel`, `source_event_id` (if stable), source/record digest and locator in the preserved original; acquisition manifest, parser version, transformation version and scope;
- raw timestamp string, normalized time interval in checked integer UTC units, source clock/epoch, precision and offset uncertainty, and separate ingest/knowledge time;
- event type, typed fields with units, status, identity namespaces, role bindings, and schema version; absent, redacted, unsupported, not collected and observed empty are distinct states;
- collector provenance, export filter/time bounds and observation-quality flags. Raw evidence stays in the authorized evidence vault; the analytical index may store a pseudonymous reference rather than its sensitive contents.

Entities are typed and scoped: a host GUID, an account SID/issuer, a session ID within host and boot epoch, an IP address with observation interval, and a process identifier within host/boot/process lifetime are different types. A common username, NAT address or PID is not a sufficient identity relation. Represent uncertain cross-source identity as a candidate edge with its own support and counterevidence. Never merge identities transitively through uncertain aliases.

Stable source-instance/epoch/event-ID matches can deduplicate identical observations; conflicting payloads under the same key are retained as conflicts and excluded from automatic counting. Do not deduplicate merely because two event messages happen to be equal. Sources lacking stable IDs need overlap accounting and may give count intervals instead of exact unique-event counts. A duplicated export must not generate a second corroborating sensor.

### 4.2 Snapshot and output receipt

All analytical requests require a pinned input manifest or immutable case snapshot and an `as_of_ingest` cutoff. Event-time cutoff alone is insufficient: a log acquired two days later was not evidence available during the earlier investigation. Do not assume current multi-bundle transactions provide snapshot isolation; initially use validated immutable manifests and reject mixed revisions.

Every result includes `scope`, `snapshot_id`, source/record references, parser/rule/model versions, cutoff, time/identity assumptions, measured coverage, a result-specific verdict, search budget/completeness and limitations. Return ranked leads separately from verified constraints. An analysis result is a new artifact with its own receipt; never overwrite source evidence or promote imputation into observations.

Case access is enforced before graph traversal, before model fitting, and before result materialization (including cached outputs). No cross-case joins, public engine writes, automatic response actions, or client evidence sent to external model APIs by these verbs. Client environment, encryption, RBAC, BAA/privacy review as applicable and incident-command approvals are deployment gates, not claims made by this design.

### 4.3 Logical storage and versioning contract

Logical case-scoped collections, not yet storage-schema changes:

| Collection | Key / version | Essential invariants |
| --- | --- | --- |
| `evidence_objects` | Case, source instance, content digest | Immutable original object reference, acquisition metadata, access scope; raw bytes external to analytical index as required. |
| `observations` | Case, normalized observation ID, normalization version | UTC interval and knowledge time, event semantics, typed roles, hashes/locator and quality flags. One observation can cite multiple duplicate-export references. |
| `identity_claims` / `relations` | Case, edge ID, version | Endpoints, relation type, validity interval, scope, status and witness IDs. Withdrawals are new versions, not erasure of historical evidence. |
| `clock_constraints` | Case, constraint ID, clock/epoch IDs, version | Exact lower/upper bounds or unbounded endpoints, source evidence, correction convention. Keep original clock readings independently. |
| `coverage_claims` | Case, sensor, class, interval/claim ID, version | Scope, expected event class, export filters, gap/loss/watermark claims and evidence. Complete coverage is an explicit, reviewable claim. |
| `snapshots` | Case, manifest digest | Canonical manifest of immutable object/record and relationship versions, parser/rule versions, cutoff, coverage/clock versions; all included dependencies reflected in the digest. |
| `baseline_models` / `motif_defs` | Case or approved reusable library, object/version digest | Declared inputs, split, snapshot, training/calibration IDs, algorithm and parameters, no hidden live refit. Reusable patterns contain definitions, not client records. |
| `analysis_receipts` | Case, request digest, result digest | Scope, pinned dependencies, status, complete/incomplete flags, score/witness IDs, runtime/version, output authorization scope. No raw credential material or PHI copied into diagnostic logs. |

Canonical serialization must specify field ordering, number/unit encoding and version before hashing; hash validation is integrity checking, not a replacement for legal chain of custody or source authenticity. A source can be faithfully hashed and still contain a false claim. Keep sensitive raw fields out of trace diagnostics by default. Never use a reversible client identifier or unhashed secret as a public lookup key; case-specific pseudonym mappings stay in the authorized enclave. In v1 store only approved copied/normalized evidence and sealed immutable manifests. Cross-bundle snapshot or transaction support must be verified explicitly rather than inferred from a successful API response.

Use checked signed integers for timestamp ticks and bounds, with a documented resolution and outward rounding when converting uncertain vendor precision; send wire times/bounds as decimal strings rather than binary64 epoch nanoseconds. An unknown endpoint is a distinct enum/null with explicit semantics, not zero or a large sentinel that silently clips search. Floating-point feature statistics and exact constraint arithmetic use distinct types and status contracts. Unsupported interval or conversion models fail closed.

### 4.4 Common request/response contract

All proposed operations are read-only except explicit authorized creation of immutable baseline/motif/snapshot objects. Every request names the case, snapshot, cutoff and allowed scope. Budgets include returned-result count, candidate count, work/edge visits, memory and wall time; bounds must be strict, surfaced and testable. Parser, cursor, authorization and capability failures return explicit errors; an evaluated but inconclusive result has its own verdict. Never return a generic success or an empty match set for work that was not performed.

Illustrative shared JSON envelope (IDs and limits are fictitious):

```json
{
  "schema_version": 1,
  "case_id": "synthetic-01",
  "snapshot_id": "manifest-42",
  "as_of_ingest": "2026-12-19T15:00:00Z",
  "algorithm_version": "trace-v1-proposed",
  "scope": {"source_ids": ["identity-1", "endpoint-1"], "event_time_interval": ["08:00Z", "09:00Z"]},
  "execution": {"status": "complete", "visited_candidates": 12, "candidate_limit": 10000},
  "visibility": {"status": "partial", "coverage_claim_ids": ["coverage-7"], "missing": ["network"]},
  "result": {"verdict": "possible_order", "witness_observation_ids": ["o-7", "o-9"], "hypothesis_ids": ["rel-4"]},
  "limitations": ["network observation coverage unknown; association is not causation"]
}
```

The example time strings in the scope are abbreviated here only for readability; the real v1 wire contract requires fully qualified interval endpoints. A partial visibility result may accompany a completed search on the specified observed graph. `execution.complete` concerns declared work, not completeness of real-world evidence. Do not overload `score`, `confidence`, `probability`, `coverage`, or `certified` across unrelated result types. A logical exact constraint verifier, finite precision diagnostic and empirical calibration have different result grades.

### 4.5 Proposed API surface

All paths below have the common prefix `/v1/cases/{case}` and are deliberately additive. Path and body case IDs must agree if both are supplied. These are interface requirements, not routes present in today's binary. A library implementation must expose the same verdicts without an HTTP server.

| Operation | Proposed method/path | Additional required inputs | Result contract |
| --- | --- | --- | --- |
| Seal snapshot | `POST /snapshots` | Authorized immutable object and version manifest, cutoff | Digest, validated dependency inventory; no overwrite |
| VISIBILITY | `POST /visibility` | Required source/class/asset obligations, query interval | Per-obligation covered intervals, holes, conflicts, witness IDs |
| TRACE | `POST /trace` | Seed IDs, allowed relation types, direction, duration and search budgets | Each candidate's typed links, joint constraint verdict, bound/witness IDs; search exhaustion flag |
| BASELINE | `POST /baselines` | Feature schema, cohort, training/calibration membership, coverage policy | Immutable model ID, fit diagnostics and calibration contract |
| SCAN AGAINST | `POST /scan` | Model ID, feature and threshold policy, result budget | Separate score, calibration verdict and ranked leads; no refit |
| Register temporal motif | `POST /motifs` | Versioned typed predicate definition, units and constraints | Immutable definition ID and validation result |
| HUNT | `POST /hunt` | Motif ID, ranker or exhaustive mode, scope and candidate budget | Candidate scores and verifier verdicts separately, witness IDs, searched remainder |
| RECONCILE | `POST /reconcile` | Typed overlap maps, trusted constraints, selected observations and anchors | Exact compatibility verdict and diagnostic residual/rank/nullspace if requested |
| REGIME | `POST /regime` | Cohort, ordered windows, exposure, reference rate/scale and decision policy | Candidate intervals, score history, coverage, pre/post counts and reference IDs |
| Advisory context | `POST /advisory-context` | Pinned catalog and inventory revisions, asset IDs, applicability policy | Advisory match, applicability status, exposure evidence and original references separately |

Define request limits for all traversals and materializations before accepting work; the configured server limit cannot be overridden by a client. Unknown units, unsupported operations, invalid signatures and scope violations have explicit failures; a syntactically valid but underdetermined case has an explicit result. The actual status codes and wire enums are to be frozen with the registered implementation contract and tested against the live binary. Do not advertise this catalog as installed capability until that gate is passed.

## 5. VISIBILITY: what could we have observed?

For each declared `(source, asset scope, event class, interval)` maintain intervals of verified collection coverage, expected filters, lag/watermark, sampling policy and source-provided loss indicators. Heartbeat receipt is evidence of a heartbeat, not evidence that every event class was collected. Distinguish:

- `observed`: a specific record exists;
- `zero_in_verified_scope`: zero matching records in an explicitly complete supported interval;
- `partial`: some required source/time/class coverage is missing;
- `unknown`: no defensible completeness statement;
- `conflict`: source health/sequence claims contradict each other.

The simplest exposure measurement is the length of the union of verified intervals divided by the length of the requested interval. Union intervals before counting; overlapping exports do not double exposure. Do not infer collection coverage merely from the first and last event times. If collection is event-triggered, an idle interval without heartbeat or independent audit counters remains unknown.

For a nonempty half-open query window $J=[a,b)$ and validated complete intervals $C_i$ for one declared source/event class, define $E=|J\cap\bigcup_i C_i|$. Sort interval endpoints and merge overlapping or touching intervals in $O(m\log m)$; retain contributor IDs on each segment. `coverage_ratio=E/(b-a)` is exposure within the defined scope, not probability that the source would detect an attack. Use intersections of required source/class coverage when a rule needs them simultaneously and unions only when the declared capture semantics permit either observer to witness the same event. A separate minimum across required class ratios is at best a summary; return the actual holes. An invalidated or contradicted completeness claim must not contribute coverage; an open-ended live export only covers through its verified completeness watermark.

Proposed REST `POST /v1/cases/{case}/visibility` with explicit `event_classes`, `assets`, `start`, `end`, `snapshot_id`, `as_of_ingest`. Return the union and holes by source, per-class counting status, watermark, late/duplicate/conflict reports and original coverage witnesses. A global percentage cannot conceal an unobserved required source. TRACE and HUNT use the per-obligation visibility verdicts rather than a case-wide scalar confidence.

**Planted control:** two sources report zero events: one has independently verified complete collection; the other has a disabled collector. The output must distinguish them even if bundle curvature, row count and last observed event are identical. A late export acquired after the cutoff cannot repair an earlier as-of answer.

## 6. TRACE: mathematics for a defensible timeline

### 6.1 Temporal evidence graph

Use a directed, typed graph (or event vertices with typed role-incidence edges). Vertices are observations and distinct typed entity references. An edge says precisely what the source records: e.g. a process creation names a parent and child, an authentication event names the target account and recorded endpoint, or a validated mapping relates one session identifier to another. Same-account or same-address edges are observational associations, not asserted causal edges. Contextual similarity edges are candidate discovery only.

TRACE may pivot backward or forward from an evidence ID, find chains between scoped entities, or enumerate feasible short paths subject to allowed edge types, maximum hops and elapsed-time intervals. Evidence chains return per-edge role types and reasons; a shared address by itself cannot create a process-parent edge. Use adjacency indexes and temporal bounds for pruning; enumeration is explicitly bounded and may be incomplete.

### 6.2 Make clock uncertainty exact

Take the logged timestamp interval `[r_i^-,r_i^+]` and allow an unknown additive correction `delta_s` for each sensor/clock epoch. The true time variable `t_i` then obeys

$$r_i^-\le t_i-\delta_s\le r_i^+.$$

An independently measured clock correction contributes `delta_s in [l_s,u_s]`. An observed order or validated delay contributes `a <= t_j-t_i <= b`. Use a shared offset where justified, not an independent arbitrary offset for each event; split epochs when a clock jumps. Unknown bounds remain unbounded. Include calibrated offset drift or epoch segment limits where needed; do not silently trust report order as event time.

All of these are simple temporal (difference) constraints. Convert `x_j-x_i <= c` into a directed bound edge of weight `c`. The interval also gives the reverse edge for its lower bound. With an anchor zero and checked integer arithmetic, negative-cycle detection establishes infeasibility; shortest-path bounds give the tight feasible difference intervals (unbounded where no path). This uses classical Simple Temporal Network theory ([Dechter, Meiri and Pearl, 1991](https://doi.org/10.1016/0004-3702(91)90006-6)). Strict order means a positive lower bound in the declared tick resolution; equal or overlapping intervals must not be made strictly ordered by a stable sort key.

For one candidate witness, check the base constraints and then the witness's additional constraints jointly. Marginal feasibility of each edge is not joint feasibility of all edges. A negative cycle yields a conflicting set of original time bounds and evidence IDs. If the base constraints already conflict, report `inconsistent_inputs`, not a vacuously true witness. A disjunction of clock/identity alternatives is not a single simple temporal network; in v1 enumerate bounded alternatives explicitly and return incomplete/unknown if that bound is exceeded. Do not flatten a disjunction into an unsound interval or assert exhaustive coverage.

For a consistent network with distance $d(i,j)$ from variable $i$ to variable $j$, the tight entailed upper bound on $t_j-t_i$ is $d(i,j)$ and the tight lower bound is $-d(j,i)$, with infinite bounds where the respective directed path does not exist. To establish necessity for one fixed witness with a conjunction of interval constraints, test each bound against the base-network closure, with validated identities; to establish possibility add all pattern constraints and check consistency once. This is the model's exact necessary-vs-possible distinction, not a score. A shortest-path predecessor certificate or negative-cycle edge list must be independently replayable against the original constraints and their integer bounds. See Section 1 of the worked model for concrete calculations and limitations.

Bellman--Ford with a super-source gives consistency in $O(VE)$ worst case and an infeasible negative-cycle witness if predecessor reconstruction is retained. For tight bounds use bounded single-source shortest-path computations from required variables (or all-pairs closure for explicitly small components). For the first implementation, use a simple audited reference algorithm rather than speculative incremental optimizations. Graph candidate enumeration can be exponential in hops, roles or ambiguous identities; prune only on sound infeasibility or indexed predicate disjointness, and report incomplete if caps intervene. Clamp the number of alternative assignments and sizes before materialization; independent witness verification is not allowed to assume ranking completeness.

For a specific typed witness:

- `necessary_order`: all its time/identity constraints are supported by the fixed observations and hold across every feasible timing assignment in that candidate's validated scope;
- `possible_order`: there is a feasible assignment, but not every assignment satisfies the path constraints, or an identity edge is only a candidate;
- `infeasible_order`: its constraints cannot jointly hold, with a conflict witness;
- `unresolved`: missing information, unbounded search, or unsupported relation prevents an answer.

Necessary order is deliberately about that particular witness, not the universal existence of some possibly different path. It does not establish attacker intent or causality. Return `no_match_in_searched_scope` only for completed explicit searches without matches and propagate missing-source coverage separately; never call this proof of no real-world activity.

### 6.3 API sketch

```json
{
  "snapshot_id": "case-snapshot-42",
  "as_of_ingest": "2026-12-19T15:00:00Z",
  "seed_event_ids": ["ev-417"],
  "direction": "both",
  "relations": ["recorded_session", "process_parent", "validated_mapping"],
  "max_hops": 5,
  "max_duration_seconds": 3600,
  "max_candidates": 10000
}
```

Proposed `POST /v1/cases/{case}/trace` returns candidate paths, bound intervals, exact witness/constraint IDs, edge role, separate observational/possible linkage, scope and completeness. `max_candidates` is a budget, not a proof threshold. Deterministic ordering of output and the evidence needed to replay verification are mandatory.

**Controls:** (i) an event with clock offset may appear to occur before another raw timestamp but be necessarily later under verified offsets; (ii) two independent overlapping timestamps admit both orders; (iii) an individually plausible pairwise chain has mutually incompatible joint constraints; (iv) five log lines from duplicate collection remain five references to one underlying action only when deduplication has proof, not five attempts. (v) the same NAT IP used by unrelated people does not produce an identity link. Excess budget or dropped source yields unresolved, not absence.

## 7. BASELINE and SCAN AGAINST: measure real deviations rather than the current population

### 7.1 Prepared references and exposure

Create a versioned, immutable baseline per approved cohort: sensor/event semantics, device role, peer class, time-of-day and units. Supply training/calibration intervals and ingest-time cutoff; time-of-day and maintenance windows must be declared, not tuned on incident labels. Keep excluded maintenance/known incident data and reasons. Refuse a missing or undersized baseline or unsupported feature shape. No post-incident observations may update a frozen fit unless an analyst explicitly creates a new version.

For numeric streams start with median/MAD and a field-specific scale floor; for count streams use rates normalized by verified exposure. Example: observed `n` events over `E` minutes, with historical conditional rate `lambda0`, compare to expectation `mu = E*lambda0`. The Poisson deviance is

$$D=2[n\log(n/\mu)-(n-\mu)],\quad n=0\text{ uses }n\log(n/\mu)=0.$$

Require positive verified exposure and positive supported expectation (zero-rate needs a separate count model); overdispersion and schedule changes are not automatically Poisson. This is a candidate score, not a p-value without the validated null. Unknown collection coverage does not mean zero events or zero rate. Use bounded counts when duplicate uncertainty prevents an exact unique count.

For joint features compare a regularized reference covariance/Mahalanobis residual and a robust/local tangent residual. Reuse a frozen version of the appropriate GIGI geometric lenses, with predeclared feature scaling, missingness handling, and explanation of which measurements drove the departure. For example, two transfer counters can remain individually within their usual ranges but cease to have their usual joint relationship. Compare against simple conditional residuals and robust statistics on exactly the same features. Do not claim the manifold lens helps until the comparison proves it on the chosen test.

### 7.2 Calibration is separate from ranking

Let `S(x)` be a fixed anomaly score fitted on training data. With a separate exchangeable calibration set of known-reference observations, use the conservative empirical rank

$$p(x)=\frac{1+\#\{j:S_j\ge S(x)\}}{m+1}.$$

Under exchangeability of reference scores and a new reference-case score, this is super-uniform (including ties); it is a marginal reference-case tail probability bound in that experiment, **not** the probability of an attack. Minimum attainable p is `1/(m+1)`: refuse an unattainable requested threshold. A hospital's chronological windows are often dependent/nonstationary, so IID/exchangeability cannot be assumed. Calibrate on appropriately separated cohorts/time blocks and demonstrate false-alert behavior on independent chronological validation. When assumptions/coverage fail, report uncalibrated score and abstain from a probability claim. Repeated testing and dependent alerts need explicit error-control policy; v1 reports a fixed analyst review budget and separate measured false-alert rates, not guaranteed automatic FDR.

Use existing SCAN for retrospective ranking with its current contract. The new proposed endpoints `POST /v1/cases/{case}/baselines` and `POST /v1/cases/{case}/scan` with `baseline_id`, snapshot, cutoff, feature list, threshold policy and `top_k` must not fit on the scored rows or silently substitute another cohort. Include model/calibration IDs and raw reference counts/exposure, component scores, score calibration status, and source evidence for every lead. A fixed-budget list is labeled shortlist even when all scores are ordinary. See [conformal anomaly detection](https://proceedings.mlr.press/v329/hennhofer26a.html) for the established rank-based approach; no novelty claim.

A prepared baseline is an artifact of a training-only fit and a separate calibration population. Its key includes schema/units, cohort rule, feature map, scaling, selected lenses/regularizer, training and calibration memberships, coverage policy, calibration status and as-of snapshot. Applying it is pure analysis. A changed unit, schema, cohort, cutoff, fitted parameter or calibration set creates a new version; no live training hidden in `scan`. If a feature requires a later observation or a label unavailable at the query cutoff, it is inadmissible. Report per-lens availability and distinguish a missing lens from a zero score. Joint residual example in the worked model shows why marginal thresholds alone can miss a deviation.

**Controls:** constant and near-constant baseline; missing source; normal backup burst; a planted outlier removed; a joint mismatch with unchanged marginal distribution; common seasonal change; same-data permutation under keys; explicitly poisoned or future baseline attempt (must refuse); calibration replay under cutoff. A score which increases because a sensor disappears is not automatically a behavior anomaly.

## 8. HUNT across events: extend the existing pattern language

The conventional temporal rules remain authoritative for their exact stated predicates. A new motif type in the registry adds event nodes with role variables, event-type predicates, equality/inequality of typed roles, required/optional steps, temporal intervals, minimum multiplicities and coverage prerequisites. An example is a declared authentication event, a later privilege change on the same validated account/session, then a recorded connection. The pattern defines required roles; it does not encode attacker attribution.

Use two independent stages:

1. **Candidate discovery.** Rank semantic event paths and bounded typed graph neighborhoods by a structural representation. An initial flat comparator is edit distance on ordered action tokens with role-consistency checks. A GIGI challenger can use normalized joint feature vectors, spectral/local geometry, or ordered path features on the same candidate pool. Do not reuse text similarity or global marginal distributions as a substitute for aligned joint structure. Candidate ranking must never invent links or strip multiplicities crucial to a predicate.
2. **Exact verification.** Match the underlying typed event graph and pattern variables, enumerate allowed bounded alternatives, and pass the timing constraints for each witness to TRACE. Report the actual matched event IDs, constraints, coverage, contradiction and missing required observations. Keep rank score separate: a top-ranked candidate can fail verification. Absence of a candidate in the retained top-k is a ranking miss or unsearched remainder, not a proof of impossibility.

A v1 pattern definition is a bounded conjunction of positive event predicates, typed role bindings, equality/inequality, explicit distinct-observation constraints for required counts, and temporal intervals on named event variables. Optional steps are declared separately, not a substitute for required steps. Absence predicates require independently established complete class/scope coverage and declared semantics for duplicate and late observations; otherwise return unknown. A bounded disjunction enumerates explicitly separate pattern variants or alternative mappings. An example proposed motif record:

```json
{
  "motif_id": "auth_then_privilege_v1",
  "nodes": [
    {"id":"login","event":"auth_success","roles":{"principal":"$account","host":"$host","session":"$session"}},
    {"id":"change","event":"privilege_change","roles":{"principal":"$account","host":"$host","session":"$session"}}
  ],
  "constraints": [{"from":"login","to":"change","min_ticks":"1","max_ticks":"900000000000"}],
  "tick_unit":"ns",
  "required_coverage_for_negative_claim":["identity.auth_success","endpoint.privilege_change"],
  "identity_policy":"validated_typed_bindings_only"
}
```

These normalized action names are illustrative, not vendor event IDs. The witness only proves a match to the declared abstraction. For a vendor event that records existing privileges rather than a privilege change, the adapter must not map it to the latter. A path match can be benign. The verifier must distinguish a missing role (unknown) from a conflicting role (fails) and maintain all distinctness constraints. Registry search and verification carry stable definition versions; exact verification cannot be a weighted score threshold.

### An ordered geometric fingerprint worth testing

For a definite-order action sequence, let $x_i$ be the one-hot vector of the normalized action at step $i$. Compute first-order counts $c=\sum_i x_i$ and the directed pair tensor

$$P=\sum_{i<j} x_i x_j^T,\qquad A=P-P^T.$$

This is a simple second-order discrete path feature related to iterated integrals and signed order information. It retains multiplicities and the direction of action pairs without using literal names. For `A,B,A` and `A,A,B`, the action counts coincide, but `(P_AB,P_BA)` is `(1,1)` and `(2,0)`. They are separable by the order feature while a histogram sees the same object. Reversing an entire sequence transposes `P` and changes the sign of its antisymmetric part. Consistent renaming of entity identities preserves normalized role-action tokens; the feature is invariant under that renaming, and under strictly order-preserving time changes when durations are not included. These are finite algebraic properties to prove and unit-test, not evidence of attack identification.

The pair tensor is not injective on all sequences; many higher-order paths can have the same counts and pair features. Deliberately search for collisions and keep them as negative controls. Time uncertainty can make an ordering ambiguous: compute a partial-order feature using only necessary pair orders, with missing-pair counts, or abstain, rather than fabricate a total order. A pair feature can be accumulated in one pass with prefix counts (fixed vocabulary); no exponential exact graph search is claimed. The actual motif verifier still checks time bounds, relation scopes and counts. Geometric rankings must beat edit distance and conventional indexed rules on blinded examples before we claim benefit. Do not collapse repeated failures in a count predicate simply to improve a signature.

This is the strongest transfer from SCJ and GIGI's existing PRECEDENCE philosophy: compare a behavior's structure while preserving the differences that can change the conclusion. It is a prototype direction, not a new proof of attack semantics.

**Controls:** consistent entity renaming, reordered/reversed actions, repeated actions with altered counts, same histogram with opposite order, same pair tensor with a different higher-order pattern, different identity namespace, ambiguous temporal order, missing required log, contradictory evidence, similar but benign administrative workflow, adversarial inserted benign steps. Removing the ordered or role-consistency mechanism must falsify its own planted gate. Score shortlist recall and exact verifier correctness separately.

## 9. RECONCILE: make incompatible sensor claims visible

The first use is deterministic: report mismatched hashes, contradictory source-identifiers, inconsistent interval constraints, incompatible units or conflicting identity assertions. Use exact equality or difference constraints when valid. For example, trusted calibration records state `delta_B-delta_A` is 2 +/- 0.1 s, `delta_C-delta_B` is 3 +/- 0.1 s and `delta_C-delta_A` is 9 +/- 0.1 s. The first two imply 5 +/- 0.2 s, disjoint from the third. Exact infeasibility can be attributed to the conflicting set of constraints, but not automatically to which clock/reference is wrong. A deletion-minimal inconsistent set is a useful optional explanation, not necessarily the globally smallest or only one.

### A genuinely useful geometric extension: a typed observation sheaf

Each sensor has its own measurements and coordinate conventions. Let $x_v$ be a vector of compatible latent or reported quantities at source vertex $v$; for overlap edge $e=(u,v)$ let $R_{u,e}$ and $R_{v,e}$ be explicit validated maps into a shared vector space (units and time scope included). The consistency residual is

$$d_e(x)=R_{u,e}x_u-R_{v,e}x_v,\qquad \mathcal E(x)=\sum_e\|d_e(x)\|_{W_e}^2.$$

Here weights are declared precision/quality weights, positive semidefinite, not learned trust labels. With fixed observed components and declared linear maps this gives an anchored least-squares problem with sheaf Laplacian $L=D^T W D$, where $D$ stacks the restrictions. This generalizes GIGI's existing scalar restriction solver to rectangular, typed overlap maps. [Hansen and Ghrist's spectral sheaf theory](https://arxiv.org/abs/1808.01513) supplies the established mathematical framework. Use the exact compatibility layer first, numerical residuals for localization second. Nullspaces and unanchored components are reported as underdetermination; never silently regularize a singular component and call it evidence. An optional robust residual estimator is a separate diagnostic, not an override of trusted exact constraints.

For an IR example, multiple logs may give counts or transfer sizes expressed in different units, at different network stages and during different windows. Only overlap with verified equivalent definitions may be equated. A firewall's payload count may not equal an endpoint's total bytes; do not fit a fictional equality. For clock offsets the interval solver is the authority; a least-squares offset fit can be useful visually but cannot make incompatible intervals compatible. Return residual contribution per overlap, source/constraint IDs, alternative plausible explanations, rank/nullspace and coverage. Do not rank a source as malicious simply because it participates in a high residual. Multiple sources re-exporting the same underlying record are not independent corroboration.

Proposed `POST /v1/cases/{case}/reconcile` receives typed comparison definitions, selected observations, anchors, explicit uncertainty and snapshot. Return exact conflict sets, independent consistency residuals and unidentifiable quantities. Any fitted value is labeled hypothetical and stored in a different namespace; do not write it into the original record. A learned conversion/restriction needs held-out validation before deployment.

**Research test:** construct seeded compatible and incompatible multi-source observations with planted conversions, missing anchors, rotated/scaled coordinates and a conflicting edge. Compare exact constraint check, ordinary weighted graph least squares and typed sheaf residual. Measure localization at fixed review budget, false cross-type matches, sensitivity to missing coverage and exact invariance under reversible representation changes (when metrics/maps transform consistently). The proposed advantage is ability to express heterogeneous overlap maps, not a guaranteed superiority of sheaf geometry.

For the linear diagnostic, partition the variables into pinned observations $x_o$ and remaining variables $x_m$. If the weighted operator is $L=D^TWD$, the stationarity equation on free variables is $L_{mm}x_m=-L_{mo}x_o$. A unique unconstrained minimizer requires $L_{mm}$ positive definite on the free space (equivalently the weighted free residual map has full column rank). In general return a minimizer family/nullspace or underdetermined status; do not assign an artificial inverse confidence. When applying a nonsingular coordinate change $x'_v=S_v x_v$, use corresponding maps $R'_{v,e}=R_{v,e}S_v^{-1}$, so the residual is unchanged in the same edge coordinates. If the edge coordinates also change by $T_e$, use $R'_{v,e}=T_e R_{v,e}S_v^{-1}$ and $W'_e=T_e^{-T}W_eT_e^{-1}$. Then each squared weighted residual and total energy is invariant. This is the precise representation test; do not assert it when a conversion is lossy or unknown. Provide rank, condition estimates and residual units. A numerical near-zero residual is not an exact compatibility certificate.

## 10. REGIME: chronological change rather than sorted-value gaps

Use actual observation time and explicit verified exposure. Build chronological sequences of per-cohort counts/rates, distributions or joint relationship residuals. Start with transparent two-window differences and cumulative-sum/Page-style change detection on predeclared alternative/scale parameters; compare to a robust sliding-window baseline. Where data are asynchronous, use exposure-weighted fixed-duration bins or event-time comparisons, and disclose the bin choice. Evaluate at several registered scales with appropriate review-budget/error accounting rather than choosing the most dramatic result after seeing the incident.

An interval across a collection hole, severe time ambiguity, changed parser schema, or insufficient history cannot produce a definite regime boundary. Return candidate change intervals in UTC, pre/post exposure and sample size, what changed, relevant records and alternatives (e.g. scheduled patching or a collector replacement). Test against slow drift, scheduled workload, abrupt shifts, sensor outages and entirely shuffled timestamps with the same marginal distribution. Never interpret this as a recovered real-world attack start time. `EPISODIC` remains a value-space gap diagnostic and need not be changed.

As one reference score, for a count $n_j$ in the verified-exposure interval $E_j$ and fixed candidate rates $\lambda_0,\lambda_1>0$, a Poisson log-likelihood-ratio increment is $\ell_j=n_j\log(\lambda_1/\lambda_0)-E_j(\lambda_1-\lambda_0)$. Define a one-sided statistic $C_j=\max(0,C_{j-1}+\ell_j)$, with predeclared threshold and reset rule; use this as a baseline/change score only under the stated count/coverage conditions. Exposure gaps split or abstain rather than inserting a zero count. Real count data can be overdispersed and dependent; verify the false-alarm/delay behavior empirically, do not assert an average run length from an IID Poisson null without checking its assumptions. The worked model contrasts sustained change and alternating bursts with identical histograms.

### 10.1 Vulnerability context is a join, not an anomaly score

Keep an independent public advisory/catalog revision with original source URL, ingestion time, catalog hash and record version, for example the [official CISA KEV data mirror](https://github.com/cisagov/kev-data). Join by exact CVE identifier to asset-inventory observations with scan/advisory provenance and timestamp. Do not infer applicability by fuzzy product names, generic version string ordering, ranking or presence in KEV. A catalog supplies global known-exploitation context, not local exploit evidence. An explicit vendor/product/build/configuration match with validated version comparison may establish applicability under a specified advisory; no match or unknown configuration remains unresolved, not safe. Exposure and local observed exploit behavior are separate fields. Preserve vendor advisory revision and the as-of inventory/catalog epochs; an updated advisory can change a derived assessment but never the original evidence.

Defer broad automated vendor range matching until the actual engagement data formats and authoritative advisory feeds are known. Classical authorized inventory and existing scanners remain the source of candidate CVEs. No scanning, external uploading of asset inventories, exploit execution or automatic remediation is proposed by this design.

## 11. Engineering registration and acceptance plan

No experiments have been registered or run under this draft. A signed engagement and explicit go-ahead are prerequisite to registering or implementing any of these steps. Register the following before implementation tests, including exact fixture versions, metric definitions and held-out splits. Keep the current offline IR toolkit as a conventional comparator and fail-closed fallback. Do not spend additional engineering budget or invoke external research runs to preempt this gate.

### P0: evidence, VISIBILITY and TRACE

- Rust pure library kernels for integer difference constraints, typed edges and deterministic bounded traversal. Independently compare against a small exhaustive timeline solver on integral finite domains; generate contradictory and ambiguous cases. Gate: zero incorrect definite-order/infeasibility claims on all finite labeled fixtures, zero unknowns mislabeled negative, exact reference membership, and zero cross-case records in access tests. Cover checked overflow, infinite bounds, cycles, empty inputs, missing time zones, source clock resets and ties.
- Immutable case manifests, bitemporal cutoff, deterministic dedup/conflict handling and append-only revision receipts. Mutation tests: change a source hash, normalized field, scope or cutoff; old derived file/model cannot silently survive. Replaying same snapshot and request yields same IDs and verdicts regardless of input ordering, process restart and storage iteration. Authorize case access before cache lookup; prove same-named cases in separate tenants cannot alias.
- Verify REST on an isolated live engine, not a parser-only or `status:ok` stub: exact planted path, witness IDs, impossible path, unresolved capped search and conflicting sources. GQL only after matching the REST result and refusal contracts. Test actual binary identity and scratch lifecycle.

### P1: prepared baseline and motif discovery

- Create frozen baseline artifacts and a separate chronological calibration set. Validate one-field and joint anomalies, missing values, poisoning, duplicate records, late arrivals, stationary heavy-tailed data and maintenance windows. Compare ordinary robust scores/rules, existing retrospective SCAN and proposed prepared SCAN at matched features and held-out review budget.
- Implement exact typed temporal motifs and ordinary edit-distance shortlist as reference. Add the ordered pair feature as an independent ranker; compare it against a histogram-only ablation and conventional alignment. Implement exact verifier separately; candidate limits never alter logical truth. Score discovery recall@k separately from conditional verifier correctness and end-to-end recall. Keep repeated witness variants grouped by underlying incident/episode, not padded by equivalent paths.
- A proposed utility target, to be frozen before the blind tests: at a fixed review budget of 20 case-episodes per test shift (or another explicitly justified equal budget), aim for at least 10 percentage points additional planted-episode recall on two held-out motif families versus the best conventional comparator, with no loss of required deterministic detections. Record precision where labels support it, false leads per source-hour, recall by mechanism, time-to-first-reviewable-lead, cost and abstention. Multiple seeds, confidence intervals and family-level counts; if the gain is absent, keep the conventional method. The numerical target is a research gate, not a prospect performance claim.

### P2: typed reconciliation, chronology and scale

- Exact compatibility checks first; sheaf diagnostic follows only once maps/units are explicit. Test anchor removal, rank defects, wrong conversions, correlated duplicate sensors and mutually inconsistent cycles; never manufacture missing observations. Compare attribution of residuals to ordinary least squares and exact conflict-set detection.
- Temporal REGIME tests use chronology, known exposure and independently labeled shift times. Report detection delay, false changes on stable/periodic traces, and abstention on collection outages; do not test the same sequence after fitting a threshold to its change location.
- Start with disclosed synthetic cases; later use approved public, non-client datasets such as [CMU SEI's CERT Insider Threat Test Dataset](https://www.sei.cmu.edu/library/insider-threat-test-dataset/) and [LANL multi-source cyber events](https://csr.lanl.gov/data/cyber1/) if terms and access permit. Split by time, scenario, actor and environment as appropriate, not random overlapping windows; neither represents hospital traffic and red-team annotations are not exhaustive labels of all malicious activity. A private hospital-like synthetic stream must contain scheduled backups, maintenance, service accounts, NAT, clinical devices that should not be disrupted, export overlap, clock offsets, partial telemetry and clean negative shifts. No real patient data in development or evaluation.
- Scale gates: measure ingestion and query latency/memory on frozen 10k, 100k, 1M synthetic record corpora, high-cardinality and adversarial fan-out. Results and resource clamps must remain honest: budget exhaustion returns incomplete, no silent truncation. Do not extrapolate from small local feasibility or smoke checks.
- Deployment readiness separately: security review, specific authorized storage/network boundary, access and audit testing, encrypted evidence retention, privacy review, operational ownership, integration with existing SIEM/EDR and explicit approval for any action. No anomaly, metric or graph result automatically isolates an asset, disables an account, or determines a breach. Hospital clinical safety and evidence preservation belong to the authorized response workflow ([NIST SP 800-61r3](https://csrc.nist.gov/pubs/sp/800/61/r3/final)).

## 12. What I would build first for the possible engagement

First implement a small standalone TRACE/VISIBILITY reference and then the GIGI-native kernels on a dedicated research branch, keeping the current toolkit usable. The first credible deliverable would be a replayable cross-source evidence chain with explicit scope, source gaps, timestamp/identity ambiguity and alternate paths. This is useful on the first day an analyst receives incomplete exports. Next implement frozen BASELINE/SCAN AGAINST and a typed HUNT verifier, then benchmark the ordered geometry as a separate ranker. RECONCILE and REGIME follow after the source contracts are stable.

The scientific opportunity is **uncertainty-aware incident geometry**: enough structure to locate repeated behavior and contradictions across different descriptions, with a mathematical test of what each reconstruction actually preserves. The established methods here are temporal constraints, graph traversal, conditional anomaly statistics, ordered pair features and cellular-sheaf consistency. The proposed contribution is their integration with a versioned evidence and refusal contract in GIGI and a falsifiable comparison to ordinary incident-response methods. Do not claim a novel mathematical theorem, or a geometric accuracy improvement, before that work exists.
