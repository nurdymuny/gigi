# Upstream execution, representation and provenance audit

Audit date: 2026-12-08. Scope is the already opened 1,280-molecule cohort, public candidate assets for admitted candidates, source code and configuration. Fresh reservation identities were used only for exclusion. No raw full training file, fresh measurements, competition input, notebook or submission was executed. Frozen code and artifacts were not modified. `W/` below means `C:/Users/nurdm/OneDrive/Documents/voracity-casmi26`; `G/` means `C:/Users/nurdm/OneDrive/Documents/gigi`; `C/` means `C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26`.

## Main conclusions

1. **The current local ranker does not execute FPNet or native GIGI.** It reads fixed encoder-derived candidate evidence, replays saved B0 coefficients, and learns/replays a correction using cached fragment evidence. Large changes below the cached evidence boundary cannot change an existing rank run unless those artifacts are rebuilt and explicitly selected. This is the actual call chain, not an inference from a results report.
2. **The supplied upstream cache has strong present-day consistency evidence.** Every original graph file and all 451,872 graph-cell identities were checked; all 1,280 query alignments passed. Four original 16-view encoder batches reproduced all cached logits and element outputs bit for bit using the pinned checkpoint and bfloat16 runtime. This does not establish every historical producer invocation.
3. **There is a real cache-admission contract defect, without evidence that stale weights caused this result.** The original prediction cache binds only `spectra.parquet` bytes, not checkpoint, encoder/preprocessing code, ordered view plan or cache output digest. A new audit-only binding/validator and deliberately broken controls are supplied for the rebuild. They do not change the frozen original loader.
4. **A substantial representation reduction precedes every later fragment/search experiment.** The encoder keeps eight source-order rows per literal ionization mode, limits each prepared view to 160 peaks, and merges raw spectra by polarity. Of 1,724 merged views, 511 mix adduct labels. The merged encoder view carries the first row's precursor/adduct and the mean energy. There is no adduct or neutral-mass alignment before merging. This is an observed design choice with an untested physical-alignment assumption, not proof that changing it improves MRR.
5. **The submitted Kaggle B0 is not the local joint model.** It shares the frozen encoder and eight-feature algebra and contains exactly the five saved external B0 heads. It averages their scores. Local CV uses the appropriate held-out outer head per molecule and then the research corrections. Submitted source contains neither joint inference nor a Voracity/fragment correction. The notebook's four core embedded modules exactly match the audited local source bytes.

## What really executes

The active call path begins in `G/research/layered_joint_ranking_20261207/rank.py:135`:

1. Hash-check the joint bank's freeze and controls; call corrected-energy admission at `fragment_f3_20261207/run_energy_ranking.py:22`.
2. Load `fragment_f3_20261207/run_ranking.py:131` to obtain `bits-v1/development/groups.json`, `layout.npz`, `base8.npz`, and corrected energy-v2 candidate matrices. These are existing files; no peak preprocessing, candidate generation or encoder inference occurs here.
3. Read the joint scalar arrays in the selected bank. The shared representation is explicitly `old['milp_rich']`, at `rank.py:173`. The greedy and Voracity joint variants therefore share a **MILP-derived common 38-feature baseline**, then add their own one-dimensional joint score.
4. Read five saved `W/evidence/ranking-development-v2/fold-*.json` records. `rank.py:221` calls `W/scripts/run_fragment_f2.py:28` to recompute B0 offsets from saved models: `beta * layout.baseline + base8 @ (coefficients / scale)`. Models and role lists are reused, not retrained.
5. Current fitting/replay helpers come from `candidate_evidence_fingerprint_20261207/ranking.py`; the earlier module's 14 correspondence vectors are not appended by the current variant. Its bank serves as pair-census/admission lineage. Current matrices have 38 or 39 columns.
6. Existing completed fold heads are replayed if their freeze matches; a new correction fit occurs only when a pipeline is absent from the output checkpoint (`rank.py:225` onward). Re-running a completed output directory is a replay, not a new experiment.

The audited final artifacts are `local-work/full-v4` and `local-work/ranking-v4`. The CLI default in `rank.py:283` names `local-work/bank-v1`, which is absent in the supplied directory; explicit final paths are required. This is an execution-configuration trap, not evidence the recorded full-v4 run used a missing bank.

`bank.py:144` builds joint scores from already frozen original graph traces and corrected energy arrays. It does not rebuild candidate fragmentation or run FPNet. `joint.build` adds factors before optimization; each completed candidate contributes one scalar to a later linear ranking head. The bank's `native()` function is JSON type conversion, **not native GIGI**. Native HTTP execution exists in `W/casmi/native.py` and was used by earlier pilot/bit working-set scripts (`run_ranking_pilot.py:20`, `run_bit_working_sets.py:16`). No current entrypoint calls it.

## Source measurements through B0

`W/scripts/prepare_fold_holdout.py:25` originally chose the opened cohort from the published fold-excluded pool, canonicalized identities under the official RDKit metric, excluded canonical overlaps and froze the cohort. The published exclusion audit explicitly does not reconstruct historical upstream model training. We did not reopen the excluded/fresh measurement source to try to prove that history.

`W/scripts/build_rank_features.py:52` originally extracted opened spectra and excluded identical exact peak vectors attached to different official identities. Its **missing-cache branch scans raw training data**; this audit never calls it. The existing opened parquet has 10,678 rows, versus 10,728 originally selected and 50 excluded rows recorded by the original overlap audit. These original raw-source counts are historical claims; the opened parquet's current bytes and identities are directly checked here.

The actual selected model rows are source-order first eight per ionization mode (`build_rank_features.py:170`, `fragment_graph.py:143`). Preparation in the pinned `fpnet.py:25`:

- retain positive m/z at most precursor +2 Da;
- normalize intensities by the view's maximum, discard relative intensity below 0.001;
- retain the 160 strongest peaks, sort by m/z and emit float32 m/z and square-root intensities.

The checkpoint is `fpnet_fold0.pt`, SHA-256 `ddf6eaaa8e541a16e3f0357ed30f0346e529054f75d5619aedb6024dcb1bd7f0`. Architecture: dimension 512, eight transformer layers, eight heads, 10,226 fingerprint logits plus ten element predictions. Candidate pool informative-bit order exactly matches the checkpoint's `fp_bits.npy`. The raw composite fingerprint includes ECFP4/6, FCFP4, RDK6, atom-pair, torsion and MACCS bits; the pool stores the selected bits packed big-endian with NumPy's default pack/unpack ordering.

The original model cache has 9,798 ordered views. `upstream_encoder_receipt.json` records a fresh read-only forward replay of views 0–15, 3200–3215, 6400–6415 and 9776–9791 using the original global batch boundaries. All z/e values match exactly, maximum errors zero. It is a 64-view canary, not an all-view encoder replay.

Candidate generation in `W/scripts/candidate_features.py:39` and `casmi/ranking.py:82` unions the inclusive ±10 ppm windows around all valid neutral masses, then retains the first pool row for each official canonical identity. Neutral mass correctly uses the public adduct table's multiplicity and charge, `(m/z * |z| - delta) / nM`; this is broader than the later graph support for only protonated/deprotonated ions. Identity uses stereo removal before tautomer canonicalization at RDKit 2026.03.3. Candidate generation has no access to query answer labels in its selection rule. Missing answers remain in the scoring denominator.

The eight raw candidate features (`candidate_features.py:51`) are:

| Columns | Meaning / units |
|---|---|
| 0–3 | mean, max, min single-spectrum fingerprint dot-logit score; mean merged-view dot-logit score |
| 4 | soft Tanimoto between candidate bits and sigmoid of mean single-view logits, dimensionless |
| 5 | negative mean absolute difference of predicted and candidate `log1p` element counts |
| 6 | negative minimum absolute precursor error, ppm |
| 7 | mean fragment explained square-root-intensity fraction; dimensionless |

Each feature is centered and standardized within a query. The separate merged baseline is raw column 3 divided by its candidate standard deviation **without centering** (`build_bit_development.py:57`). Context32 adds polarity/high-energy/multiple-spectrum interactions, but active B0 uses only base8. B0 then fits a bounded positive scale beta and eight-feature listwise correction with train-only scaling and tuning (`strong_baseline.py:35`, `:49`). Its OOF/external roles are saved. The active ranker's B0 is this stronger fitted model, not plain merged FPNet, and not the old native least-squares pilot.

## Representation losses and unavailable measurements

The unchanged polarity merge in `build_rank_features.py:176` combines raw m/z peak lists with maximum intensity for near-duplicates within 0.005 Da, after normalizing each source spectrum. It does not shift peaks into neutral-mass or common-adduct coordinates. `model_item(group[0], ...)` then supplies the **first source row's** precursor/adduct, the mean of all finite input energy values and capped merged count. Unknown ion mode is treated as negative by this encoder adapter; the actual admitted mode census is recorded in the core receipt.

Independent merge census (`upstream_merge_receipt.json`):

- 1,724 merged views, 1,600 with multiple rows;
- 511 with multiple adducts, including two with multiple absolute charge states;
- 91 with multiple instrument labels and 119 with multiple source libraries;
- 1,454 with multiple distinct energies;
- 517 with precursor spread above 0.01 Da;
- 130 mixed-adduct merges contain peaks above the chosen first precursor +2 Da; 9,861 merged raw peaks satisfy that cutoff condition.

These last peaks are removed by that model-view cutoff. The count includes whatever raw peaks the source supplied; it does not establish that each was a valid molecular fragment or would improve ranking. The merged representation collapses acquisition metadata even though single-view features are also retained. Corrected energy-v2 changed the later graph summaries, **not this frozen B0/encoder aggregation**.

Graph masks are stricter. `W/scripts/build_fragment_f2.py:45` admits only `[M+H]+` and `[M-H]-`. For a spectrum to be common to all candidates, **every candidate in the mass-union list must be within 10 ppm of that spectrum's neutral mass**. One candidate construction/refusal can remove that spectrum for all candidates, preserving a common denominator. This is an explicit conservative rule, not a missing-score bug.

Of 8,074 selected spectra, 3,951 survive. Independent census totals for the 4,123 exclusions are: unsupported relation adduct 2,405; candidate/precursor inconsistency 1,695; no candidates 18; explanation node limit two; no usable peaks three. They affect overlapping query sets, so query counts must not be summed. Exactly 940 queries have original graph evidence; 340 retain B0. Graph construction limits are 2,048 nodes and 16,384 edges, with hypotheses from one/two bond cuts and ±2 hydrogen shifts. Match tolerance is max(0.01 Da, 15 ppm); `rho` is signed mass error divided by that tolerance. Graph weights are normalized square-root intensity.

Energy-v2 (`features_v2.py:23`) retains every raw energy vector. Only one distinct finite nonnegative value supplies a scalar; mixed vectors are not replaced by their mean. Pair/slope metadata must contain four known values and match exactly in `(adduct, ionization_mode, instrument_type, ingest_lib)`. Unknown-equals-unknown does not establish comparability. Among common spectra there are 2,542 singleton energies, 961 mixed-energy vectors and 448 missing vectors. Energy slopes are feature units/eV, pooled only after within-stratum centering. The raw field is named `collision_energy_ev`; physical correctness of the source's energy calibration/unit conversion is not independently recoverable from this cache alone.

The current joint mask further requires actual compatible cross-spectrum pairs and every candidate certified. Of 940 old-available queries, 121 have no compatible pair, 819 have pairs, and 78 of those are withheld after an unresolved candidate. The joint scalar is usable for 741/1,280 queries. On the other 199 originally available queries, only the added scalar is zeroed; common38 still operates. On the 340 original-unavailable queries, the result is exact B0 (`rank.py:73`, `:119`, `:246`). Missing values are not claimed to be measured zeros.

## Cache provenance defect and reviewable correction

At `W/scripts/build_rank_features.py:186`, an existing `fpnet-predictions.npz` is accepted if its sole `view_hash` equals the parquet file SHA. The producer writes only z, e, and this spectra hash (`:192`). The checkpoint is verified before this branch but is **not bound to the cached predictions**. The ordered view plan and preprocessing code are also not bound. `build_bit_development.py:44` repeats only the spectra-hash admission. Consequently a legitimate change to checkpoint/preprocessing/view ordering can reuse stale/misaligned predictions under unchanged parquet bytes. The later hashes freeze those cached bytes; they cannot retroactively supply missing producer provenance.

The present audit finds no evidence that this defect caused the unchanged MRR: bit-exact encoder canaries, independent candidate-feature reconstruction and whole-bank identity checks argue against it for the verified subset/boundaries. `feature-build.json` says cache reuse was true; its checkpoint SHA describes the verified file at that build, not a signed historical binding to the z/e producer invocation.

`upstream_provenance_checks.py` supplies `collect_current_cache_binding()` and `validate_cache_binding(actual, expected)`. The collector authorizes identities first, reads only opened identity/row/polarity metadata to derive view order, hashes the actual checkpoint/source/builder/parquet/prediction bytes, and reads z/e **headers** for dimensions. The strengthened separately pinned `upstream_cache_binding_v2.json` also binds `chem.py`, `spectra.py`, `frag.py`, and both checkpoint/candidate-pool informative-bit assets. Expected dependency hashes come from the independent pinned public-asset manifest and `MODEL_INPUTS.json`; actual hashes are recomputed from the relevant files. The validator refuses changes in each of eleven required fields and in each of five nested dependency digests. `upstream_cache_contract_controls_v3.json` records all sixteen swaps refused and an intentionally guardless mutant making the gate fail. This audit-created binding proves current consistency; it must not be presented as proof of the original cache's historical production. The original cache loader remains untouched. Earlier v1/v2 control receipts describe earlier development snapshots and are superseded by v3.

## Local versus submitted B0

Read-only `upstream_submission_receipt_v2.json` independently verifies:

- asset manifest SHA `e4f4624f3938ccd254bccab2f476f3fc136e2e942996097ac0392603074a0035`;
- head package SHA `e9f549f50f6dacb74f6c5e4fd9d0ad53922b05ce8372dbd45d8a5b939588b8e3`;
- all five submitted beta/coefficient/scale triples exactly equal saved outer-stage external B0 models;
- current notebook embedded `run_baseline.py`, `inference_adapter.py`, `baseline_head.py` and `runtime_assets.py` exactly match disk bytes, including newline representation;
- submitted and local checkpoint hashes match.

`baseline-v1/run_baseline.py:26` runs fresh pinned encoder inference, builds B0 features and calls `baseline_head.py:83`, an arithmetic mean of five scores. It writes top-25 candidate SMILES and does no fitting. Neither active joint rank nor a fragment graph builder is imported. Therefore a Kaggle baseline score cannot validate or invalidate the local joint change. Applying the five-head ensemble to these opened development labels would also mix training exposure into the reported local CV procedure; this audit did not do that. The first submission receipt's naive nested-JSON/newline comparison is superseded by v2, which parses the `FILES=json.loads(...)` payload without execution.

## Verification artifacts and limits

`upstream_inventory.json` provides module SHA-256, every AST function/class and source line, imported dependencies, stage I/O shapes/units and execution/cache status for the complete traced upstream chain. `upstream_graph_alignment.json` checks 600,832,846 compressed trace bytes, all graph-cell identity/order sequences, all corrected energy rowIDs/strata/raw vectors, all joint candidate indices/array shapes and availability masks. It deliberately does not claim to recompute every scientific graph score; the graph-logic audit owns independent graph reconstruction and ledger checks.

The exhaustive core/energy receipts and remaining identity-check coverage are summarized in the final verification addendum below. Scope limitations remain: raw extraction and global pretraining-overlap removal were not repeated; the upstream historical training history is not independently proved; encoder replay covers 64 of 9,798 views; public source energy calibration is not reconstructible from the admitted cache; no fresh holdout or submitted competition input was read.

## Final exhaustive upstream verification

`upstream_core_receipt.json`: **zero failures**. Independently reconstructed all eight raw features and within-query standardized features for all **165,444 candidate rows / 1,280 queries** from cached z/e and admitted public candidate fingerprint/fragment assets. Raw features reproduce exactly except soft Tanimoto's maximum roundoff of **1.943e-16**; standardized maximum error is **5.529e-14**. Flattened base8 candidate-row alignment and merged baseline offsets reproduce exactly. All five partitions have 1,024 training / 256 external / 205 inner-validation queries; their B0 fit/tune/predict roles and complete outer coverage pass. There are **14 queries with no true identity in the candidate list**, including empty-universe cases; these are genuine candidate/measurement limitations, not an MRR denominator omission.

`upstream_energy_receipt.json`: **zero failed queries**. Recomputed all corrected 38-vectors independently from retained per-spectrum arrays and raw metadata, maximum absolute error **1.776e-15**. All **5,120 per-spectrum method arrays** are identical to the original bank. Independently obtained 2,542 known-energy spectra, 2,458 slope-participating spectra, 734 energy-eligible queries, 819 compatible-pair queries, and exact agreement with both pair censuses.

`upstream_cache_runtime_receipt_v2.json`: the independently recomputed current binding exactly matches the strengthened `upstream_cache_binding_v2.json`, SHA-256 **fa14dc594847e5b6d70561e73ec1f4926367cd6972c95daed9a28a522136faf9**. This is the final manifest to pin in the rebuild reader before measurement-array access. The original audit binding remains preserved as a superseded development artifact.

One directly observed source-metadata inconsistency remains: **eight selected rows across three opened queries have known adduct sign opposite to `ionization_mode`**. There are no unknown mode strings. `upstream_polarity_mismatches.json` preserves exact witnesses (source rows 1489290; 2335962–2335965; 1551566–1551568). The adapter passes the contradictory adduct index and mode feature to FPNet and uses declared polarity for merging. All eight rows were excluded from the common graph mask, so this discrepancy can affect frozen B0/single/merged evidence but does not enter current joint graph observations. The audit does not guess which source field is correct or alter it.

`upstream_identity_receipt.json`: **zero mismatches**. Independently canonicalized all **124,426 unique admitted candidate pool rows** under RDKit 2026.03.3 and checked the resulting identities against all **165,444 candidate entries**. All **1,289 distinct opened query structures** reproduce their official identities. All **10,678 exact sorted peak-coordinate/intensity digests** reproduce the stored digests. This exhaustive chemical-identity pass took 754.8 seconds; it read no full official-training identity table. Together with the graph-alignment receipt, both the chemical identities and their cached query/candidate/spectrum row positions are checked across the entire admitted cohort.

## Reproduction

The audit scripts are deliberately write-once: they refuse to replace a receipt. Their original production inputs are read-only. For an independent repeat, copy the `upstream_*.py` audit sources into a new sibling directory under `G/research/`, then run the following from that new directory with `W/.venv/Scripts/python.exe -B`:

```text
upstream_audit.py core
upstream_audit.py graphs
upstream_energy_reconstruct.py
upstream_provenance_checks.py encoder
upstream_provenance_checks.py binding_v2
upstream_provenance_checks.py contracts
upstream_provenance_checks.py submission
upstream_merged_views.py
upstream_polarity_check.py
upstream_identity_checks.py
upstream_inventory.py
```

`core` must precede `binding_v2`, which strengthens the independently reconstructed v1 binding. The other commands are independent once the explicit identity admission succeeds. `identity_checks` is the most chemistry-intensive operation because it canonicalizes every unique admitted candidate under the exact official RDKit version. None of these commands invokes the old raw-source extraction or a submission runner.
