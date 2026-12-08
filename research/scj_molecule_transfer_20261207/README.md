# Shadow Clone Jutsu: what transfers to molecule ranking?

7 December 2026

**The useful transfer is a structured, context-aware evidence fingerprint followed
by an explicit consistency check. The inspected checkout does not contain a
finished learned manifold ranker or chemical solver that we can simply plug in.**

This review follows actual implementation paths, not the security claims in the
paper or README. SCJ was inspected at HEAD
`2311ffb3e64712a437026cd17229e41b517d0247`, including its existing uncommitted
working-tree changes. No SCJ implementation was changed. No security hunt,
network service, molecular measurement, encoder cache, saved metric weights,
or fresh holdout measurements were accessed. CASMI comparisons below use source
and previously saved aggregate results. The only executed checks used invented
inputs. This folder contains review artifacts, not a new ranking experiment.

SCJ root: `C:/Users/nurdm/OneDrive/Documents/shadow_clone_jutsu`.
CASMI root: `C:/Users/nurdm/OneDrive/Documents/voracity-casmi26`.
GIGI root: `C:/Users/nurdm/OneDrive/Documents/gigi`.
Line pointers refer to these inspected working-tree files, not necessarily their
committed versions.

## What the actual code does

| Path and anchor | Implemented mechanism | What can transfer |
|---|---|---|
| SCJ `scj-hunt/src/features.rs:82` | Regex features are extracted within specific argument scopes, rather than only whole-function bags of words. | Keep the spectrum, precursor interpretation and measurement context attached to a chemical observation. |
| SCJ `scj-hunt/src/features.rs:122` | Two-pass composition: raw match AND required-present bits AND no required-absent bits. It can incorporate graph-derived extras. | Construct named relational evidence before compressing it into a ranking score. |
| SCJ `scj-hunt/src/ingest.rs:129` | Forward BFS supplies source-reachability context before feature composition. | A proposed fragment relationship should carry a concrete candidate-specific path witness. |
| SCJ `scj-hunt/src/score.rs:10`, `query.rs:127` | Configured weighted risk score, clipping, filtering and sorting. | An interpretable feature baseline; this route is not a trained Riemannian nearest-neighbor ranker. |
| SCJ `scj/hunt/reachability_gate.py:370` | Combines a diffusion threshold with a directed backward path witness; reports missing/unknown graph states. | Separate similarity from structural applicability. A high resemblance score does not supply a missing witness. |
| SCJ `scj/gasm/provenance.py:156` | Bounded reverse-graph BFS constructs the path witness. `param_flow` is empty at line193. | Concrete graph provenance is useful, but graph reachability alone is not execution semantics or chemical kinetics. |
| SCJ `scj-hunt/src/gigi.rs:857` | Real HUNT v2 HTTP client exposing sat/unsat/near_miss and explanations. | A structured query/diagnostic interface. |
| GIGI `src/parser.rs:10160` | HUNT v2 evaluates predicates over stored records; the satisfied branch evaluates a WEIGHT expression and sorts. | Honest rule evaluation and reasons. This is not a molecular latent-variable solver. |
| SCJ `scj-hunt/src/gigi.rs:724` | WISH client is explicitly documented as a 2D toy-manifold boundary-value interface. | A numerical capability, not evidence of a trained chemical distance. |

I did not locate a dedicated synchronous/asynchronous fingerprint model in the
inspected paths. The concrete concepts present are **sources, sinks, scoped
patterns and reachability**. That may be the mechanism the earlier description
was referring to; this review does not assume that interpretation is certain.

## Prototype parts should not be mistaken for a trained system

The Python embedding route differs from the current Rust pattern route:

- `scj/embeddings.py:133` uses a random token projection;
  `:181` initializes random GraphSAGE weights; `:313` initializes a random matrix
  called PCA. Comments describe weights that would be learned or fitted.
- `scj/geodesic/metric.py:48` initializes a near-identity random metric network;
  `:75` forms a positive-definite tensor through a Cholesky factor. The reviewed
  paths did not reveal a metric-fitting method or training caller.
- `metric.py:107` integrates metric length along the straight segment between
  points. It does not optimize over paths to find a shortest geodesic.
- `scj/geodesic/cache.py:147` uses centered SVD and quantized buckets; empty
  buckets can cause a full scan at `:217`. Cache serialization at `:241` does not
  persist the metric weights; `:262` constructs a default metric unless supplied.
  This is not a ready-to-reuse reproducible learned-distance pipeline.

The geometric formula itself is a reasonable parameterization:

\[
G(x)=L(x)L(x)^\top,\qquad
\ell(\gamma)=\int_0^1\sqrt{\dot\gamma(t)^\top G(\gamma(t))\dot\gamma(t)}\,dt.
\]

A metric needs evidence determining its weights and a tested numerical
implementation. Calling the tensor Riemannian does not identify which chemical
differences should matter. A fixed positive-definite matrix is already a valid
flat metric and gives a useful simpler comparator.

SCJ also has a genuine graph fingerprint interface in
`scj/gasm/heat_kernel.py:335`:

\[
h_i=[(e^{-t_1L})_{ii},\ldots,(e^{-t_mL})_{ii}].
\]

It compares these heat-kernel signatures by cosine at `:377`. This is a
multiscale descriptor of the supplied graph. Its chemistry value would depend
on graph construction, labels and conditioning. The symmetric call-graph route
(`scj/gasm/laplacian.py:85`) also cannot substitute for directed causal evidence.
A topology-only signature should be an ablation to test, not a replacement for
fragment identity, mass, charge and measurement context. No HKS chemistry
benchmark was run here.

## Two executed checks

[probe.py](probe.py) imports only the necessary SCJ modules, bypasses package
initialization and forces the metric's NumPy fallback. It reads no corpora.
The source hashes and outputs are in [probe-results.json](probe-results.json).

1. **The Python SPES verifier is a call-name heuristic.** Its own implementation
   says this at `scj/spes.py:123`; matching at `:238` accepts names or substrings.
   Opposite supplied P-code descriptions, “guard before use” and “use before
   guard,” both return `match`. Reversed call order still matches, and
   `not_validate_size_actually` alone also matches. No new reference invariant
   returns `inconclusive`. The `pcode_ops` argument is not used in this path.
   This is not evidence of ordering or SMT verification.
2. **The metric prototype has a nonzero self-distance.** For the identical
   synthetic zero vector, the implementation returns approximately 0.001 with 10
   integration steps and 0.002 with 20. `metric.py:134` floors each squared
   increment at 1e-8 before taking its square root. This must be fixed before
   treating this routine as a distance. It does not diagnose the current Rust
   pattern-ranking route, which does not use this metric.

In addition, the Python pipeline computes PSI with `spes_score=0`
(`scj/pipeline.py:297`), attaches parity later (`:364`), and the final ranker
orders `(sri, usl, psi_prime)` (`scj/scoring.py:411`). The inspected path therefore
does not establish that its verifier changes the final ranking.

These findings are limited implementation checks. They do not re-review SCJ's
reported security findings or imply that its useful pattern machinery fails.

## Why a solver alone will not fix our CASMI result

The submitted B0 already compares frozen encoder fingerprints with candidate
fingerprints, then compresses them into a few evidence scores:
GIGI `research/casmi_submission_readiness_20261207/baseline-v1/inference_adapter.py:225`
and `baseline_head.py:61`. It also uses fragment coverage. Renaming this process
as fingerprint search would not add information.

The fragment work already includes a stronger optimizer. CASMI
`casmi/fragment_score.py:58` scores an assignment A as

\[
S(A)=\sum_{v\in A}w_{p(v)}(1-\lambda\rho_v^2)
-\kappa\sum_{v\in A}w_{p(v)}
\mathbf1[\text{nonroot with no selected parent}],
\]

with at most one explanation per peak. `casmi/f2_fragment_oracle.py:10` solves
this same objective by MILP, checks its incumbent and records the optimality
bound. The saved F3 result has 451,872 graph certificates
(`research/fragment_f3_20261207/RESULTS.md:94`). Its opened-development MRR was:

| Method | MRR@25 |
|---|---:|
| Strong baseline | 0.855371 |
| Rich greedy | 0.864697 |
| Rich Voracity | 0.863511 |
| Rich MILP | 0.864902 |
| Parent links removed | 0.864839 |

These are previously computed development results, not new scores or forecasts
of the 0.295 competition result. MILP minus no-links was 0.000063 with interval
[-0.002869, +0.003066]. Voracity minus greedy had interval [-0.003512, +0.001243].
Neither establishes an edge-specific or Voracity ranking advantage.

Our newest six partial-spectrum graphs had no parent edges. For such a graph,
the parent penalty is fixed per chosen node and the objective separates by peak:
there is no joint interaction for a more powerful search to exploit. That is
not a statement about all real graphs: a prior independent sample found parent
edges in 19 of 32 graphs. The broad MILP comparison is the stronger evidence that
the current objective's optimum is not the main missing ingredient.

F3 also already computes root reachability, parent support and shortest rooted
depth (`research/fragment_f3_20261207/features.py:33`), then summarizes per-spectrum
features into means, SDs and collision-energy slopes (`:130`). We should not
repackage these same aggregates as a new representation and claim progress.

## The adaptation worth designing

The missing object to examine is a **candidate-conditioned joint evidence
fingerprint**. Instead of only asking how much intensity a candidate explains,
keep a record of which candidate fragment hypothesis explains which peak, its
parent/neutral-loss hypotheses, which spectrum supplied it, its adduct/polarity,
collision-energy context and the availability of each measurement.

For example, two candidates can explain the same amount of intensity. Their
evidence may differ in whether the explanations belong to one compatible
fragmentation family across observations, or require changing incompatible
interpretations between observations. The representation must distinguish
those situations before any distance or optimizer can exploit them. This is a
hypothesis about a useful representation, not a result shown by this review.

Three aspects of the SCJ architecture transfer:

1. **Scope before comparison.** A relation is meaningful under particular
   measurement conditions. Preserve the entire fixed observation universe and
   masks from the compatibility ledger. Do not improve a score by discarding
   inconvenient measurements.
2. **A witness before a claim.** Store the candidate-specific explanation for a
   relation. A generated possible fragmentation path is model support, not an
   observed sequence of reaction events. Collision energy is a condition, not
   elapsed time. An unobserved parent peak is not automatically a contradiction.
3. **Calibration before geometry.** Give a simple ranking model the new
   fingerprint first. Then compare standardized Euclidean distance, a regularized
   fixed Mahalanobis metric and any learned local metric on the same inputs,
   using training-fold fitting only. Geometry must earn its additional
   complexity by better held-out-development ranking.

A fixed metric comparator would use

\[
d_M(u,v)^2=(u-v)^\top M(u-v),\quad M\succ0,
\]

where u and v are compatible, consistently defined evidence coordinates. This
requires a declared comparison target, such as training-only reference evidence
profiles or model-predicted profiles. Molecule bits and observed peak vectors
cannot simply be subtracted because both are called fingerprints. Missing
coordinates also cannot be silently filled with zero or dropped independently
for each candidate. The present conservative interval accounting remains the
default until a calibrated missing-observation model is specified.

SCJ's Boolean composition should **not** be copied literally:
`scj-hunt/src/features.rs:127` treats an absent field as false, so a
`requires_absent` condition can pass on missing data. Chemistry must retain the
existing measured/contradicted/unmeasured distinctions. A timeout or exhausted
search budget also is not a chemical impossibility certificate.

## What would distinguish this from another search-only experiment

Before ranking, construct an equal-coverage pair of fixtures with different
joint relationships. The proposed fingerprint must distinguish them. Removing
or scrambling only those relationships must erase that distinction, while
identity-preserving graph relabeling must leave it intact. A missing observation
must not satisfy a negative predicate or create a strict preference. Any copied
metric must pass self-distance, symmetry and numerical stability checks.

On opened development data, first check whether these relationship-specific
coordinates improve ranking over B0 plus existing rich coverage. Use the same
candidate list, masks, training folds and tuning allowance for every comparator;
include a relationship-scrambled ablation. Only after such a representation
effect is visible should greedy, Voracity and MILP compete on the same new
objective and graphs. This separates better evidence from better search.

The recommendation is to borrow SCJ's **scoped relationships and witnesses**, not
its security-specific weights or prototype distance implementation. Fixing those
prototype limitations would be separate SCJ work; no such edits were made here.
No new molecular experiment or Kaggle submission was run. The fresh holdout
remains sealed.

## Reproduce the implementation probes

From this folder, with the existing CASMI numerical environment:

```powershell
$py = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
& $py -B probe.py
```

Default execution prints results without writing any files. `--output NEW_PATH`
saves another receipt and refuses an existing destination. `--scj PATH` selects
a different checkout; compare the emitted source hashes before interpreting a
changed result. No live GIGI endpoint or security corpus is required.
