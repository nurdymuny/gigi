# Circle D0: measurable signal, but not a competitive ranker

Bee Rosa Davis · 10 December 2026

I tested the circle directly. It ranked candidates by distance, with no B0
correction, learned head, greedy selection or Voracity search controlling its
answer. It improves on the line-distance comparator and the scrambled-angle
controls, but it loses badly to ordinary fragment coverage. The registered gate
fails. I am not advancing this version to fusion or a Kaggle submission.

This is a result about one representation and its declared fragment weighting,
not a verdict on every geometric encoding. There is signal here, but much less
useful discrimination than the evidence already available to us.

## What was fixed before scoring

[Registration](REGISTRATION-CIRCLE-D0.md) was committed at `df0b0a8e` before
implementation. The scorer and synthetic gates were committed at `57512f7d`
before empirical scoring. These are repository registrations, not an external
preregistration service. Both follow the already-opened development data and
earlier results; this is exploratory evidence, not fresh confirmation.

All 256 external queries from the existing development fold 0 were included,
with their 33,991 unchanged candidates. Of those queries, 182 had common spectra
in the restored F3 cache; 74 had none. No additional spectrum was excluded by the
new adduct/charge rule. One query's truth was absent from its list.

The run used 742 cached spectra. Each retained its adduct and normalized
sqrt-intensity weights. Candidate measures used the existing neutral fragment
catalog, upstream ion offsets and +/-2H shifts, with uniform probability over
generated ions. Distances were averaged equally across each query's spectra.
There was no alignment over rotations and no collision-energy model.

The B0 reference used the saved nested five-head scores fitted outside this
entire 256-query block. It has additional encoder evidence; the equal-information
comparison is among the circle, line, mass+circle, scrambled-circle and coverage
arms. The raw challenge data, encoder and fresh holdout were not opened.
Reservation identities were read only to check development exclusion.

## Results

MRR@25, with the registered identity tie-breaking:

| Method | All 256 queries | Same 182 available queries | Correct first choices on those 182 |
|---|---:|---:|---:|
| Exact numerical mass-line W1 | 0.0781 | 0.1098 | 8 |
| Kendrick-circle W1 | 0.0967 | 0.1360 | 12 |
| Fixed mass + circle distance | 0.0987 | 0.1388 | 13 |
| Existing fragment coverage | 0.4732 | 0.6656 | 99 |
| Scrambled circle, seed 20261210 | 0.0683 | 0.0960 | 7 |
| Scrambled circle, seed 20261211 | 0.0766 | 0.1077 | 9 |
| Scrambled circle, seed 20261212 | 0.0641 | 0.0902 | 5 |
| Saved B0 ensemble, separate reference | 0.8532 | 0.8757 | 145 |

Unavailable geometry receives zero reciprocal rank, with no B0 fallback. This
explains part of the full-cohort deficit but cannot explain the poor comparison
on the same 182 available queries. These are local development scores, not
Kaggle scores or predictions of leaderboard performance.

The primary circle-minus-comparator differences over the fixed 256 queries were:

| Comparator | MRR difference | Paired 95% bootstrap interval |
|---|---:|---:|
| Line distance | +0.01860 | [+0.00525, +0.03339] |
| Mean RR of three scrambled controls | +0.02699 | [+0.00631, +0.04926] |
| Fragment coverage | -0.37651 | [-0.43017, -0.32424] |

The preregistered gate required improvement over all three, using one-sided
bootstrap lower bounds at 0.05/3. It passes the first two comparisons and fails
coverage. The intervals describe fixed scores on this development sample; they
do not account for the project's preceding representation choices.

Mean within-query truth-versus-decoy AUC was 0.6231 for the circle, 0.5825 for
line distance, and 0.9423 for coverage. Thus the circle does not simply return
random order, but broad discrimination does not translate into good first ranks.
On the common available queries, it rescues two B0 top-1 mistakes and damages
135 B0 top-1 successes. There is no case for replacing B0 with this scorer.

## What the numerical and code controls establish

- 17 synthetic/unit tests pass. Tests were written before the implementation;
  their first run failed because the implementation did not yet exist.
- Nine actual source-removal mutants fail the targeted assertions. They remove
  wrap-around, angles, mass correspondence, weights, absolute-mass retention,
  square-root weighting, holdout exclusion or candidate-order checking. One
  checks the end-to-end score output when angles are removed, rather than only
  testing a helper in isolation.
- Circular W1 matches an independent transport LP on 40 synthetic measures.
  After the run, 12 full real spectrum/candidate comparisons also match the LP;
  the largest absolute discrepancy is below 7.4e-16 cycles. Their mass-line
  distances agree with SciPy within 1.5e-12 Da.
- Every one of 84,151 spectrum/candidate peak masks matches the frozen coverage
  implementation: 5,050,695 peak decisions. The maximum difference from the
  upstream float32 mean-coverage result is 2.98e-8.
- A separate audit reconstructs all 2,048 query/method ranks from saved scores
  and verifies all 266 pinned input files, source hashes and output hashes.
- Scoring, preflight and worker startup took 23.53 seconds on four CPU workers;
  subsequent reporting/audit time is separate. No GPU or new encoder pass.

The implementation therefore computes the stated objective accurately. There
is no evidence here of an optimizer gap or a baseline suppressing the circle's
effect. This time the geometry directly determines the ranking.

## What remains unresolved

The circle identifies shifts by P=14.01565006446/14, approximately 1.001 Da,
as well as shifts by a whole CH2 unit. That is an aggressive quotient for
identification. A planted alias test shows the loss; the product arm retains
absolute mass but barely improves the observed ranking. This does not isolate
the quotient as the cause of failure.

There were 366 duplicate candidate representations counted beyond the first
copy within each available list, both for the original catalogs and for the
exact floating-point circular signatures. No extra exact collisions appeared
under that diagnostic. Near-collisions and loss of useful ordering can still
matter. Only three available queries had a circle-score tie involving the truth;
averaging over tie orders changes circle MRR from 0.1360 to 0.1387. Tie-breaking
cannot explain the gap to coverage.

Another unresolved assumption is the measure itself. A catalog describes
fragments that *could* occur, not their measured probability of occurring.
Balanced transport with uniform candidate weights requires all that hypothetical
mass to participate. Coverage asks how much of the observed spectrum has any
plausible explanation. The large gap makes this weighting/objective distinction
worth investigating, but this run does not establish causation or justify
silently changing the objective and trying again.

The three nulls independently randomize mass coordinates while retaining counts
and weights. They remove mass correspondence as well as neighborhood geometry;
beating them does not isolate a uniquely Kendrick-specific mechanism.

I have the bounded answer I wanted: this circle contains some signal, but this
registered encoding is not sufficient for accurate candidate ranking. No fusion,
new training or submission follows automatically from these results.

## Reproduction and receipts

[Code and instructions](../../../research/kendrick_circle_20261210/README.md),
[aggregate results](../../../research/kendrick_circle_20261210/results.json),
[removal controls](../../../research/kendrick_circle_20261210/controls.json), and
[independent verification](../../../research/kendrick_circle_20261210/verification.json).

Private candidate-level files remain outside git, in the run directory recorded
in the local preflight receipt. Source and aggregate receipts are sufficient to
review the method; replay requires the existing private prepared workspace.
