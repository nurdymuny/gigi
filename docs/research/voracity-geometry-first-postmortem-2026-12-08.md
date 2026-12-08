# I started with the search when I needed to start with the geometry

Bee Rosa Davis | Davis Geometric

8 December 2026 | Research note and architectural postmortem

## The distinction I need to put on the record

**The geometry-first molecule ranker I wanted was never directly tested.**

I wanted a geometric representation in which the structure of the observation
and the structure of a candidate made their compatibility measurable. The
geometry was supposed to determine what counted as a good match. Search and
selection algorithms would help use that representation.

What I ended up evaluating was a different proposition: whether a graph-based
correction could improve an existing molecular ranking system. Those are
different hypotheses. The negative result from the second does not answer the
first.

I take responsibility for the direction of the project. I let the goal of
improving something like greedy become the organizing question. For this
project, that was the path to failure: I was optimizing the machinery before
establishing what it ought to measure. I need to start with the geometry. If
the geometry makes sense and carries useful information, the other algorithms
can supplement it.

## How I got here

This started with biochar and phosphorus, and a practical question about what
GIGI could help a laboratory learn. It moved into choosing measurements, then
into geometric search, then into trying to beat greedy. The synthetic examples
made that last question compelling: sometimes two overlapping components are
useful together even though neither looks useful alone.

That is a real search problem. It does not follow that making a better search
for that problem gives me a useful representation of a mass spectrum. When I
moved into CASMI, I carried the search competition forward without requiring
the representation to justify that move first. The [earlier research
reflection](voracity-what-the-representation-must-preserve-2026-12-07.md)
records the progression; this note identifies the mistake in its direction.

I described it as holding the sword by the blade. The geometric encoding was
supposed to be the point of the sword. Instead, I kept making the handle more
elaborate and asking why it was not cutting.

This is not a claim that greedy is inherently wrong or that the sparse-search
work has no value. It is a claim about my research sequence. I made the choice
of optimizer the center of a problem whose unresolved question was what
constituted a meaningful geometric comparison.

## What the code actually scored

The rebuilt candidate score was

\[
s_{qc}=b_{qc}
       +\widetilde{x}_{qc}^{\mathsf T}\theta
       +g_\phi(G_{qc},z_{qc}^{(m)}).
\]

Here \(b\) is the score offset derived from the frozen FPNet encoder,
\(\widetilde{x}\) contains the 38 conventional features after declared
centering and scaling, and \(g_\phi\) is a learned graph correction. The
method-specific \(z^{(m)}\) records the assignments produced by greedy,
Voracity or MILP, together with their availability masks.

This is the actual addition performed by [the score-producing code][score].
The conventional head and graph module are trained together. The graph's last
readout starts at zero, preserving the conventional reference at initialization.
Voracity's decisions enter the [node encoder as selected and known-selection
channels][nodes]. Voracity is therefore an assignment procedure inside this
pipeline, not the final molecule-ranking rule.

The rebuild did make a substantive change: the graph module receives the full
supplied set of explanation alternatives, measured peaks, condition layers and
typed relationships. It is not merely receiving the old optimized scalar.
However, after processing that graph, it still produces an additive score in
the formula above. Fixing the input did not replace the ranking architecture.

There is also a learned positive-definite metric inside the relationship
messages. Its role is to gate messages using declared local descriptors. That
is not the same as defining a common geometric space for observations and
candidates, establishing a meaningful distance in that space, and ranking
molecules by that distance. The [method documentation][method] already records
that limitation. I should have made it central to the interpretation.

I need to be precise about what this diagnosis does and does not establish.
Zero initialization does not mathematically force the correction to stay small;
it can learn. An additive architecture is not intrinsically incapable of using
geometry. Nor is producing a scalar at the end itself a defect: a distance is
also a scalar. The failure was allowing this residual-ranking experiment to
stand in for the geometry-first experiment I intended.

## What the measurements establish

The [independent interim audit][audit] compares the same 768 opened development
molecules across original folds 0, 1 and 2:

| Method | MRR@25 |
|---|---:|
| Strongest archived conventional reference | 0.858762035 |
| Corrected conventional reference | 0.848512750 |
| Full graph with greedy assignments | 0.851144302 |
| Full graph with Voracity assignments | 0.851035795 |
| Full graph with certified MILP assignments | 0.851411952 |

Moving from greedy to Voracity changes numerical scores on 571 queries,
complete candidate orders on 409, and top-25 orders on 268. The true candidate's
rank changes on three queries; only one changes reciprocal rank at the top-25
cutoff, and that change is worse. The other 767 reciprocal ranks tie. The
distinction matters: one changed scored result is not the same as one changed
rank or an entirely inactive computation.

The relationship-only comparison, on its separate matched set of 512 queries,
also fails to establish a benefit from the added relationship network. These
are findings about the implemented architecture and training protocol. They
are not a verdict on an unimplemented geometry-first ranker.

The tests established that the repaired code uses its inputs, preserves its
declared evidence, performs real search moves and fails when specified
mechanisms are removed. Those are necessary checks. They do not establish that
I selected the right scientific architecture. I treated that distinction too
lightly.

The run stopped at my request after 14 of 25 method/fold results completed.
This was an interim, data-dependent stop, not a completed five-fold evaluation
or a predeclared sequential test. The fresh holdout remains sealed. These local
MRR values are not forecasts of the Kaggle score. The implementation ran in
local Python/PyTorch; this particular run did not execute through a live GIGI
instance.

## What geometry-first has to mean

I need to define the object being compared before choosing how to search it.
That includes what is measured, what structure is preserved, what acquisition
conditions change the representation, and which transformations legitimately
leave a molecular explanation equivalent. I cannot simply declare that
different spectra are rotated copies and assume the chemistry permits it.

A schematic version of the intended ranking question is

\[
z_{\rm obs}=\Phi(\text{spectrum},\text{conditions}),\qquad
z_c=\Psi(\text{candidate},\text{conditions}),\qquad
\widehat c=\arg\min_c d_{\mathcal M}(z_{\rm obs},z_c).
\]

This is a design obligation, not an implemented result. I still have to define
\(\Phi\), \(\Psi\), the common space \(\mathcal M\), and its distance.
If the representation is instead a joint spectrum–candidate fingerprint, I
must specify what compatible reference or geometric relation that fingerprint
is compared against. Calling a matrix a fingerprint, or calling a learned
quadratic form a manifold, does not settle those questions.

The first direct test must let that defined geometry determine the ordering,
with its own performance visible. The strong conventional reference remains a
comparator, so I can tell whether the geometry is useful. It should not already
determine the experimental arm's score before I have answered that question.

Only after establishing what the geometry preserves and how its comparison
behaves should I decide where greedy selection, Voracity, an exact solver or
another algorithm belongs. They can make a geometric calculation accessible,
efficient or more complete. They cannot supply information that the
representation never captured.

I take the L on letting the project become a campaign to improve greedy. The
research priority is geometry first, with algorithms serving that geometry.
That change of direction is the decision recorded here. No new experiments
were run for this note, and the archived results have not been rewritten.

## Evidence for review

The [complete handoff](../../research/casmi_review_20261208/README.md) contains
the source, audits, controls, failed-run evidence, trained states and output
scores. The code links below are pinned to the reviewed publication, so this
account can be checked against the implementation that actually ran.

[score]: https://github.com/nurdymuny/gigi/blob/d50e0ae516ce1123b947713cf11f433e59f55ba3/research/layered_geometry_ranker_20261208/neural_train.py#L134
[nodes]: https://github.com/nurdymuny/gigi/blob/d50e0ae516ce1123b947713cf11f433e59f55ba3/research/layered_geometry_ranker_20261208/layered_model.py
[method]: ../../research/layered_geometry_ranker_20261208/README.md
[audit]: ../../research/layered_geometry_ranker_20261208/evaluation-interim-review-v2.md
