# Proposed mass-spectrometry evaluation

Historical initial design. The implemented experiment is specified in
[the frozen protocol](FOLD_SAFE_PROTOCOL.md); its outcome and proposed amendments
are collected in [the review packet](VORACITY_CASMI_REVIEW_PACKET.md).

Status: design draft, not a registered result. Source data and metric parity
must be audited before freezing a final cohort manifest. No score is reported.

On December 6, 2026 the user reported that Kaggle registration succeeded and
started downloading the official CASMI archive. This is the active data source;
local evaluation remains the priority, with no submission made. The open
MassBank 2026.11 release (doi:10.5281/zenodo.24082491) is an optional comparison
source. Any MassBank results must be reported separately as independent library
retrieval/ranking results, not as a Kaggle result or novel-structure discovery.

## GIGI-native ingest plan

Priority update after the [challenge review](CHALLENGE_REVIEW.md): establish the
chemical baseline and frozen holdout first. DHOOM fidelity and throughput are a
bounded engineering experiment, not a prerequisite for running the scientific
comparison from the original Parquet files. Include Parquet-native preparation
in the cost comparison; a win against verbose JSON alone is insufficient.

Keep the original downloaded archive and source checksums unchanged. Build a
declared schema separating molecular identities, spectrum/acquisition metadata,
and peaks with explicit spectrum IDs and peak ordinals. Preserve original units,
licenses, null/missing distinctions and measurement ordering. The choice of
typed fields, relations and feature transforms supplies the analytical structure;
changing the wire encoding alone does not discover a chemical manifold.

DHOOM is the preferred candidate for the GIGI bundle ingest wire. The deployed
`POST /v1/bundles/{name}/ingest` accepts `application/dhoom` and NDJSON, both
decoded into records validated against the existing bundle schema. Test both
with the same source measurements and schema. Check exact values and counts
after ingest, export and restart, including string IDs, finite float bits,
empty arrays, missing values, paired peak coordinates and acquisition context.
Measure conversion, transfer, ingest, storage and query time separately.

Two implementation findings prevent blindly converting the raw archive today:
the deployed general encoder can infer computed numeric fields with a 1e-9
absolute tolerance, and the bundle value bridge maps unsupported nested objects
and empty/non-numeric arrays to null. Normalize into supported typed bundles
and require an explicit, independently verified encoding of measured values.
An explicit-record encoder exists in the separate dirty development checkout;
it is not part of the deployed Voracity commit and is not assumed available.

Voracity's new prepared endpoints and immutable prepared-object files currently
use JSON; bundle DHOOM ingestion does not automatically connect to these objects.
A schema/version-checked adapter or native wire extension is a separate upgrade.
Before enabling it, removal controls must catch dropped peaks, substituted
missing values, altered float values, frame mismatches and lost context. No
DHOOM conversion, parity test or speed result is claimed yet.

## What Voracity would do

Build one shared candidate-generation pipeline, then expose a fixed set of
evidence features for each query/candidate pair: spectral matching, peak and
neutral-loss coverage, precursor agreement, and agreement across acquisition
contexts. Feature definitions and source licenses must be recorded before fitting.
The first experiment tests selection and combination of these evidence sources.
It does not interpret an unconstrained linear fit as a mixture of molecules.
Context can enter through declared interactions such as matching-score times
adduct class or collision-energy bin. A context-only column cancels in a
within-query pair difference, so it cannot by itself change the ranking. Test
the interactions by removing them, and keep unmeasured context explicit. This
is conditional evidence weighting, not a claim of online manifold learning.

For training molecule q with correct candidate c+ and incorrect candidate c-,
form a row x(q,c+) - x(q,c-). Fit these rows to a target margin of one. Weight
pairs so each molecule has equal total weight. Normalize columns using training
rows only, and save the scales. Voracity selects at most four evidence columns
and fits their coefficients. Inference ranks candidates by the resulting linear
score. Its least-squares objective is a surrogate: lower training loss does not
guarantee better held-out MRR.

The current GIGI bounds are 64 columns and 4096 fitting rows. A pilot must select
whole molecule groups by a frozen hash before selecting a capped number of
negative pairs within those groups. Do not take the first 4096 arbitrary rows.
Report pilot sample size and uncertainty. Scaling beyond that pilot is a separate
engineering decision; do not imply it has trained on every available spectrum.

## Comparisons

All methods receive identical candidates, features, splits and tuning budgets:

1. Best single evidence score and reciprocal-rank fusion.
2. Forward OLS; forward OLS plus strict swap refinement.
3. Backward alone; full Voracity; Voracity without backward and without swaps.
4. Ridge and elastic-net pairwise regressors, tuned only on validation molecules.
5. LightGBM LambdaRank on the same candidate groups, with bounded validation-only
   tuning. Record the full configuration and training budget.
6. On a tractable preselected subset of columns, exhaustive support search as an
   optimization diagnostic, not as a claim about whole-task optimality.

The strongest permitted public competition pipeline is a separate end-to-end
reference to reproduce with attribution once its source and inputs are audited.
Beating only forward OLS is not the success criterion for the final application.

## Data separation

Calibration, validation and final local test molecules are disjoint under the
official tautomer-canonical scoring identity, not merely file row IDs or raw
SMILES. Assign all repeat spectra of a molecule together. Record instrument,
source library, adduct and energy distributions. Audit exact peak-list duplicates
and remove cross-role measurement copies before fitting.

Distinguish two questions. For known-library retrieval, an independent reference
spectrum of a test molecule may intentionally remain in the retrieval library,
but the same measured spectrum cannot appear as both reference and query, and
the ranker has not fitted that test molecule's labels. This tests matching known
compounds across measurements. For unseen-structure claims, remove the molecular
identity from model-fitting spectra and audit external model pretraining; a
structure-only candidate catalog must be declared independently. Report these
regimes separately. A library-only pipeline cannot identify an absent candidate.

The downloaded competition test file is used only for input/output compatibility
until its provenance is verified. The official hidden evaluation remains Kaggle's.

## Outcomes and decision

Primary: molecule-averaged MRR@25 on a locked local test set, followed by a frozen
official submission if the entry and license requirements are satisfied.
Also report top-1/top-5/top-25 accuracy, candidate recall before reranking,
coverage, failures, runtime and peak memory. Candidate-generation misses remain
zero-score molecules in the end-to-end denominator; conditional reranking scores
are secondary and labelled. Do not call top-25 recall proof of chemical completeness.

Compare paired molecule scores and bootstrap molecules, never individual
replicate spectra. Choose the strongest baseline using validation results, then
freeze that choice before opening final local test scores. A positive difference
whose 95% interval excludes zero supports a gain on that cohort. A null or
negative result is retained. Report all declared methods, not just winners.

## Controls that must fail when removed

- Wrong rank cutoff; deduplicating guesses before metric evaluation.
- Removing molecule-disjointness or exact-measurement-overlap checks.
- Dropping molecules whose correct candidate was never generated.
- Later: train-only feature normalization, held-out labels, context features,
  forward retention, backward search and swap refinement.
- Shuffle labels within training groups as a negative control; never fit test
  labels. Any unexpectedly high shuffled-label score triggers a leakage audit.

The first five controls are implemented in `scripts/check_controls.py`; the
remaining controls require the actual data/model pipeline and are not claimed
to have passed. No leaderboard submissions have been made.
