# Candidate–spectrum compatibility, first implementation

Bee Rosa Davis — 7 December 2026

This continues the precursor/measurement lead. It does not add a new encoder,
candidate catalog, charge correction, ranking fit or competition submission.
Shadow Clone Jutsu is a deferred alternative suggested for a later review if
this path reaches a limit: investigate its fingerprint/solver approach and
whether a justified manifold distance helps ranking. No claim about that
implementation is made here, and it is not part of this experiment.

## The concrete change

The old common-spectrum graph bank rejects a spectrum unless every candidate
passes its precursor window. The new representation keeps a rectangular
candidate-by-spectrum ledger. Each cell records mass compatibility separately
from whether the current graph model supports the annotation. All candidates
retain the same original spectrum identifiers and original candidate universe.

For this first implementation:

- Use only the already-opened 1,280 development queries and their frozen first
  eight spectra per polarity. Use the existing cleaned-cache decisions and
  verified catalog masses, not excluded spectra or fresh holdout measurements.
- Preserve the original 165,444 candidate–query entries. The earlier blanket
  charge-two probe is not adopted. Keep the supplied adduct/polarity and its
  explicit unconfirmed interpretation; do not coerce unsupported chemistry.
- Follow the frozen F2 mass comparison exactly:
  abs(candidate_mass - annotated_mass) / annotated_mass * 1e6 <= 10.
  Check polarity separately. Retain outside-window and unknown states.
- The graph model still supports only `[M+H]+` and `[M-H]-`. Metadata eligibility
  means an attempt may be made; it does not mean fragments were generated,
  peaks survived processing, a graph was built or a solver succeeded.
- No unknown cell is assigned a graph score. In particular, neither outside
  a mass window nor an unsupported annotation is turned into zero residual,
  zero score or a perfect fit. Those flags are conditional model information,
  not proof that a candidate molecule is false.
- Do not merge measured spectra into the observation denominator. Existing
  merged encoder views are a separate, unchanged representation.

## Score accounting without rewarding missing data

For a declared algorithm's graph output, require a normalized measured score
q_s in [0,1]. This range applies to outputs that retain the empty assignment;
it is not a claim about every arbitrary graph assignment. A heuristic output
is the value it actually achieved, not a certified optimal graph score.

With fixed nonnegative weights w_s, sum_s w_s = 1, known outputs K and unknown
outputs U, enclose the mean algorithm output by

    lower = sum_{s in K} w_s q_s
    upper = lower + sum_{s in U} w_s.

The complete observation IDs, order, normalized weights and objective definition
are bound into a comparison fingerprint. A comparison across different
fingerprints is refused. With no observations there is no score comparison.
Known scores must be finite; NaN is not silently converted into missingness.

Only disjoint ranges imply a strict order of this numerical objective. Overlap
means unresolved, including equal point values. A fixed 1e-12 numerical margin
makes near-boundary decisions conservatively unresolved; it is not tuned.
These are deterministic bounds
on uncomputed outputs, not confidence intervals, molecular-identity probabilities
or a calibrated likelihood. No lower-bound sorting is presented as a new ranker.

Masking one measured output, while retaining its ID and weight, cannot raise
the lower bound or lower the upper bound. Therefore it cannot create a new
strict interval preference. Deleting the observation or normalizing over known
outputs would break this guarantee and must be caught by controls.

## Gates in this implementation

1. Tests first: a planted candidate union where the old all-candidate rule drops
   partial support; an incompatible cell; unsupported charge/adduct and wrong
   polarity; stable rectangular alignment; rejected truth columns.
2. Missingness controls: fully measured positive order, unresolved partial
   evidence, zero/one imputation, available-only averaging, wrong spectrum IDs,
   altered weights and row deletion. Remove the actual mechanisms in isolated
   copies and require the intended assertions to fail.
3. Synthetic graph integration: give existing greedy, Voracity and MILP the
   same eligible graph, IDs and objective. Record actual work budgets; heuristic
   assignment checks and MILP nodes are different units, not equal CPU budgets.
   No speed comparison is made. Remove a planted parent relationship and show
   that the mechanism-sensitive assertion fails. Do not solve ineligible cells.
4. Real metadata census: compare the original all-candidate admission rule and
   per-cell eligibility on every opened query. Reproduce the old ledger first;
   report differences caused by the newly explicit polarity check separately.
   Count candidate–spectrum cells, spectra and queries separately. Unknown
   scores remain unknown. Save hashes and the full candidate/spectrum alignment.
5. Small graph-feasibility pilot, selected without answers or graph scores:
   take the first three queries in frozen order containing a spectrum with a
   nonempty proper subset of metadata-compatible candidates. Within each query,
   choose the lowest source-row ID with that property and the first two compatible
   candidates in original candidate order (or the available one). At most six
   cells are attempted. Use unchanged F2 fragment generation, peak preprocessing,
   graph limits, kappa=0.5 and exact coverage-mask parity. Greedy and Voracity get
   100,000 assignment checks; MILP gets 100,000 nodes and 60 seconds. Report refusals
   and uncertified outcomes, never silently replace a difficult cell. All methods
   get the identical successful graph. This tests graph execution feasibility,
   not representative quality, ranking accuracy, or equal wall-clock cost.

This stage measures whether the representation preserves admissible information
and refuses misleading comparisons. It does not establish that additional graph
attempts will succeed or that molecule ranking improves. A later graph/ranking
stage must use the same ledger and declared objective for every method, retain
refusal reasons, and compare against a strong baseline before any deployment.
