# Circle D0: does a mass-defect representation distinguish candidates?

Bee Rosa Davis · 10 December 2026

Registered before implementing the scorer or inspecting its real-data scores.
The user authorized this diagnostic now; it supersedes the parked note's proposed
post-14-December start for **this test only**. This is exploratory development
evidence on a repeatedly studied cohort, not a new confirmatory evaluation.

## Question and scope

Does a Kendrick-circle representation distinguish true candidates from decoys on
measured spectra? Rank directly by geometry; do not bury it in a neural residual.
No Voracity/greedy selection, training, fusion, encoder inference, candidate
expansion, Tier 0 reuse, fresh-holdout access, or Kaggle action in this stage.
This is a Python research instrument in the GIGI repository, not a live GIGI verb.

The sample is all 256 external query indices of existing development fold 0,
selected by membership, not baseline errors or availability. Use the unchanged
candidate lists in the pinned development groups.json. Missing truths count as
zero reciprocal rank. Read reservation.csv **identities only** to enforce
exclusion, never its spectra or labels. Raw train.parquet is unnecessary.

Use the restored F3 header peaks, retaining individual spectra and their adducts.
Header intensity is I: weights are sqrt(I), normalized per usable spectrum.
Average distances and coverage equally across usable spectra. Use only known
single-molecule, single-charge adducts (n=1, z=1 in the upstream table); report
excluded spectra. Zero-weight/empty spectra are unavailable, not a zero distance.
No B0 fallback for unavailable geometry. Report full-cohort and common-availability
results separately. All geometry/coverage arms see the same spectra and ions.

## Frozen representations and distances

For each candidate use the existing cached neutral fragment masses, with every
upstream ion_delta for the spectrum's adduct and H shifts -2,-1,0,1,2. Each generated
ion has equal probability; repeated ion masses retain their multiplicity. No
new fragments, graph edges, precursor nodes, intensity prediction, learned fragment
weights, spectrum alignment, or fitted rotations. Cached masses are rounded and
stored as float32: this is not an exact chemical-mass catalog.

CH2 mass M=14.01565006446 Da, nominal mass N=14; period P=M/N.
Coordinates x(m)=frac(m/P), in cycles. A translation by M is invisible, but so is
a translation by P: this quotient loses more than just homologous-series identity.
Homologous grouping is not molecular identification. Keep original masses.

Arms (lower distance is better):

1. **Line:** exact numerical 1-D Wasserstein-1 on the supplied ion masses, in Da.
2. **Circle:** circular W1 with geodesic ground distance, in cycles, no rotation
   optimization. For normalized measures, compute min_c integral_0^1 |Fq-Fc-c| dx
   by a weighted median of the piecewise-constant CDF difference.
3. **Mass + circle:** fixed product-representation distance
   0.5*(W1_line/1000 Da) + 0.5*(2*W1_circle). The 1000-Da reference scale and equal
   weights are declared now, not selected for ranking. A sum of marginal distances
   retains both marginals, not their joint coupling. This arm is descriptive only.
4. **Coverage:** existing mean sqrt-intensity explained fraction, negated for
   ascending ranking. Verify every peak mask against frozen fragment_graph.match_mask
   and the aggregate against upstream frag_features[...,1] (float32 tolerance).
5. **Scrambled circle:** three fixed nulls, seeds 20261210/11/12. Replace each distinct
   mass coordinate with a uniform random angle, independently for query spectrum
   and candidate/adduct, then attach the unchanged weights. Duplicate masses share
   an angle. Keep spectra, counts, intensities, ion catalog and candidate order.
   This destroys mass correspondence and locality; it is a mechanism null, not
   a physically realistic spectrum or a conditional null for neighborhood alone.
6. **B0 reference:** saved nested five-head scores for block 0, fitted outside this
   block. No refit; validate score hashes, candidate order and training exclusion.
   B0 has additional encoder evidence and is a reference, not equal-information.

## Metrics, ties and decision

MRR@25 uses identity-lexicographic ties for every arm, distance rounded to 12
decimal places; B0 retains its frozen full-precision score. Also report expected
RR@25 under a uniformly random order within distance ties (not reciprocal of
average rank), truth-vs-decoy AUC with half-credit for ties, correct top-1, and
truth tie counts. Missing/unavailable geometry gets RR=0 and AUC unavailable.
Report exact catalog/representation collisions and rounded score ties separately.

Report paired query bootstrap intervals with 10,000 resamples, seed 20261210.
The predeclared signal gate requires Circle MRR improvement over **each** of Line,
Coverage and the per-query average RR of the three Scrambled arms, with one-sided
lower bounds at 0.05/3 all above zero. No picking the best null or alternate score
after seeing outcomes. Standard 95% two-sided intervals remain descriptive.
Report B0 errors rescued/damaged as a diagnostic, never as a selected cohort.
The mass+circle result cannot rescue a failed primary gate after the fact.
Even a passing gate warrants a new registration, not automatic fusion/submission.

## Pre-run gates and actual mechanism removal

Write tests first and record initial failure. Before real scoring require:

- circular W1 agrees with independent SciPy transport LP on small random measures;
- line W1 agrees with SciPy; circular symmetry, seam, rotation-of-both-measures,
  CH2 invariance, nontrivial discriminating fixture and explicit alias counterexample;
- removing wrap-around fails a planted seam test; removing mass-to-angle geometry
  fails the planted correct-candidate test; flattening weights fails a weighted test;
- retaining absolute mass distinguishes an intentionally aliased circular pair;
- intensity square-root, per-spectrum averaging, no rotation fitting, unavailable
  handling and tie-at-25 behavior tested explicitly;
- holdout overlap and candidate-order mismatch are refused and corresponding
  guard-removal mutants fail tests;
- coverage peak masks match the frozen implementation, not just mean scores.

Run mutants on temporary copies, execute the relevant tests, and require assertion
failures rather than syntax/import errors. Store receipts. Hash and commit source
before empirical scoring. An input mismatch stops the run; do not patch candidate
lists or outcomes. Record every score, source/input hashes, exclusions, runtime,
environment, and this registration hash privately; publish aggregate receipts only.

## Limitations and sources

Uniform hypothetical-fragment weights need not resemble measured abundances.
Adduct and +/-2H rules are inherited conventions, not validated fragmentation
chemistry. A negative result can implicate representation or weighting, not prove
all geometric rankers fail. A positive result is local development evidence.

Kendrick grouping: https://lipidmaps.babraham.ac.uk/tools/ms/kendrick_form.php

Circular transport: Rabin, Delon and Gousseau, *Transportation Distances on the
Circle and Applications*, https://arxiv.org/abs/0906.5499 (2011 journal version).
Independent LP tests verify the implemented circular distance.
