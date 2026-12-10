# Buoyancy D0: candidate prior and fingerprint-interaction ranking

Bee Rosa Davis · 10 December 2026

Registered before descriptor computation, buoyancy scores or parameter selection.
This follows Circle D0. It uses repeatedly opened development data and is not
fresh confirmation. No fresh-holdout spectra/labels, Tier 0 proxy, encoder run,
catalog expansion, external download or Kaggle submission is authorized here.

## Available evidence and question

The candidate pool has packed fingerprints and SMILES. Cached NP-likeness is
incomplete, so it is not used. Compute RDKit's frozen NP_Score uniformly on every
distinct PID appearing in the existing 1,280 development candidate lists. Its
external pretrained model is a descriptor, not a newly trained encoder; chemical
disjointness from its historical training corpus is not established. Do not use
pool source IDs, train_sid, missingness, documentation counts or guessed occurrence
counts as features. LOTUS organism counts are not available locally in this stage.

The question is whether a structure-derived prior helps B0, and whether interactions
between candidate fingerprints add anything beyond that prior. This tests a
specific available-property version of buoyancy, not every proposed metadata prior.

## Frozen mathematics

Let s be the existing B0 ensemble score, phi the RDKit NP-likeness score centered
within the candidate list, and K the binary Tanimoto kernel of the existing 10,226
fingerprint bits. Include its unit diagonal. Do not row-normalize or divide by
candidate count. All vectors keep the original identity/PID order.

Minimize over the probability simplex:

F(p) = -(s + beta*phi)^T p + sum_i p_i log(p_i) + lambda/2 * p^T K p.

Temperature is fixed to 1 in B0 score units. NP_Score is not a calibrated log
prior, and B0 is not a calibrated likelihood; no Bayesian-posterior claim is made.
The solution satisfies p=softmax(s+beta*phi-lambda*Kp). Rank by the corresponding
logits, not rounded probabilities, to avoid underflow ties. beta=lambda=0 must
return original B0 scores exactly.

Use beta in {0, -0.5, 0.5, -1, 1} and lambda in {0, -0.75, 0.75, -1.5, 1.5}.
Zero-first order breaks equal calibration-loss choices in favor of the simpler
model. Positive lambda repels similar candidates; negative lambda attracts them.
No grid expansion after scoring.

For K_ij in [0,1] and probability difference v with sum(v)=0,
||Kv||_infinity <= ||v||_1/2. Softmax is 1-Lipschitz from infinity norm to 1-norm:
its derivative maps a bounded vector h to p*(h-E_p h), whose 1-norm is at most
sqrt(Var_p h) <= ||h||_infinity. Thus the fixed-point map contracts in 1-norm
by at most |lambda|/2 <= .75. This avoids an unnecessarily candidate-count-dependent
spectral-norm bound. Iteration starts at softmax(s+beta*phi), with residual <=1e-11
required within 500 steps; otherwise refuse. Report iteration and residual maxima.

The stationary point is the unique minimizer. For lambda>=0, the binary Tanimoto
kernel is PSD. For negative lambda, on the simplex tangent the entropy Hessian
obeys sum v_i^2/p_i >= ||v||_1^2. Also v^T K v <= ||v||_1^2/2: same-sign terms
sum to at most ||v_+||_1^2+||v_-||_1^2 and cross terms are nonpositive. Hence
strict convexity holds for |lambda|<2. Positive mass follows from the entropy
boundary derivative. These bounds assume nonempty binary fingerprints and the
stated kernel, not arbitrary learned matrices.

## Leakage-safe comparison

Use the already saved nested B0 block scores: each 256-query block was scored by
five heads trained entirely outside that block. Check every head's training and
tuning exclusion, score hashes, groups hash and original fold hashes.

Within each block use the two existing deterministic 128-query halves from the
GN nested registration. Choose beta/lambda on one half and score the other, then
reverse. Do not calibrate on scores produced by heads trained on the calibration
or evaluation queries. No B0 refitting is needed. All 1,280 queries are evaluated
once. These are dependent cross-fitted estimates; intervals are conditional on
the saved scores and the chosen experiment, not protection against prior reuse.

Select grid parameters by mean per-query listwise negative log likelihood on
calibration queries with a listed truth; missing truths are omitted from fitting
and count as zero MRR at evaluation. Held-out labels are used only for final
scoring, not selection. All candidate lists remain unchanged.

Arms:

- B0 unchanged.
- NP descriptor alone (descending phi), descriptive; no spectrum evidence.
- B0 + prior: select beta, lambda=0.
- B0 + interactions: beta=0, select lambda.
- B0 + prior + interactions: select the full grid.
- B0 + prior + shuffled interactions: independently select the same grid using
  a fixed query-specific permutation of K rows and columns, leaving scores,
  prior, identities and kernel eigenvalues unchanged. Seed 20261210; no best-null
  selection. This breaks which fingerprint belongs to which candidate.

Report MRR@25, top-1, NLL on present truths, changes in correct-candidate rank and
candidate order, parameter choices, and the range/median size of prior and kernel
corrections. Identity lexicographic ties, no score rounding. Report descriptor
truth-vs-decoy AUC with half-credit ties as descriptive evidence, not a selection
gate: an AUC of .5 alone cannot rule out conditional or nonlinear usefulness.

Two claim gates, with paired query bootstrap (10,000 resamples, seed 20261210):
1. Prior benefit: B0+prior minus B0 one-sided .025 lower bound >0.
2. Interaction benefit: full minus prior AND full minus shuffled-full both have
   one-sided .025 lower bounds >0 (an intersection requirement for this claim).
Report ordinary two-sided 95% intervals too. No full-model gain is attributed to
geometry if it is already obtained by the prior. No automatic submission or proxy
reuse follows even from a passing gate.

## Before real scoring

Write tests first. Check exact B0 endpoint, candidate permutation equivariance,
kernel entries against independent set intersection/union, solver against an
independent constrained optimizer, and the stated contraction residual. Plant
separate attraction/repulsion ranking fixtures. Removal of the prior, kernel
off-diagonal relationships, equilibrium iteration, or calibration/evaluation
exclusion must make the corresponding assertion fail. Mutation failures must be
assertions, not imports or syntax errors. Check a wrong candidate order is refused.

Duplicate identity rows are refused before kernel construction. Distinct structures
with identical fingerprints are retained and reported: this model is list-dependent,
not invariant to arbitrary added decoys. A planted list-composition sensitivity
test records that limitation; it is not disguised as a stability guarantee.

Freeze local model/helper hashes and commit source before real scoring. All
candidate-level structures, descriptors, kernels, scores and per-query receipts
stay outside the public repository. Publish code, tests, aggregate receipts and
an honest results note. This is Python research code, not a deployed GIGI verb.

## Sources and corrections to the parked proposal

RDKit NP_Score source: https://github.com/rdkit/rdkit/blob/master/Contrib/NP_Score/npscorer.py
Local copies and model are hash-pinned for replay. No public notebook is executed.

The parked note's Bayes corollary needs a scale correction: when s/T is a log
likelihood and phi is log prior, beta must equal T, not 1, unless T=1. That
corollary does not justify treating an arbitrary NP descriptor as log prior.
This experiment instead estimates its coefficient in the inner calibration split.
