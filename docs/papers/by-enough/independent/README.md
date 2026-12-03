# Independent recomputation of By Enough v1.1

The supplied run tested the [v1.1 deposit](https://doi.org/10.5281/zenodo.24472821).
Its script and log are byte-preserved. The received receipt (SHA-256
ca7936ab142db86741035ca1dc7f08b3b0b060d8b7d464a24ea64f8826b479c2)
is reproduced here with only the original temporary directory in
options.repo replaced by a portable description. The checks, values and
recorded script hash are unchanged. The log and receipt both report **131
passed, 0 failed**. Two gates, G22 and G23, specifically expect the historical
mislabel at draw 159; a pass does not endorse the old label.

Parts A--F independently assemble the SU(2) blocks. Part G checks saved outputs
and replays eight original scripts. This does not constitute a Lean build,
a full interval-certificate replay, an independent reproduction of Tests
C--F, or a proof check of the version 2 manuscript.

For a repeat of the historical run, extract the original v1.1 code-and-data
archive and pass its root to the reviewer script:

    python by_enough_check.py --repo <extracted-v1.1-code-and-data> --out new-v1.1-receipt.json

The version 2 audit is separate. From the root of the version 2 archive, use:

    python docs/papers/by-enough/independent/audit_revision.py --repo . --out new-audit-revision.json

The latter checks the exact homogeneous meron gradient, the single Test B
draw and its amended tallies, and the fine/coarse sampled clearance in the
last near-edge box. It does not run a new grid, regenerate the frozen figure,
or rewrite any source receipt. The mathematical deduction about sufficiently
high sectors at the meron is in the paper, not a verdict of this audit.
