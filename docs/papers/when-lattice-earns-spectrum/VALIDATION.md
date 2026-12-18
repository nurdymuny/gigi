# Draft validation

- Research base: `84fbe1d1ebd43a6d692ed2dccb8f860f96f06128` (includes the H6 refinement proof and Amendment 1).
- The manuscript uses the amended diameter coefficient `c_P <= 2 H_P`. The supplementary geometry note records the local-degree argument and alternative packing bound. The specialization to the prescribed V2w base depends on its archived W0a evidence; no new hull or geometry computation is represented as a certificate.
- The three read-only scoring scripts reproduce their archived outputs line for line: `routeB_L1_crime_score.py` (41 lines), `routeB_L1_crime2b_score.py` (47 lines), and `routeB_newchart_score.py` (29 lines). This is a replay of the scoring, not a rerun of the original experiments.
- The evidence remains at its original repository paths. `EVIDENCE-BLOBS.txt` pins the existing source objects and receipts; `SOURCE-AND-REPLAY.md` describes their scope and reproduction commands.
- The draft distinguishes exact/vanishing quadrature defects from fixed binary64, finite counts from spectral convergence, and the classical fixed-background theorem from quantum claims. No eigenvalue rate is established.
- The PDF was built from `paper.tex` with two successful pdfLaTeX passes and checked for unresolved references and layout warnings. This is document validation, not independent mathematical peer review.
- No new spectrum, numerical mesh, or relaxation was computed. The finite-count Lattice Bridge draft and Zenodo record were not modified.
