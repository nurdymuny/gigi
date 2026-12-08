# Energy-ingest correction before any F3 ranking fit

Bee Rosa Davis — 7 December 2026

The initial F3 energy ingest is rejected. A label-blind metadata audit found that
`collision_energy_ev` is an array-valued field. The first builder attempted
`float(value)`; with the installed NumPy version this discarded the arrays as
unavailable. It therefore recorded zero known energies for all 3,951 common
spectra. The synthetic tests had used scalar energies and did not cover this
real input representation. No F3 ranking model had been fitted when this was found.

The original protocol, source freeze, metadata audit and initial bank are retained.
Graph construction, peak masks, assignment solutions and the twelve per-spectrum
measurements do not depend on the energy decoder, so the expensive solver replay
continues unchanged. Its initial 38-coordinate aggregates are not admitted to
ranking. A separate `energy-v2` bank joins the guarded original metadata by exact
query/source row identity and reaggregates the retained spectrum measurements.

## Correct measurement contract

- Preserve the complete original energy value/list, with explicit offsets and
  status, instead of storing only the scalar used for a slope.
- A spectrum has a usable scalar energy only when its reported entries are finite,
  nonnegative numbers with exactly one distinct value. Repeated copies of the same
  value do not create multiple exposures. Empty, missing, malformed or nonfinite
  energy entries are unavailable; do not silently discard invalid entries.
- A spectrum with several distinct energies is a mixed-energy measurement. Keep
  the list and retain that spectrum in means and variability summaries, but exclude
  it from scalar-energy slopes. Do not substitute its average, maximum, first
  entry, or a row index.
- Compute slopes only within fully known adduct, mode, instrument and source
  strata containing at least two distinct measured scalar energies. Two unknown
  instruments/sources do not establish a shared condition. Unknown-stratum rows
  retain their measurements but cannot contribute to the energy regression.
- Preserve the 38-coordinate feature schema, identical aggregation for all
  assignment methods, B1 controls, energy-deletion controls, ranking folds,
  candidate lists, penalty grid, solver budgets and original baseline fallback.

The metadata-only census found 2,542 singleton arrays, 961 mixed-energy arrays
and 448 missing values. The corrected single-energy interpretation permits
energy slopes on 734 queries using 2,458 spectrum rows. No slope-eligible row
depends on an unknown stratum in this cohort. These counts were established
without fitting or comparing molecular ranking outcomes.

## Acceptance before fitting

Add real-format fixtures for scalar/singleton/repeated/mixed/invalid arrays.
Source-removal controls must fail when array decoding is removed, mixed exposures
are replaced by their mean, unknown strata are pooled, relationship topology is
discarded or the real energy clock is replaced by an index. Intact and restored
tests must pass.

Freeze the correction's source, controls, original bank/source hashes and raw
metadata hashes before reaggregation. The new bank must reproduce every retained
per-spectrum measurement and all eight F2 means, preserve graph/assignment
provenance, retain full energy lists and explicit availability, and reproduce the
metadata census. An independent aggregate audit must agree with the stored
features before any ranking fit. All ranking results must identify the v2 freeze;
no initial zero-energy aggregate is an admissible result.

This is an input-format correction and a conservative measurement rule, decided
before observing F3 ranking outcomes. It does not make collision-energy slopes
causal, turn a candidate graph into a measured reaction tree, or open the fresh
holdout.
