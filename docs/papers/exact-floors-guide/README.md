# Exact Floors of the Yang–Mills Hessian on Berger Spheres, and What Gauge Fixing Can Move

*A guide to a programme.* A draft (version 0.2, 3 December 2026), with five figures.

This is the front door to my papers on the floor of the Yang–Mills Hessian on Berger spheres. It states the results
in standard terminology and says what each one rests on: a proof, an interval certificate, a Lean check or a
registered computation. It places them next to Bourguignon–Lawson–Simons, Atiyah–Bott, and the Faddeev–Popov and
Gribov picture of gauge fixing. It also says plainly what is not claimed: nothing here is about the quantum mass gap.

- **Source:** `paper.tex`, using the house style `../dgstyle.tex`. **Build:** `pdflatex paper.tex` twice.
- **No new computations.** Every number is quoted from the papers in the reading guide (Section 10).
- **Figures:** `python docs/papers/exact-floors-guide/make_figures.py` from the repository root writes `figures/fig_*.pdf`
  from closed forms and saved receipts (numpy and matplotlib).
- **Status:** a draft for review before posting to arXiv (math-ph, with a cross-list to hep-lat).
