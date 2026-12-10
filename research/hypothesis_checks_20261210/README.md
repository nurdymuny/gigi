# Hypothesis checks, 10 December 2026

Bounded synthetic checks and cached-input audit. No empirical ranking, training, new encoder inference, fresh holdout access or submission.

Read the [research note](../../docs/research/geometric-ranker-20261208/FOLLOWUP-HYPOTHESIS-CHECKS.md) for decisions and limitations.

## Synthetic reproduction

From the repository root, with Python 3.12 and NumPy/SciPy installed:

```powershell
python research/hypothesis_checks_20261210/run_checks.py
```

This runs six tests and four source mutations in temporary directories, then writes `checks.json`. A mutation must produce the expected assertion failure, not an import or syntax error. The original implementation is not modified. Logs contain temporary paths and elapsed times, so receipt bytes are not expected to match between runs.

- `checks.py`: exact CTMC examples, minimal predicted-only scoring boundary, shifted-mass pool.
- `test_checks.py`: planted outcomes, conservation, independent ODE calculation and input checks.
- `run_checks.py`: passing suite plus mechanism-removal failures.

The retrieval functions are prototypes. They do not verify encoder provenance, identify adducts, exclude library identities, assemble views or implement an empirical retrieval experiment. Their tested input whitelist alone cannot prevent mislabeled oracle data.

## Private cached-input audit

Requires pandas, pyarrow and RDKit as well. The recorded audit used RDKit 2026.03.3. It pins the Windows scorer, model, library, descriptor cache and Tier 0 package hashes; a changed input is a refusal, not a reason to remove the checks.

```powershell
python research/hypothesis_checks_20261210/audit_cached_inputs.py `
  --buoyancy-run 'C:\path\to\buoyancy-d0\run-v2' `
  --pool 'C:\path\to\casmi26-v2-pool' `
  --tier0 'C:\path\to\tier0-package' `
  --out 'C:\path\to\new-audit.json'
```

Use a new output path. Required private files:

- Buoyancy run: `results.json`, `descriptors.npz`.
- Pool: `pool_meta.parquet`.
- Tier 0 package: `np_rows.parquet`, `np_b0.npz`.

The script samples 200 existing development descriptor records, compares CRLF/LF scorer sources, and reads only measured metadata columns from Tier 0 rows. It inspects B0 export field names without reading candidate scores. It does not read query truth positions, the raw training table, candidate lists or the sealed holdout. Only aggregate output is published here as `cached-input-audit.json`. The private inputs stay outside git.

Source parity is verified locally against the recorded Mac source hash; the actual Mac RDKit runtime is not replayed. The energy census excludes all multi-energy rows and counts distinct settings within query/adduct/mode. Instrument metadata absence means that this census alone cannot certify comparability of measurements.
