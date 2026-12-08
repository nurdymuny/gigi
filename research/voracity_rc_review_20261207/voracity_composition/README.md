# Voracity RC reproducibility bundle

Read HANDOFF.md first. Original algorithm is authenticated by SHA-256; repository untouched. Python 3.13.5 / NumPy 2.3.5 / SciPy 1.17.0 was the test environment. Exact results and separate stress checks are bundled. Use a fresh directory for every benchmark output.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate ; Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python benchmark.py --output replay --reps 3
```

`checks.py` and `numerical_audit.py` write only to the local `results/` directory. Run from an extracted working copy to preserve the supplied receipts, or copy the directory before running:

```bash
python checks.py
python numerical_audit.py
```

For the exact archived cohort, from a separate read-only checkout of the pinned packet:

```bash
python benchmark.py --archive /path/to/gigi-biochar/experiments/voracity_search/evidence/inputs.npz --output archived_replay --reps 3
```

The archive loader checks the published SHA-256. To independently verify the existing official benchmark, use its own README and `python -m experiments.voracity_search.verify` from that checkout. That command was not executed here. New cohorts are never merged into the original headline denominator. Timings vary by machine; quality near ties/rank cutoffs may vary. `MANIFEST.sha256` fingerprints this bundle's files, not the official archive.

Contents: `algorithm.py` unchanged V1, `rc.py` composition, `fixtures.py` original generator transcription plus new cases, `benchmark.py` nine-method harness, `checks.py` diagnostic tests, `numerical_audit.py` same-solver exhaustive check, `results/` full machine-readable receipts, `HANDOFF.md` implementation contract and decision gates. No repository modifications.
