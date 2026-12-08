# Layered representation and trainable geometric readout

This module changes the input to the learned ranker. It receives each supplied
candidate's measured-peak nodes, alternative explanation nodes, condition layers,
raw energy multiset and typed relationship incidences. It does not receive the
old optimized objective scalar or the 14 correspondence summaries. A candidate
score is produced only after trainable processing of this ragged structure.

The module is a local PyTorch numerical prototype. It does not call a native
GIGI engine, claim a new physical Riemannian manifold, or establish a real-data
ranking gain. The parent experiment owns candidate admission, condition-safe
encoder inference, search, folds, losses, fitting and evaluation.

## Exact input contract

`collate_graphs(graphs, selections=None, device='cpu')` consumes a list containing
one dictionary per candidate, or `None` for a candidate without a measured graph.
It creates `LayeredBatch`, retaining every supplied row and incidence. No top-K,
feature hashing, truncation, candidate-ID feature or label is used.

| Array | Shape and meaning |
|---|---|
| `node_x` | N×6: peak weight, signed normalized mass residual, root indicator, measured m/z divided by1000, neutral loss divided by1000, measured-m/z known indicator. |
| `node_peak`, `node_layer` | N integer indices identifying each explanation's measured peak and acquisition layer. |
| `node_h_shift` | Optional N integers in[-2,2]. Absence becomes unknown, not measured zero shift. Real bank builders supply every shift. |
| `peak_x`, `peak_layer` | P×3: weight, m/z divided by1000, known indicator; P layer indices. Peaks with no explanations remain present. |
| `layer_x` | L×6: single-valued energy/100, single-energy known, polarity, charge, condition-valid, mixed-energy indicator. Unknown/mixed energy must not be replaced with a fake scalar mean. |
| `layer_categorical` | L×3 nonnegative vocabulary IDs for adduct, instrument and source. Zero means unknown. Vocabulary sizes include zero. |
| `layer_energy_values`, `layer_energy_index` | Every valid recorded exposure value divided by100 and its layer index. Mixed values remain a multiset. |
| `factor_type`, `factor_x` | F types:0 parent,1 identity,2 ordered energy; F×3 coefficient, absolute energy difference/100, difference-known indicator. |
| `incidence_factor`, `incidence_node`, `incidence_side`, `incidence_weight` | E factor/node/side coordinates and positive weights. Two-sided factors avoid expanding dense cross-products into cliques. |
| `selected`, `selected_known` | Each method's explicit N boolean assignment and knowledge mask. An unavailable assignment is unknown, never an observed all-false assignment. |

Parent factors use left=child/right=parents. Ordered-energy factors use
left=high-energy child/right=low-energy parents. Identity sides are symmetric;
changing their arbitrary left/right naming cannot change the prediction.

The same graph and model architecture apply to greedy, Voracity and MILP. Only
their selection channels may differ. The enclosing experiment must make
selection availability common if the methods are compared on those channels.

## Computation

Conditions are encoded from continuous layer coordinates and three learned
categorical embeddings. Each raw energy value e is encoded through a nonlinear
map of `(e,e²)` *before* pooling. The layer receives the mean and second moment
of these embeddings and the exposure count. Thus two mixed exposure multisets
with the same scalar mean need not have the same representation. This is still
a finite learned set representation, not an injective encoding of every possible
multiset.

Every measured peak has an initial state. Each explanation's state is computed
from its six continuous coordinates, hydrogen shift, selection and known masks,
its measured peak's state, and its condition-layer state. Unselected alternative
explanations participate in every pass.

For a factor incidence, the two sides provide weighted mean hidden states and
their separate incidence masses. The outgoing message includes the factor type,
semantic side, physical factor coordinates and these two states. Identity uses
one side code for both directions; parent/energy factors use directed codes.

A learned positive-definite metric gates relation messages. With a free matrix
R, define

\[
L=\operatorname{tril}(R,-1)+
\operatorname{diag}(\operatorname{softplus}(\operatorname{diag}R)+0.1),
\qquad M=LL^\top.
\]

The local descriptor difference d contains normalized mass-residual contrast,
measured-mass contrast, known energy separation and peak-weight contrast.
Unknown measured-mass contrast is masked explicitly; energy separation is only
used when its known flag is set. A relation message is gated by

\[
g(d)=\exp[-\tfrac12\min(d^\top M d,50)].
\]

The metric is learned through the ranking loss. It is an SPD quadratic form on
declared relation descriptors, not an independently validated distance between
chemical identities. Feature units and normalizations are part of the contract.

Two or more message-passing rounds update explanation states using relationship
messages, peak alternatives and condition states. Peak states are updated from
all explanations, with alternative counts retained. Layers receive their peak
and explanation states. A learned attention readout and a mean readout over all
layers produce the final candidate score. A candidate without any measured
layers receives exactly zero correction; its external baseline remains the
enclosing scorer's responsibility.

All computations use float32 unless the caller explicitly changes the complete
model/batch precision. Graph permutation invariance is numerical to declared
tolerance; this is not byte-identical invariance under every reduction order.

## Mechanism tests

The tests were written before the implementation; the initial missing-module
failure is preserved in `model-initial-red.txt`. The relation fixture holds node,
peak and condition marginals fixed and changes only which child connects to a
parent. A small model learns the planted candidate ordering. Removing relations
from the same fitted model makes the two candidates identical. A source mutant
that removes relation messages before fitting must also fail the planted gate.

Other gates cover all-row retention, unselected alternatives, no cross-candidate
mixing, node relabeling, identity-side symmetry, continuous energy gaps, equal-mean
mixed-energy multisets, condition categories, unknown assignment masks, hydrogen
shifts, empty candidates and positive-definite learned metric gradients.

The initial identity-side mutation survived a nearly symmetric test fixture.
The fixture was replaced with unequal incidence masses and a larger residual
contrast, so its directional mutant changes the score and is detectable. This
was a test weakness; the intact symmetric model was unchanged. Likewise an
overly aggressive toy optimizer with a parameter penalty collapsed the planted
outputs; a smaller step size and the unpenalized planted objective learned the
intended relation. Neither change uses real molecule labels or tunes the actual
experimental protocol.

Run the controls with the existing CASMI environment:

```powershell
& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe' -B model_controls.py
```

`model-controls.json` records intact/restored tests, each isolated source-removal
failure, the planted score margin and all executable source hashes. The controls
run on CPU and read no real measurements or fresh holdout data.

Executed result: **16 tests pass and all eight source removals are caught**.
The planted relation-only ranking margin is **7.543932**; deleting the relations
from that fitted model makes the margin **exactly zero**. These are synthetic
mechanism checks, not molecule-ranking performance claims.

## Full-candidate listwise training

`neural_train.py` adds a trainable common-feature head and the graph correction
to a frozen baseline offset. The common head is initialized from the declared
strong comparator. The graph's final linear layer starts at exactly zero, so
checkpoint zero reproduces that comparator. Evaluation can skip graph loading
only while this final layer is exactly zero; a planted ranking test catches a
shortcut incorrectly applied after the layer has learned.

Graph chunks limit memory, not candidate recall or the softmax denominator.
For one query with candidate scores s and truth t, a first deterministic pass
collects every score and computes p=softmax(s). A second pass backpropagates
each chunk's dot product with the corresponding entries of p-onehot(t). The
sum of these gradients equals the gradient of logsumexp(s)-s[t]. A direct
unchunked comparison checks this identity at 1e-12 tolerance in float64, and
normalizing each chunk independently causes the gate to fail. Graph kernels
use float32; both passes must reproduce their scores within 1e-6.

The method arms use the same architecture and supplied graphs. Greedy,
Voracity and MILP differ only in their assignment channels. `selection_blind`
and `unlinked` both receive all-unknown assignment channels; the latter also
removes the typed factors and their incidences. Thus this pair isolates the
relationship representation without changing assignment availability. The
stored unary assignment in the bank is not used by either ablation.

The declared optimizer is AdamW with learning rate3e-4, weight decay1e-3,
seed628431, hidden width16, two message-passing rounds and at most four epochs.
Inner checkpoints are0,1,2,4; earlier checkpoints win exact MRR ties. The outer
experiment owns all role splits, baseline offsets and feature scaling. The
training API refuses overlapping roles and fractional query identities.

The graph head's zero initialization intentionally gives most internal graph
parameters zero gradient on the first update. Receipts therefore include the
maximum gradient norm of each graph parameter over the entire epoch, as well
as first-step gradients. A two-query integration test confirms that an
internal node encoder receives a nonzero gradient on the later step.

The default chunk limits are100,000 explanation nodes and250,000 incidences.
No candidate graph is truncated: an oversized candidate occupies a chunk by
itself. A12GiB CPU tensor LRU caches validation and collation, then transfers
the same tensors for both passes. Category-range metadata is validated on
CPU before GPU computation rather than synchronizing three GPU maxima on
every forward pass; removing the range check is caught by a refusal test.

Label-blind timings on opened queries0,9,34 used a planted target index only
to exercise gradients. At these limits the warm two-pass medians were
0.138,0.150,0.139 seconds and peak allocated GPU memory was approximately
157,412,175 MB. These measurements exclude real fitting, optimizer steps and
validation. Increasing the limits to250,000/600,000 made no consistent
improvement on these three queries because their chunk counts stayed at one.
The timing receipts are `neural-benchmark-100000-250000.json` and
`neural-benchmark-250000-600000.json`.

`neural_controls.py` records the intact and restored integration tests and
isolated source mutations: **12 tests pass and all seven mutations are caught**.
This is a local PyTorch training harness, not a
deployed GIGI endpoint. Its synthetic gates and timing checks establish
implementation behavior; real-data ranking results belong to the enclosing
cross-fitted experiment.

## Limits

Complete supplied graphs enter the model, but finite message depth, pooled
states and finite hidden width still define a lossy learned representation.
Nonisomorphic graphs can share an embedding. This model does not recover atoms,
unrecorded reactions or peaks discarded before the declared graph bank. Its
usefulness must be measured against a strong baseline, relationship ablations
and equal-evidence search methods on the declared folds. Passing planted gates
does not establish any ranking advantage on real molecules.
