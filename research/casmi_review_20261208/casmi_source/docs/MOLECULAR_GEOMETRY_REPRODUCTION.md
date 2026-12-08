# Reproduce the frozen-encoder geometry study

Use the pinned Python environment and opened-cohort inputs described in
`BIT_LEVEL_REPRODUCTION.md`. The source encoder outputs and candidate catalog
remain in AppData. No GPU inference, new downloads or fresh held-out data are
needed. The exact model and selection rules are in `MOLECULAR_GEOMETRY_PROTOCOL.md`.

```powershell
./.venv/Scripts/python.exe -m unittest discover -s tests -v
./.venv/Scripts/python.exe scripts/check_molecular_geometry_controls.py
./.venv/Scripts/python.exe scripts/build_molecular_geometry_inputs.py
./.venv/Scripts/python.exe scripts/run_molecular_geometry.py --prepare
./.venv/Scripts/python.exe scripts/run_molecular_geometry.py --fold 0
./.venv/Scripts/python.exe scripts/run_molecular_geometry.py --fold 1
./.venv/Scripts/python.exe scripts/run_molecular_geometry.py --fold 2
./.venv/Scripts/python.exe scripts/run_molecular_geometry.py --fold 3
./.venv/Scripts/python.exe scripts/run_molecular_geometry.py --fold 4
./.venv/Scripts/python.exe scripts/run_molecular_geometry.py --summarize
./.venv/Scripts/python.exe scripts/audit_molecular_geometry.py
./.venv/Scripts/python.exe scripts/write_molecular_geometry_report.py
```

The input builder and completed folds refuse overwrites. Skip completed steps
when resuming under identical hashes. To reproduce from scratch, use a separate
checkout and separate archived copies of its generated cache/results; retain the
original evidence. The audit replays the existing files without optimizing new
ranking coefficients. It does reconstruct training-only geometry and scaling.

The input cache is `%LOCALAPPDATA%/DavisGeometric/voracity-casmi26/molecular-geometry-v1`.
Its manifest binds the original FPNet outputs, fingerprints, projection seed and
projected arrays. Input preparation includes two queries with no measured views
and no candidates: they remain scored, with no geometric correction. Evidence is
in `evidence/molecular-geometry`; failure controls are in
`evidence/molecular-geometry-controls`. Raw arrays remain outside Git and OneDrive.

The stronger baseline is reconstructed from the unchanged model coefficients and
provenance in `evidence/ranking-development-v2/fold-{0..4}.json`. The exact previous
fold files are hash-bound. No current outer outcome is used to choose a baseline,
geometry parameter, correction penalty, representation or support.

Workers use four BLAS/OpenMP threads. The run used up to four concurrent workers
on the local 16-logical-processor, 64 GB machine. This is a scientific reference
implementation; elapsed time is not a comparative speed result or native GIGI
deployment. Fresh test/validation identities remain sealed.

Nine disposable source removals exercise learned geometry, hard-negative
supervision, repeated-view covariance, alignment, contextual evidence, the
training boundary, per-molecule weighting, shared-selector inputs and the
unmeasured guard. Each must produce its named assertion failure; intact and
restored suites must pass. Earlier ranking and numerical-solver controls remain
bound to unchanged source hashes.
