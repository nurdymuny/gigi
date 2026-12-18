# Validation, version 1

**The research base.** `84fbe1d1ebd43a6d692ed2dccb8f860f96f06128`, with the post-review note corrections `d457de81`,
merged into this branch at `985c6760`.

**What version 1 incorporates.** The technical reviews of 17 December 2026. `REVISIONS.md`
maps every finding to its change, and the old statement numbers to the new ones.

**The theorems' footing.**
- **Theorem 2.1** is stated under (G0)–(G2), (P) and (Q). (P) is the imported projection theorem. Proposition A.1
  derives it from (G0)–(G2), with Licht v2's hypotheses checked against the PDF.
- **Theorem 7.1** constructs admissible refinements of exact seeds such as the 600-cell; spectral convergence on
  them additionally assumes (Q).
- **V2w** uses Proposition 7.2 through receipt W0a (Remark 7.3), with the receipt's limits stated. No new hull or
  geometry computation is represented as a certificate.

**The scorers.** The three read-only scoring scripts reproduce their archived outputs line for line:
`routeB_L1_crime_score.py` (41 lines), `routeB_L1_crime2b_score.py` (47 lines) and `routeB_newchart_score.py`
(29 lines). This is a replay of the scoring, not a rerun of the experiments.

**The citations.** Every citation resolves to a bibliography entry, and every entry is cited. New entries were checked
against Crossref, publisher, repository or arXiv records, as listed in the `LITERATURE-REVIEW.md` addendum.

**The figures.** `make_figures.py` builds them. Data points are read from receipts and curves are the paper's closed
forms; nothing is typed by hand.

**The PDF.** Built from `paper.tex` in the Davis Geometric house style (`../dgstyle.tex`) with two pdfLaTeX passes.
There are no warnings, no overfull or underfull boxes and no undefined references. This is document validation, not
independent mathematical peer review.

**Final precision pass.** The PDF was rebuilt in a fresh temporary directory using two pdfLaTeX passes. It remains
20 pages; the final log has no warnings or overfull/underfull boxes. The five corrections were checked in the extracted
PDF text and the affected pages (6, 7, 13, 14, 17 and 18) rendered and inspected. Only Figure 1 was regenerated, from
its existing formula and archived mesh markers. Figures 2 and 3 and the numerical receipts are unchanged.
The manuscript PDF SHA-256 is `3332166cc463e613a1de8a991d41b16418da69d9fd10d14a9939aaa8c8b8b2ba`.

**Not computed.** No spectrum, numerical mesh or relaxation was computed. The finite-count Lattice Bridge draft and its
Zenodo record were not modified.
