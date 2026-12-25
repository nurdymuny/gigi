# The Same Price, a Different Route

Private mathematical follow-up to [What the Passage Remembers](https://github.com/nurdymuny/gigi/tree/4e900c2a025c94d2029c860beaebd764f0b1c71f/docs/research/sat-hessian-rewrites/what-the-passage-remembers). No change to the review edition or its registrations.

## What the comparison establishes

Start with [The Same Price, a Different Route](translation.pdf). The main result is Theorem 1, pp. 5-9. The two travelers can each take a shortest path with no failures. If they must flip the same coordinates in the same order, the price is exactly one. This distinction occurs with high probability in the stated random model at density 4.2. The theorem is existential within a formula. It does not claim a typical random pair has the property.

- Pages 1-3: the translation domain, price defect, shared-route excess and the two different orders on seed 631711. The diagram shows shortest paths; the disjoint first-step lists exclude all free detours. The 2,703 comparisons concern opposite-pair prices, not synchronized routes. The record density is 50/12.
- Page 4: the four-bit examples separate the two maxima in both directions, with equal Hessians at the center of the signed cube.
- Pages 5-9: guarded cycles, the fixed-pin argument, a common outside assignment, spare directions, and the count of disjoint cycles whose variables occur with both signs elsewhere. The proof takes the limit in the formula size before increasing the fixed cycle length. The number of cycles is fixed in advance.
- Pages 10-12: exact restriction of prices; ternary XOR on a specified product region; the isolated-clause control. The two binomial laws have different populations. Removing isolated clauses cannot explain away the shared-route example.
- Pages 13-16: four archived ring controls, displacement models, a hidden additive obstruction and a constructed family with a linear shared cost. None of these is another random draw at 4.2.

The only external random-formula input is satisfiability with high probability at some fixed density above 4.2. Here it is taken from [Achlioptas and Vorobyev, arXiv:2612.21251v2, Theorem 1.1(i)](https://arxiv.org/pdf/2612.21251v2#page=2), not proved here. The construction separates shared instructions from independent routes. It does not prove ordinary disconnection, a linear ordinary barrier, a runtime lower bound or a complexity separation.

## Evidence boundary

The mathematical additions are deductions, not newly registered outcomes. The original four records, checker, text receipt and style are unchanged. No additional formulas were sampled. The checker below tests the saved evidence only, not the asymptotic proof.

## Provenance and arithmetic check

All original records in this folder are exact copies from commit 4e900c2a025c94d2029c860beaebd764f0b1c71f, under [docs/research/sat-hessian-rewrites](https://github.com/nurdymuny/gigi/tree/4e900c2a025c94d2029c860beaebd764f0b1c71f/docs/research/sat-hessian-rewrites).

- records/evidence.json: joint-support/evidence.json. Use proofs.B, not Bw or clean.
- records/sizes.csv, records/census.csv, records/receipt.json: how-wide/data/ under the same pin. Distinct anchors are taken within each seed. The other columns of sizes.csv are not independent samples.
- dgstyle.tex: what-the-passage-remembers/dgstyle.tex.

With Python 3.10 or newer, run `python -I -B check_records.py` in this directory. The output should match [checks.txt](checks.txt) up to line endings. The checker uses only the standard library. It verifies the saved anchors, masked edges, zero-component counts, recorded joining walks, 901 four-sets and four ring templates. It evaluates the listed first moves at 65 and 355 and checks the two clauses for the detours. It uses the archived solution counts for completeness and the archived one-component count at budget one for seed 631711. It does not redraw formulas, enumerate the entire Boolean cube or rerun the original solvers. The two orders on page 1 are a retrospective deduction, not a path chosen in the original registration.

[TeX source](translation.tex). Compile twice with PDFLaTeX using the included style. Check SHA256SUMS before rebuilding since the PDF creation time can change. The manuscript and the record check make no claim of priority or of a new result about computational complexity.
