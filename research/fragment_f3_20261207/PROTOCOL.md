# F3: spectrum-resolved fragment evidence

Bee Rosa Davis — 7 December 2026

This protocol is fixed before fitting the new ranking models. This is exploratory
development work on the already opened 1,280 molecules, not a fresh confirmation.
The 4,096 test and 2,048 validation measurements remain sealed. Only their
reservation identities may be read to check exclusion. No competition test rows
or full training archive may be loaded. No existing F2 source or result is changed.

## Question and estimands

Do variation across spectra, measured collision-energy dependence, and selected
parent relationships add candidate-discriminating information beyond the eight
mean F2 features? Does Voracity benefit more than greedy or the strict MILP when
all receive the same richer representation? A better assignment objective alone
is not a molecule-ranking success.

Report MRR@25 and top-1 on all 1,280 molecules, paired molecule differences and
the same descriptive paired-bootstrap intervals used in F2. Retain the full
candidate lists and original folds. Report 940 usable queries and 340 baseline
fallbacks if exact F2 parity holds; abort rather than silently change this cohort.
Uncertainty is conditional on these development fits and does not undo repeated
development on this cohort.

## Fixed computational comparison

- Reconstruct the exact F2 common spectra, graph hashes and coverage match masks.
- Fix kappa at 0.5, the middle of the original declared grid, for every method.
  There is no kappa selection in F3. Refit the mean-feature comparators at this
  same kappa; do not compare selected F2 pipelines as if their kappas were equal.
- Greedy and Voracity use identical graphs and the original allowance of 100,000
  distinct assignment evaluations. Greedy retention remains mandatory.
- MILP uses the original strict numerical settings: objective scale 1e6,
  zero requested gaps, feasibility tolerances 1e-9, 60 seconds and 100,000 nodes.
  Its work measure differs from assignment evaluations; report that distinction.
  Require the independent ledger and dominance over known heuristic incumbents.
- The no-edges diagnostic deletes observed parent links, retains root flags and
  peak matches, then resolves with greedy. It has the same feature dimension as
  other richer methods. It tests this relationship representation, not chemical
  causality. No shifted-mass or true-candidate rescue controls are used.

## Data retained before averaging

For every common candidate/spectrum, retain the original eight F2 summaries,
four selected-assignment topology measurements, the actual collision energy,
adduct, ionization mode, instrument and source stratum, and compact selected-node
and parent-edge witnesses with graph hashes. Keep per-spectrum arrays and traces
locally in an ignored cache. Do not publish spectra, structures or raw graph
traces. The graph is a candidate explanation hypothesis, not a measured reaction
tree, and missing observed parents remain heuristic penalties.

The four topology measurements are root-selected weight, selected-parent-supported
nonroot weight, root-reachable nonroot weight and weighted rooted shortest-path
depth. Exact depth and reachability conventions are documented in `features.py`.

The richer vector has 38 coordinates: means of the 12 spectrum measurements,
population standard deviations of those 12, 12 slopes against actual eV centered
within identical adduct/mode/instrument/source strata, and two energy-availability
fractions. Missing slopes use neutral numeric zero plus explicit availability
metadata/flags; zero is not asserted to be a measured zero slope. At least two
distinct measured energies in a stratum are required. Do not use spectrum index
as a substitute for collision energy or pool incomparable strata into one slope.

The first eight means recover F2's eight features exactly, and mean S is still
recoverable as feature 0 plus feature 4. This first test uses linear energy
dependence; it cannot exclude useful nonlinear or unenumerated chemistry.

## Ranking and controls

Reuse the saved five outer folds, inner splits and strong baseline offsets.
Candidate centering and scaling must be learned using only the appropriate
training identities. Use the same listwise objective, L2 grid {0.1, 1, 10}, and
explicit zero-correction option for each method. Tie rules remain zero first,
then stronger regularization. Unavailable queries retain exact baseline scores.

Fit the following without selecting candidates based on their labels or old errors:

1. B0: saved strong eight-score baseline.
2. B1 mean: four nonrelational means; B1 rich: the corresponding four means,
   four standard deviations, four energy slopes and two energy flags (14 total).
3. Greedy, Voracity and MILP: their eight means, then their full 38 features.
4. Each richer method with all energy slopes and energy flags zeroed, keeping
   the 38-column interface and independently fitting the same L2 grid.
5. No-edges mean and rich diagnostics, with all common input checks unchanged.

Disclose the B1 feature-count difference. Primary comparisons are each rich
method versus its own mean version and B1 rich; Voracity rich versus greedy rich
and MILP rich. Energy increments compare each rich model to its no-energy fit.
Report all prespecified methods, including zero selections and negative results.
No fresh-holdout opening or Kaggle submission follows automatically from a gain.

## Required checks before interpreting results

- All old mean features, graph sequence hashes and per-peak match masks replay.
- Planted assignments demonstrate root reachability and supported-parent effects;
  deleting the relationship must break the intended assertion.
- Planted equal-mean spectra distinguish a meaningful energy pattern; replacing
  the cardinal energy clock, removing the slope block or mixing strata must be
  detectable by a specific assertion, not merely by changed error wording.
- A downstream planted ranking case must lose its separation when relationships
  are removed. Controls are run on isolated source copies, with intact/restored
  tests passing. A test passing only because a collection is empty is invalid.
- Check fresh-identity overlap, training-only scaling, exact fallback and finite
  deterministic rankings. Archive source hashes before the full build and fits.

Initial parity smoke uses the first eight queries in the frozen source order,
without scoring ranking labels. Full replay uses all 1,280. Checkpoints must bind
to the source/input freeze; stale checkpoints refuse. Save runtimes, solver
certificates and budget exhaustions. A notebook may be prepared privately in
parallel, but no competition submission, license change or public release is part
of this experiment.
