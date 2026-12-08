# Candidate-specific evidence fingerprint — frozen development protocol

Bee Rosa Davis — 7 December 2026

This stage tests whether preserving fragment identity and parent–child identity
across measured spectra adds useful ranking evidence beyond the existing F3
summaries. The design is fixed before reading the graph traces for this stage
or fitting any new ranking head. Previous development outcomes informed this
research question; the opened cohort is not a fresh confirmation set.

## Scope and immutable inputs

Use all 1,280 already-opened development queries, their original full candidate
lists and the original F3 common-spectrum bank. It contains 451,872 graphs and
stored greedy, Voracity, certified MILP and parent-links-removed assignments.
Use the corrected `fragment_f3_20261207/energy-v2` metadata and 38-column rich
features. Preserve the original five outer folds, inner validation split, B0
offsets, answer-absent cases and fallback queries.

Do not reopen fresh validation/test measurements, excluded spectra, competition
inference inputs or the full training archive. The reservation manifest may be
read solely to check disjoint identities; its expected SHA-256 is
`a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d`.
Identity/source guards must precede trace or ranking-data reads. All input and
implementation hashes are saved before the corresponding computation.

Do not expand to the newly eligible partial-spectrum cells in this experiment.
That would change availability at the same time as representation and require
new assignments. The compatibility ledger remains a separate completed result.
No new graph search is needed: replay the identical existing assignments,
scores, work budgets and certificates. Every method receives the same graph,
candidate, spectrum and metadata universe. No method gets extra chemical data.

## Fingerprint definition

A token is `(candidate fragment index, hydrogen shift)` under the frozen
enumerator. It is meaningful across spectra of the SAME candidate, not across
different molecules. The trace's peak prefix is not fragment identity. Verify
the frozen graph provenance and parser format. Consistently relabeling tokens
must not change features; assigning independent identities in each spectrum
must erase cross-spectrum identity comparisons.

For each method's selected assignment in spectrum s, with original normalized
peak weights w, retain these maps:

- A_s(t): sum of selected peak weights explained by token t.
- R_s(t): the corresponding sum for selected root nodes.
- E_s(p,c): selected child's peak weight divided over its distinct selected
  parent tokens; sum contributions for the same parent–child token pair.
- H_s: all parent–child token pairs allowed by that spectrum's hypothesis graph,
  not only selected edges.

The first three maps have nonnegative total mass at most one. For two maps,
define weighted identity overlap O(X,Y)=sum_k min(X(k),Y(k)). It lies in [0,1].
No learned buckets, token-ID numeric magnitudes, labels or candidate identity
hashes are features.

Compare a pair only when all four measured stratum components are known and
equal: adduct, polarity, instrument and source. Missing==missing does not qualify.
Use every eligible unordered pair with uniform weight; no best-pair selection.
For energy-oriented features, both observations must have exactly one finite
nonnegative measured collision energy and distinct values. Mixed/missing energy
cannot be replaced by an average or row index. Reuse the strict F3 decoder.

For an eligible low/high-energy pair, let H=H_low union H_high. Define

    C(low,high) = sum_child min(A_high(child),
                              sum_parent A_low(parent) over H parents of child).

Define C(high,low) analogously. This is a bounded relational co-occurrence
descriptor, not a conserved mass flux, independent observations, a kinetic rate
or proof that a parent ion physically produced a child ion. Collision energy is
an experimental condition, not time. An unobserved parent does not constitute a
chemical contradiction.

The fixed 14 columns are:

1. Means and population SDs of O(A_i,A_j), O(R_i,R_j), O(E_i,E_j) over compatible
   pairs (six columns).
2. Means of token overlap, edge overlap, C(low,high), C(high,low) over eligible
   energy pairs (four columns).
3. Comparable-pair fraction and energy-pair fraction, both relative to all
   unordered retained spectrum pairs; pair-score and energy-score availability
   indicators (four columns).

No qualifying pair means unknown, represented internally by a zero placeholder
and false availability, never claimed as a measured zero. If a descriptor is
missing for an eligible pair, mark its whole feature block unavailable rather
than averaging over available pairs. The chosen common bank makes these
availability masks query-shared across candidates/methods; verify this property.
No candidate-specific change to the observation denominator is allowed.

## Mechanism ablations and invariances

- **Identity removed:** independently namespace every token in each spectrum,
  preserving within-spectrum nodes, assignments, edges, weights and metadata.
  This removes cross-spectrum correspondence. It is a mechanism deletion, not
  a randomization p-value or a chemically realistic negative example.
- **Parent links removed:** replay the already stored optimized no-edges
  assignments on the same graphs with parent lists cleared. The original
  no-edges objective separates by peak; independently check its optimum.
- Consistent token relabeling and graph node/peak relabeling with aligned weights
  must preserve the fingerprint. Spectrum permutation with its metadata must
  preserve aggregation. Reversing measured energy order must affect a planted
  oriented descriptor; unsupported metadata must not create a valid pair.

Tests are written before the implementation. Include equal-coverage/equal-token
overlap fixtures with different directed parent relationships, an identity-only
contrast, a full-measurement positive case and an unavailable case. Removing
relationship construction, cross-spectrum matching, condition checks, actual
energy orientation or missingness handling in isolated source copies must cause
the intended assertion to fail. Preserve green intact/restored runs and actual
mutant receipts. Pipeline tests must catch graph/candidate/spectrum misalignment,
stale hashes and unequal method evidence. Ranking tests must detect external
partition leakage, non-training scaling, missingness-induced correction, and
loss of the zero-correction option.

## Ranking comparison, fixed before outcomes

Fit the same listwise linear correction used in F3. Candidate-center features;
estimate scale using training queries only. Keep full candidate lists and the
same group weights. For each outer fold select among L2 penalties 0.1, 1 and 10
and an explicit zero correction using only its inner validation MRR. Zero wins
ties, then stronger regularization. Refit the selected nonzero model on outer
training queries. Unavailable original F3 queries retain byte-identical B0
scores. Retain exact numerical score replay with the fitter's memory order.

Run these eleven pipelines:

- Greedy, Voracity, MILP: existing rich 38 columns; rich plus fingerprint 14
  columns; rich plus identity-removed fingerprint 14 columns (nine).
- Parent-links-removed: existing rich 38 columns; rich plus fingerprint 14
  columns from its own cached no-edges assignments (two).

All get the same penalty grid and selection rule. The zero option returns B0,
not the own-rich comparator; extra features have no guarantee of improving MRR.
Reproduce the archived rich-comparator reciprocal ranks before interpreting new
differences. Do not tune again after viewing outer outcomes.

The single primary comparison is **Voracity plus fingerprint minus Voracity
rich** on all 1,280 opened queries. Also compare it with B0 and the strong MILP
rich reference. Report every method, not whichever wins after inspection.
Use the existing paired molecule bootstrap: 2,000 draws, seed 628431, descriptive
95% intervals conditional on fitted models. These intervals do not account for
the history of development experiments or provide fresh confirmation.

A provisional representation gain requires the primary interval and the
Voracity-fingerprint minus B0 interval both to be positive. Attribution to the
new relationships additionally requires positive intervals versus both the
identity-removed and parent-links-removed fingerprint pipelines. A Voracity
search advantage is a separate comparison against greedy with the same
fingerprint; MILP remains the optimal-assignment reference. Report negative or
inconclusive findings directly. Do not convert a planted mechanism result into
a real-data attribution claim.

## Execution and reporting

Build new, ignored per-query feature caches; never overwrite existing F3 assets.
Save trace/graph-sequence/assignment/energy alignment receipts and the feature
freeze before processing. Save the ranking freeze before fits. Verify numerical
stationarity/certificates, full-candidate evaluation, group splits, saved-score
replay and exact baseline fallback. Report wall time and refusal/missingness
counts separately from ranking accuracy. A build or audit failure is not a
license to select easier queries or relax a guard after scores are known.

No native GIGI change, SCJ repair, new metric learning, competition notebook
change, Kaggle submission or fresh-holdout scoring belongs to this stage.

Pre-build wording clarification: the initial protocol hash was
`b51bbd1064676ee1558f8dad7bc2975950ff9b01924900158d97c502c1e1353a`.
Before graph replay or ranking, “changing energy spacing/order” was clarified
to “reversing measured energy order.” The specified co-occurrence descriptors
are dimensionless and use measured ordering; they do not divide by an energy
gap. No feature definition, outcome or fitting rule changed.
