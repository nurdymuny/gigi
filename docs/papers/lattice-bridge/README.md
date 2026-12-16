# The Lattice Bridge (research draft)

The draft concerns the weighted Wilson Hessians at the prescribed round
midpoint on level 1 and V2w, not the separate all-midpoint V2 mesh or a
relaxed V2w background. No convergence rate or quantum spectral result is
claimed.

**Proof review is still open.** The separate [replacement basis check](../../../research/lattice-reduced-basis-20261216/RESULTS.md)
closes the basis contribution for its new chart on both meshes, conditional
on the exact mesh action. It does not revalidate the archived inertia
signs. The original count receipts are retained without modification.

From the repository root, check both archived receipts against the exact
spin-addition count reference without assembling a Hessian:

```sh
python -B docs/papers/lattice-bridge/check_counts.py
```

This checks canonical-LF SHA-256 pins, all 738 claimed threshold counts,
recorded sign margins, and link/site dimension coverage. It does not
revalidate the operator and basis error bounds or simulate a new mesh.

The original numerical run, pinned at
[`342ee25f`](https://github.com/nurdymuny/gigi/tree/342ee25fedc153ba4ddf83dacaa7f0dbc78b65fd/research/lattice-bridge-20261214),
uses Python with NumPy, SciPy and mpmath. Replay with the archived
research checkout, using scratch paths for both output files:

```sh
python -B research/lattice-bridge-20261214/stageD_sweep.py /scratch/level1.json 1
python -B research/lattice-bridge-20261214/stageD_sweep.py /scratch/level2w.json 2w
```

Compare the certified counts and margins, not elapsed time or exact JSON
bytes from a different numerical environment. The original certificate
drivers were not rerun while preparing this draft. The separate
level-6 overlap and envelopes are in `stageD_level2w.json` and its score
receipt; the floating lines in the sweep receipts are not interval
eigenvalue enclosures.

To typeset the paper, run `pdflatex -halt-on-error lattice-bridge.tex`
twice from this directory (the shared style requires the newpx fonts).
