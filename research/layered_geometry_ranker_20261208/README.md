# Condition-aware ranking on complete layered fingerprints

Bee Rosa Davis — 8 December 2026

This experiment asks whether a molecule ranker learns useful evidence when it
receives each candidate's full supplied network of peak explanations and
relationships, instead of one optimized score or a small set of summaries.
Greedy, Voracity and a certified MILP reference receive the same evidence. Their
assignments are optional channels in the same learned architecture.

The condition adapter, graph representation, search-budget repair and training
controls are implemented. The corrected conventional baselines have been fitted
and independently replayed. **Training was stopped at Bee's request after 14 of
25 method/fold results completed.** The matched interim audit does not establish
a Voracity ranking advantage. All training and monitoring jobs have stopped;
the remaining fits have not been silently counted as completed.

This is a **local Python/PyTorch/SciPy prototype in the GIGI research repository**.
It does not execute through a native GIGI engine or establish a GIGI deployment.
The earlier **0.295 Kaggle submission is a different frozen inference artifact**;
it is not the score of this model. Local development MRR cannot be substituted
for a competition score or converted into a leaderboard forecast.

## Scope and the problem being repaired

The preceding pipeline optimized full layered assignments but then fed the
ranker a scalar derived from those assignments. A better assignment could leave
that scalar, the candidate order, or the true candidate's rank effectively
unchanged. Separately, the greedy initialization could consume Voracity's entire
search budget, leaving no work for its relationship-based refinement. Encoder
views also mixed acquisition conditions and averaged mixed collision energies.

This folder separates those issues:

1. Correct acquisition handling and fit its own matched baseline.
2. Pass every supplied explanation alternative, measured peak, condition layer
   and relationship to a learned graph model before making a scalar.
3. Reserve actual work for Voracity refinement under the same total proposal cap.
4. Measure score movement, order movement and true-rank movement separately.
5. Keep a zero-correction option, strong conventional references and destructive
   mechanism tests so that an inert path cannot be mistaken for useful geometry.

The old experiments, their sources and their receipts remain separate. This is
an amended development study, not a retrospective rewrite of their results.

```mermaid
flowchart LR
    S[Opened spectra and acquisition conditions] --> E[Frozen FPNet]
    E --> B[Condition-safe eight-score baseline]
    B --> R[Baseline plus common38 head]
    H[Archived common38 candidate features] --> R
    S --> G[Complete supplied explanation factor graph]
    C[Candidate fragment catalog] --> G
    G --> A[Greedy / Voracity / MILP assignments]
    G --> N[Typed graph network with learned metric]
    A --> M[Selected and known-selection channels]
    M --> N
    N --> P[Learned graph correction]
    R --> F[Full-candidate listwise ranking score]
    P --> F
```

The graph network and common38 head are fitted together on each training fold;
FPNet stays frozen. This diagram describes local Python/PyTorch computation.
No arrow calls a native GIGI server. The selection-blind control masks the
assignment channels, and the unlinked control additionally removes typed
relationships from the graph-network input.

## Admitted data and the sealed holdout

The only admitted observations are the **already opened 1,280 development
identities**, with the unchanged **165,444 candidate entries**. Query order,
candidate order and candidate identities come from the frozen development
`groups.json`; candidates are not filtered after looking at their labels.

The fresh reservation is read only as an identity-exclusion list. Its spectra,
encoder outputs and answers are prohibited inputs. Original five outer folds
and each fold's inner training/validation identities remain unchanged. Because
this cohort has been repeatedly examined during development, even outer-fold
results here remain development evidence rather than an untouched discovery
test.

The layered graph source is the archived common-spectrum bank from
`../fragment_f3_20261207`, with joint-factor semantics from
`../layered_joint_ranking_20261207`. It retains that bank's supported chemistry,
peak preprocessing and acquisition scope. This rebuild does not recover source
peaks that were previously discarded, add new candidate molecules or expand the
fragment catalog. In particular, the graph bank supports the existing
unit-charge `[M+H]+` and `[M-H]-` scope; the condition-safe FPNet stage can validate
other adducts known to its public helper without inventing graphs for them.

## Condition-safe frozen encoder

[condition_views.py](condition_views.py) retains the original first-eight source
rows per literal ion mode and the original FPNet checkpoint. It validates known
adduct/polarity and, when recorded, explicit charge. Contradictory fields are
flagged and excluded instead of guessing which is correct.

Replicate merging requires identical known adduct, charge, polarity, instrument,
source and exact scalar collision energy. All precursors within a cluster must
also satisfy a complete-cluster 10 ppm spread. Mixed-energy or missing-energy
records stay individual views. Their scalar energy is explicitly unavailable to
FPNet; their raw exposure vectors remain available to the graph model. Known
zero energy is distinct from missing energy. Two unknown condition labels do
not establish compatible conditions.

| Condition stage | Executed count |
|---|---:|
| Originally selected spectra | 8,074 |
| Retained valid individual spectra | 8,066 |
| Excluded polarity/adduct contradictions | 8 |
| Compatible replicate merges | 325, combining 668 rows |
| Freshly encoded views | 8,391 |
| Known / mixed / missing energies among valid singles | 5,156 / 1,958 / 952 |
| Queries without valid singles | 2; both already have zero candidates |

The pooled fingerprint channel uses merged replicates plus unmerged singles;
it does not double-count a replicate cluster. Individual-view features still
use all valid singles. Candidate features preserve the original eight formulas
and full candidate universe. `condition-features.npz` contains raw and
within-query standardized eight-column features, the pooled baseline score,
candidate lengths and an explicit query availability mask.

Cache reuse binds the checkpoint, public helper sources, bit ordering, admitted
source bytes, ordered view plan, condition records and actual output arrays.
The complete condition diagnostics independently replay every real merge and
retained/rejected partition from the opened source metadata. Details, timings,
exact removed row IDs and pins are in [condition_report.md](condition_report.md).

## The representation and its mathematics

For query \(q\) and candidate molecule \(c\), let \(G_{qc}\) be the supplied
ragged factor graph. Its nodes are **alternative explanations of measured
peaks**, rather than one selected explanation per peak. The graph also contains
every prepared measured peak, including peaks with no explanation.

| Tensor family | Information retained |
|---|---|
| Explanation nodes | Normalized peak weight, signed normalized mass residual, root indicator, measured m/z, precursor-minus-peak mass, measured-mass mask, H shift in −2…2. |
| Peak nodes | Weight, measured m/z, known mask, and acquisition-layer membership. |
| Condition layers | Known scalar energy, energy-known mask, polarity, charge, condition completeness, mixed-energy mask; separate adduct/instrument/source categories. |
| Raw energy sets | Every valid recorded exposure and its layer index; repeated exposures retain their count. |
| Typed factors | Within-spectrum parent support, cross-spectrum fragment identity, ordered-energy parent/child support. |
| Factor incidence | Node membership on each semantic side and positive incidence weights; no dense clique expansion. |
| Optional assignment | Selected flag plus an independent known/unknown flag for each explanation. |

Candidate IDs, answer flags, query IDs and arbitrary enumeration indices are not
trainable features. Fragment token indices define relationships within a
candidate; they are not trainable identity embeddings. Condition vocabularies
are label-blind metadata from the opened cohort, rather than separately inferred
vocabularies for each outer fold.

### Energy, relation messages and the learned metric

Each raw exposure \(e\) is normalized by 100 and mapped through a nonlinear
encoder of \((e,e^2)\) before aggregation. The layer receives the mean, second
moment and log-count of these encoded exposures. Equal scalar means therefore
need not erase distinct mixed-energy sets. This is a finite set representation,
not a claim that every possible energy multiset has a unique embedding.

At a factor incidence, both semantic sides supply weighted mean hidden states
and incidence masses. A learned message receives those states, relation type,
side/direction code, fixed factor coefficient and measured energy-gap metadata.
Parent and energy factors are directed; identity factors are side-symmetric.

A learned positive-definite quadratic form gates each relation message. For a
free matrix \(R\),

\[
L=\operatorname{tril}(R,-1)+
\operatorname{diag}(\operatorname{softplus}(\operatorname{diag}R)+0.1),
\qquad M=LL^\top,
\qquad a(d)=\exp[-\tfrac12\min(d^\top M d,50)].
\]

The descriptor \(d\) contains mass-residual contrast, known measured-mass
contrast, known absolute energy separation and peak-weight contrast. Missing
measurements are explicitly masked. This is a learned local metric on declared
descriptors, **not a validated Riemannian distance between molecules**.

Two message-passing rounds update explanation states using relationships, peak
alternatives and condition states. Peak states aggregate all alternatives;
layers aggregate their measured peaks and explanations. Mean and attention
readouts across layers finally produce a candidate scalar. The declared model
uses hidden width 16 and two rounds. Full input retention does not make this
finite pooled representation injective: distinct graphs may still collapse to
the same embedding, and long-range dependencies may require more than two rounds.

### The complete candidate score

The trained score is

\[
s_{qc}=b^{\mathrm{OOF}}_{qc}
 + \left(x^{38}_{qc}/\sigma\right)^\top\theta
 + g_\phi(G_{qc},z^{(m)}_{qc}),
\]

where \(b^{\mathrm{OOF}}\) is the corrected eight-score baseline offset,
\(x^{38}\) is the common 38-column conventional comparator,
\(\sigma\) is fitted on permitted training queries only, and \(z^{(m)}\) is
the chosen method's assignment/knowledge channel. The common head and graph
parameters are trained jointly. The common head's fitted training predictions
are **not** passed off as out-of-fold offsets; only B0's training offsets are
cross-fitted.

The last graph readout is initialized to zero, preserving the fitted common38
head at epoch zero. A query with no supplied graph receives zero graph
correction. An unavailable assignment is unknown, not an observed all-false
assignment; the full graph remains available in that case.

The old objective is no longer the graph model's single input, but its fixed
factor coefficients and solver assignments still carry modeling choices.
FPNet enters through the baseline features, not as an additional raw latent
tensor inside the graph module. See [model_report.md](model_report.md) and the
independent [model_review.md](model_review.md).

## Search comparison and work accounting

The discrete assignment objective is unchanged. With peak-normalized weights
\(w_i\), mass residuals \(\rho_i\), a binary assignment \(z_i\), and one
selected explanation at most per measured peak, it combines unary coverage and
mass fit with nonnegative two-sided factor support:

\[
J(z)=\sum_i u_i z_i+
\sum_f \alpha_f\min\!\left(
\sum_{i\in L_f}v_{fi}z_i,
\sum_{j\in R_f}v_{fj}z_j\right).
\]

The inherited unary contains the missing-parent penalty; factors restore
support when compatible explanations are jointly present. No parameter in this
objective is retuned from the new ranking results.

For \(N\) supplied spectrum layers, the precise unary is
\(u_i=(w_i/N)[1-0.5\rho_i^2-0.5(1-\mathrm{root}_i)]\).
A within-parent factor has coefficient \(0.5w_i/N\), child incidence one and
unit incidence for each permitted parent. Cross-layer identity factors have
coefficient \(0.25/P\), where \(P\) counts all comparable measured layer pairs;
their incidence values are peak weights. Ordered-energy factors similarly use
\(0.25/Q\), with \(Q\) the number of eligible known, unequal-energy layer pairs.
These denominators depend on measured layer conditions, not on how many
explanations a particular candidate generates. No corresponding factor is
created when its required pair count is zero.

Greedy has the full **100,000-proposal cap**. Voracity receives the same total
cap but reserves at most half for its greedy seed; the remaining work is split
between singleton and linked-pair refinement. It alternates refinement sweeps,
preventing singleton improvements from starving the pair stage. Unused seed
work can become refinement work. Each proposal is charged, with independent
delta-call accounting and separate affected-factor counts.

Voracity retains its own budgeted incumbent. It does not receive an uncharged
full-budget greedy solution and is not guaranteed to dominate that solution.
Equal proposal caps are not equal runtime: proposals can touch different
numbers of factors. Dense objective verification and packing overhead are
reported separately from proposal counts.

Archived MILP assignments are reused only when the exact rebuilt problem hash
matches, the certificate is present and the assignment score replays. An
uncertified or unavailable assignment is not labeled optimal. Its availability
mask is shared across G/V/M within a query. The MILP is an assignment-quality
reference, not a claim of budget-matched speed or optimal molecule ranking.

The real diagnostic at query 9/candidate 4 now executes 50,000 seed, 25,000
singleton and 25,000 pair evaluations. Its score still remains 0.402152285,
below the diagnostic MILP optimum 0.845258650. This proves that starvation was
repaired without pretending the repair solves every search trap. Two other
opened witnesses improve to the diagnostic optimum. The full ledger and
limitations are in [budget_report.md](budget_report.md).

## Training, fairness and evaluation

All graph variants share the full candidate universe, offsets, common38 head,
architecture, initialization seed, learning rate and checkpoint-selection rule.
The variants are:

- `greedy`, `voracity`, `milp`: identical graph, with their own explicit
  assignment channels where all are available.
- `selection_blind`: identical full graph, with all assignment channels unknown.
- `unlinked`: the same peak/alternative/layer tensors and the same unknown
  assignment channels as `selection_blind`, with relationships removed.

The last comparison isolates the added explicit relationship path with identical
common38 inputs, offsets and initialization; its coefficients are subsequently
trained separately in each arm. Common38 itself includes old relationship-derived summaries;
this is therefore a test of relationships **beyond that strong baseline**, not a
comparison against a system with no relational information anywhere.

A full-model gain over the fixed common38 reference can also include changes
to its jointly trained conventional head. It cannot by itself attribute a gain
to the learned metric or to Voracity. The matched selection-blind/unlinked
contrast and Voracity/greedy contrast address those narrower questions.

For each eligible training query, the loss uses every candidate:

\[
\ell_q=\log\sum_{c\in C_q}\exp s_{qc}-s_{q,c^*}.
\]

Queries whose answer is absent or which have no supervised choice cannot
contribute this loss. They are skipped during training but **remain in the
evaluation denominator**, with reciprocal rank zero when the answer is absent.
MRR@25 is the mean of \(1/r_q\) when the true candidate has rank at most 25,
and zero otherwise. Exact score ties use deterministic candidate-string order.

Large queries are chunked by graph size, not truncated. A first pass obtains all
candidate logits and the full softmax normalizer. A second deterministic pass
accumulates the exact \(p_c-1[c=c^*]\) gradient in bounded chunks. Tests compare
this with an unchunked reference and fail if each chunk is normalized separately.
An oversized individual candidate remains whole. Thus the chunk limits are not
hard upper bounds on the memory of one exceptionally large candidate.

Graph computations use float32; common-head contributions, logits and the full
softmax normalization use float64. The two passes must agree within 1e-6. The
network excludes dropout and batch normalization that would invalidate replay.
V2 additionally enables strict deterministic PyTorch execution and configures
the CUDA BLAS workspace before initialization. This addresses variable reduction
order in GPU aggregation; the replay guard remains unchanged. See the
[PyTorch reproducibility guidance](https://docs.pytorch.org/docs/2.11/notes/randomness.html)
and the installed-runtime replay receipts. Repeatability is scoped to the
recorded hardware/software; it does not promise identical results everywhere.
Prepared CPU tensors use a bounded 12 GiB LRU cache per worker; no candidates
are discarded when the cache fills. The measured run uses two independent GPU
workers on disjoint fold sets (0, 2, 4) and (1, 3), with the same numerical
protocol. A label-blind throughput check measured a 1.63-fold aggregate speedup
for two workers on one fixed graph query under v1 kernels; that is a historical
engineering measurement, not a measured v2 runtime or ranking result.

Saved `cuda_peak_bytes` values are cumulative PyTorch allocated-memory high-water
marks for each worker process, including its earlier folds and methods. They
exclude reserved memory and other processes, and are not isolated per-method
memory benchmarks.

The declared optimizer is AdamW, learning rate 3e-4 and weight decay 1e-3, with
one full-query update at a time and fixed seed 628431. Inner validation chooses
among epochs **0, 1, 2 and 4** by MRR. Zero correction wins exact ties, followed
by earlier epochs. Outer training then starts afresh and uses the selected
number of epochs. Outer answers do not select the checkpoint. The zero option
uses the independently fitted reference scores exactly.

Common38 features are centered within each query, then divided by training-only
RMS scales that weight queries equally and have a minimum of 1e-6. Those scales
remain fixed during neural training. Each epoch reshuffles queries using seed
628431 plus the epoch number. AdamW uses one parameter group, including the
common head, graph layers, biases, embeddings and metric, with default betas
(0.9, 0.999) and epsilon 1e-8. There is no gradient clipping or learning-rate
schedule. The earlier common38 ridge penalty is not retained during joint
training. Zero initialization of the final graph readout deliberately makes the
internal graph's first data-loss gradients zero. Subsequent updates propagate
through the graph; the epoch-wide gradient receipts verify this.

The primary contrast is Voracity versus corrected common38. Voracity versus
greedy addresses the additional search policy. Selection-blind versus unlinked
addresses the added relation representation conditional on common38. Report
paired molecule intervals from 2,000 bootstrap draws, seed 628431, alongside
score changes, complete/top-25 order changes, true-rank changes, better/worse
reciprocal ranks, timing and memory. The intervals describe this opened cohort.

## Results available now

The condition correction changes the data used by the baseline and changes its
rankings. It **does not improve baseline accuracy** on this cohort.

| Same five-fold opened-development evaluation | MRR@25 |
|---|---:|
| Archived B0 | 0.855370717 |
| Archived B0 plus common38, replayed without fitting | 0.864901967 |
| Corrected condition-aware B0 | 0.847214260 |
| Corrected B0 plus common38 | 0.854986319 |

Corrected B0 versus archived B0 has mean change −0.008156456, with descriptive
95% interval [−0.014952732, −0.001528949]; 53 molecules improve and 71 worsen.
Common38 adds 0.007772059 to corrected B0 [0.003679311, 0.011962323]. Corrected
B0 plus common38 differs from archived B0 by −0.000384397
[−0.007005039, 0.006233649]. All 40 saved B0 models and ten common38 heads were
independently replayed, including train-only scales and exact ranks. Details are
in [offset_report.md](offset_report.md) and `offset-validation.json`.
`archive_reference.py` separately reconstructs the stronger archived common38
reference from its frozen heads and verifies exact score digests and reciprocal
ranks. The new graph model must be compared with that historical reference as
well as its matched condition-corrected baseline; condition repair does not
justify hiding a stronger earlier result.

### Layered neural results — stopped, audited interim comparison

After inspecting interim results, Bee requested that the remaining fits stop.
This was a data-dependent early stop, not a predeclared sequential stopping
rule. The findings below are descriptive opened-development evidence, not a
completed five-fold evaluation or a forecast of the Kaggle score.

The [independent interim audit](evaluation-interim-review-v2.md) verifies all
14 completed results and 35 frozen bindings. The main comparison uses exactly
the same 768 external queries from original folds 0, 1 and 2:

| Method on the same 768 queries | MRR@25 |
|---|---:|
| Strongest archived common38 baseline | 0.858762035 |
| Corrected common38 baseline | 0.848512750 |
| Full graph with greedy assignments | 0.851144302 |
| Full graph with Voracity assignments | 0.851035795 |
| Full graph with certified MILP assignments | 0.851411952 |

Voracity minus greedy is -0.000108507: zero molecules improve reciprocal rank,
one worsens, and 767 tie. Numerical scores change for 571 queries, complete
candidate orders for 409, top-25 orders for 268, and true-candidate ranks for
three. The implementation is active; these changes rarely alter the scored
position of the correct molecule.

Voracity exceeds its corrected common38 reference by 0.002523045, with a
descriptive paired 95% interval of [-0.001617051, 0.006993712]. It trails the
strongest archived common38 reference on the identical cohort by 0.007726240.
The fixed-baseline contrast also includes refitting the conventional head and
does not isolate a graph or search mechanism.

The separate relation comparison uses only the 512 common queries from folds
0 and 1. Selection-blind full graphs score 0.855431195; the otherwise matched
unlinked arm scores 0.856188419. Their difference is -0.000757223, with
descriptive interval [-0.004338282, 0.002322049]. It does not establish a benefit
from the added relationships in this architecture. These 512-query numbers
must not be compared directly with the 768-query table above.

Completed fold 3 greedy results are retained but excluded from paired main
comparisons because its matching Voracity/MILP results are incomplete. Partial
training checkpoints are preserved and are not treated as scored models.
No full `ranking-summary.json` or 25-run final manifest has been manufactured.
The saved-artifact auditor verified 210 artifacts from the 14 completed runs;
its report is explicitly partial. Review copies and hashes are under
`review-artifacts/`; measured inputs and pretrained external assets remain
separate dependencies.

The initial `neural-run-v1` attempt stopped when fold 1's greedy outer training
exceeded the declared two-pass consistency tolerance. Its log did not record
the offending query or discrepancy, so an exact reconstruction of that failed
update is not claimed. V1 logs/checkpoints and exact source snapshots are
preserved in `local-work/failed-v1-sources` and `local-work/neural-run-v1`.
Its one completed fold is not used in the v2 comparison. V2 restarts every
method with deterministic reductions, unchanged model/folds/budgets, the same
1e-6 refusal limit, and more precise refusal diagnostics.

### Verified search and data movement

The independent [bank audit](bank-audit.md) verified all 1,280 query records,
41,612,554 explanation nodes, 28,400,899 peaks and 34,465,148 relation factors.
Graphs are available for 940 queries; common assignment evidence is available
for 862. Missing graph evidence and missing assignment evidence remain distinct.
Independent replay of final G/V/M and Voracity-seed objectives differs from the
recorded values by at most 1.11e-15.

Among 98,358 candidates with shared assignments, Voracity improves the objective
over full-budget greedy on 21,689, worsens it on 3,044 and ties on 73,625.
Assignments change for 24,781 candidates, and objective scores change in 754
queries. Voracity matches the stored MILP objective within 1e-9 on 86,159
candidates, compared with greedy's 70,378. It accepted 92,452 pair moves.
The reserved refinement path therefore executes and changes real assignments.

These are assignment-objective results, not molecule-ranking results. Voracity
uses more work overall: 1.206 billion proposals versus 1.024 billion for greedy,
and 5.188 billion factor visits versus 1.814 billion. The common limit is a
100,000-proposal cap per candidate, not equal elapsed time or equal arithmetic.
No speed advantage follows from these search results.

The separate [coverage diagnostic](coverage-diagnostic.md) asks where the
strongest archived common38 baseline's 263 top-1 errors could receive new
evidence. Of those errors, 171 have a supplied graph, 157 have shared assignment
channels, 162 have explanation nodes for the true candidate, 150 have
true-candidate relationships, and 128 have cross-spectrum relationships.
There are also 84 truth-present errors with no graph and 14 queries whose
answer is absent from the candidate list. Thus limited coverage explains part
of the opportunity gap, but a substantial cohort still has relationships that
could in principle help. Their presence does not establish that they distinguish
the true molecule from its rivals. This is a descriptive audit of the opened
cohort and fixed conventional scores, not a new filter or a tuning rule; all
1,280 queries remain in the evaluation denominator.

The first v1 trained inner checkpoint was also inspected independently on CPU,
without labels. Its internal metric and both relation-message layers changed
beyond weight decay; removing relations with assignment channels held fixed
changes all 364 candidate corrections across three inspected queries. This is
recorded in `trained-wiring-review.json`. It establishes active learned wiring,
not improved identification accuracy.

The separate `trained-wiring-review-v2.json` repeats this check on the
deterministic run, preserves the v1 receipt, and verifies nonzero metric,
relation-embedding, node-encoder and both message-pass gradients in all four
inner epochs. Every recorded v2 two-pass discrepancy is zero in that audit.
The relationship-removal comparison holds the assignment masks fixed.

## Tests that must fail when a mechanism is removed

Each control runner copies the actual source into an isolated ignored directory,
removes a specific mechanism and requires its targeted assertion to fail. The
original implementation must pass before and after. Syntax/import failures do
not count as successful mutant detection. Initial red tests and later failures
are kept in receipts/logs; the source being tested is hashed.

| Runner | Mechanisms exercised |
|---|---|
| `condition_controls.py` | Polarity/charge refusal, each merge condition, unknown conditions, exact energy handling, precursor spread, cache binding and encoder metadata propagation. |
| `budget_controls.py` | Seed and pair reserves, actual pair escape, proposal charging, incumbent preservation and greedy's full cap. |
| `tensor_controls.py` | Complete peaks/alternatives/energies, typed relationships, H shifts, signed residuals, missingness and admission/binding. |
| `model_controls.py` | Learned topology-only ordering, metric gradients, energy multisets, conditions, H shifts, missing assignments and identity symmetry. |
| `offset_controls.py` | Nested roles, array binding, corrected features, exact fallback, training-only scales and the common38 head. |
| `neural_controls.py` | Full-query softmax gradient, graph-to-score path, relation ablation, complete chunks, role separation and prepared-tensor reuse. |
| `experiment_controls.py` | Exact zero fallback, validation tie policy, nested roles, external coverage, source/census binding, resume decisions, missing-answer denominator and distinct motion counts. |

The condition suite has 18 passing tests and 11 caught source removals; budget
has 14 and six; tensor has ten and eight; offset has nine and six. The final
orchestration suite has 11 passing tests and 15 caught source removals, including
separate fold and method relabeling faults. The frozen model suite has 16 tests
and eight caught source removals; the v2 training suite has 14 and nine. The
combined discovery run passes **92 tests**, and all **63 isolated mutations**
are caught, including actual CUDA repeatability with deterministic execution
removed. Each receipt binds the source that was actually checked; the combined
source/receipt checks are recorded in `verification-v2.json`.

The separate saved-artifact auditor adds nine passing tests and two caught
source removals. It checks checkpoint keys, shapes, dtypes and finite values;
fold/epoch metadata; initial common heads; external score masks; and frozen
source/result bindings. Its final mode refuses an incomplete 25-run inventory.
These are artifact-integrity checks, distinct from the 92 frozen numerical
tests. A checkpoint hash binds the file that was saved; it does not independently
prove the history of every training update.

Independent [review_model.py](review_model.py) checks two real opened queries
without labels or fitting. Across 248 candidates, simultaneous candidate,
node, peak, layer, factor, incidence and exposure permutations change scores by
at most 5.96e-8. Removing relationships changes scores and candidate order; raw
energy and H-shift paths are also active. The first candidate of each query is
independently checked against raw source traces. These are wiring/conservation
checks, not evidence of chemical ranking accuracy.

## Reproduce on the existing local workspace

This research directory is **not a self-contained download of CASMI data or
model assets**. It depends on the already authorized local archive, public
baseline assets and earlier frozen research artifacts. Missing assets are a
prerequisite failure, not permission to substitute new data or open the holdout.

Required existing locations:

- `C:/Users/nurdm/OneDrive/Documents/voracity-casmi26`: the CASMI code, original
  fold records, sealed reservation identities and existing Python environment.
- `%LOCALAPPDATA%/DavisGeometric/voracity-casmi26`: opened `pilot-v1` spectra,
  aligned `bits-v1/development/groups.json`, public FPNet code/checkpoint and
  candidate-pool fingerprints/fragments under `baseline`.
- The sibling audit, F3 and joint-ranking research folders referenced above,
  including frozen per-query graph traces and existing MILP certificates.

Use the existing environment containing NumPy, SciPy, pandas/Parquet support,
PyTorch, Numba, RDKit and the CASMI/public-helper dependencies. GPU execution
requires its compatible CUDA PyTorch installation. CPU is supported by the
neural CLI but is expected to take longer. These commands do not install or
upgrade dependencies or submit anything to Kaggle.

The CUDA repeatability-removal gate requires a compatible GPU. A CPU-only
machine can exercise the CPU model, but cannot claim to have reproduced that
GPU control or reuse this CUDA-bound run's freeze.

```powershell
Set-Location 'C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_geometry_ranker_20261208'
$rankPython = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
$env:NUMBA_CACHE_DIR = 'C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_geometry_ranker_20261208/local-work/condition-numba-cache'
```

The following preparation commands describe a first build, before the neural
freeze is created. **Do not regenerate control receipts or baseline artifacts
before resuming an existing frozen run:** even a passing rerun can change a
receipt's bytes and correctly invalidate reuse. For a read-only test rerun use
`& $rankPython -B -m unittest discover -p 'test_*.py' -v`; for a checkpoint resume,
go directly to `rank_experiment.py` with the existing bound artifacts intact.

For a first build, run the local mechanism gates. These do not train on real data:

```powershell
& $rankPython -B condition_controls.py
& $rankPython -B budget_controls.py
& $rankPython -B tensor_controls.py
& $rankPython -B model_controls.py
& $rankPython -B offset_controls.py
& $rankPython -B neural_controls.py
& $rankPython -B experiment_controls.py
```

Prepare condition-safe views and the tensor bank, waiting for each dependent
command to finish successfully:

```powershell
& $rankPython -B condition_views.py plan
& $rankPython -B condition_views.py infer
& $rankPython -B condition_views.py features
& $rankPython -B condition_diagnostics.py
& $rankPython -B tensor_bank.py --full --workers 4
& $rankPython -B bank_audit.py
& $rankPython -B review_model.py
```

Fit and independently verify the matched conventional baselines:

```powershell
& $rankPython -B strong_offsets.py --folds 0 1 2 3 4
& $rankPython -B offset_verify.py
& $rankPython -B archive_reference.py
```

Finally run the nested neural evaluation after the complete bank and all frozen
receipts are available:

```powershell
& $rankPython -B rank_experiment.py --device cuda --max-nodes 100000 --max-incidences 250000
```

After all 25 method/fold results exist, verify and bind the saved artifacts:

```powershell
& $rankPython -B artifact_manifest.py --final
```

For an interim read-only inventory, use `--partial`. A partial inventory is not
a completed evaluation and cannot replace the final manifest.

The default is all five methods and all five folds. `--folds` and `--methods`
allow an interrupted run to resume a declared subset; they do not change the
original identities or tuning rule. Verified completed checkpoints are reused.
Inner resumes must preserve their roles, frozen validation scores and selected
epoch. Every completed or resumed artifact must retain its exact fold and method;
copying a greedy artifact into a Voracity folder is refused. Per-query tensor and
receipt hashes are checked against the immutable census, so replacing both
together cannot silently change the experiment. A modified source, input,
receipt or per-query tensor must refuse reuse.

Model/tensor and freeze files are not portable by filename alone: absolute paths
and source/array hashes are part of this local protocol. To deliberately change
the protocol or refit, preserve the completed evidence and work in a separate
research copy with a new freeze. Do not silently overwrite old measurements,
clear binding checks or revise folds after seeing their scores. Bitwise
reproduction across GPU/library versions is not asserted; actual environment,
source hashes, numerical tolerances and rank agreement must be recorded.

## Artifact map

| Artifact | Role |
|---|---|
| `PROTOCOL.md` | Declared study scope, comparison and acceptance rules. |
| `condition-*.json`, `condition-*.npz` | View plan, corrected encoder/features, bindings and diagnostics. Large NPZs are ignored locally. |
| `local-work/tensor-bank-v2` | Complete ragged query tensors, shared assignment masks, receipts and frozen census. |
| `offset-fold-*.json/.npz` | Stage-specific OOF baseline offsets, fitted common heads and original nested roles. |
| `offset-external.npz` | Conventional outer-fold evaluation outputs, not substitutes for nested training offsets. |
| `archived-reference.json/.npz` | Exact replay of the original B0 and common38 scores without refitting. |
| `local-work/neural-run-v1` | Archived interrupted attempt; excluded from the final comparison. |
| `local-work/neural-run-v2` | Deterministic frozen neural protocol, per-method/fold checkpoints and external score arrays. |
| `ranking-summary.json` | Not produced: the declared 25-run evaluation was stopped after 14 results. |
| `evaluation-interim-review-v2.md/.json` | Independent matched-cohort audit after the requested stop. |
| `artifact-manifest-v2-partial.json` | Integrity checks for 210 artifacts from 14 completed runs. |
| `review-artifacts/` | Byte-preserved checkpoint/score/receipt/log copies for review; incomplete runs are explicitly identified. |
| `*-controls.json` and logs | Intact, mutated and restored assertions plus executable source bindings. |
| `model-review.json` | Independent label-free real-graph conservation, permutation and removal probes. |

The relevant claim is whether this added representation improves external-fold
molecule ranking under these controls. Better assignment scores, more active
parameters or visually richer graphs are not substitutes for that result.
