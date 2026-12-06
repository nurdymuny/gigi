# Live cycle-screening C1 verification

The C1 branch adds a mutation controller and this documentation; production response code remains the same as 475719632fa3b075230db67456e7c8888a34a06e.

The companion [biochar C1 reproduction guide](https://github.com/nurdymuny/gigi-biochar/blob/feat/cycle-screening-c1/experiments/cycle_screening_c1/README.md) describes a 23-test live GIGI/SciPy comparison. Its archive preserves the exact requests, responses, source and executable hashes, failed mutation assertions and restored baseline.

Run scripts/verify_cycle_c1_mutations.py only in a clean isolated checkout. It takes --biochar, --baseline (the passing live C1 results.json), --output (a new evidence directory) and --target-dir. It temporarily edits src/response.rs, builds the actual gigi-stream executable with --locked --features kahler, and runs seven named live gates. No other build or running process should use that target directory concurrently.

The removed mechanisms are forcing, phase state carry, real elapsed time, independent export, microgram conversion, structural conservation validation and concentration-times-flow integration. Every compiled mutant must produce a single assertion failure with no test errors and the expected executable hash. Refusing a valid planted request is a failure and is recorded separately from returning an incorrect value. A compiler error, empty suite, server crash or Python error never counts as a detected mutant.

The controller restores source bytes in a finally block. After a successful mutation sequence it rebuilds and reruns all 23 live checks. If interrupted or a build/gate fails, inspect the report and rebuild before reusing the executable.

The recorded first native mutation run used the initial 21-test baseline and restored the intermediate 22-test suite. The final clean run passed 23 after adding an adapter chunk-carry test. The seven selected native gate bodies did not change. The original controller is archived; the current controller requires the final 23-test baseline for reproduction.

The numerical agreement is a correctness result on planted linear systems. Shared-state alignment, tracer conditioning and model-family decisions belong to the Python research workflow; they are not new native GIGI inference capabilities.
