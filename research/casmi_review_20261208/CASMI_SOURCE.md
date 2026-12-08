# CASMI source and evidence snapshot

This directory makes the separate CASMI workbench reviewable from this GitHub
checkout. The original workbench had no Git remote. Its **entire tracked tree**
is included under [casmi_source](casmi_source): **849 original files, 69,167,210
bytes**, with no size-based omissions. These files contain the implementations,
tests, protocols, historical source snapshots, fitted-head receipts, benchmark
results and mechanism-removal evidence through the fragment F2 study.

The source revision is
`8d796219559fcbae5b78e68fc46eaad0f53f38c6`, on `feat/fragment-ranking`, authored
by **Bee Rosa Davis <bee_davis@alumni.brown.edu>**. Its subject is
“research: complete F2 ranking comparison and preserve audited results”. The
source checkout was clean before and after copying. This export does not rewrite
that repository, create a remote for it, or copy its Git database.

The [manifest](casmi-source-manifest.json) gives every original path, destination,
size, SHA-256, original Git blob identity and file mode. All original file bytes
are preserved. One repository-metadata path is deliberately relocated: the
original `.gitattributes` lives at
[casmi_source/.snapshot/original.gitattributes](casmi_source/.snapshot/original.gitattributes).
The snapshot's new `.gitattributes` disables Git text conversion, so Windows
checkout rules cannot silently change hash-bound source and evidence. Every other
tracked file retains its original relative path.

## Where to start reviewing

The original [README](casmi_source/README.md) is a historical account of the
workbench through F2. Its “private workbench” wording and historical “latest”
sections are preserved verbatim; they are not claims that this is the latest
December 8 result. Follow the parent review index for the later full-graph
ranker, condition repair, search-budget repair and independent audits in GIGI.

| Question | Source and explanation |
| --- | --- |
| How is ranking scored and leakage prevented? | [evaluation.py](casmi_source/casmi/evaluation.py), [ranking.py](casmi_source/casmi/ranking.py), [evaluation plan](casmi_source/docs/EVALUATION_PLAN.md) |
| What does ranking-aware Voracity optimize? | [rank_voracity.py](casmi_source/casmi/rank_voracity.py), [rank_certified.py](casmi_source/casmi/rank_certified.py), [ranking-aware protocol](casmi_source/docs/RANKING_AWARE_PROTOCOL.md) |
| What is the stronger baseline and its cross-fitting? | [strong_baseline.py](casmi_source/casmi/strong_baseline.py), [bit_fit.py](casmi_source/casmi/bit_fit.py), [development reproduction](casmi_source/docs/RANKING_DEVELOPMENT_REPRODUCTION.md) |
| What does folding preserve? | [folding.py](casmi_source/casmi/folding.py), [observable_fold.py](casmi_source/casmi/observable_fold.py), [fold protocol](casmi_source/docs/FOLD_PROTOCOL.md) |
| How was learned geometry put above the frozen encoder? | [molecular_geometry.py](casmi_source/casmi/molecular_geometry.py), [geometry protocol](casmi_source/docs/MOLECULAR_GEOMETRY_PROTOCOL.md), [geometry diagnosis](casmi_source/docs/GEOMETRY_DIAGNOSIS_RESULTS.md) |
| How do fragments, parents and peak exclusivity enter? | [fragment_graph.py](casmi_source/casmi/fragment_graph.py), [fragment_score.py](casmi_source/casmi/fragment_score.py), [fragment_search.py](casmi_source/casmi/fragment_search.py) |
| What changed for full F2 execution? | [f2_fragment_graph.py](casmi_source/casmi/f2_fragment_graph.py), [f2_fragment_fast.py](casmi_source/casmi/f2_fragment_fast.py), [f2_fragment_oracle.py](casmi_source/casmi/f2_fragment_oracle.py), [F2 protocol](casmi_source/docs/FRAGMENT_F2_PROTOCOL.md) |
| What results and failure cases were retained? | [F2 results](casmi_source/docs/FRAGMENT_F2_RESULTS.md), [F2 evidence](casmi_source/evidence/fragment-f2), [fold evidence](casmi_source/evidence/fold-experiment), [bit-level evidence](casmi_source/evidence/bit-dense-gate) |
| Do tests exercise removed mechanisms? | [tests](casmi_source/tests), [fragment controls](casmi_source/scripts/check_fragment_controls.py), [F2 controls](casmi_source/scripts/check_fragment_f2_controls.py), and the corresponding `evidence/*controls*` directories |

`evidence/fragment-explanation/f1-graphs/` is included because its 200 JSON files
are **solver receipts**, containing counts, identifiers, hashes, selected
assignments and outcomes. They do not contain the raw graph-node/peak tables.
The files named `fold-*.json` are fitted-model and score/provenance receipts, not
the pretrained spectral encoder's weight files. The two included holdout CSVs
contain split/exclusion metadata; no fresh spectra or fresh encoded measurements
are included or opened by this export.

## What is deliberately outside this snapshot

There are **no omitted tracked files**. The snapshot is not a copy of ignored
directories or external caches. The manifest records the following complete
excluded scopes:

- `.git/**`: local Git objects, configuration, remotes and history. The source
  commit and each tracked blob identity are recorded instead.
- `.venv/**`, `**/__pycache__/**`, and `*.pyc`: installed software and generated
  interpreter caches.
- `data/**`: ignored downloaded or derived datasets.
- `outputs/**`: ignored local exports and review ZIPs, which can contain
  competition measurements, candidate catalog material or upstream excerpts.
- `.env*`, `kaggle.json`, `access_token`, and every other untracked or ignored
  local file. No authentication material is included.
- `%LOCALAPPDATA%/DavisGeometric/voracity-casmi26/**`: the external raw-data,
  frozen-encoder, fingerprint-catalog and derived-feature caches.
- The original `Downloads/enveda-CASMI26-molecule-id-mass-spectra.zip` archive.

The largest copied file is about 2.44 MB. All copied original files decoded as
text; no `.parquet`, `.zip`, checkpoint, pretrained-weight, NumPy-array or binary
data files were copied from the workbench. A pattern-based scan of all 849 files
found no private-key blocks, recognizable provider API tokens, long literal
Bearer tokens, credential-bearing URLs or literal Kaggle credentials. This is
the recorded scope of the scan, not a claim of an exhaustive security proof.

## Reviewing versus reproducing

The source, equations, saved results and tests can be reviewed immediately on
another computer. Full numeric replay requires separately obtained, authorized
upstream assets and the derived caches described by the historical reproduction
documents. The snapshot does not grant new redistribution rights to those
assets. Their sources and component terms remain in
[THIRD_PARTY_NOTICES.md](casmi_source/THIRD_PARTY_NOTICES.md).

The original dependencies are pinned in
[requirements.txt](casmi_source/requirements.txt); the recorded environments are
under `evidence/upstream-snapshot/`, `evidence/ranking-development-v2/`, and
`evidence/molecular-geometry/`. Use Python 3.12 for the documented workbench.
The upstream encoder also requires its recorded PyTorch environment; PyTorch
is not added to the copied requirements file by this export.

To recreate the Python environment on Windows, start inside `casmi_source`:

```powershell
py -3.12 -m venv .venv
& .venv/Scripts/python.exe -m pip install -r requirements.txt
```

Then follow the relevant dependency chain, rather than running all experiments
blindly:

1. [Pilot setup and authorized upstream downloads](casmi_source/docs/REPRODUCING_PILOT.md)
   establishes the frozen FPNet, catalog, original split and local cache.
2. [Bit-level reproduction](casmi_source/docs/BIT_LEVEL_REPRODUCTION.md) and
   [ranking development reproduction](casmi_source/docs/RANKING_DEVELOPMENT_REPRODUCTION.md)
   establish the opened development arrays, eight-feature baseline and original
   nested folds.
3. [Fragment F0/F1 reproduction](casmi_source/docs/FRAGMENT_EXPLANATION_REPRODUCTION.md)
   establishes exact match-mask parity and the fragment graph checks.
4. [Fragment F2 reproduction](casmi_source/docs/FRAGMENT_F2_REPRODUCTION.md)
   gives the full build, control, fit and independent-replay commands and all
   required cache paths.

Several archived scripts contain the original Windows workspace paths and
hash-bound source references. Those paths are preserved for review and exact
provenance. A different machine must recreate the documented layout or make an
explicitly versioned path-porting change; this package does not pretend every
historical script is already relocatable. Native-GIGI control scripts additionally
require the corresponding built engine and pinned Voracity implementation. The
later Python/PyTorch graph experiment is documented separately in the parent
review package and must not be confused with native engine execution.

No new fits, holdout measurements, Git commits or pushes were performed while
creating this CASMI snapshot. Packaging validation compared every destination
file's SHA-256 with its original source bytes; it did not rerun or relabel the
archived scientific tests.
