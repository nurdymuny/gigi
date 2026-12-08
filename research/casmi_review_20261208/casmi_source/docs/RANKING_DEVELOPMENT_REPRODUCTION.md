# Reproduce the ranking-aware development comparison

Use the same pinned environment and opened-cohort caches documented in
`BIT_LEVEL_REPRODUCTION.md`. No new downloads, encoder inference, native GIGI
service or fresh reserved measurements are needed. The implementation is the
Python ranking-aware reference, not the native least-squares endpoint.

The frozen specification is `RANKING_DEVELOPMENT_PROTOCOL.md`; exact numerical
and provenance mechanics are in `RANKING_AWARE_PROTOCOL.md` and
`RANKING_CATALOG_GUARD.md`. The original 19 source-removal controls remain under
`evidence/rank-controls`. Seven additional controls cover selection, split
boundaries and shared representation/order access.
Five numerical-solver controls exercise the independent stationarity check,
Newton refinement and stable arithmetic. Read `RANKING_SOLVER_AMENDMENT.md`:
the original incomplete attempt is preserved in `evidence/ranking-development/`;
the complete amended run uses `evidence/ranking-development-v2/`.

```powershell
./.venv/Scripts/python.exe -m unittest discover -s tests -v
./.venv/Scripts/python.exe scripts/check_rank_study_controls.py
./.venv/Scripts/python.exe scripts/check_rank_solver_controls.py
./.venv/Scripts/python.exe scripts/run_rank_development.py --prepare
./.venv/Scripts/python.exe scripts/run_rank_development.py --fold 0
./.venv/Scripts/python.exe scripts/run_rank_development.py --fold 1
./.venv/Scripts/python.exe scripts/run_rank_development.py --fold 2
./.venv/Scripts/python.exe scripts/run_rank_development.py --fold 3
./.venv/Scripts/python.exe scripts/run_rank_development.py --fold 4
./.venv/Scripts/python.exe scripts/run_rank_development.py --summarize
./.venv/Scripts/python.exe scripts/audit_rank_development.py
./.venv/Scripts/python.exe scripts/write_rank_development_report.py
```

Run `--prepare` before starting workers. Each worker uses four BLAS/OpenMP threads
and writes its own fold file, so folds can run independently when memory permits.
The amended run used at most four concurrent workers on a 16-logical-processor,
64 GB machine. Scheduling changes wall time, not model settings. Timing is not
a speed comparison between methods.

The runner refuses changed frozen sources or inputs and does not overwrite
completed folds/results. Skip already completed folds when resuming. To recompute
from scratch, use a separate checkout and archive that copy's previous study
outputs first; preserve the original evidence. `audit_rank_development.py` can
replay completed coefficients and scores directly. It rebuilds training catalogs
but does not optimize new model coefficients.

On this machine, `scripts/check_rank_refusals.py` also replays the two captured
optimizer refusals from `%LOCALAPPDATA%/DavisGeometric/voracity-casmi26/rank-refusals`.
Those opened-training arrays remain outside Git; their hashes and replay results
are in `evidence/rank-solver/real-refusals.json`. They are diagnostic inputs, not
additional scored molecules. The archived `probe_original_refusal.py` records
the original capture procedure; it is not a standalone reproduction command.

The source freeze includes all ranking/baseline numerics and selection rules,
the input manifest, fresh-reservation hash and exact previous split manifests.
Per-fold outputs preserve training/test IDs, baseline cross-fit and tuning
membership, coefficients, catalog scales/pairs/priorities, inner scores and
choices, outer models, traces, raw-bit footprints and every out-of-fold reciprocal
rank. Data caches remain outside Git and OneDrive; research evidence remains in
this repository. No remote upload is performed.

All 1280 opened molecules are scored once per method, including candidate misses.
Sparse training omits unavailable positive answers but scoring retains those
molecules. Every fit exposes only the first four scheduled blocks; all remaining
coordinates are explicitly unvisited. A complete five-fold report is not a
claim of complete dictionary search.
