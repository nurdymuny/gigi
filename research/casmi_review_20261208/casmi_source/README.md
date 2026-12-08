# Voracity mass-spectrometry evaluation — private workbench

**F2 result:** new fragment-derived features improve molecule ranking on the
1,280 opened development molecules, but a distinct Voracity advantage is not
established. Voracity scores **0.862639 MRR@25**, versus 0.855371 for the saved
baseline, 0.860754 for non-relational features, 0.862105 for greedy and 0.862104
for the MILP. Its extra gains over the non-relational control and the other
searches do not clear the declared uncertainty gates. Shared spectra are usable
for 940 molecules; the other 340 retain exactly their baseline predictions.
All 1,355,616 MILP cases certify, 270 fitted score vectors replay, and the twelve
new removal controls fail as intended. The fresh holdout stays sealed.
Read the [full results](docs/FRAGMENT_F2_RESULTS.md),
[frozen protocol](docs/FRAGMENT_F2_PROTOCOL.md), and
[reproduction instructions](docs/FRAGMENT_F2_REPRODUCTION.md).

**Fragment-explanation first gates:** baseline coverage now reproduces exactly
across 1,085,229 candidate–spectrum checks. On 200 real fragment graphs, the new
assignment adapter improves on greedy on 29 distinct graphs and on greedy-plus-swaps
on 20, across three declared penalties. It reaches the certified optimum in 591/600
runs; the standard MILP certifies all 600 and is faster. No new MRR was measured,
and the fresh holdout remains sealed. All 113 tests pass and 27 removal controls
fail as intended. Read the [results](docs/FRAGMENT_EXPLANATION_RESULTS.md) and
[reproduction instructions](docs/FRAGMENT_EXPLANATION_REPRODUCTION.md).

**Why Voracity still ties greedy:** we checked every allowed selection of up to
two learned-geometry features—1,918 fits across 14 training cases. None improved
greedy's objective. More search over this same feature space cannot fix that tie.
The representation needs attention: its 10,226-to-64 sketch preserves candidate
separation reasonably well but often changes which candidate is closer to the
observation. This is evidence of altered ranking contrasts, not proof that a
larger representation will improve identification. The diagnostic has 91 passing
tests and five removal controls that fail as intended. No new ranker was scored
externally; the fresh holdout stays sealed. Read the
[diagnosis and proposed changes](docs/GEOMETRY_DIAGNOSIS_RESULTS.md) and
[reproduction instructions](docs/GEOMETRY_DIAGNOSIS_REPRODUCTION.md).

**Latest result, in plain English:** a learned representation now sits above the
unchanged spectral encoder. It learns a distance model from matched and mismatched molecules,
accounts for variation across repeated spectra, and gives greedy and Voracity the
same 16 evidence coordinates. **It did not establish better identification in
the five-fold development test.** Learned-geometry greedy and Voracity both score
0.85486 MRR@25, versus 0.85537 for the stronger baseline. The dense reference
scores 0.85628, but its descriptive gain interval spans zero. The learned
representation was selected in four of five folds; it is being used, without a
demonstrated accuracy advantage. The fresh holdout remains sealed.

All 86 tests pass, nine new geometry-removal controls fail as intended, and the
audit reconstructs every learned head and reproduces all scores. Read the
[geometry results](docs/MOLECULAR_GEOMETRY_RESULTS.md),
[mathematical protocol](docs/MOLECULAR_GEOMETRY_PROTOCOL.md), and
[reproduction instructions](docs/MOLECULAR_GEOMETRY_REPRODUCTION.md).
This is a Python reference implementation, with no native GIGI deployment.

**Previous ranking-aware result:** the upgraded search did not improve molecule
identification in this test. Across five development folds covering 1280 opened
molecules, validation rejected every sparse correction under gradient-priority
feature access. Greedy and ranking-aware Voracity both returned the stronger
baseline: **0.85537 MRR@25**. Under fixed hash-order access, both scored 0.85514;
folding did not change their per-molecule reciprocal ranks. This is a bounded
search over about 40 coordinates per fit, not a verdict on all 10226 features.
The fresh holdout remains sealed.

Read the [five-fold results and audit](docs/RANKING_DEVELOPMENT_RESULTS.md),
[frozen protocol](docs/RANKING_DEVELOPMENT_PROTOCOL.md),
[numerical fitting amendment](docs/RANKING_SOLVER_AMENDMENT.md) and
[complete reproduction instructions](docs/RANKING_DEVELOPMENT_REPRODUCTION.md).
This study remains a Python reference evaluation; it does not deploy a native
GIGI engine change.

**Ranking-aware reference implemented:** selection and refitting now share a
listwise objective, use a cross-fitted eight-feature baseline, and discover
contrasts before bounded screening. The full 10226-coordinate catalog is retained.
The bounded integration check showed no ranking gain; it visited only 20
coordinates. See [implementation, controls and reproduction](docs/RANKING_AWARE_IMPLEMENTATION.md).
The fresh holdout is sealed. This reference implementation is not deployed to
the native GIGI engine.

**Why it stalled:** the [bottleneck audit](docs/VORACITY_BOTTLENECK_AUDIT.md)
finds that about 96% of the initial selection loss penalizes already-correct,
large score gaps; the 64-bit screen also removes distinctions needed for some
errors. The audit specifies a ranking-aligned adapter, stronger baseline and
screening safeguards before another experiment. It fits no new models and keeps
the fresh holdout sealed.

**Fold-if-possible completed:** the new preparation keeps shared patterns and
their useful differences, and groups computations only when it can preserve the
requested answer. It passes the planted mechanism tests, but **this version did
not improve real molecular ranking**. On variance-selected bits, folded greedy
scored 0.82913 MRR and folded Voracity 0.82909, versus 0.82988 for unchanged FPNet.
The fresh holdout remains sealed. All 39 tests pass; 15 deliberate source-removal
checks fail as intended and pass after restoration, with additional live GIGI
controls. Read [the fold results](docs/FOLD_RESULTS.md),
[mathematical protocol](docs/FOLD_PROTOCOL.md),
[query-preservation amendment](docs/FOLD_QUERY_CERTIFICATE_AMENDMENT.md), and
[reproduction instructions](docs/FOLD_REPRODUCTION.md).

**Bit-level extension completed:** on repeated development CV, the full-bit
correction scored 0.81123 MRR, versus 0.82988 for the unchanged merged score and
0.85622 for the eight-feature listwise model. Actual native Voracity and greedy
were effectively tied on shared 64-bit working sets. The declared gate did not
pass. The fresh 4096-molecule test and 2048-molecule validation set remain unopened.
Read [the bit-level results](docs/BIT_LEVEL_RESULTS.md) and
[complete reproduction instructions](docs/BIT_LEVEL_REPRODUCTION.md).

The original pilot below remains archived separately.

We ask a computer to identify a molecule from mass-spectrometry measurements.
A published model turns the measurements into chemical clues. GIGI's Voracity
chooses which clues to combine. **In this first real-data test, Voracity did not
improve the ranking over greedy selection or the baseline chosen on validation.**
It put the correct molecule first for 379 of 512 test molecules, compared with
385 for plain greedy and 385 for the selected elastic-net baseline.

| Method | MRR@25 | Correct first choice |
|---|---:|---:|
| Published FPNet, merged spectra | 0.8210 | 72.3% |
| Plain greedy OLS | 0.8401 | 75.2% |
| Voracity | 0.8325 | 74.0% |
| Elastic net, chosen on validation | 0.8392 | 75.2% |

Voracity minus the selected baseline was -0.00666 MRR, with a 95% paired
molecule-bootstrap interval of [-0.01580, +0.00181]. That does not establish a
gain. Voracity matched OLS plus swaps exactly. Its backward search ran; the
specified training-loss rule selected the forward branch, then accepted two
swaps. Those swaps improved training fit and worsened test ranking.

This is a local, closed-catalog experiment using a published fold-excluded FPNet
component. The full Fox ensemble has **not** been reproduced. Its all-training-data
components cannot supply an unseen-positive-spectrum local holdout from this
archive. No competition submission or leaderboard result is claimed. Catalog
structures could have appeared as negative candidates during encoder pretraining;
the exclusion concerns their positive labeled spectra.

The [original review packet](docs/VORACITY_CASMI_REVIEW_PACKET.md) preserves the first pilot's inputs, mathematics, source and controls. Its local ZIP is in outputs/voracity-casmi-review.zip. The bit-level development extension is documented above; the fresh test remains unopened.

Read the [complete results](docs/RANKING_PILOT_RESULTS.md),
[frozen protocol and prescore amendment](docs/FOLD_SAFE_PROTOCOL.md), and
[full reproduction instructions](docs/REPRODUCING_PILOT.md). The comparison uses
512 training, 256 validation and 512 final-test molecules, common candidate lists
and evidence, and native GIGI results checked against the Python reference.
All 19 tests pass. Eighteen deliberate source-removal or live decision-path
ablations fail their intended gates and pass after restoration.

## Official data now available

The archive contains 2,539,608 training spectra with 275,810 distinct supplied
InChIKey14 values, and 1,213 test spectra covering 400 molecule IDs. The sample
submission contains exactly those 400 IDs. Training has no `molecule_id` or
`spectrum_id`; assign stable source-row IDs without confusing them with molecular
identity. The test file has no structure labels. Local scoring therefore needs
a separate, molecule-disjoint holdout from the labeled data.

The provided-ID counts above remain distinct from canonical chemical identities.
The pilot independently re-keyed all 275,810 published structure records and
found no aliases crossing its published pretraining boundary. All 2,539,608
source spectra were scanned for exact peak-list copies; 50 conflicting selected
measurements were excluded. No scored molecule was dropped. Repeat rows are not
automatically independent experiments.

The source ZIP stays in Downloads. Extracted files are cached outside OneDrive
under `%LOCALAPPDATA%/DavisGeometric/voracity-casmi26/data/raw` (about 3.04 GB).
All ZIP members passed CRC checks; SHA-256 hashes of the archive and files are
recorded. No publisher SHA-256 was supplied, so this records integrity and
provenance rather than asserting independent publisher-hash verification.

```powershell
./.venv/Scripts/python.exe scripts/import_casmi_archive.py "$env:USERPROFILE/Downloads/enveda-CASMI26-molecule-id-mass-spectra.zip"
$casmiRaw = "$env:LOCALAPPDATA/DavisGeometric/voracity-casmi26/data/raw"
./.venv/Scripts/python.exe scripts/audit_data.py $casmiRaw --output outputs/data-audit.json
./.venv/Scripts/python.exe scripts/audit_casmi_metadata.py $casmiRaw --output outputs/casmi-metadata-audit.json
```

DHOOM is the proposed GIGI bundle wire format, subject to exact roundtrip and
typed-schema gates. The original Parquet measurements remain the reference.
See the [native ingest plan](docs/EVALUATION_PLAN.md#gigi-native-ingest-plan).
The [challenge review](docs/CHALLENGE_REVIEW.md) explains why reproducing a strong
chemical baseline now takes priority over full-dataset format conversion, and
records the host's clarification that the downloadable test file is a placeholder
for a separate hidden evaluation set.

## Open data without competition enrollment

MassBank is an optional independent comparison source. On December 6, 2026,
Kaggle verification temporarily blocked access, but the user subsequently
reported registration succeeded and started the official CASMI download.
CASMI is again the active data source; local model evaluation is the priority.
The fallback MassBank download was stopped before verification completed.

Download the [MassBank 2026.11 release](https://zenodo.org/records/24082491):

```powershell
./.venv/Scripts/python.exe scripts/download_massbank.py
```

This retrieves the original archive without login, verifies its published MD5
and byte size, and records a SHA-256 digest and source metadata under
`data/massbank-2026.11`. Original data stay outside git. The Zenodo deposit is
labelled CC BY 4.0; individual record license and attribution fields must also
be retained. This is an independent spectral-library benchmark, not the CASMI
competition dataset or a leaderboard submission.

The next stage audits repeat measurements, molecular identities, acquisition
conditions and record-level licenses before freezing a usable evaluation set.
MassBank availability alone does not establish ranking accuracy or an advantage
for Voracity. Apply the same strong baselines and leakage controls in the
[evaluation plan](docs/EVALUATION_PLAN.md).

The optional competition task is [Enveda CASMI 2026](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview).
Entry closes December 7, 2026 at 23:59 UTC; final submissions close December 14.
Its official target is ranked molecular structures from mass spectra, scored
with MRR@25. [Official evaluation](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/overview/evaluation).

## Completed pilot and reproduction

The official metric parity, identity and exact-copy audits, candidate pipeline, shared features, baseline comparison and unchanged live replay are complete. All 19 tests pass with 18 effective mutation or decision-path controls. Full Fox reproduction, DHOOM parity and an official submission remain separate, uncompleted tasks.

Use [the complete reproduction guide](docs/REPRODUCING_PILOT.md) for authorized downloads, pinned dependencies, all controls and the unchanged --verify run. Use scripts/build_review_packet.py to export the actual numerical inputs and a NumPy/SciPy replay. The exporter refuses an existing review folder to protect reviewer edits.

The original test is now development evidence. This is a local completed experiment with no public remote or competition submission. Data, credentials, models and review outputs remain ignored by Git. Read [the source notices](THIRD_PARTY_NOTICES.md) before sharing any inputs.
