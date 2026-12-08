# CASMI review and revised priorities

Historical pre-pilot review. For completed work, use
[the review packet](VORACITY_CASMI_REVIEW_PACKET.md), the frozen protocol and
the archived results. Statements below about pending work describe this earlier stage.

Reviewed December 6, 2026. This is a targeted review of publicly readable
competition pages, original discussion posts and host replies, notebook metadata,
and upstream model documentation. The dynamic Models/Code listings and full Kaggle
notebook source were not readable through the web tool. No notebook or pretrained
model has been reproduced locally, and this is not a leaderboard census.

## DHOOM decision

DHOOM is a candidate GIGI wire/storage optimization, not a demonstrated accuracy
improvement. The actual downloaded source is Parquet. Keep it as the immutable
reference and do not convert all 2.54 million spectra before the scientific
baseline works. Compare Parquet-native preparation, NDJSON bundle ingest and
DHOOM bundle ingest on a fixed subset, with identical values/schema and separate
conversion, transfer, ingestion, query, memory and size measurements. Require
exact roundtrip checks and unchanged scientific results. No size or speed win
for DHOOM on CASMI has been measured.

The native structure comes from declared spectrum IDs, molecule groups, peak
coordinates, units, acquisition context, relations and feature transformations.
The wire format can represent that organization; conversion alone does not
identify chemical fragments or learn a manifold. Existing deployed encoder and
value-bridge limitations are recorded in EVALUATION_PLAN.md. The new Voracity
prepared-object API is currently JSON-only. These are specific implementation
boundaries, not reasons to abandon DHOOM.

## Findings that change the experiment

1. **The downloaded test file is a demonstration input.** A participant reported
   overlap with training, but competition host David Healey clarified that the
   public leaderboard uses the public split of a separate hidden test dataset.
   Thus local exact matching on the downloadable file is not a validation score,
   and overlap there is not evidence of hidden-leaderboard leakage. Our local
   file audit has not yet independently checked peak-level overlap.
   [Host clarification](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/741404).

2. **Score molecules, not individual spectra.** The official evaluation ranks up
   to 25 structures per molecule and matches tautomer-canonical InChIKey14 with
   RDKit 2026.03.3. Aggregate multiple spectra before scoring. Supplied identity
   keys still need independent canonicalization checks; a low regression loss
   does not establish improved molecule ranking.
   [Official evaluation](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview).

3. **Candidate generation and ranking are different bottlenecks.** Participants
   report that expanding structure catalogs can add distracting candidates and
   reduce ranking quality. Their quantitative gains are not our reproduced
   results. Record candidate recall before ranking and MRR after ranking, keep
   missing answers in the denominator, and use identical candidate lists in
   each controlled Voracity comparison.
   [Participant experiments and follow-up corrections](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743254).

4. **Context includes real measurement issues.** A participant reports a possible
   positive-mode mass-calibration offset. The host reply says they are tracking
   which test spectra used that processing version. This is an unresolved
   report, not authorization to shift every positive-mode peak. Preserve raw
   masses and compare any calibration adjustment only on calibration data with
   provenance and a held-out check.
   [Calibration discussion](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/discussion/743395).

## Baselines and models to inspect next

| Resource | Relevant role | What is verified here | Remaining work |
|---|---|---|---|
| [Fast spectral cosine baseline](https://www.kaggle.com/code/foysalemonshanto/enveda-casmi-2026-fast-spectral-cosine-baseline) | Reference-spectrum matching baseline | Notebook listing and Apache 2.0 notice | Obtain exact source/version and reproduce on our frozen holdout |
| [Analog Propagation baseline](https://www.kaggle.com/code/prvsiyan/analog-propagation-casmi-2026-baseline/notebook) | Broader candidate/ranking comparator | Notebook metadata lists fingerprint models, ranker features and candidate catalogs; Apache 2.0 notice | Inspect source, training provenance and dependencies; do not infer method details from its title |
| [DreaMS](https://github.com/pluskal-lab/DreaMS) | Learned spectrum embeddings and similarity | Read upstream README, blob `3e368eadb33e97fbc989ae4b4e6669aaf9d43cb0`; example output is a 1024-dimensional embedding | Pin weights, inspect training overlap, preprocessing and model coverage; compare with spectral cosine |
| [ICEBERG / GLACIER](https://github.com/coleygroup/ms-pred) | Predict spectra from candidate structures, then compare to measurements | Read upstream README, blob `52b938accb400045c2f9c31da5553177d2672f80`; documents public MassSpecGym weights and separately controlled NIST-trained weights | Choose permitted weights, audit training overlap, covariates and CPU/GPU cost; do not assume all weights are unrestricted |

DreaMS supplies learned spectral representations; ICEBERG supplies candidate
spectral predictions. Neither documentation establishes that adding Voracity
helps. Use the same upstream models in both the baseline and Voracity pipelines
so gains can be attributed to the selection/combination mechanism. Current
Voracity bounds also preclude blindly passing every 1024 embedding coordinate
as a separate candidate atom; an explicit feature/score representation is needed.

## Revised order

1. Obtain and inspect the official metric source and one reproducible public
   baseline. Check peak duplicates, tautomer identities and source-library shifts.
2. Freeze molecule-grouped splits and distinguish known-library retrieval from
   identification without reference spectra. Do not evaluate the downloadable
   demonstration file as a holdout or use true formula/structure as an undeclared
   inference-time input.
3. Build a common candidate pool and chemical evidence table. Record precursor
   mass, adduct, collision-energy units and missingness; retain individual spectra
   before molecule-level aggregation.
4. Compare the baseline, greedy, greedy+swap, backward, Voracity and the declared
   strong ranker on identical candidates and splits. Test removal of backward,
   swaps and context interactions; report paired uncertainty and candidate misses.
5. Benchmark a small DHOOM ingest path and extend it only when fidelity passes
   and measured engineering benefit warrants it. It is not a prerequisite for
   chemistry evaluation using the already downloaded Parquet files.

The target claim is improved held-out molecule ranking or equivalent quality at
lower cost, attributable to Voracity. No such real-data result exists yet.
