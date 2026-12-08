# Why the fold result did not transfer, and what must change first

This is a retrospective audit of the frozen development runs, not another
prediction experiment. No new model was fitted or tuned. The fresh reservation
remains sealed. Reproduce the measurements with:

```powershell
./.venv/Scripts/python.exe scripts/diagnose_voracity_limits.py
```

The machine-readable evidence is `evidence/voracity-diagnosis/diagnostics.json`.
It binds all 40 input reports and the reservation by SHA-256, verifies native
receipt hashes, and uses the existing loader's input hashes and exclusion check.
Only the original 1280 development molecules are accessed.

## Finding 1: the selector is solving the wrong intermediate problem

The selection adapter in `casmi/bit_geometry.py` constructs up to eight negatives
per training query, using their unchanged baseline order. Write the baseline
score as b, its fitted positive calibration as beta, and the correct-minus-wrong
feature vector as d. Its target and objective are:

    y = 1 - beta * (b_correct - b_wrong)
    L_select(theta) = sum_query mean_negative (d theta - y)^2
                   = sum_query mean_negative (final_margin - 1)^2.

It therefore penalizes a correct margin of 10 by 81, and a wrong margin of -1
by 4. A selection that shrinks a confidently correct gap can improve this
objective substantially without fixing a single rank. The subsequent listwise
refit uses a different objective, after the support has already been chosen.

Measured at zero correction, **95.965%** of the initial selection loss in the
variance-screen audit came from already-correct margins above 1; only **3.977%**
came from wrong or tied pairs. The hash-screen values were **95.955%** and
**3.987%**. These are fractions of initial squared loss, not fractions of
optimization time, gradient norm or final ranking errors. Large correct-margin
pairs constituted about 86.4% of the selected pairs.

Calibration was recoverable from nonzero saved models in 18/20 variance and
19/20 hash full fits. The remaining fits selected zero correction for all saved
models; this audit does not fit a new calibration to fill that gap. Repeated
training folds overlap, so these counts are descriptive, not independent samples.
The script also reconstructs each saved raw greedy k=4 residual directly from
the original pair rows and checks it against native GIGI loss; loss changes by
margin bin are retained in the evidence.

For those saved raw greedy four-feature fits, **all net reduction** in the
squared selection loss came from the large-correct-margin bin. In aggregate,
the other two bins became worse under that same surrogate:

| Screen | Loss reduction, correct margin >1 | Loss reduction, correct margin 0–1 | Loss reduction, wrong/tied |
|---|---:|---:|---:|
| Variance | +30532.82 | -673.40 | -595.03 |
| Hash | +23382.78 | -894.46 | -2239.03 |

Positive means lower squared loss; these are sums across the overlapping saved
fits, not MRR changes. This describes the unregularized subset proposal **before**
listwise refitting and does not describe every validation-selected budget. The
direct uncompressed losses match the saved native results to at most
3.64e-11 absolute error.

**Conclusion:** objective mismatch is verified in the implementation and is
material in the measured loss. It is not yet a causal demonstration that fixing
the mismatch improves held-out MRR. Listwise refitting alone cannot undo an
earlier choice to omit a useful feature.

## Finding 2: screening removes some distinctions before Voracity runs

The full fingerprint has 10226 bits; the native working set has at most 64.
Variance and hash screening do not certify preservation of candidate distinctions.

Across the 5120 query-fold evaluations per screen (1280 molecules, four repeats),
1304 had an available correct candidate below the baseline winner. In **187/1304
(14.34%)** variance-screen cases and **156/1304 (11.96%)** hash-screen cases, the
64 selected features were exactly identical for those two candidates, while
the full bit vectors differed. These are repeated query-fold counts, not 187 or
156 independent molecules.

For such a pair, every linear correction on the working set adds the same amount
to both candidates. With positive baseline calibration their existing order
cannot improve. An invertible fold of those same columns cannot restore the lost
distinction. Full-bit differences show a distinction was discarded, not that a
learnable, generalizable weight for it necessarily exists.

Fourteen development answers are absent from the candidate lists entirely
(56 repeated query-fold cases per screen). A reranker cannot recover those;
they are a separate candidate-generation limit, not the main explanation for
the remaining errors.

## Finding 3: the toy's useful direction was planted; the real objective did not select it

In `tests/test_folding.py` and `scripts/check_fold_native.py`, the target is
explicitly the standardized difference of the two columns. The constructed
shared/contrast basis therefore contains the answer as one coordinate. The
fixture correctly tests recovery and contrast preservation, and both greedy
and Voracity pass. It does not establish that real fingerprint correlations
identify a direction useful for chemical ranking.

The real fold uses stable, label-free covariance and a disjoint pair matching;
it does not use candidate confusion or the current ranking objective. It found
4–13 stable pairs in every variance-screen full fit. Of the 20 selected folded
V2 models, 13 used a nonzero correction. Together those models selected **zero
contrast coordinates**, 11 shared coordinates and 31 unpaired coordinates.
The hash screen found no stable pairs and used the identity fallback.

This is direct evidence that the selected real models did not use the mechanism
that made the toy easy. It does not prove those contrasts are useless: the
selection target itself is misaligned, and the working set is narrow.

The notebook-inspired exact row quotient preserves its declared observable, but
only saves about 0.00075%–0.00308% of selected-model rows here. It is a correctness
capability, not a demonstrated practical acceleration on this dataset.

## Finding 4: extra search almost never changes the selected solution

The audit inspects all inner and full native receipts, not just the final model.
All 480 V2 proposals completed the eligible backward route. Among the **240
full-training proposals**, V2 differs from forward in only **3**: two raw and one
folded variance-screen proposals. None of those full-training proposals accepts
a swap. The backward branch is selected in those three cases. Across inner
proposals there are 12 backward selections and one accepted-swap proposal;
the raw/hash and identity-folded/hash runs duplicate each other's inputs.

At the validation-selected nonzero budgets, every final V2 model uses the
forward branch with zero accepted swaps. Thus the production mechanisms are
executing, but the current working dictionaries and objective provide almost
no advantage over their retained greedy candidate. This is not evidence that
the numerical backward or swap mechanisms are broken. Nor is it proof that
forward is globally optimal: these are bounded heuristic searches.

## Finding 5: the latest experiment omits evidence in the stronger baseline

The bit correction starts from merged FPNet alone (MRR 0.829884). The archived
eight-feature listwise model scores 0.856219 and also uses single-spectrum,
element, precursor and fragment evidence. The current bit experiment does not
fit a correction on top of that stronger model. Within each comparison all
selectors got identical information, but the experiment did not answer whether
Voracity can add value to the best existing evidence combination.

The earlier negative dense-bit gate is also not proof that sparse bit selection
cannot work. Its feature family was not nested in the eight-feature model, its
penalty grid frequently ended at the selected boundary, and training-set size
was never varied. Insufficient sample size remains a hypothesis, not an
established binding limit. Neither additional GPU inference nor a larger budget
is justified as the first cure by these results alone.

## Changes required before another accuracy experiment

### 1. Make selection and refitting optimize the same ranking loss

First change the reference adapter, then consider a native ranking capability.
Keep the existing least-squares Voracity endpoint and its guarantees intact.
For a frozen baseline offset b and feature matrix X within each query q, use:

    s_q = b_q + X_q theta
    F(theta) = mean_q [logsumexp(s_q) - s_q,correct] + lambda/2 ||theta||^2
    p_q = softmax(s_q)
    g = mean_q X_q^T (p_q - e_correct) + lambda theta
    H = mean_q X_q^T (diag(p_q) - p_q p_q^T) X_q + lambda I.

This supplies task-dependent geometry: covariance under the current candidate
probabilities, rather than covariance of every feature variation equally.
The correct-candidate term supplies direction; covariance alone is not a target.
Listwise loss is an established ranking approach, not a novelty claim; see
[Cao et al., ICML 2007](https://www.microsoft.com/en-us/research/publication/learning-to-rank-from-pairwise-approach-to-listwise-approach-2/).
The formulas above are derivatives of the stated softmax loss, not a claim that
this surrogate exactly optimizes MRR.

Use this geometry to propose single, group, backward and swap moves. A quadratic
gain such as g_G^T (H_GG + damping I)^(-1) g_G / 2 is only a proposal score.
Account for already-selected variables when evaluating conditional proposals,
refit the proposed support under the actual F, and accept only measured F
improvement. Retain the same-objective greedy candidate. That can preserve a
training-loss safeguard; it cannot guarantee better unseen MRR.

The old static augmented QR is exactly sufficient for a fixed squared-loss
problem, not for this entire listwise objective. Probabilities and H change as
the model changes. Stream query-wise gradient/Hessian contributions or cache
the original prepared features with explicit model versions. Do not relabel a
fixed least-squares compression as an exact ranking engine.

### 2. Make the stronger baseline the zero-change candidate

Fit the eight-feature model on training data only. Training residual/selection
inputs must use cross-fitted baseline scores rather than predictions of a
baseline fitted on those same answers; inner/outer held-out scores come from
the corresponding training-only model. Freeze that baseline for the correction.
With correction zero, rankings must reproduce it exactly. Give every selector
the same baseline, candidates, scaling, folds and tuning budget.

### 3. Preserve relevant distinctions before enforcing the 64-column limit

Add a train-only, declared candidate-confusion/contrast coverage diagnostic
before screening. Explore bounded blocks or group proposals over the full
dictionary, rather than finding folds only after most bits have been removed.
Pair members must be available together when testing a contrast. Any screening
or fold learner must be identical across greedy and Voracity and learned only
inside the training partition. Query-adaptive inference can use candidate
features and baseline scores, never the unknown correct answer.

Exact preservation of every arbitrary 10226-dimensional distinction in 64
linear coordinates is not promised. Document which query family or score error
is certified; keep excluded contrasts accessible through another block, or
explicitly report an approximation. Equal sparse coefficient budgets and raw-bit
footprints must both remain visible in comparisons.

### 4. Require these pre-experiment gates

- A planted ranking case where shrinking a large correct margin improves the
  old squared loss but does not repair an error; the new decision gate must
  distinguish a genuine ranking/loss repair. Substituting the old objective
  must fail the intended gate.
- Finite-difference gradient/Hessian checks and exact listwise acceptance;
  disabling acceptance must expose a deliberately bad quadratic proposal.
- A complementary ranking fixture where greedy plus single swaps cannot find
  the planted group; group/backward removal must lose recovery. Also include
  a fixture where the greedy safeguard wins and a noise-only/null case.
- A screen that initially hides a distinguishing contrast; removing the new
  coverage/access mechanism must reproduce that failure. An unsupported
  certificate must refuse, not silently merge.
- Identical data and computational/tuning budgets for rank-aware greedy,
  greedy+swaps, actual rank-aware Voracity and regularized dense references.
  Distinguish changes from the objective, representation and search in separate
  comparisons. A ranking improvement from the new objective alone is not a
  Voracity search win.
- Zero correction exactly reproduces the strong baseline; deliberately leaking
  held-out answers into baseline fitting or fold construction must fail a
  membership/provenance gate.

Only after those gates pass should a new development comparison be frozen.
A learning-curve study or further training identities can then test the data-size
hypothesis, under a declared acquisition plan. Existing fresh validation and
test identities remain sealed until a separately authorized confirmatory run.

## Decision

The first necessary change is the **ranking adapter and its task-dependent
geometry**, followed by the baseline and pre-screen visibility contract. The
current native numerical routines have passed their controls; faster execution
cannot correct an objective mismatch or recover a distinction already discarded.
The audit identifies concrete design limits. It does not promise that repairing
them will make Voracity beat a well-matched greedy or dense baseline.
