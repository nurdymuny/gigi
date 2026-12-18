# Validation, version 1

**The research base.** `84fbe1d1ebd43a6d692ed2dccb8f860f96f06128`, with the post-review note corrections `d457de81`,
merged into this branch at `985c6760`.

**What version 1 incorporates.** The external referee report of 17 December 2026 (revise, not a block). `REVISIONS.md`
maps every finding to its change, and the old statement numbers to the new ones.

**The theorems' footing.**
- **Theorem 2.1** is stated under (G0)–(G2), (P) and (Q). (P) is the imported projection theorem. Proposition A.1
  derives it from (G0)–(G2), with Licht v2's hypotheses checked against the PDF.
- **Theorem 7.1** is unconditional for exact seeds such as the 600-cell.
- **V2w** meets Proposition 7.2's hypotheses by an exact certificate (Remark 7.3). It was registered at `69f099e5`
  and run at `ff87d8e4`, with the receipt in `research/lattice-bridge-20261214/v2w_seed_certificate.json` and SHA-256
  `b4f8d318…` for the tetrahedron list. The certificate covers that list only. It does not identify the earlier,
  unrecorded list used by W0a.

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

**Not computed.** No spectrum, numerical mesh or relaxation was computed. The finite-count Lattice Bridge draft and its
Zenodo record were not modified.
