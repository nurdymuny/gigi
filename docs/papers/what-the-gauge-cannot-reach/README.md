# What the Gauge Cannot Reach

A living draft (version 0.6, 3 December 2026). It covers a selection rule and an edge law for classical gauge-fixed
spectra $H+\alpha GG^*$, with registered tests on Berger spheres, the 600-cell and the engine's lattice graphs. The
plasma end spring appears
only as a boundary-penalty analogue.

- **Source:** `paper.tex`, using the house style `../dgstyle.tex`. **Build:** `pdflatex paper.tex` twice.
- **Figures:** `python make_figures.py` writes `figures/fig_*.pdf` from the saved receipts. Figure 1 also needs
  `python make_data.py`, which writes `data/alpha_sweep.json` from the Square 3 operators (an illustration, not a
  registered test). Both run from the repository root with numpy, scipy and matplotlib.
- **The record:** tests were registered before their scored computations. The registrations and results are in
  `docs/research/`:
  - the gauge-observer notes;
  - Square 1;
  - the positive-x proof;
  - Square 3;
  - the lattice hand-off;
  - the mode-by-mode test on the engine's lattice graphs.

  The receipts are in `research/gauge-observer-20261202/`. This revision does not change the registrations, gates,
  numerical records, or solver code.
- **Status:** a draft. Version 0.2 separates the non-blind cluster before applying the edge law, proves the exact
  lattice reflection, and includes the projected continuum witness. Version 0.3 adds the scored mode-by-mode test on
  the engine's lattice graphs. Version 0.4 adds five figures. Version 0.5 proves the covariant gauge-coupling identity,
  the one-gauge-direction tie formula and the exact symmetric-circle action derivative; it also corrects the
  distinction between overlap-matched modes and spectral floors. Figures 4 and 5 were redrawn from saved data only.
  Version 0.6 adds [independent evidence](independent-check.md) for the 600-cell tie and the distribution of the
  correction across gauge directions in two separate flows. It leaves the original gate outcomes unchanged.
