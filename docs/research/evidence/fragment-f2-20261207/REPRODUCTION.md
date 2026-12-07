# Reproducing F2: fragment assignments to molecule ranking

Bee Rosa Davis · 7 December 2026

This is a development-only experiment on the 1,280 already-opened molecules.
The fresh 4,096 test and 2,048 validation molecules remain sealed. It uses the
Python reference workbench; there is no native GIGI deployment or submission.
The [frozen protocol](FRAGMENT_F2_PROTOCOL.md) records the choices made before
any F2 ranking fit, including the numerical oracle correction.

## Inputs and environment

Use Python 3.12 and the pinned `requirements.txt`, including NumPy, SciPy,
Numba and llvmlite. The existing PyTorch environment is required to import
the upstream preprocessing module; this experiment performs no encoder
inference and needs no GPU. Follow [the original setup](REPRODUCING_PILOT.md)
and [the F0/F1 instructions](FRAGMENT_EXPLANATION_REPRODUCTION.md) to obtain
authorized assets and verify the original coverage baseline.

The cache root is `%LOCALAPPDATA%/DavisGeometric/voracity-casmi26`. Required
inputs are:

- `pilot-v1/groups.json`, `features.npz`, and `spectra.parquet`;
- `baseline/assets/casmi26-v2-pool/` candidate metadata and fragment masses;
- `baseline/assets/casmi26-v3-models/code/casmi/` pinned preprocessing helpers;
- `bits-v1/development/{groups.json,layout.npz,base8.npz,manifest.json}`;
- the 200 cached F1 graphs in `fragment-explanation-v1/graphs/`;
- repository `evidence/ranking-development-v2/fold-{0..4}.json`, original F0/F1
  receipts and `evidence/bit-holdout/reservation.csv`.

Reading the reservation identities enforces exclusion; it does not open their
measurements. The F2 loader reads the opened pilot spectra only after checking
identities. It does not read the full training archive, fresh measurements,
competition test spectra or new encoder outputs. All 165,444 original candidate
entries remain; there is no top-40 restriction or true-candidate rescue.

Do not publish the raw or derived cache. See `THIRD_PARTY_NOTICES.md`. A public
source-and-receipt packet enables inspection but is not a replacement for the
authorized upstream inputs or permission to redistribute them.

The public review packet includes the five saved baseline-fold receipts under
`prior_baseline/`. Their hashes match the feature freeze; in the workbench they
live under `evidence/ranking-development-v2/`. These are fitted-model and score
receipts, not spectra, fingerprint arrays or encoder weights. The packet is a
review export, not a standalone substitute for the workbench and its setup.

## Commands

Run from the workbench root in PowerShell:

```powershell
& .venv/Scripts/python.exe -m unittest discover -s tests -v
& .venv/Scripts/python.exe scripts/check_fragment_f2_fast.py
& .venv/Scripts/python.exe scripts/check_fragment_f2_graph.py
& .venv/Scripts/python.exe scripts/check_fragment_f2_oracle.py
& .venv/Scripts/python.exe scripts/check_fragment_f2_controls.py
& .venv/Scripts/python.exe scripts/check_fragment_f2_baseline.py
& .venv/Scripts/python.exe scripts/build_fragment_f2.py
& .venv/Scripts/python.exe scripts/run_fragment_f2.py
& .venv/Scripts/python.exe scripts/audit_fragment_f2.py
& .venv/Scripts/python.exe scripts/summarize_fragment_f2.py
```

The full feature build is a substantial CPU job, with eight bounded workers.
It checkpoints completed molecules under `fragment-f2-v2/queries/`. Running the
same command resumes only after the frozen source and input hashes agree and
each completed feature file's hash verifies. Stop on a refusal or an uncertified
MILP; do not turn a numerical failure into a missing candidate or denominator
change. The parent process terminates its worker pool on an exception.

The compiled search must first replay all 1,800 archived F1 heuristic decisions,
scores, distinct-assignment counts and exhaustion flags. The indexed graph
builder must reproduce all 200 archived graphs, including their provenance and
hashes. Numba uses no fast-math arithmetic. Compilation time is not presented
as a search speedup. A cache hit is not an additional budget unit.

## What the common-spectrum check does

Start with the baseline's first eight spectra per ionization mode in source-row
order. A spectrum must satisfy the metadata, precursor, provenance, exact match
mask and graph resource checks for **every** candidate. If any candidate fails,
remove that spectrum for all candidates and all methods. Store first witnesses;
these are not an exhaustive census of every failing candidate.

Only score a spectrum after all its candidate graphs have passed. Every method
gets the same graph, same peak weights and same penalty grid `{0.25,0.5,1}`.
Greedy, swaps and Voracity each receive 100,000 distinct-assignment evaluations.
The MILP has a separate 60-second/100,000-node allowance and must certify its
objective within the numerical contract. These are different work measures.
When no common spectrum survives, the molecule receives exactly its original
baseline prediction and remains in the ranking denominator.

## Ranking and audit

The five saved outer folds each score 256 molecules. Selection uses only the
saved inner validation partition; fitting uses its disjoint training partition.
The unchanged baseline is reconstructed from its saved cross-fitted coefficients
and provenance and must reproduce its previous reciprocal ranks exactly.

B1 adds four non-relational mass/count/ambiguity features. Each assignment
method adds those same four plus four assignment-derived features. Equal
candidate lists, common spectra, feature capacity, L2 grid, penalty grid and
zero-correction option are shared across the relational methods. B1's lower
capacity is disclosed. Scales are estimated from training molecules only.

The selection rule prefers zero on ties, then stronger regularization, then
smaller kappa. The selected correction is refitted on outer training data and
scored once on that fold's external molecules. `run_fragment_f2.py` saves every
inner option and selected outer model, optimization certificates, candidate
score hashes and per-molecule reciprocal ranks. MRR@25 and top-1 include all
1,280 molecules, including misses and unavailable spectra.

`audit_fragment_f2.py` performs no fitting. It rebuilds the predictions from
saved coefficients, verifies exact score hashes, checks unchanged fallbacks,
repeats selection and reproduces the 2,000-draw paired bootstrap intervals.
These intervals are descriptive development intervals conditional on the fitted
models, not fresh confirmation after repeated experimentation.

The final summary script adds descriptive counts of differing feature vectors,
improved/worsened reciprocal ranks, availability reasons, aggregate worker times
and work-limit exhaustions. These are post-fit diagnostics, not new selection
rules. Times sum concurrently running workers and are not cold wall-clock times.

## Numerical failure retained, rather than hidden

The first expanded-cohort build found an original MILP result 4.17e-8 below a
known feasible assignment despite a reported zero gap. No F2 ranker had run.
`feature-freeze-rejected-initial.json` and `failure-diagnosis.json` preserve it.
The new F2 oracle scales the objective by 1e6, requests zero absolute and
relative MIP gaps and 1e-9 feasibility tolerances, independently recomputes the
ledger and checks every certificate against all three heuristic incumbents.
Scores and bounds are converted back to their original units.

The original F1 module remains unchanged for historical replay. All 600 F1
scores were rechecked with the strict oracle without a score change. A small
two-choice regression detects the loose settings without needing real data.
If the private failure graph is still cached, this optional diagnostic replays
the original real counterexample without touching the primary bank:

```powershell
& .venv/Scripts/python.exe scripts/diagnose_fragment_f2.py
```

These are floating-point MILP certificates, not interval-arithmetic proofs.
Do not reuse `fragment-f2-v1` feature files in the corrected run.

## Relationship-removal controls

The twelve F2 source mutants must fail their intended assertions, not fail to
import. They cover relationships reaching the fitted ranker, retained relational
features, compiled parent lookup, work limits, wide assignment keys, common
availability, training-only scales, training/external separation, exact fallback,
zero selection and the strict oracle. Intact and restored source must pass.
The earlier 27 F1 controls remain archived separately.

The real-data no-edges method deletes observed parent links while retaining
matches, root flags and feature capacity. It is a diagnostic, not a replacement
for the sixteen degree-preserving rewiring permutations deferred explicitly
before the F2 fit. Real MRR is not required to worsen under deletion. The
planted regression tests, in contrast, are required to fail when relationships
are removed from the implementation.
