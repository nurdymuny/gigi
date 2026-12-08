# Precursor consistency: the charge lead and the evidence we exclude

Bee Rosa Davis — 7 December 2026

The first official B0 submission scored **0.295**. That is a weak competition
result, and the local 0.855 development score did not predict it. This audit
investigates a concrete input/representation lead; it does not establish the
cause of that score gap or a Voracity improvement. No model or notebook was
changed and no further submission was made.

The follow-on [candidate–spectrum compatibility implementation](../candidate_spectrum_compatibility_20261207/README.md)
now preserves partial measurement availability, with source-removal controls,
a full metadata census and a fixed six-cell graph pilot. It demonstrates
additional possible graph attempts, not a new ranking score.

The most useful distinction is between **a charge we measured**, **an ion
interpretation worth considering**, and **evidence our software currently
cannot use**. The present cache supplies MS2 peaks and an adduct annotation,
but no MS1 precursor isotope envelope or independently measured charge.

## What was built

[The diagnostic core](consistency.py) preserves supplied annotations, explicitly
reports invalid or polarity-inconsistent records, carries charge-two hypotheses
as unconfirmed alternatives, checks common neutral-mass intervals, and accounts
for the signal removed by the frozen precursor+2 cutoff. Repeated collision
energies do not become independent charge corroboration.

[The declared protocol](PROTOCOL.md) preceded the full census. The probe applies
to every eligible opened query, preserves the original candidate list, and uses
the unchanged 10-ppm tolerance. Measurement decisions are written and hashed
before the answer comparison. The `official_key` field is needed only to route
the existing query's spectra; chemical answer information does not enter the
diagnostic core. The cohort and earlier overlap exclusion are identity-aware,
so the complete historical preparation must not be called label-blind.

## The measured census

The [measurement-only summary](measured-census-summary.json) binds the frozen
decision artifact for all 1,280 queries and 8,074 retained spectra. Fifteen
queries have no common intersection among their annotated 10-ppm neutral-mass
windows. Of 1,724 same-polarity merge groups, 510 contain multiple adduct types
and 14 have no common mass interval. Multiple adduct types need not be an error;
the concern is using the first row's metadata for a merged representation without
preserving the distinctions.

The precursor+2 cutoff removes positive-intensity peaks in 1,533 retained spectra
from 761 queries. Among affected spectra, median removed intensity is only
**0.0336%**, the 90th percentile is **1.14%**, and the maximum is **100%**. The
motivating charge case loses no peaks to this cutoff. These are normalized
within-spectrum fractions, not absolute ion current. The audit does not say
that removed peaks would survive the separate intensity floor/top-160 cap, or
that they are genuine useful fragments. Changing the cutoff is not yet justified
as a ranking improvement.

## Availability is the larger lead

[The availability audit](AVAILABILITY.md) accounts for all 340 F3 query fallbacks.
Of 1,695 spectra excluded by the all-candidate precursor rule, **1,677 still
match some candidates**. Those measurements are present; the common graph
contract cannot use them across the entire candidate union. Another 2,405
retained spectra fail the graph's supported-adduct rule. These are exclusive
first-failure counts, not proof that every excluded spectrum is useful.

The two zero-row cases account for five and six spectra in the catalog count
ledger. Counts reconcile with all 50 historical cross-identity peak exclusions.
This supports deliberate removal, conditional on that metadata correspondence;
individual conflict witnesses were not retained. The excluded peaks remain
excluded. A future extraction needs a proper per-row exclusion ledger.

## What the charge example establishes

For `dev-0283`, precursor m/z 553.281 gives neutral mass 552.273724 Da under the
supplied `[M+H]+` annotation and 1104.547447 Da under `[M+2H]2+`. The latter is
numerically close to the known catalog structure. That is a retrospective lead,
not an independent charge measurement. The small displayed mass error should
not be confused with instrument precision, especially for rounded metadata.

The input contains no precursor MS1 isotope envelope. Fragment isotope spacing
does not automatically identify precursor charge, and a peak above precursor
m/z can have other causes. The alternative remains explicitly unconfirmed.
[The methods review](METHODS_REVIEW.md) gives the equations, primary sources,
uncertainty qualifications and restrictions of the singly charged graph model.

## The candidate probe: one rescue, many additional distractors

The [completed census](census-summary.json) and independent
[candidate accounting](candidate-probe.json) give the same result:

| Measurement across the 1,280 opened queries | Original lists | Charge-hypothesis union |
|---|---:|---:|
| Answers present | 1,266 | 1,267 |
| Candidate recall | 98.90625% | 98.984375% |
| Candidate–query entries | 165,444 | 181,833 |
| Empty candidate lists | 5 | 3 |

The added interpretation makes the motivating answer, `dev-0283`, available.
It also adds **16,388 incorrect candidate–query entries**, for 16,389 total
additions, about **9.91%** more entries. Lists change in 1,066 queries, including
1,058 that already contained the answer. Median addition is eight candidates;
the maximum is 297. No original candidate is removed. Reducing the empty-list
count does not mean recovering the correct answer in those empty cases.

This is **not sufficient evidence to deploy blanket charge expansion**. The
retrieval gain is 0.078125 percentage points on this already-studied cohort;
ranking could improve, remain unchanged or worsen after adding distractors.
No new ranking score was computed, and these development counts do not estimate
hidden-test coverage or explain the official 0.295 score.

All 5,665 eligible retained protonated/deprotonated rows receive the same
alternative-hypothesis rule. There are eight adduct/polarity conflicts among
the 8,074 retained rows, exposed as named statuses rather than silently repaired.
Every alternative remains unconfirmed; zero automatic charge corrections occur.

Exact official molecular-identity canonicalization was expensive. The reference
serial calculation and a four-worker calculation both completed using the same
pinned chemistry rule. Their entire 1,280-case comparison files are
**byte-identical**, SHA-256
`20c841ee0c47c641fdf1f93b292da4db27649f534551eef0b8ae3075a82468df`.
[The parity receipt](identity-parity.json) records the checks. This was not a
matched speed benchmark: the parallel route additionally reused verified caches.

## What should change next

The next representation should preserve **candidate–spectrum–ion-hypothesis
compatibility**, with evidence and missingness carried separately. It should
also avoid silently merging incompatible precursor species merely because they
share a polarity. This is a method to specify and validate, not a switch from
`all` to `any` in the old eligibility rule.

Required properties for a follow-up implementation:

- Every candidate sees the same measured spectrum collection. Explicit masks
  and ion hypotheses explain why a particular graph or likelihood is supported.
- A candidate must not look better simply because its evidence is unavailable.
  Scores need common denominators or a separately justified likelihood model;
  unsupported chemistry is not zero residual or perfect fit.
- Charge-two interpretations require a compatible fragmentation model. Do not
  coerce them through the current singly charged relationship graph.
- Keep the frozen encoder path as a reference. Changing its cutoff or merging
  scheme changes its input distribution and is not automatically an improvement.
- Give greedy, Voracity and the reference method the same hypotheses, candidates,
  spectra and work budget. Report recall, distractors and ranking separately.
- Test a planted query whose candidate union defeats the old common-spectrum
  gate, an incompatible precursor that must remain unsupported, and an abstention
  case that must not gain score by losing evidence. Remove the compatibility and
  missingness mechanisms and require those assertions to fail.

The charge-only candidate probe can quantify availability and cost; it cannot
justify a new leaderboard submission by itself. F3's availability limits also
cannot explain the entire 0.295 score: the submitted B0 did not contain the F3
relationship augmentation. Baseline transfer remains a separate question.

## Reproduce and review

Use the existing CASMI environment and verified opened cache. Exact versions and
source hashes are in [environment.json](environment.json). No fresh holdout
measurement is needed. From this directory:

```powershell
$py = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
& $py -B -m unittest discover -s . -p 'test_*.py' -v
& $py -B check_controls.py
& $py -B check_runner_controls.py
& $py -B complete_candidate_comparison.py --controls-only
& $py -B availability_audit.py
& $py -B run_census.py --output local-work/replay-new
```

`run_census.py` refuses an existing output directory. Do not overwrite the
recorded run. Its decision artifact and detailed answer comparison are local
working artifacts, not uploaded competition inputs. Exact molecular identity
deduplication uses the pinned official canonicalizer and may take several
minutes. The full replay needs the local paths recorded in the scripts; this
is not a redistributable dataset bundle.

For an independent replay of candidate accounting from the **recorded**
`local-work/census-v2` decisions, `prepare_identity_cache.py` builds a verified
four-worker exact-identity cache and `complete_candidate_comparison.py
--frozen-run local-work/census-v2` consumes it. Both are bound to the recorded
hashes and refuse existing result files. Neither reloads spectrum columns.
Their output is not substituted for unfinished work: both serial and parallel
calculations completed and their full per-query results agree exactly.

The reservation CSV assigns 53,501 identities to roles: 47,357 potential training
identities, 2,048 validation and 4,096 test. The census checks exact role counts
and requires the opened cohort to be disjoint from the entire assigned pool.
The initial `census-v1` attempt incorrectly expected the whole file to contain
only the 6,144 holdout identities and refused before loading measurement columns.
`census-v2` corrects that metadata check while preserving the same hash and the
stronger all-role disjointness check. No excluded measurement was accessed.

The **40 diagnostic tests pass**. Tests were written before the core, runner
function and candidate-union helper. The core's 13 isolated source removals,
the runner's five, and the candidate-union helper's three cover charge/multiplicity, polarity,
hypothesis preservation, interval intersection, duplicate views, intensity
accounting, measured-column boundaries, source order, view budget and uniform
application beyond the motivating case, original-candidate preservation, exact
identity deduplication and refusal of incomplete identity caches. All 21 controls
fail by assertion when the relevant mechanism is removed; restored tests pass.
The first runner mass-window fixture
failed to kill a 30-ppm mutation; it was corrected to include candidates between
10 and 30 ppm. The revised control fails as intended. See [core controls](controls.json),
[runner controls](runner-controls.json), [candidate-union controls](candidate-comparison-controls.json),
and [TDD record](tdd.json).
