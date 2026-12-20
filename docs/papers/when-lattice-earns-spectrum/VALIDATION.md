# Validation

## Version 2 (19 December 2026)

- **Build:** two pdfLaTeX passes with no warnings; 21 pages.
- **The identity of §3.1:** it is Proposition 1 and Corollary 1 of the quadrature note. The note's prototype was
  replayed independently (all 10 tests pass, and every exact field is identical). An exploratory binary64 comparison
  on every level-0 and level-1 cell agrees: M² and I match to rounding, and only M¹ differs.
- **The numbers in §8:** each is read from `research/routeB-quadrature-20261219/w4-split/w4_split.json`, rounded
  outward. P1, P2 and P3 were met, and all five controls passed.
- **No AI names and no home-directory paths:** checked in every changed file.
- **After the external review:**
  - The W4 outward-rounding audit was run, and its receipt compared field by field with the registered one. Only μ^R
    and C2's bound differ, each by one unit in the last place, upward.
  - The normalization defect, 7.64·10⁻¹⁷ at most, was computed exactly from the stored nodes of
    `routeB_m2c.symmetric_rule(4)`.
  - The deposit's home-path filter now also catches Windows paths.
  - The final proof pass states the explicit scaling under normalization
    of a stored barycentric node. The uniform ideal-rule result is
    unchanged. The D1 diagnostic is a norm ratio, not a decomposition
    of the truncation error.

## Version 1

**The research base.** `84fbe1d1ebd43a6d692ed2dccb8f860f96f06128`, with the post-review note corrections `d457de81`,
merged into this branch at `985c6760`.

**What version 1 incorporates.** The technical reviews of 17 December 2026. `REVISIONS.md`
maps every finding to its change, and the old statement numbers to the new ones.

**The theorems' footing.**
- **Theorem 2.1** is stated under (G0)–(G2), (P) and (Q). (P) is the imported projection theorem. Proposition A.1
  derives it from (G0)–(G2), with Licht v2's hypotheses checked against the PDF.
- **Theorem 7.1** constructs admissible refinements of exact seeds such as the 600-cell and the certified V2w
  complex; spectral convergence on them additionally assumes (Q).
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

**Final precision pass.** The PDF was rebuilt in a fresh temporary directory using two pdfLaTeX passes. It remains
20 pages; the final log has no warnings or overfull/underfull boxes. The five corrections were checked in the extracted
PDF text and the affected pages (6, 7, 13, 14, 15, 17 and 18) rendered and inspected. Only Figure 1 was regenerated, from
its existing formula and archived mesh markers. Figures 2 and 3 and the pre-existing numerical receipts are unchanged.
The separately registered V2w seed certificate was integrated from `b5bb01b8` without a rerun.
All 345 evidence objects match their pinned Git tree. Both new seed fingerprints match the receipt when archived with
LF line endings; the Windows line-ending configuration is addressed in the source guide.
The combined manuscript PDF SHA-256 is `120c23058a4e059cb8dd44c6c159c5cb6bf30e7e72956e78c3ee2469261a7918`.

**Not computed in this precision pass.** No spectrum, numerical mesh, relaxation or seed certificate was computed.
The finite-count Lattice Bridge draft and its Zenodo record were not modified.
