# Biochar, Voracity and CASMI: review handoff

Bee Rosa Davis — 8 December 2026

**Start with the result, not the machinery: the rebuilt layered ranker has not
demonstrated a Voracity ranking advantage.** Training was stopped at my request
after the interim results. The code, failed attempts, audit records and saved
artifacts are here so the next decision can be made from the actual work.

**Architectural correction:** [I started with the search when I needed to start with the geometry](../../docs/research/voracity-geometry-first-postmortem-2026-12-08.md).
The geometry-first ranker I intended was never directly tested. The stopped
experiment tested a graph correction to an existing ranker; its negative result
does not establish that the intended geometry-first design fails.

## The current result

The [independent stopped-run audit](../layered_geometry_ranker_20261208/evaluation-interim-review-v2.md)
verified 14 completed method/fold results and all 35 frozen bindings. The main
comparison uses the same 768 already-opened development molecules, original
folds 0, 1 and 2:

| Method | MRR@25 |
|---|---:|
| Strongest archived common38 baseline | 0.858762035 |
| Corrected condition-aware common38 baseline | 0.848512750 |
| Full layered graph with greedy assignments | 0.851144302 |
| Full layered graph with Voracity assignments | 0.851035795 |
| Full layered graph with certified MILP assignments | 0.851411952 |

Voracity versus greedy changes scores on 571 queries and complete candidate
orders on 409, but improves reciprocal rank on zero molecules, worsens one and
ties 767. The code is doing different work. The difference is not becoming
better identification. A separate matched 512-query control also does not
establish a benefit from the added relation network.

This is an interim, data-dependently stopped development study. It is not a
completed five-fold result or a prediction of the Kaggle leaderboard. The
earlier Kaggle score of 0.295 belongs to a different frozen inference artifact.
The fresh reservation's measurements and answers remain sealed.

**Execution:** this rebuild runs locally in Python, NumPy/SciPy, Numba and
PyTorch on the Windows workstation. No live GIGI instance serves it. Being in
the GIGI repository does not make these engine measurements or a native
deployment. The older biochar live-engine work has its own receipts.

## Read in this order

1. [Research reflection: how biochar led to geometric search and CASMI](../../docs/research/voracity-what-the-representation-must-preserve-2026-12-07.md).
2. [Full pipeline audit](../casmi_pipeline_audit_20261208/README.md): what the previous code actually passed to the ranker.
3. [Rebuilt method, equations and controls](../layered_geometry_ranker_20261208/README.md).
4. [Matched interim audit](../layered_geometry_ranker_20261208/evaluation-interim-review-v2.md) and its [machine-readable calculations](../layered_geometry_ranker_20261208/evaluation-interim-review-v2.json).
5. [Coverage diagnostic](../layered_geometry_ranker_20261208/coverage-diagnostic.md): where candidate-specific evidence exists and where it does not.
6. [CASMI source map](CASMI_SOURCE.md): all 849 previously local tracked workbench files, with their original commit and byte hashes.

## All method and audit stages

| Stage | Review material |
|---|---|
| Biochar experiments, cycle screening, measurement design and original sparse Voracity | [Biochar review branch](https://github.com/nurdymuny/gigi-biochar/tree/research/voracity-review-20261208), [publication audit](BIOCHAR_PUBLICATION_AUDIT.md) |
| Original CASMI baselines, bit/fold/ranking/geometry work, fragment F0–F2 | [Complete source snapshot and method map](CASMI_SOURCE.md) |
| Fragment specification and corrections | [Specification](../../docs/research/voracity-fragment-explanation-spec-2026-12-07.md), [first gates](../../docs/research/voracity-fragment-explanation-first-gates-2026-12-07.md), [F2 results](../../docs/research/voracity-fragment-ranking-f2-2026-12-07.md) |
| Why better fragment assignment did not produce clear ranking gains | [F2 diagnosis](../fragment_f2_diagnosis_20261207/README.md) |
| Per-spectrum and energy relationships | [F3 study](../fragment_f3_20261207/README.md) |
| Notebook and frozen competition submission | [Readiness package](../casmi_submission_readiness_20261207/README.md) |
| Precursor and availability checks | [Precursor consistency](../precursor_consistency_20261207/README.md), [candidate-spectrum compatibility](../candidate_spectrum_compatibility_20261207/README.md) |
| Shadow Clone Jutsu transfer and candidate evidence | [Transfer review](../scj_molecule_transfer_20261207/README.md), [candidate fingerprints](../candidate_evidence_fingerprint_20261207/README.md) |
| Layered joint assignments and prior scalar ranking path | [Joint ranker](../layered_joint_ranking_20261207/README.md), [pipeline audit](../casmi_pipeline_audit_20261208/README.md) |
| Residual-conditioned composition review | [RC materials](../voracity_rc_review_20261207/) |
| Full learned graph, condition repair and budget repair | [Current implementation and audited interim result](../layered_geometry_ranker_20261208/README.md) |

The snapshot preserves historical code and claims. A historical positive result
is not automatically a validated claim for the later molecule-ranking task.
Read the paired controls and each stage's actual data scope.

The native-engine revisions referenced by the biochar studies were checked
against freshly fetched public remote branches. They remain available:

| Recorded engine stage | Pinned source |
|---|---|
| Original package benchmark | [a7549c2](https://github.com/nurdymuny/gigi/tree/a7549c2224e2831d87f904a9c77f378dee3756d0) |
| Persistence repair | [e4375cf](https://github.com/nurdymuny/gigi/tree/e4375cffb66509e59f90126a2e12a79157b9d661) |
| C1 live-engine comparison | [d169acd](https://github.com/nurdymuny/gigi/tree/d169acd0d431d4211564a8d243a37bee78d8dfb5) |
| C2 comparison | [6c48082](https://github.com/nurdymuny/gigi/tree/6c48082eadec44b4a056b63e4902ce9e1d28c78e) |
| Measurement design | [c2833c8](https://github.com/nurdymuny/gigi/tree/c2833c8d2618b5c41835775a9bbce8875feaebb9) |

The separately published [prepared Voracity runtime branch](https://github.com/nurdymuny/gigi/tree/feat/voracity-prepared-runtime)
contains the native sparse-search engineering. It is distinct from the local
Python layered graph experiment reported above.

## Saved evidence and verification

The current rebuild has 92 passing numerical tests and 63 caught isolated
source-removal mutations. Its separate artifact auditor has nine passing tests
and two caught removals. These establish working mechanisms and safeguards;
they do not establish better real-data ranking. The partial artifact audit
checks 210 files from the 14 completed runs.

[Review artifacts](../layered_geometry_ranker_20261208/review-artifacts/)
contain byte-preserved trained states, output scores, run metadata, logs and
the first failed attempt's source snapshots. Incomplete training checkpoints
are preserved but excluded from all scored comparisons. The [export manifest](../layered_geometry_ranker_20261208/review-artifacts/manifest.json)
maps their original locations to copies and records every SHA-256.

The first neural attempt refused a nondeterministic GPU replay. Its evidence is
retained. The restarted run used strict deterministic kernels, unchanged model
and folds, and the original refusal tolerance; all completed runs report zero
replay discrepancy. Neither attempt has been rewritten into a success.

## Review on another computer

```sh
git clone --branch research/casmi-audit-review-20261208 https://github.com/nurdymuny/gigi.git
cd gigi
python research/casmi_review_20261208/verify_review_snapshot.py
```

Add `--self-test` to exercise temporary changed-file, missing-file and escaping-path
controls. The verifier also checks the [historical source/figure exports](historical-artifacts/manifest.json).

The verifier uses only the Python standard library and the published snapshot;
it verifies integrity without a GPU, Kaggle credentials or the original Windows
paths. It does not fit models or claim to reproduce predictions from raw data.

Full scientific replay still requires the authorized competition data,
pretrained baseline assets, prepared measurement banks and the recorded
software environment. They are dependencies, not silently substituted inputs.
Original scripts preserve absolute source paths and freezes; changing machine
paths requires an explicit new replay record, not disabling hash checks.

The [publication audit](PUBLICATION_AUDIT.md), [CASMI source manifest](casmi-source-manifest.json)
and [biochar inventory](biochar-publication-inventory.json) explain what is
included and omitted. Downloaded raw spectra, external pretrained assets,
credentials, environments and build caches are not published in this handoff.
No further fitting, holdout opening, submission or native deployment is needed
to review it.
