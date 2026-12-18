# *The Lattice Bridge*: code and data

Version 1 · Bee Rosa Davis · Davis Geometric

**The pin.** Every file is from `nurdymuny/gigi` commit `5523648c52c10b2ee1a2d0e1b40f16548f4657ce`, exactly as stored in
git, with LF line endings, so the receipts' pinned hashes match the files here. `RIGHTS.md` lists the few packaging
files written for this deposit. The paper cites some records at the revisions where they were made; the files here are
those records as they stand at the pin.

## What is here

- **`docs/papers/lattice-bridge/`:** the paper's checkers:
  - `check_counts.py`, the audit of all 738 counts against the exact smooth reference;
  - `make_figures.py`, with `figures/figure-data.txt`, every value plotted in the two figures;
  - `README.md`, the paper's own replay guide.
- **`docs/research/`:** the seven research notes the paper cites:
  - the well-centred refinement;
  - the sweep registration and results;
  - the V2w doublet;
  - the replacement-chart results and the rigorous doublet replay;
  - the exact incidence check.
- **`research/lattice-bridge-20261214/`:** the programs and receipts. The paper uses:
  - the count receipts `routeB_newchart_level1_wilson.json` and `routeB_newchart_level2w_wilson.json`, made by
    `routeB_newchart.py`;
  - the doublet replay `stageD_level2w_rigorous.json`, made by `stageD_level2w_rigorous.py`;
  - the exact incidence check, `incidence_exact.py` with its `.json` and `.log`.

  The folder also holds the related route-B and sweep records.
- **`research/lattice-reduced-basis-20261216/`:** the reduced-basis review: its specification, verifier and results.

## Two notes on completeness

- **`IMPORT-CLOSURE.txt`** lists the supporting modules the replays import from other folders. They come from the same
  commit, and the list gives their blob IDs.
- **`EXCLUDED.txt`** lists files left out because they contain a local home-directory path. They are unchanged in the
  repository at the pin, and no replay here needs them.

## Replay, from this folder's root

**The count audit** uses the standard library only and takes seconds. It must end with `PASS:`:
```
python docs/papers/lattice-bridge/check_counts.py
```

**The figure data** needs Matplotlib and takes seconds. It must print exactly
`docs/papers/lattice-bridge/figures/figure-data.txt`:
```
python docs/papers/lattice-bridge/make_figures.py
```

**The exact incidence check** takes about three minutes. Its output must equal `incidence_exact.json` byte for byte:
```
python research/lattice-bridge-20261214/incidence_exact.py incidence.json
```

**The heavy reruns** rebuild the certificates themselves, with the packages in `requirements.txt`. On the original
machine they took about 1.5 minutes (level 1), 24 minutes (V2w) and 17 minutes (the doublet):
```
python research/lattice-bridge-20261214/routeB_newchart.py level1.json 1 wilson
python research/lattice-bridge-20261214/routeB_newchart.py level2w.json 2w wilson
python research/lattice-bridge-20261214/stageD_level2w_rigorous.py doublet.json
```
Compare the certified counts, margins and enclosures, not elapsed time or exact JSON bytes. The chart's SVD proposals
and threaded sums can differ across numerical libraries.

## What the code does not do

`check_counts.py` reads the saved receipts. It does not assemble the operators or re-prove their rounding budgets. The
certificate rests on the operator bounds and floating-point model (O) and mesh-reproduction hypothesis (T) stated in
the paper. The exact incidence replay verifies the regenerated list, not the undocumented identity of the original list.
