# Validation

The registration (4ac70351) and runner source (e688ad1e) were pushed
before execution. The original helicity kernel and historical
integration tests match the source pin ff87d8e4.

| Evidence | File | Result |
| --- | --- | --- |
| Historical integration suite | receipts/R0-original-tests.log | 12 passed, 1 normally ignored |
| Historical L48 | receipts/R0-l48.log | 1 passed |
| Independent reference and exact incidence audit | receipts/study.json | R0, R1, R2, R3 pass |
| In-memory native GQL and local stencil replay | receipts/native-probe.log | 1 integration test passed and 20 records |
| Cross-language comparison | receipts/native-comparison.json | 20 expected, 20 matched, none missing or unexpected |

The original Rust suite was built offline with locked dependencies and
the halcyon feature. The resulting integration-test executable was run
with `--nocapture --test-threads=1` for the saved transcript, and its
normally ignored L48 test separately with
`n1_abc_beltrami_l48 --ignored --nocapture --test-threads=1`.
All exited successfully. The native comparison used the command in
README.md; the retained log contains the test status and all
HELICITY_PAIRING_ROW records, without build paths and compiler warnings.
Both the Python reference and native validator exited zero.

The native floating-point comparison uses 1e-9 max(1, |reference|)
per value, and exact equality for the six integer records. The
registered gates on the independent reference use their own fixed
face, scalar and accuracy tolerances. A passing floating comparison
does not make its values exact.

Run `python -B verify_receipts.py` in this directory to check the archived
receipt hashes and gate summaries without regenerating or overwriting
them. This is an archive check, not a replay of the computations.

Local CPU only. No cloud resources, GPU, downloads, production deployment,
PDE evolution or spectral runs.
