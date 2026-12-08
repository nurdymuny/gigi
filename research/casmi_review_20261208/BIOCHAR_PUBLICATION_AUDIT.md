# Biochar methods and evidence publication audit

Audited 8 December 2026. This is a publication-scope review, not a new scientific experiment or a claim that every historical benchmark was rerun.

The proposed handoff contains **138 files, 8,105,993 bytes**, comprising the working-tree methods, specifications, workflows, tests and compact evidence listed in [biochar-publication-inventory.json](biochar-publication-inventory.json). The exact allowlist is `allowed_working_tree_files`; each file has a size and SHA-256. It includes ten required evidence ZIPs that an ordinary `git add` would omit because `*.zip` is ignored. The publisher should explicitly stage those paths and preserve their bytes.

This inventory describes the inspected snapshot. Subsequent publication-only edits to notices, attributes or the index need their final hashes recorded by the publisher. No commit or push was made by this audit.

## Scope and repository state

The source checkout is `biochar-phosphorus-gigi`, on `main`, initially matching `origin/main` with no local commits ahead. The scope includes the package benchmark and its persistence repair evidence; C0, C1 and C2 cycle screening; measurement-design benchmarks; response-engine and phosphorus research specifications; supporting documentation; workflows; and the newly acquired public Dryad workbook. It excludes environment directories, caches, live databases, executables, build products, credentials and LaTeX auxiliary files.

No repository or ancestor `AGENTS.md` was found in the checked paths. The user's owner instructions still apply: descriptive branch names and commits authored by Bee only. The source's unchanged tracked license was inspected using `git show HEAD:LICENSE` because reading the OneDrive working-file placeholder stalled.

Some methods are already available on public feature branches rather than `main`. The remote-tracking refs inspected were:

- `feat/cycle-screening-c0`
- `feat/cycle-screening-c1`
- `feat/cycle-screening-c2`
- `feat/measurement-design-benchmark`
- `feat/voracity-dual-refinement`
- `feat/voracity-structural-search`

The central review index should link those revisions. This audit does not mistake their absence from the current main working tree for missing research. In particular, `experiments/voracity_search` is represented on the existing Voracity branches. `experiments/response_engine` is absent from this working tree; the response specification and subsequent C1 implementation evidence should be distinguished rather than claiming an absent directory was published.

## Required frozen archives

These ten archives are explicitly approved for inclusion unchanged:

| Path | Bytes |
|---|---:|
| `benchmarks/package_benchmark/evidence/clean-checkout/raw_run.zip` | 835,868 |
| `benchmarks/package_benchmark/evidence/durability/raw_run.zip` | 8,785 |
| `benchmarks/package_benchmark/evidence/repaired-v2/engine_verification.zip` | 80,597 |
| `benchmarks/package_benchmark/evidence/repaired-v2/raw_run.zip` | 1,095,477 |
| `benchmarks/package_benchmark/evidence/v1/frozen_input_bytes.zip` | 68,121 |
| `benchmarks/package_benchmark/evidence/v1/raw_run.zip` | 779,965 |
| `benchmarks/package_benchmark/evidence/v2/raw_run.zip` | 834,715 |
| `experiments/cycle_screening_c1/evidence/raw_runs.zip` | 557,557 |
| `experiments/cycle_screening_c2/evidence/raw_runs.zip` | 517,655 |
| `experiments/measurement_design/evidence.zip` | 669,607 |

The C1, C2 and measurement-design evidence verifiers require their archives and member hashes. Omitting them would break the published reproduction path. No archive has an absolute or parent-traversing member path, and none contains an executable or private-key file identified by this review. Do not rewrite frozen receipts or archives to make the handoff look cleaner: their hashes are part of the evidence.

## Credentials, synthetic state and source data

The pattern scan covered 44,105,503 bytes of proposed text and expanded archive text, with no credential-format findings and no text omitted for the scan's size cap. Patterns covered recognizable GitHub/OpenAI/AWS keys, private-key blocks, long literal bearer strings, quoted credential assignments and credential-bearing URLs. Binary runtime members were separately scanned for credential formats, also with no findings. This is a bounded review, not a mathematical proof that arbitrary secrets cannot exist.

Twelve embedded SQLite files were inspected entirely in memory. Their `records` rows match the frozen synthetic corpus exactly: 650 records per file, with only the documented planted rollback record added in four primary databases. The additional payload says `must disappear on rollback`. Tables are the benchmark's cases, records and decisions. This is synthetic transaction evidence, not a production database or personal scientific dataset.

For SQLite inspection, a temporary in-memory copy of header bytes 18 and 19 was changed from WAL mode to rollback mode so Python could deserialize the main database pages. Original archive bytes were never changed. This inspection is not a replay of SQLite WAL transactions. The GIGI WAL files were checked separately; their schema/probe strings match the persistence fixtures. One startup record contains a local username/path already used throughout the project and an ephemeral listening port. It contains no detected credential. That incidental machine metadata remains in the frozen archive and is disclosed here.

`THIRD_PARTY_NOTICES.md` initially said no database snapshot was included. The publisher should qualify that sentence to permit **synthetic SQLite/WAL benchmark persistence witnesses**, while retaining the exclusion of production databases. This is a factual packaging correction, not a license change.

The added `data/source/dharmakeerthi_2020/Dharmakeerthi_Datadryad.xlsx` is 44,816 bytes. Its SHA-256 is `bbe8d6a7e402f546abf2c483ff905e5595f3bf62bcbab02d83e2eaddd5b3cea7`; its MD5 matches the saved acquisition record. The recorded source is Dryad DOI `10.5061/dryad.bv10m57`, with the 2020-11-01 archive and Zenodo mirror 4243435, under recorded CC0-1.0 terms. This audit checked the saved provenance and bytes, not a new external legal interpretation. The workbook was acquired but was not newly analyzed here.

The existing license split remains: new code/tests/workflows under PolyForm Noncommercial 1.0.0; new paper, documentation and figures under CC BY-NC 4.0; original third-party article/table and dataset terms retained. The notices and data README identify the public source material separately.

## Recovered test and reproducibility limits

The package benchmark README references `tests/test_package_benchmark.py`. That file was missing from the working tree and every evidence ZIP, so its original discovery command could silently run zero tests. The exact test was located in immutable Git history and the publisher restored it byte-for-byte:

- Commit: `a6ba5bbffafbcda4045de3c7d5b0550144a85663`
- Blob: `7216b4f0c77404020532587ed55b9dfa812de8a9`
- Size: 1,751 bytes
- SHA-256: `aef6bf42658e5d7d09edad80eac128546708f71c76615098b39cacf552242b4f`

The publisher reported that its three development unit tests pass. This audit independently checked the restored source hash. It did not rerun the package benchmark, live engine, C0–C2, measurement-design experiment, training, inference or the fresh holdout. Historical scientific results remain historical receipts, not newly replicated results.

The publisher should preserve bytes with scoped attributes for the hashed benchmark and experiment trees. Referenced engine revisions must be reachable from the handoff, including C1 `d169acd0d431d4211564a8d243a37bee78d8dfb5`, C2 `6c48082eadec44b4a056b63e4902ce9e1d28c78e`, measurement design `c2833c8d2618b5c41835775a9bbce8875feaebb9`, the original package engine `a7549c2224e2831d87f904a9c77f378dee3756d0`, and the repaired engine `e4375cffb66509e59f90126a2e12a79157b9d661`. This audit recorded these pins but did not independently verify remote fetchability.

The handoff should preserve the negative findings: the real-data C2 comparison tied on 103 decisions; its predictive model was worse than the simpler comparator; the measurement-design benchmark did not establish superiority over its strong baseline. Research specifications describe hypotheses and planned stages, not completed chemistry evidence. Public readability should make those limits easier to find, not remove them.

## Publication disposition

The exact inventory is suitable for a separate descriptive research branch, with the notice clarification, byte-preserving attributes and central links described above. Include all ten archives and the recovered test. Exclude fresh holdout data, credentials, runtime/build caches and unrelated work. Preserve the existing public branches and all historical result bytes. No new experiment is required to make this reviewable handoff available on another computer.
