# Why learned-geometry Voracity still matches greedy

The current search is not missing a better allowed training solution. Exhaustive
enumeration confirms greedy's objective in all 14 audited fits. The representation
does change useful-looking candidate contrasts, especially at the random sketch,
but this audit does not establish a replacement representation's ranking gain.
Work on preserving and targeting the evidence should precede more search depth.

This is a diagnosis of the frozen five-fold development study, not another
prediction experiment. The fresh 4,096 test and 2,048 validation molecules remain
sealed. No newly enumerated support was scored on external molecules. The original
models, penalties, scales, folds, baseline and results are unchanged.

## 1. Search: we checked every allowed answer

Each existing fit has 16 coordinates and a budget of at most two. There are

\[
\binom{16}{0}+\binom{16}{1}+\binom{16}{2}=137
\]

possible supports. We fitted all of them using the unchanged regularized listwise
objective: ten inner fits (five folds, two penalties) and four selected nonzero
outer-training fits. The fifth outer fit selected zero correction and was omitted.

| Check | Result |
|---|---:|
| Training cases | 14 |
| Support fits | 1,918 |
| Cases where another support improved greedy's objective | 0 |
| Largest measured improvement | 0 |
| Largest possible improvement under numerical stationarity bounds | 1.23e-15 or less |

The bound is computed from the minimum of each convex support fit's objective
minus its stationarity gap bound. It is a floating-point numerical check, not
interval arithmetic. It applies to this objective, feature space and budget;
it does not prove globally optimal MRR, optimal generalization, or optimality at
larger budgets. All 14 saved forward/Voracity objective pairs also agree within
1e-12. There are 7–31 positive pair interactions per case, but none makes another
pair beat the greedy incumbent. Correlation or complementarity alone does not
guarantee a search advantage.

**Decision:** deeper search over these same supports cannot deliver the desired
training improvement. The diagnostic is capable of detecting a miss: its planted
complementary-pair test fails when support enumeration is removed.

## 2. Representation: separation survives, preference often does not

For each existing outer query we compared the true molecule with the highest
baseline-scored incorrect candidate. We obtained 1,256 pairs: 984 baseline-correct
queries and 272 baseline errors. The other 24 queries lack an available answer,
measurements or an incorrect competitor. Every exclusion is recorded. These are
one-competitor diagnostics, not whole-catalog MRR estimates.

The distance margin is positive when the true candidate is closer. These stages
are evaluated before the final baseline-plus-signed-correction ranker:

| Stage transition | Correct preference becomes wrong | Wrong preference becomes correct | Correct preferences after stage |
|---|---:|---:|---:|
| Mean-logit evidence → probability Euclidean distance | 56 | 40 | 941/1,256 |
| Raw probability distance → 64-coordinate sketch distance | 447 | 162 | 656/1,256 |
| Sketch distance → aligned sketch distance | 207 | 184 | 633/1,256 |
| Aligned sketch → learned eight-axis distance | 257 | 256 | 632/1,256 |
| Learned eight axes → completed covariance metric | 210 | 208 | 630/1,256 |

The raw logit evidence favors the correct candidate in 957/1,256 pairs. No tested
pair becomes an exact collision at the sketch, learned-head or squared-coordinate
stage. Exact collision is therefore not the explanation on these pairs.

The sketch's squared pair-separation ratio has median 0.981 and 10th–90th
percentiles 0.777–1.244. It can preserve the distance *between the candidates*
while disrupting the difference between their distances *to the observation*.
That difference can be small even when both distances are large.

The sketch's reversals mostly damage preferences on already-correct queries:
428 correct→wrong versus 46 wrong→correct there. On the 272 baseline errors the
counts are 19 versus 116, respectively. Thus compression is not uniformly harmful;
it creates alternative evidence but has not made that evidence selectively useful.
These strata were chosen using the baseline, so they must not be read as an
independent accuracy comparison or a validated correction rule.

## 3. The geometry changes the evidence before it compresses anything

Let binary fingerprints be f_t and f_w, and let z be frozen encoder logits.
Write Δf=f_t−f_w. Mean-logit candidate scoring uses

\[
m_{\rm logit}=\Delta f^T\overline z.
\]

For p=mean(sigmoid(z)), a probability-space Euclidean distance uses

\[
m_{\rm prob}=\|f_w-p\|^2-\|f_t-p\|^2
             =\Delta f^T(2p-1).
\]

For one merged view, 2p−1=tanh(z/2). Large confidence values are bounded before
any dimensional reduction. With z=(10,−2,−2), f_t=(1,1,1) and f_w=(0,0,0), the
logit margin is +6 but the probability-distance margin is negative. This exact
sign reversal is a tested fixture. Neither score is automatically the better
calibrated model; they are different evidence weights.

For sketch S of shape 10,226×64, the new margin is

\[
m_S=\Delta f^TSS^T(2p-f_t-f_w).
\]

It is not the raw margin with fewer stored numbers. The sketch introduces
cross-coordinate terms and changes candidate norms. A representation intended
to preserve ranking must preserve relevant **signed query–candidate margins**,
not merely distances between fingerprints.

## 4. What the eight-axis head and context block leave out

The learned head's span contains a median 11.3% of the sketch pair displacement's
Euclidean squared norm. This is **not** a claim that 88.7% of useful signal was
discarded. There are only eight axes out of 64, and the head intentionally selects
a subspace. Completing the training-defined covariance metric with all omitted
directions gives 210 harmful and 208 helpful preference reversals. On baseline
errors it gives 48 harmful and 43 helpful reversals. Simply restoring all axes
has no consistent benefit in this pair audit.

For a head L, aligned residual h=L^T(f_sketch−p_sketch−b), and view variance v_j,
the two feature blocks are −h_j² and −h_j²/(1+v_j). Within a query the second
block is a positive rescaling of the first. It provides reliability context
across queries, not eight additional independent candidate distinctions.
Across the five training folds their paired-coordinate correlations range from
0.968 to 0.986 (median 0.978).

Squaring also makes h and −h indistinguishable. A planted reflection test detects
that loss, but no exact reflection collision occurred in the audited real pairs.
The contextual features retain diagonal view variance, omitting cross-axis
covariance. Off-diagonal terms account for a median 63.3% of the squared Frobenius
norm of the projected view covariance among 1,192 nonzero-covariance queries.
This quantifies omitted structure; it does not establish that the structure
predicts the correct molecule.

The head is a training-fitted global linear metric with per-query reliability
rescaling. It is not a learned nonlinear manifold or a locally changing geodesic
model. Inspiration from Herald/Prism does not make those capabilities implicit.

## 5. Objective alignment is a second issue

The head maximizes negative scatter relative to positive scatter and repeated-view
variation. It does not directly optimize the correction to the stronger baseline's
remaining errors. Already-correct baseline queries are 77.9–79.6% of the eligible
training queries and contribute 77.9–81.2% of its negative-scatter energy. This is
roughly proportional to their prevalence, rather than evidence of a few extreme
queries dominating. It shows that the head is not specifically error-targeted.

The downstream listwise fit *is* baseline-aware. That downstream objective cannot
reconstruct missing distinctions from the head features, although the unchanged
baseline bypass still carries original encoder evidence. Therefore the diagnosis
is not “all encoder information was destroyed.” It is “the new representation
has not supplied a reliable incremental distinction that requires better search.”

## 6. What to change before another predictive experiment

1. **Preserve the existing evidence as an explicit invariant.** Define the
   uncompressed signed-margin reference and verify what an adapter preserves.
   Keep the baseline bypass. Treat probability-distance substitution as a model
   change, and bound or expose sketch margin error rather than assuming distance
   preservation is enough.
2. **Target residual ranking ambiguity using training-only information.** Define
   geometry supervision relative to the cross-fitted baseline and hard competitors,
   with query weighting and regularization declared before external scoring.
   Avoid fitting a map to the diagnostic outer outcomes reported here.
3. **Retain signed and cross-coordinate contrasts when justified.** Compare a
   controlled adapter that can represent them against the current squared-axis
   adapter. Do not automatically add all 56 omitted axes, and do not count context
   rescaling as new chemical dimensions. Test uncertainty covariance rather than
   presuming it helps.
4. **Require a training-side search opportunity before claiming one.** On the
   proposed feature space, demonstrate objective gaps missed by greedy and closed
   by actual Voracity under equal inputs and budgets. Keep strong dense references.
   A better representation may improve both methods equally; that is a different
   result from demonstrating a Voracity search advantage.

These are design requirements, not changes executed in this audit. More data,
more features and a larger budget remain possible interventions, but the present
evidence does not show that any one would improve held-out molecular identification.

## Verification and evidence

All 91 repository tests pass. Five deliberate source removals each fail their
named assertion: support enumeration, sketch separation, head separation,
logit/probability distinction and squaring loss. Intact and restored controls
pass. These validate the diagnostic instrument, not an accuracy gain.

The receipt audit checks all 137 unique supports per case, numerical bounds,
saved forward/Voracity ties, pair counts, transition counts, quantiles, frozen
source hashes and unchanged original-study bindings. It does not independently
re-solve all 1,918 optimizations. Raw source fingerprints and logits were hash
verified and their projections checked against the existing input cache during
diagnosis. Holdout exclusion is enforced by the existing input loader and the
unchanged reservation hash; no new external ranker scores were generated.

- [Frozen protocol](GEOMETRY_DIAGNOSIS_PROTOCOL.md)
- [Results JSON](../evidence/molecular-diagnosis/results.json)
- [Per-pair receipts](../evidence/molecular-diagnosis/compression-pairs.json)
- [Audit receipt](../evidence/molecular-diagnosis/audit.json)
- [Removal controls](../evidence/molecular-diagnosis-controls/summary.json)
- [Reproduction](GEOMETRY_DIAGNOSIS_REPRODUCTION.md)

No native GIGI implementation or deployment changed.
