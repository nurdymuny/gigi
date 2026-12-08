# Fold-if-possible v1: reversible structure before sparse search

Frozen before fitting or scoring this extension. All work uses only the old
1280 development molecules. Fresh reservation hash
`a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d`
remains binding: 4096 test and 2048 validation identities are sealed.

## Scope and mathematical contract

This v1 is a lossless change of feature coordinates, not literal protein folding,
manifold discovery, a new chemistry model, or full-rank dimensional reduction.
It keeps both shared and contrast directions. Sparse selection can express a
coupled raw-bit pattern with one coefficient, but that coefficient may involve
two original bits. Report both selected coefficients and original-bit coverage.
Greedy and Voracity get precisely the same folded dictionary and budget grid.
The protocol makes no guarantee of improved held-out ranking.

Use the existing two common 64-bit screens (variance and hash) from the previous
working-set experiment, with exactly its training-only inner/full fold IDs and
cached bit sets. Verify each source fold's hash and membership. No new marginal
gain screen or outcome-informed grouping is introduced. The screen itself is
not claimed to explore every useful group among all 10226 original bits.

For each training partition, center candidate rows separately within each query.
Estimate covariance with equal total weight per molecule (equal weight per
candidate inside a molecule). Scale each coordinate by its training within-query
standard deviation; zero-variance coordinates use scale 1. Pair only features
whose correlation has magnitude >=0.5 with a consistent sign in the full training
partition and both deterministic molecule halves (sorted training indices,
alternating membership). Require at least eight molecules per half. No answers,
targets, validation rows or test rows enter the covariance or grouping.

Sort eligible pairs by descending minimum of the three absolute correlations,
then original coordinate indices. Greedily match disjoint pairs. This pairing
heuristic is shared by every downstream selector and is not a novelty claim.
Unpaired coordinates remain as they are. No eligible pairs means an explicit
`unfolded_no_stable_pairs` fallback; too few groups means
`unfolded_insufficient_groups`. Invalid numerical inputs are refused.

For standardized coordinates i,j with stable sign s in {-1,+1}, use

    shared   = (x_i + s*x_j)/sqrt(2)
    contrast = (x_i - s*x_j)/sqrt(2)

This constructs an orthogonal U, z=(x/scale) U. Inversion is x=z U^T scale.
Both directions remain, regardless of variance or their marginal target score.
Check orthogonality and reconstruction. No evidence is assigned to a discarded
"noise" channel. A low-variance direction is not presumed useless.

## Fair evaluation and fallback

Use the previous four repetitions of five-fold development CV and its inner
20% validation partitions. Fit folds independently on inner training and outer
training. Freeze raw and folded models and select only on inner validation.

Compare raw/folded forward, forward+swaps and actual native V2 at budgets 1,2,4.
Also compare raw/folded listwise L2 models using all available working-set
coordinates. Native subset proposals use the original residual-margin least-
squares adapter, exact augmented QR and source/reference parity. Selected
supports are refitted with the same full-candidate listwise objective and
training-only scaling. The merged score remains the fixed starting baseline;
this is an isolated representation/selector study, not a joint fit of all eight
auxiliary scores with bit corrections.

For every representation/method, tune penalties [0.001,0.01,0.1,1,10,100] and
sparse budgets on inner MRR. Include a zero-correction candidate explicitly.
Ties prefer zero correction, then smaller budget, then larger penalty. Refitting
on full outer training uses the chosen configuration. These changes apply to
both raw and folded methods; rerun raw comparisons rather than borrowing the
previous, differently tuned scores.

Report forced-folded and raw results, plus `if_possible` per selector: choose
folded only when its best inner MRR is strictly greater than raw; ties retain raw.
This acceptance rule is identical for greedy and Voracity and never uses outer
scores. A structural fold and an accepted predictive fold are distinct events.

Primary descriptive contrasts: folded V2 minus folded greedy (search value),
folded greedy minus raw greedy (representation value), if_possible V2 minus
if_possible greedy, and each against the unchanged baseline. Dense working-set
models are separate higher-capacity references. Keep all declared comparisons.
Average four out-of-fold scores per molecule before a 2000-draw paired bootstrap
(seed 628431). These are correlated development CV results with conditional
descriptive intervals, not fresh confirmatory evidence or multiplicity-adjusted
significance claims. No fresh inference or scoring is authorized by a good CV
result alone within this protocol.

## Removal-sensitive controls

Start with failing tests. A planted nearly equal feature pair must have a
one-coordinate contrast solution after folding that raw one-coordinate selection
cannot recover. Replacing U with identity must fail this assertion. Deleting
the contrast must fail both reconstruction and recovery tests. Remove the
split-stability requirement and a sign-flipping pair must fail its refusal gate.
Fit on held-out rows and the training-invariance test must fail. Remove the
inner-validation acceptance rule and the raw-preferred fixture must fail.
Raw/folded permutations, scales, footprints and input binding must be explicit.

Run the live geometric ablations on folded planted inputs and directly compare
full and compressed losses. Preserve the existing independent production Rust
source-removal evidence for backward search, dual normalization, swaps and
forward retention. Report real-data ties honestly. The tests establish that
mechanisms can matter on planted cases, not that they help these molecules.
