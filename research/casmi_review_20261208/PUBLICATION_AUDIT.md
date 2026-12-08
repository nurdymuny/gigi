# CASMI / Voracity publication audit

8 December 2026. Read-only review of the eleven requested GIGI research directories. No fit, engine run, source edit, commit or push was performed by this audit.

Before the ignore repair, Git admitted **802 files /58.78 MB**. The root added the missing Numba-cache and regenerated-helper ignore rules during this audit. The refreshed publication set is **785 files /58.10 MB**. Exact allowed paths and content hashes are in `publication-inventory.json` (`recommended_include_files` and `included`); `recommended_exclusions` preserves the18 resolved findings. This count excludes this audit directory itself.

## Directory inventory

| Directory | Git-eligible files | Eligible MB | Ignored MB |
|---|---:|---:|---:|
| `candidate_evidence_fingerprint_20261207` | 31 | 0.36 | 27.95 |
| `candidate_spectrum_compatibility_20261207` | 22 | 0.34 | 8.61 |
| `casmi_pipeline_audit_20261208` | 74 | 8.66 | 2.13 |
| `casmi_submission_readiness_20261207` | 84 | 1.42 | 2.54 |
| `fragment_f2_diagnosis_20261207` | 3 | 0.15 | 0.01 |
| `fragment_f3_20261207` | 73 | 13.40 | 925.17 |
| `layered_geometry_ranker_20261208` | 376 | 30.72 | 693.04 |
| `layered_joint_ranking_20261207` | 68 | 0.53 | 86.20 |
| `precursor_consistency_20261207` | 28 | 0.68 | 15.64 |
| `scj_molecule_transfer_20261207` | 4 | 0.02 | 0.00 |
| `voracity_rc_review_20261207` | 22 | 1.81 | 0.01 |

Git continues to exclude **19,042 files / 1.76 GB**: raw graph/peak caches, tensor and encoder arrays, runtime products and local experiments. Do not broadly force-add `local-work/`, `cache/`, or AppData assets.

## Include, exclude and selected exports

- Include owned code, tests, mathematical/protocol documents, research notes, audit JSON/CSV, manifests, SVG figures, and the three notebooks. Each notebook has zero saved outputs and zero attachments.
- Exclude `layered_joint_ranking_20261207/numba-cache/` (14 `.nbc`/`.nbi` files). The root added `numba-cache/` to its nested ignore; this finding is resolved.
- Exclude `casmi_submission_readiness_20261207/baseline-v1/cpu-runtime-parity-work/` (four eligible helper `.py` copies). The root added `cpu-runtime-parity-work/` to its nested ignore. They are regenerated copies of mounted upstream FPNet/chemistry helpers, not new research methods. The original code license is documented in `ASSET_AUDIT.md` and `UPSTREAM_CODE_LICENSE.txt`; if intentionally vendored instead, preserve that MIT notice.
- The 112,983-byte `cpu-runtime-local-canary.npz` is eligible and suitable as a synthetic diagnostic artifact. `runtime_preflight.synthetic_records` fabricates its input; `compare_cpu_runtime.py` saves only the resulting synthetic encoder arrays. It contains neither competition spectra nor a trained checkpoint.
- `condition-view-plan.json` is 5.66 MB of per-view acquisition/provenance metadata. The structured-key scan found no raw peak arrays in eligible JSON files. This scan is scoped evidence, not a proof about every possible encoding.
- The root explicitly selected `layered_geometry_ranker_20261208/review-artifacts/`: 277 files /17.97 MB including owned neural state dictionaries, 14 derived development score NPZs, frozen metadata/results, interrupted-source history and logs renamed to text. Keep its byte-hash manifest. These are selected review exports; external FPNet weights, raw spectra/graph traces and fresh-holdout inputs remain excluded.
- The stopped neural run has 14 completed method/fold results out of25 declared. Preserve that incomplete status, its paired interim comparisons and the distinction from the interrupted v1 attempt. Neither the export nor this audit creates a completed25-run result.
- Small renderings suppressed by root image/PDF ignores may be explicitly included: `fragment_f3_20261207/plots/development-comparisons.png` (165 kB), `layered_joint_ranking_20261207/ranking-comparisons.png` (108 kB), and `ranking-comparisons.pdf` (29 kB). Their SVG counterparts are already eligible.

`selected_export_candidates` identifies309 source/doc/figure files (2.57 MB) currently hidden by ignores. This is a review whitelist, not a request to publish every ignored file. It covers the220-file historical pipeline source snapshot, numerical-certification source versions, failed-v1 source/receipt history, and the executed `local-work/numeric_replay.py` and `local-work/artifact_controls.py` drivers. Entries already byte-covered by `review-artifacts` are marked. Exact historical copies can be exported with a manifest without changing the frozen originals; generated mutant clones and raw failure-input traces should stay excluded.

## Secret and content scan

The scan covered **984 text files / 50.71 MB**, including proposed historical source exports. It searched private-key blocks, GitHub/OpenAI/AWS/Google-style tokens, literal API/password/access-token fields, bearer tokens and JWTs. There were **zero unresolved matches**. Two matches in archived `casmi/native.py` lines24 and46 are visibly fixed local-test credential strings, not a live account credential. The inventory records only their hashes and dispositions.

No credential filename or unexplained credential-like value was found in the proposed standard set. Binary model/state files are not text-secret-scanned; their provenance is the explicitly selected owned-run export. No secret values were copied into the inventory. A staged-file scan remains appropriate after assembling the final branch, because this inventory is a publication snapshot, not a future guarantee.

## Reproduction dependencies

| Work | Required context beyond these source folders |
|---|---|
| Precursor consistency → candidate/spectrum compatibility | Existing `voracity-casmi26` checkout/environment, opened cleaned AppData cache, public baseline assets, reservation identities used only for exclusion. |
| F2 diagnosis → F3 | Frozen F2 features/heads/folds from CASMI, the F2 reproduction packet in `docs/research/evidence/fragment-f2-20261207`, and original/corrected energy banks. |
| Candidate evidence fingerprints → layered joint ranking | Verified F3 raw graph bank plus corrected energy aggregation; archived certificates and common38 inputs. Public source packets deliberately omit raw graph traces. |
| Pipeline teardown/audit | Historical CASMI and GIGI sources, pinned source snapshots and saved earlier inputs/results. The independent audit arithmetic is published; full local replay still requires the authorized caches. |
| Layered geometry ranker | Above artifacts, corrected FPNet views, common38 and OOF baseline arrays, tensor-bank census, immutable fold roles and frozen numerical/control receipts. This is local PyTorch, not a native GIGI endpoint. |
| Kaggle notebook/readiness | Public pinned FPNet helper code/checkpoint, candidate pool/fingerprints, offline RDKit wheel and competition input obtained under their own terms. The notebooks carry code/heads and fetch or mount separately pinned assets. |
| Shadow Clone Jutsu transfer review | The separately maintained `shadow_clone_jutsu` checkout at the cited source revision. Its probe uses synthetic inputs; no security corpus or GIGI server is required. |
| Voracity RC review | Included reviewer bundle and supplied receipts; comparison with currentV2 also requires the archived biochar/Voracity source and140-input archive identified in its review. |

Common numerical dependencies are Python, NumPy, SciPy, pandas, PyArrow, RDKit, Numba and PyTorch; the deterministic CUDA run additionally binds its hardware/library versions. The exact local paths and hashes are intentional provenance. Publishing the methods does not make the experiments a standalone data download, and these absolute paths were not silently rewritten. Existing repository and third-party notices remain in force; this audit makes no relicensing decision.

## Final assembly check

Use the explicit allowed paths rather than `git add -A`; separately whitelist any selected ignored figures/source snapshots. Retain negative and incomplete results. Verify the review export manifest and staged hashes, confirm no raw caches, external weights, environment files or credentials entered staging, and then publish under the owner-authored commit policy. No frozen source or receipt needs modification for publication.
