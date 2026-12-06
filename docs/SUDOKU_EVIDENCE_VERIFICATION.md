# SUDOKU evidence verification

Verified locally on Windows, 6 December 2026, with the kahler feature.

- Final command: cargo test --locked --features kahler --all-targets.
- Exit code 0; 2,114 passed, 0 failed, 19 ignored, across 230 target-result blocks.
- Four dedicated native evidence tests pass.
- Four compiled source-removal mutants produce the intended assertion failures:
  missing-as-failure, incomplete counterfactuals, removal of the aggregate
  unknown verdict, and removal of known-failure precedence.
- Original source bytes restored exactly; all four clean tests pass afterward.
- A fresh live binary passes 20 checks: five planted cases, two endpoints
  (SUDOKU and intent_gate), before and after an abrupt restart.
- Case records, field-level states, global verdicts and solution inclusion are
  checked. The standalone route additionally checks relaxation/near-miss exclusion.

Build configuration: CARGO_PROFILE_DEV_DEBUG=0, CARGO_BUILD_JOBS=2.
No running user engine was reused. The live probe owns its process and data directory.

Live binary SHA-256:
3e4d1e498dfd251b5f477f41235aa60dcbaad3d716a976bbd24f0c6838a024b9

[Raw receipts, mutation logs and final full-suite output](https://github.com/nurdymuny/gigi-biochar/tree/feat/cycle-screening-c0/experiments/cycle_screening/engine_evidence)
are archived alongside the cycle-screening C0 experiment.
See [the contract and commands](SUDOKU_EVIDENCE.md) to reproduce.

This validates evidence handling and restart behavior on planted records,
not chemical measurements, model calibration or a scientific advantage over SQLite/SciPy.
