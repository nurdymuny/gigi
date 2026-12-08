# Reproduce the geometry/search diagnosis

Use the existing pinned `.venv` and the frozen study/cache described in
[MOLECULAR_GEOMETRY_REPRODUCTION.md](MOLECULAR_GEOMETRY_REPRODUCTION.md). This
diagnosis needs no new inference, downloads, GPU or fresh held-out molecules.
Raw cached inputs remain under
`%LOCALAPPDATA%/DavisGeometric/voracity-casmi26/`:

- `molecular-geometry-v1/{inputs.npz,projection.npz,manifest.json}`
- `pilot-v1/fpnet-predictions.npz`
- `baseline/assets/casmi26-v2-pool/pool_fp.npy`
- `bits-v1/development/` (groups, view alignment, layout and baseline inputs)

The source logits and fingerprint catalog are hash-verified. The input loader
enforces opened-cohort/fresh-reservation separation. The diagnostic freeze also
binds original study source, five fold receipts, results and input manifest.
Original arrays, models and receipts must not be edited to make a replay pass.
This is the existing Windows reproduction environment: historical study JSON
hashes bind their Windows checkout bytes (CRLF). A checkout with different line
ending settings can fail those older bindings without a numerical change. Use
the original byte-preserved evidence when reproducing elsewhere; do not reset
the freeze. New diagnostic JSON receipts disable Git newline conversion.

For an existing completed checkout:

```powershell
./.venv/Scripts/python.exe -m unittest discover -s tests -v
./.venv/Scripts/python.exe scripts/check_geometry_diagnosis_controls.py
./.venv/Scripts/python.exe scripts/audit_geometry_diagnosis.py
```

The first command runs 91 tests. The second works in disposable source copies;
five mutations must cause assertion failures, with intact/restored success. It
rewrites its control logs. The third checks frozen bindings and independently
recomputes aggregates from saved receipts; it rewrites `audit.json`. It performs
no ranker optimization and does not score new supports externally.

To generate diagnostic receipts from scratch in a separate checkout with the
same original-study evidence and caches:

```powershell
./.venv/Scripts/python.exe scripts/diagnose_molecular_geometry.py --prepare
./.venv/Scripts/python.exe scripts/diagnose_molecular_geometry.py --fold 0
./.venv/Scripts/python.exe scripts/diagnose_molecular_geometry.py --fold 1
./.venv/Scripts/python.exe scripts/diagnose_molecular_geometry.py --fold 2
./.venv/Scripts/python.exe scripts/diagnose_molecular_geometry.py --fold 3
./.venv/Scripts/python.exe scripts/diagnose_molecular_geometry.py --fold 4
./.venv/Scripts/python.exe scripts/diagnose_molecular_geometry.py --compression
./.venv/Scripts/python.exe scripts/diagnose_molecular_geometry.py --summarize
./.venv/Scripts/python.exe scripts/audit_geometry_diagnosis.py
```

Completed diagnostic steps refuse overwrites. In a reproduction checkout, archive
its generated `search-*.json`, `compression-pairs.json`, `results.json` and
`audit.json` elsewhere before regenerating; retain `freeze.json` so changes cannot
silently reset provenance. Leave this checkout's receipts intact. Fold workers
are independent and use four BLAS/OpenMP threads each. Timings are recorded but
are not a comparative speed benchmark or expected to reproduce byte-for-byte.

`evidence/molecular-diagnosis/` contains all support fits, per-query margins,
exclusions, summaries, freeze and audit. Its logs preserve the initial failing
test run, passing suite and execution outputs. The report is a written
interpretation of these frozen results, not an automatically selected new model.
Do not use the per-pair outer outcomes to fit a replacement geometry and then
report that same cohort as fresh validation.
