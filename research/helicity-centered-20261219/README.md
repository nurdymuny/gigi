# Centered helicity: registered study

Registration: [centered helicity](../../docs/research/helicity-centered-registration-2026-12-19.md),
pushed as `435be572`. The baseline remains the original GIGI HELICITY kernel
and the intact preceding study. No production code is edited.

In a disposable checkout without existing new receipts, run in order:

```powershell
python -B research/helicity-centered-20261219/study.py
cargo test --locked --offline --features halcyon --test helicity_centered_research registered_centered_helicity -- --nocapture --test-threads=1
```

Capture the native test output and all CENTERED_ROW records in a UTF-8 log.
Then run:

```powershell
python -B research/helicity-centered-20261219/validate_native.py PATH_TO_LOG
```

The Python calculation applies separable filters, the exact incidence
check independently constructs weighted placements from oriented face paths,
and Rust performs a direct tensor sum and calls the original native GQL
verb for each input. The centered stencils are development-only.
Both scripts refuse to overwrite their own saved receipts.

[Results](../../docs/research/helicity-centered-results-2026-12-19.md)
and [validation](VALIDATION.md) are archived with the raw receipts.
Run `python -B verify_receipts.py` in this folder to check their hashes
and gate summaries without a new run.
