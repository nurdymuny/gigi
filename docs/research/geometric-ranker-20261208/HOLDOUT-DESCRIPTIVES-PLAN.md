# Holdout descriptives: what I will look at before scoring, and what I will not

Bee Rosa Davis · 9 December 2026 · Written while the holdout build was running, before its output was read.

## Why

The confirmation scores the sealed test set once. Before that, I want to know whether the test set *looks like*
development: the shape of its spectra and of its candidate lists. If it does, the development result is a fair guide
to what the one look might show. If it does not, I will know how to read the result before I see it.

## The rules

- **Label-blind.** Nothing here uses which candidate is the true molecule. That means no rank, and no "truth among
  the candidates".
- **Score-free.** No M0 or M5 score, no transport distance and no fragment-model prediction is computed on the test
  set.
- **Order.** The descriptives run only on the inputs after they are pinned by hash and the pin is committed. They read
  `inputs.json` and nothing else.
- **No feedback.** The method is pinned: model, code, γ = 0.5 and the reservation are fixed by hash. Nothing seen here
  can change it, and the score step refuses to run if any pinned hash changes.
- **Development is described the same way, by the same script,** so the two sets are compared like with like.

## What is measured, for development and test alike

1. Queries, and queries with at least one usable spectrum.
2. Usable spectra per query: the distribution.
3. Peaks per spectrum (after `prep_peaks`): median, quartiles and maximum.
4. The adduct mix of usable spectra: [M+H]+ against [M−H]−.
5. Precursor m/z: median and quartiles.
6. The weight profile of a spectrum: the share of total √I carried by its top 5 peaks, median over spectra. The
   transport sees exactly this weight.
7. Candidates per query: median, quartiles, maximum, and the share of queries with more than 25 candidates (MRR@25
   counts only the top 25).
8. The peak-overlap audit: rows selected and rows removed.

## What it cannot tell me

Whether H3 holds on the test set. That is the one look, and only the registered report answers it.
