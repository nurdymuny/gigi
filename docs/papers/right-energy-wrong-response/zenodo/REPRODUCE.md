# Reproduction

Extract the code-and-data ZIP in a scratch directory. All original files
and their SHA256SUMS are present, pinned to 38c292af470743d719b5b82a20963f188537482b.

Python 3.12.10, NumPy 2.4.0, SciPy 1.16.3, SymPy 1.14.0, Matplotlib 3.10.8
were available locally during packaging. The original numerical receipts
are authoritative; floating-point differences across BLAS libraries are
possible. Exact rational tests should agree.

The first-run registration and outputs are frozen. For replay, preserve
the archived verification.json outside the scratch directory before
running verify_receipts.py (it refuses to overwrite), and preserve other
receipts before rerunning their corresponding audit scripts. See REVIEW.md
for the exact checks and scope. The following commands are for optional
local validation, not required to read the evidence:

    python -B verify_receipts.py
    python -B audit_response.py
    python -B audit_tail.py
    python -B verify_load.py

Figure regeneration reads the recorded data only:

    python -B figure.py

Build the manuscript with two runs of pdflatex on paper.tex from the
LaTeX archive. It includes the house style and the original figure.
No scientific runner is invoked by the package builder.
