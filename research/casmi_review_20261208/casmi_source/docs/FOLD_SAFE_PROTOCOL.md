# Fold-excluded FPNet ranking pilot, protocol v1.1

Frozen before inference or ranking scores, December 6, 2026. This tests whether
Voracity improves evidence selection on real CASMI training spectra. It is a
local validation experiment, not a leaderboard submission. The full Fox
ensemble is a separate reproduction target: its all-training-data models are
ineligible for an unseen-molecule local holdout. This pilot must not be described
as reproducing or beating the complete Fox ensemble.

## Inputs and separation

Use the published `dmitriigluzdov/casmi26-fold-safe-fpnet` model 0, SHA256
`ddf6eaaa8e541a16e3f0357ed30f0346e529054f75d5619aedb6024dcb1bd7f0`,
with its original architecture and 10,226 selected fingerprint bits. Validate
downloaded files against the publisher's manifests. Load tensor weights with
PyTorch `weights_only=True`. This independently checks files and split
membership, not the author's historical training execution.

Recompute identities of all 275,810 published training structures under RDKit
2026.03.3 and the official stereo-before-tautomer rule. Exclude fold-0 identities
that alias any model-training identity. Natural-product panel identities are
not part of this pilot. Hash canonical identities with seed 628431 into
60/20/20 training/validation/test roles. Within each role, use the smallest
`SHA256('cohort-v1:628431:' + identity)` values: 512 training, 256 validation,
512 test. Save all raw identity members and the cohort checksum before inference.
No selection depends on model success, candidate presence, or number of candidates.

All measured spectra of a selected identity remain in its role. Retain up to
eight spectra per polarity, ordered by original Parquet row index. Audit exact
peak-list duplicates against other roles and model-training spectra before
fitting; ambiguous cross-role measurements must be reported and excluded from
inputs, without removing scored molecules. Do not use the downloaded placeholder
competition test for local model selection.

## Candidate generation and evidence

Use the fixed 710,701-entry training-plus-COCONUT structure catalog published
with the baseline. A structure catalog containing a test identity is allowed;
its labeled test spectra are not model-fitting inputs. Generate a union of
10-ppm windows around neutral masses calculated from **measured** precursor
m/z and recognized adducts. Unknown adducts produce no mass window. Never insert
the answer or use its formula/mass. Deduplicate candidates using official
identity, retaining the first pool row before ranking. Missing answers score
zero in the primary metric. This is closed-catalog identification, not discovery
of structures absent from the catalog.

Use the original FPNet peak preprocessing and checkpoint. Infer each retained
spectrum and a merge per polarity using the original merge routine. The latter
reproduces the baseline's same-polarity merge convention, including its first
spectrum's precursor/adduct. Disclose that convention and retain single-spectrum
scores as an independent baseline. Float32 logits follow the model's supported
GPU autocast computation; all ranking fits use float64.

Eight base features: mean, maximum, minimum and merged fingerprint dot-product
scores; soft fingerprint Tanimoto; negative mean absolute log-element error;
negative minimum absolute precursor ppm error; mean fragment-intensity coverage
from the original fragment library and matching routine. Query-relative centering
and scaling use candidate features only, never truth. Add three interactions per
feature: fraction positive-mode spectra, known mean energy at least 30 eV, and
more than one available spectrum. Total 32 candidate-evidence columns. Missing
energy gives a zero high-energy interaction and is counted in the report.

## Fitting and comparisons

For each training molecule whose answer is present, take up to eight highest
mean-FPNet-scoring incorrect candidates, ties by candidate ID. Every learned
method gets the same positive and these negatives; all score the full common
candidate list. Pairwise regression uses positive-minus-negative rows, target
one, weight `1/sqrt(number of negatives)` so each molecule has total weight one.
At most 4,096 fit rows. Fit column norms on training pairs only. Remove zero
columns and choose a fixed-order independent column subset on the training
matrix, incrementing its SVD rank at relative tolerance 1e-12 after column
normalization. Every method receives that same subset. Preserve near-collinear
columns above this rank threshold; the 1e6 condition refusal is unchanged.

**Prescore amendment, December 6:** v1 dropped only zero columns. Before any
ranker fitting or validation/test score, the context construction was found to
imply exact dependencies. For example, mean and maximum single-spectrum scores
are equal when there is one spectrum, so their difference equals that difference
times the multiple-spectra flag. Leaving both coordinates would structurally
disable the backward method. The common training-only rank rule resolves this
without choosing features by validation or test performance. Unit/removal
controls require redundant columns to disappear and near-collinear columns to
remain. The molecular cohort and chemical features are unchanged.

Compare mean and merged FPNet, best single feature, reciprocal-rank fusion,
forward OLS, forward plus swaps, backward only, hybrid without swaps, full
Voracity, ridge, elastic net and LightGBM LambdaRank. Sparse methods have budget
four; no test tuning. Ridge alphas {0.001, 0.1, 10}; elastic-net alpha
{0.0001, 0.001, 0.01}, l1_ratio 0.5; LambdaRank leaves {7,15,31}, 200 trees,
learning rate 0.05, min_child_samples 10, deterministic seed 628431, four threads.
These are three configurations each for dense learned baselines. No optimizer
gets extra labels. A backward refusal is recorded, not relabeled as success;
the complete Voracity method retains its forward fallback.

Before any score is opened, add an explicit no-context Voracity ablation using
only the eight base columns. Exhaustively enumerate supports up to size four
within those eight columns as a training optimization diagnostic. This does not
claim exhaustive optimality over the full 32-column evidence representation.

Select strongest baseline and all tuning choices using validation MRR only;
write choices and hashes to disk before computing any final test MRR. Report
all methods, candidate recall, top-1/5/25, molecule-mean MRR@25, timings, memory
where available, and paired 2,000-resample molecule bootstrap intervals. A gain
requires the interval for Voracity minus the validation-selected strongest
baseline to exclude zero. A training-loss gain is not a ranking-accuracy gain.
Use the native GIGI implementation and independently check its support,
coefficients and loss against the Python reference.

## Controls

Mechanism-removal controls on disposable source copies must fail by assertion:
identity separation, official canonicalization order, per-molecule weighting,
training-only normalization, contextual score interactions, measured-mass
windows, deterministic truth-independent tie-breaking, retained forward answer,
backward search, and swaps. Synthetic controls demonstrate that gates can fire;
they do not guarantee any real-data ablation loses. Report real ablations even
when they tie. Fit a shuffled-training-label negative control using the same
inputs and disclose its score; never shuffle or train on final test labels.
Also report a seeded uniform-random ordering of the same candidates, so easy
one-candidate windows are not mistaken for evidence that shuffled labels work.

## Limits and follow-up

Public pretrained fingerprint bit selection used the catalog, including held-out
structures; this is declared transductive structure vocabulary, not withheld
catalog discovery. The published training code also draws negative candidate
fingerprints from the full catalog. Thus the exclusion concerns the molecules'
positive labeled spectra, not every exposure to their structures as candidate
decoys. Published aggregate holdout evaluations may also have informed upstream
development; this is not a prospectively collected independent validation set.
The split is molecule-disjoint, not scaffold-disjoint.
This audit cannot establish absence from every upstream
source used by a third party. Full Fox reproduction needs its complete input
stack and compatible compute, and must be scored on genuinely independent
data or a hosted hidden evaluation. No leaderboard claim follows from this pilot.
