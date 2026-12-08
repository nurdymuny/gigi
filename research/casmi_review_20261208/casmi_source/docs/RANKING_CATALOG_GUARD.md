# Whole-catalog retention amendment

The first engineering check is retained in `evidence/rank-integration`, including
exact source snapshots verified against every hash in its original freeze.
Review after that check found a search-contract gap: retaining greedy separately
inside each window does not retain the complete greedy path when later windows
carry different incumbent supports.

The final v1 check in `evidence/rank-integration-v1` therefore also executes the
whole scheduled greedy reference path. Its per-window fit costs are deducted
from the V2 per-window allowance before advanced search runs. If no allowance
remains, return the reference with explicit incomplete advanced-work status.
Final retention independently evaluates both fits under the same full listwise
objective, including regularization, rather than trusting supplied losses.

This preserves the best evaluated greedy-path candidate for the same scheduled
blocks. A truncated reference run is not a guarantee against an unbounded greedy
search, and neither result is a global optimum guarantee. A dedicated removal
gate supplies two valid fits with different actual losses and fails when the
whole-catalog retention decision is removed.

The integration cohort, splits, seed, baseline, pair-discovery settings,
penalty, coefficient budget, two-block coverage and 192-fit allowances are
unchanged. This amendment fixes a contract, not a model choice selected to
improve engineering MRR. Initial and amended results are both retained.
