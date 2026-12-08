# Frozen baseline head package

Bee Rosa Davis — 7 December 2026

This package exports the five existing **outer-fold B0 heads** and averages their
candidate scores with equal weight. It does not fit a new model, select another
penalty, use Kaggle feedback, or read fresh holdout measurements. The choice of an
arithmetic score mean is fixed before export/parity checks; no alternative
ensemble is compared. The inference encoder remains the previously frozen FPNet.

F3 B0 used eight evidence columns, not the earlier 32 contextual features:
`fp_mean`, `fp_max`, `fp_min`, `fp_merged`, `soft_tanimoto`, `element_agreement`,
`precursor_agreement`, `fragment_coverage`. The inference adapter may reconstruct
context32 for parity, but these heads do not use it.

Each query's eight raw columns are centered and divided by their candidate-wise
population standard deviations, with the original `sd > 1e-12` fallback to one.
That produces `base8`. The independent baseline offset is **uncentered** raw
`fp_merged / std(fp_merged)`, with the same threshold/fallback. The existing saved
training scales are applied exactly once:

```
score_fold = beta_fold * baseline + CSR(base8) @ (coefficients_fold / scale_fold)
score = mean(score_fold, over the five saved outer heads)
```

All arithmetic uses float64 for the head; CSR accumulation preserves the
archived reference operation. Candidate ties use ascending canonical identity.
Candidate order, feature order, nonfinite values and missing candidate sets are
validated; the scorer does not invent a fallback answer.

The parity check uses the already opened 1,280 development molecules only.
For each molecule it checks its original held-out outer head against the saved
model-equation replay, full candidate ordering and archived reciprocal rank.
Saved model parameters and scalers are copied, never refitted. The original
receipts retain reciprocal ranks rather than full baseline score arrays, so
byte-exact score parity is against an independent replay of the saved model
equation. It is not a claim that original per-candidate score files existed.

The five-head ensemble is **not evaluated for development accuracy**: four of
the five heads have trained on each development fold. The archived OOF B0 score
describes the five separate held-out evaluations, not this deployment ensemble.
No fresh validation/test metric or leaderboard claim follows from export.

Only model coefficients, scalers, calibration factors, counts and provenance
hashes enter the portable JSON. It contains no training identities, labels,
spectra, candidate tables or prediction lists. The sealed reservation is read
only to verify its existing hash and disjointness from the opened cohort.
