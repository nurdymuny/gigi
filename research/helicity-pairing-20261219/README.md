# Registered helicity pairing study

The [registration](../../docs/research/helicity-pairing-registration-2026-12-19.md) was pushed as `4ac70351` before execution. The original native GIGI source is `ff87d8e4` and is unmodified. The prototype is not the production `HELICITY` verb.

`study.py` is the independent, standard-library implementation of the registered finite integer and smooth comparisons. It also constructs independent oriented boundary incidence matrices and certifies the two exact identities. It refuses to replace an existing `receipts/study.json`.

`native_probe.rs` (through `tests/helicity_pairing_research.rs`) uses the actual GIGI in-memory engine, queries the original verb and compares three local face placements on the same edge data. `validate_native.py` independently compares those native measurements to the Python receipt. No cloud resources, GPU or PDE evolution are used.

Run in a disposable checkout or copy, preserving existing receipts:

```powershell
cargo test --offline --locked --features halcyon --test helicity_basic -- --nocapture --test-threads=1
python -B research/helicity-pairing-20261219/study.py
cargo test --offline --locked --features halcyon --test helicity_pairing_research -- --nocapture --test-threads=1
```

Capture the second native command's complete stdout to a UTF-8 log and pass it to `validate_native.py`. This is a finite research test, not a change to the documented storage or query contract.

For the complete historical replay invoke the normally ignored L48
test separately:

```powershell
cargo test --offline --locked --features halcyon --test helicity_basic n1_abc_beltrami_l48 -- --ignored --nocapture --test-threads=1
```

The [results note](../../docs/research/helicity-pairing-results-2026-12-19.md)
and [validation record](VALIDATION.md) report all four gates, including
the coarse smooth-grid failure of accuracy. For a read-only integrity
check of the archived receipts, run `python -B verify_receipts.py`.
