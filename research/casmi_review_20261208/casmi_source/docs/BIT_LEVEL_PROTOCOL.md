# Bit-level correction experiment v1

Prespecified before constructing or scoring bit-level models. Original pilot
results remain unchanged. The 1280 opened molecules are development data;
the fresh reservation in evidence/bit-holdout is not opened by these scripts.

## Reservation

Exclude all 1280 old canonical identities and every published positive-encoder
training identity. Hash-sort eligible remaining identities with seed 2026120601:
first 4096 test, next 2048 validation, remainder eligible training pool (47357).
No fresh spectra, features, labels or scores are used in development CV. Reserve
files are immutable. Historical upstream exposure limitations still apply.

## Development gate

Reconstruct each old query's mean merged-spectrum logits from the original
view order. For candidate c, bit b, use x_gcb = f_cb z_gb / t_g, where t_g is
the within-query standard deviation of the original merged score (floor rule:
use 1 when standard deviation <=1e-12). Retain the original merged score divided
by t_g as baseline b_gc. Verify sum of bit contributions matches that baseline.
No chemical labels enter contributions or candidate generation. Original
candidate lists, misses and scoring identities are unchanged.

Fit a positive baseline temperature beta on training molecules only, then
score beta*b + X*delta. Zero delta exactly retains baseline rankings. Train
delta by molecule-mean full-candidate softmax cross entropy plus L2 penalty.
Scale feature columns by their training-only molecule-weighted RMS, floor 1e-6.
Do not infer feature scales, temperature, screen or penalties from held-out rows.
Molecules without an available answer supply no training loss; they still score
zero. Single-candidate groups have zero ranking loss and remain in evaluation.

Compare dense bit corrections with the unchanged merged score and identically
trained corrections using eight base features and 32 context features. The latter
two use the original label-free per-query feature standardization. Penalty grid:
0.001, 0.01, 0.1, 1.0. For each outer fold choose the penalty by MRR on a
deterministic inner 20% validation split of the outer training identities.
Refit with that penalty on the entire outer training partition. No fixed 0.858
score is used as a theoretical ceiling or as a substitute for a paired comparison.

Four repetitions of five-fold CV, seeds 2026120610..2026120613. Within each
repetition sort molecule identities by seeded SHA-256 and assign round-robin
folds. This is independently specified CV, not a reproduction of the reviewer's
unprovided folds. Report all out-of-fold scores and fold-specific tuning.
For descriptive paired intervals average each molecule's four out-of-fold
reciprocal ranks and bootstrap molecules (2000 draws, seed 628431). Repeated
folds share training data; these intervals do not include full refitting or
model-selection uncertainty and are not a fresh confirmatory test.

The development gate is promising only if dense bit correction exceeds both
base-feature families in mean MRR and the paired descriptive lower bounds are
positive. Otherwise report no demonstrated headroom under this implementation;
do not infer that sparse models or other representations cannot improve. Keep
the fresh test sealed. The gate determines whether to spend on new encoder
inference and a confirmatory trial, not whether to erase an unfavorable result.

## Bounded geometry experiment

Use the same candidate contributions, loss, training identities, negative
selection and tuning for all sparse selectors. Working sets contain up to 64
bits, using a declared label-free within-query variance ordering; use a second
identity-independent hash ordering of variable bits as sensitivity analysis.
Only training rows determine variability and independent-column eligibility.
Every selector receives the exact same working set for a given fold/rule.
Report how much of the 10226-bit representation these working sets cover; never
call this exhaustive search over every bit combination.

Forward, forward+swaps, backward, hybrid and V2 must use the actual pinned GIGI
engine. V2 executes forward and eligible backward search, retains the better
least-squares candidate and applies strict swaps. Report backward refusals.
Budgets 1, 2 and 4 apply equally to sparse methods. These are single working-set
fits, not repeated four-bit rounds disguised as a four-bit budget.

Geometry uses training positive-minus-negative pairs (up to eight negatives,
ranked by the unchanged merged baseline, ties by identity), equal total squared
target weight per molecule. The target is the residual margin after the
calibrated baseline: (1-beta*(b_positive-b_negative))/sqrt(m). Normalize pair
columns from training only. Streaming QR of the augmented [D,y] preserves all
rows' subset losses, including perpendicular energy; send the resulting at-most
65-row problem to GIGI. More rows do not guarantee rank or conditioning.

The selected native support is then refitted with the same listwise objective
as the dense models. Native dual deletion remains a least-squares proposal
mechanism, not an exact listwise deletion identity. Refit and penalty/budget
selection must be nested inside outer CV. V2's training-loss safeguard does not
extend to the refitted rank score. Dense regularized models are separate accuracy
references with larger capacity, not equal-sparsity competitors. Include
elastic-net and ridge comparisons on the same representation where applicable;
clearly distinguish pairwise squared-loss fitting from listwise fitting.

## Required controls and fresh-test release

Start with failing tests. Then deliberately remove each geometric mechanism
on fixtures where backward search, swaps and retained-forward selection have
different predetermined answers. Require the original/restored tests to pass
and broken mechanisms to fail assertions, not crash on import. Include exact
QR residual-energy preservation, bit-order/dot-product alignment, molecule
weighting, gradient finite differences, training-only scaling and separation
from every fresh identity. Persist exact native requests/responses and source
hashes. A real-data ablation may tie without invalidating a sensitive planted gate.

Before any fresh test, freeze the final method, all settings, trained model,
candidate/data audit, evaluation script and validation-selected comparator.
Audit fresh exact peak copies across development/training/evaluation boundaries.
Use the same upstream exposure caveats and no answer insertion. Report the
single fresh result regardless of direction. No production engine changes or
deployment are part of this research harness.
