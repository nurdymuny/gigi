# C2 live real-data mutation verification

Production GIGI code is unchanged from d169acd0d431d4211564a8d243a37bee78d8dfb5.
This branch adds scripts/verify_cycle_c2_mutations.py and this note.

The [biochar C2 guide](https://github.com/nurdymuny/gigi-biochar/tree/feat/cycle-screening-c2/experiments/cycle_screening_c2)
contains the frozen protocol, real-data predictions, independent SQLite/SciPy
comparison and archived HTTP requests/responses.

The controller requires --biochar, --baseline (passing 12-test paired C2 results),
--output (new directory) and --target-dir. Run in a clean isolated checkout, with
no other build or server using that target. It edits src/geometry/sudoku.rs to
remove missing-evidence handling, known-failure precedence and incomplete
counterfactual exclusion, rebuilding the actual gigi-stream executable each time.
Each mutant must cause exactly one assertion failure and zero test errors in
its named live C2 gate. Compiler failures, crashes and empty selections do not count.

Exact source bytes are restored in a finally block. After a successful sequence,
the controller rebuilds and reruns the full paired C2 suite. If interrupted or
otherwise unsuccessful, rebuild before reusing its executable.

The native guards passed on restored code and failed on removal. Shared Python
handles units, provenance context, fitting and revision selection. The real-data
comparison found matching decisions and predictions, not a demonstrated GIGI
accuracy advantage over the equivalent SQLite/SciPy workflow.
