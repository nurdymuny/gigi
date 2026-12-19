# Validation

The registration `435be572` and runner freeze `cbc7494b` were pushed
before the new results. The source kernel and prior receipts have
not been modified.

| Gate | Evidence | Status |
| --- | --- | --- |
| C0 | study.json, C0; previous 5 receipt hashes | PASS, 12 registered prior rows replayed |
| C1 | study.json, integers | PASS; three exact grids and mutant |
| C2 | study.json, oblique | PASS; both coarse retention and refinement gates |
| C3 | study.json, no-head-phase | PASS; signed result and negative accuracy control |
| C4 | native-probe.log, native-comparison.json | PASS; 18/18 rows, 6 exact integer |

Python study, Rust test and native validator all exited zero.
The Rust test used a local cached scratch target directory with four
build jobs and offline locked dependencies. The original GQL read
was called on each case. The output archive keeps all 18 CENTERED_ROW
records and test status, omitting compiler paths and build warnings.
The native test itself took 30.34 seconds after the local build.

The Fourier formula scores compare the integrated readings at fixed
mesh sizes. The exact certificate is a matrix identity in integer
arithmetic with denominators 8 and 4096; the native and smooth
comparisons are not interval certificates. No new PDE or spectral
work, dependency downloads, GPU or cloud services.

`python -B verify_receipts.py` checks the archived hashes and registered
gate summaries, including direct native Fourier and gauge comparisons
from the saved records, without a new simulation. It does not rewrite
the receipts.
