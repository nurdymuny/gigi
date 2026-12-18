# The Lattice Bridge (version 1)

Published 18 December 2026 as an open-access preprint:
[10.5281/zenodo.25390876](https://doi.org/10.5281/zenodo.25390876).
See [the publication record](zenodo/PUBLICATION.md) for the source pin and
verified deposit hashes.

The paper concerns the weighted Wilson Hessians at the prescribed round
midpoint on level 1 and V2w, not the separate all-midpoint V2 mesh or a
relaxed V2w background. No convergence rate or quantum spectral result is
claimed.

**Status.** The counts are certified under hypotheses (O) and (T) in the replacement chart of the
[reduced-basis review](../../../research/lattice-reduced-basis-20261216/RESULTS.md).
The certificate rests on the stated operator bounds. The Wilson Hessian bound
is carried over from the sweep. The receipts also list a second condition, the
exact action of the symmetry group on the prescribed mesh incidence. That was
verified exactly for the regenerated incidence at `cedd755a`
([registration and results](../../research/lattice-incidence-exact-registration-2026-12-17.md),
receipts `research/lattice-bridge-20261214/incidence_exact.*`), so it is no
longer an independent symmetry assumption for that regenerated incidence. The original count receipts do not hash
the tetrahedron lists, so their agreement with the regenerated lists remains a reproduction hypothesis. The original count receipts
at `342ee25f` used a basis bound that the review found unjustified. They are
kept unchanged and are no longer used for the counts.

From the repository root, check the replacement-chart receipts and the
doublet replay against the exact spin-addition count reference without
assembling a Hessian:

```sh
python -B docs/papers/lattice-bridge/check_counts.py
```

This checks:
- the canonical-LF SHA-256 pins;
- all 738 threshold counts;
- the certification flags and the stated margins;
- the link and site dimension coverage;
- the 14 line enclosures on each mesh, and the two-mesh comparison;
- that the printed doublet intervals contain the replay's bounds.

It does not revalidate the operator and basis error bounds or simulate a new
mesh.

**Figures.** `make_figures.py` draws both figures from the same two receipts,
after checking their pinned hashes, and prints every plotted value. Its output
is saved in `figures/figure-data.txt`. It needs Matplotlib:

```sh
python -B docs/papers/lattice-bridge/make_figures.py
```

The replacement-chart run and the doublet replay are pinned at
[`3e659656`](https://github.com/nurdymuny/gigi/tree/3e6596567e4278a4db82a1e268baec7519632ec6/research/lattice-bridge-20261214).
They use Python with NumPy, SciPy, mpmath and python-flint, and the review's
verifier in `research/lattice-reduced-basis-20261216/`. Replay from that
checkout, with scratch output paths:

```sh
python -B research/lattice-bridge-20261214/routeB_newchart.py /scratch/level1.json 1 wilson
python -B research/lattice-bridge-20261214/routeB_newchart.py /scratch/level2w.json 2w wilson
python -B research/lattice-bridge-20261214/stageD_level2w_rigorous.py /scratch/doublet.json
python -B research/lattice-bridge-20261214/incidence_exact.py /scratch/incidence.json
```

The incidence check is exact and takes about three minutes; its verdicts must
equal those in `incidence_exact.json`.

Compare the certified counts, margins and enclosures, not elapsed time or
exact JSON bytes from a different numerical environment. The chart's SVD
proposals and threaded sums can differ across numerical libraries. The
original sweep drivers are pinned at
[`342ee25f`](https://github.com/nurdymuny/gigi/tree/342ee25fedc153ba4ddf83dacaa7f0dbc78b65fd/research/lattice-bridge-20261214).

To typeset the paper, run `pdflatex -halt-on-error lattice-bridge.tex`
twice from this directory (the shared style requires the newpx fonts). The
Zenodo drop for version 1 is built and checked by `zenodo/build_zenodo.py`.
