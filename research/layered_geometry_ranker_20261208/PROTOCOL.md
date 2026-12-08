# Condition-aware layered fingerprint ranking

Bee Rosa Davis — 8 December 2026

This is a local numerical prototype. Python/PyTorch execute the model; no native
GIGI engine or live GIGI deployment is claimed. The previous study and audit stay
unchanged. Use only the already opened 1,280 development identities and their
full 165,444 candidate entries. The fresh reservation is exclusion metadata only;
fresh measurements, encoded outputs and answers are prohibited inputs.

## Representation contract

The learned ranker receives the full supplied sparse explanation factor graph,
not a fixed objective value or a vector of post-assignment summaries. Retain all
prepared peaks (including unmatched peaks), all explanation alternatives, peak
exclusivity groups, within-spectrum ancestry, cross-spectrum identity, ordered
energy factors, layer boundaries, continuous mass residuals/intensities/masses,
acquisition conditions and the actual recorded energy vectors. The retained
source scope is the already audited common-spectrum graph bank; this does not
recover unsupported chemistry or peaks removed by its original preprocessing.

Use typed factor message passing, learned peak-alternative processing, layer
processing and candidate readout. A scalar is formed only after learned processing
of these structures. Relation incidence uses sparse factor nodes rather than
dense pair cliques. No candidate IDs, query answers or source enumeration IDs may
enter trainable features. No node/edge top-K truncation. Candidate/peak/layer
permutations must preserve predictions after consistent reindexing. This is a
learned structured representation, not a claim of a calibrated Riemannian metric.

Greedy, Voracity and MILP receive identical evidence and model architecture.
Their selected explanations may enter as a separate explicit channel. Unavailable
selections use a known/unknown mask, never an invented observed-false assignment.
All original candidate identities remain in every ranking.

## Conditions and frozen encoder

Retain the existing source-row scope (up to eight rows per original ion mode).
Validate known adduct charge and polarity. Contradictory metadata is flagged and
withheld from condition-safe inference; do not guess which field to correct.
Merge only compatible known adduct/charge/polarity/instrument/source/energy and
precursor conditions. Missing or mixed energy is not replaced by its mean. Keep
mixed acquisitions as individual views with scalar energy unavailable to FPNet;
preserve their full energy vectors separately for the graph model.

Use the same frozen FPNet checkpoint. Recompute condition-safe encoder outputs
and the eight candidate scores with the original fixed candidate universe.
Bind cached outputs to checkpoint, preprocessing and helper sources, bit ordering,
ordered view plan, conditions and actual arrays. Compare the corrected baseline
with archived B0 before attributing changes to learned graph geometry.

## Search fairness

Both G and V receive a 100,000-proposal total cap, including initialization.
G may spend that cap on forward selection. V reserves explicit work for
singleton and linked-pair refinement, so its initial greedy pass cannot exhaust
all of its work. Count proposals and factor visits separately. V retains its own
seed, not an uncharged full-budget greedy result. Do not claim it must dominate
full-budget G. Report exhausted stages and unused reserves.

Reuse an archived certified MILP assignment only if its immutable graph problem
hash matches the rebuilt problem and its objective replays exactly. Never relabel
a timeout/refusal as an optimum. The full graph remains available independently
of certification; assignment-channel availability is shared by all three methods
within each query. A query with incomplete common assignment evidence uses the
same explicit unknown-assignment channels for G/V/M, not different candidate lists.

## Learning and evaluation

Keep the original five outer folds and inner partitions. Fit condition-corrected
eight-score baselines with training-only fitting/scales and out-of-fold offsets.
Retain the common38 rich baseline as a strong comparator. All graph methods use
the same offsets, architecture, initialization seeds, training budget and inner
selection rule. Record training cost separately from discrete assignment work.

Use full-candidate query-level listwise loss and an exact chunked gradient when
a query exceeds the GPU memory budget; chunking may not change the softmax
denominator or discard candidates. Check it against an unchunked reference.
Select zero correction as an explicit option. All tuning uses inner development
partitions only. No leaderboard feedback or fresh labels enter selection.

Primary comparison: learned Voracity graph correction versus the corrected
common38 strong baseline. Search attribution is separately V versus G with the
same graph model. MILP is an assignment-quality comparator, not a guaranteed
best identification model. Report the selection-blind full geometry variant and
an unlinked representation with relation channels and relation-derived selection
information removed together. Geometry attribution requires external-fold gains
against that ablation, not merely a planted gate.

The selection-blind and unlinked arms both set selected/known-selection channels
to unknown. Their only input difference is removal of factor/incidence relations.
The common38 baseline remains identical in both and itself contains historical
relation-derived summaries: this tests added learned graph structure conditional
on that baseline, not the value of all chemical relationships from scratch.

The fixed neural budget is four epochs, with inner selection among epochs
0, 1, 2 and 4. Exact ties choose the earliest epoch, including the independent
common38 reference at epoch zero. Use AdamW, learning rate 0.0003, weight decay
0.001, seed 628431, hidden width 16 and two message-passing rounds. Each query
gets one optimizer step and its complete candidate softmax. Shuffle training
queries by seed plus epoch. Initialize the graph's final linear layer at zero
and the common38 linear head at its training-only fitted solution; optimize both.
Use 100,000-node / 250,000-incidence chunks chosen from label-blind timing,
with oversized individual candidates kept intact. The CPU tensor cache is
bounded at 12 GiB. These are resource budgets, not candidate selection rules.
Reinitialize and fit the outer model for the inner-selected number of epochs;
never evaluate outer queries while training. All five methods get these same
rules. Report the archived B0 and archived common38 predictions as additional
references so a condition-handling change cannot hide a stronger prior result.

Execute disjoint fold sets (0, 2, 4) and (1, 3) in two independent GPU worker
processes. Label-blind fixed-query timing measured 1.63 times aggregate
throughput relative to bracketing single-worker runs. Each worker has its own
12 GiB cache and seeded model state; no gradients, fitting identities or
checkpoints cross between folds. Monitor host/GPU memory. Concurrency does not
increase a method's epochs, candidate budget or graph budget. If memory requires
serial execution, retain the identical frozen numerical protocol and report it.

Execution amendment, before the v2 rerun: v1 stopped at the two-pass replay
guard during fold 1's greedy outer fit. Its checkpoints, logs and source
snapshots remain archived and its partial score is excluded from v2. V2 sets
`CUBLAS_WORKSPACE_CONFIG=:4096:8` before CUDA initialization and requires strict
deterministic PyTorch algorithms before freezing, training and evaluation.
The replay tolerance remains 1e-6; a refusal must report query, epoch, method,
chunk and measured discrepancy. Model architecture, seed, folds, inner selection,
budgets and original baselines stay unchanged. All methods restart from their
original initial conditions under the new source-bound run.

This controls repeatability on the recorded machine/software, not across all
hardware or library versions. The earlier throughput pilot used v1 kernels;
it is retained as engineering history, not a measured v2 speed result. Controlled
trained-weight replays must show identical scores and gradients with the v2
runtime before launching the full rerun.

Use paired molecule intervals, 2,000 bootstrap draws, seed628431, descriptive95%.
This repeatedly opened cohort supplies development evidence only. Report full
score/rank movement, true-rank crossings, availability, runtime and memory, even
when MRR ties. No new Kaggle score forecast or superiority claim follows from a
working implementation or a synthetic example.

## TDD and mechanism-removal gates

Plant equal-marginal/different-topology candidates whose correct ranking requires
relations. Removing the relation path must break the intact rank assertion.
Also test continuous energy gap sensitivity, same-mean/different-energy-set
sensitivity, condition separation, all-node/alternative retention, permutation
invariance, explicit unknown selection, exact empty-evidence fallback, and
gradient flow through relation parameters. Actually mutate isolated source copies;
preserve failing and restored outputs.

Search gates must expose the previous greedy-budget starvation and pair-phase
starvation. Encoder gates must refuse mixed conditions and contradictory metadata
and invalidate a stale cache. Integration gates must detect removed graph input,
lost masks, changed candidate universe, chunked-softmax errors and leakage across
fold roles. Freeze sources/configuration before scored real-data runs. A small
label-blind graph sample may measure feasibility without selecting on MRR.
