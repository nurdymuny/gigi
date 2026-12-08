# Shared molecular geometry above the frozen encoder, v1

Freeze this protocol, implementation and input hashes before development fitting.
All 1280 previously opened molecules remain development data. No fresh validation
or test measurements, labels, encoder inference or competition submission are used.

## Representation, construction before search

Herald supplies the design idea of task-informed geometry above a fixed encoder;
Prism supplies alignment and separate evidence blocks. This implementation is a
linear, low-rank PSD metric head, not a new protein encoder, a proof of a smooth
Riemannian manifold, or an implementation of either paper's theoretical claims.

Reuse the hash-bound FPNet logits and candidate fingerprints. Apply sigmoid to
logits. A single fixed sparse signed projection maps all 10226 fingerprint bits
to 64 coordinates (seed 2026120701, three signed entries per source bit). The
same map transforms candidate fingerprints, individual spectra and merged views.
This is lossy compression, not a guarantee that every useful contrast survives.
The existing eight-score baseline is retained as an independent bypass.
Queries without measured encoder views are marked unmeasured, excluded from head
and correction training, and receive zero correction at evaluation. They remain
in the scored cohort; an unused storage placeholder is not treated as an embedding.

The query is the average projected probability vector across polarity-specific
merged outputs. Individual spectra remain separate for measuring view variation.
Cache projection results for the opened cohort only. No training-dependent
projection, candidate screen or feature ranking occurs in this input builder.

For allowed training queries, choose up to eight incorrect candidates with the
highest cross-fitted baseline score, excluding the true candidate. Each molecule
has equal weight, regardless of candidate or spectrum count. Queries without an
available answer or a negative candidate do not fit the head; they remain scored.

Let p_i=c_true-q_i and n_ij=c_negative-q_i. Learn alignment b=mean_i(p_i), then

    P = mean_i (p_i-b)(p_i-b)^T
    A = mean_i mean_j (n_ij-b)(n_ij-b)^T
    V = mean_multiview_i Cov_population(single-spectrum projections for i)
    C = P + V + 0.01 max(trace(P+V)/64, 1e-8) I.

Solve A v = lambda C v and retain the eight largest generalized eigenvectors.
Choose deterministic eigenvector signs and scale the whole head L to Frobenius
norm sqrt(8). Save all scatters, eigenvalues, alignment and selected negative rows.
The learned distance is ||(c-q-b)L||^2, with PSD metric LL^T. View variation is a
regularizer, not a claim that every difference across spectra is irrelevant.
Single-spectrum queries provide no measured within-query variance; zero empirical
variance there is absence of repeated-view evidence, not proof of certainty.

Two blocks retain 16 coordinates: ordinary negative squared distances along the
eight axes, and those same energies divided by 1+the query's measured projected
single-view variance. Preserve the ordinary block alongside the contextual one.
Remove candidate-common query shifts and fit per-coordinate RMS scales on allowed
training molecules only. The downstream listwise ranker can use signed weights;
its final score is not constrained to be a metric distance.

The geometry-removal comparison uses the first eight axes of the SAME fixed
64-dimensional sketch, zero alignment, and the same two-block construction and
training-only scaling. It has 16 coordinates and identical input availability.
It is a fixed-head control, not an exhaustive benchmark of representation learning.

## Fair comparison and model selection

Reuse the exact five splits from ranking-development-v2, including the existing
205-query inner validation sets. Reuse that study's frozen eight-feature baseline
models and cross-fitting provenance; reconstruct their predictions from coefficients.
For each stage, fit the head on its allowed training queries only (819 inner-fit
or 1024 outer-training identities). Validation/test data never fit alignment,
scatters, scales, negative selection or eigenvectors. Freeze the head while scoring.

For each fixed/learned representation, give forward, forward+swaps, actual ranking
Voracity V2 and dense listwise the SAME materialized feature matrix, offset, penalty
and candidate rows. Record hashes of the actual matrix received by each selector.
All 16 coordinates are accessible; sparse budget is two coefficients, max 256
support fits. Voracity retains forward, runs backward and swaps, and considers
eight pair proposals ranked by current listwise curvature at the zero correction.
Dense uses all 16 coefficients and is explicitly a higher-capacity reference.

Evaluate penalties [0.1,1.0] plus zero correction on inner-validation MRR@25.
Ties choose zero, then the stronger penalty. Refit selected configurations on outer
training. Also report a learned-if-better rule: choose learned only for strictly
higher inner MRR than fixed; ties choose fixed. Do not tune geometry dimensions,
projection seed, regularizer, negative count, budget or grid from outer scores.

The contrasts are learned forward versus fixed forward (representation), learned
Voracity versus learned forward (search), and the validation-selected pipeline
versus the stronger baseline. Report swaps and dense too. Paired 2000-draw molecule
bootstrap intervals use seed 628431 and condition on these fitted models. They
omit refitting/adaptive-development uncertainty. No fresh-test or speed claim.

## Required failure controls and audit

Remove the learned head, negative scatter, repeated-view covariance, alignment,
context block, training boundary, molecule weighting or shared-selector geometry
in disposable copies. Each intended assertion must fail; intact and restored pass.
Use an oblique identity contrast with a stronger nuisance direction, plus distinct
fixtures for negative supervision and view covariance, not a control that can pass
without exercising the mechanism. Retain the earlier ranking mechanism controls.

Rebuild every head and scale from allowed training data and reproduce all saved
outer scores without refitting ranking coefficients. Check shared matrix hashes,
source/input/reservation hashes, selected penalties, complete molecule coverage,
stationarity and actual Voracity forward retention. Freeze original encoder-cache
hashes before and after. A failed fit refuses; it is not silently dropped.

This experiment tests this specified compressed geometry, not all possible
Herald/Prism-inspired representations or whether the spectra contain enough
information to distinguish every candidate.
