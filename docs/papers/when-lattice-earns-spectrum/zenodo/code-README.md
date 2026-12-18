# *When the Lattice Earns the Spectrum*: code and data

Version 1 · Bee Rosa Davis · Davis Geometric

**The pin.** Every file is pinned to `nurdymuny/gigi` commit `c1db2509a278c5b43f1a2d37aaeb1c7bacf4c5ee`, exactly as
stored in git, with LF line endings. The receipts' recorded hashes therefore match the files here. `EVIDENCE-BLOBS.txt`,
in the LaTeX archive, lists every file with its git blob ID.

## What is here

- **`docs/research/`:** the registered research notes behind the paper, with their registrations and results:
  - the midpoint consistency;
  - the gauge lift;
  - ordinary Hodge–Poisson compactness;
  - the spectral assembly;
  - the refinement family;
  - the V2w seed certificate.
- **`research/lattice-bridge-20261214/`:** the programs and receipts:
  - the Step 2 and Step 2b runners, with their certified score outputs;
  - the replacement-chart finite counts;
  - the smooth round-sphaleron reference;
  - the V2w seed certificate and its two fingerprinted files.
- **`research/lattice-reduced-basis-20261216/basis_budget.py`, `research/gauge-observer-20261202/` and
  `scripts/ricci_su2_*.py`:** supporting modules.

## Two notes on completeness

- **`IMPORT-CLOSURE.txt`** lists two supporting modules the replays import that the paper's evidence index omits:
  `identify.py` and `lattice_measure.py`. They come from the same pinned commit, and the list gives their blob IDs.
- **`EXCLUDED.txt`** lists one Stage D run log that is left out because it contains a local home-directory path. It is
  unchanged in the repository at the pinned commit, and no replay here needs it.

## Replay, from this folder's root

**The paper's three scorers** use the standard library only and take seconds. Each prints exactly its archived file:
```
python research/lattice-bridge-20261214/routeB_L1_crime_score.py     # = routeB_L1_crime_score.log
python research/lattice-bridge-20261214/routeB_L1_crime2b_score.py   # = routeB_L1_crime2b_score.log
python research/lattice-bridge-20261214/routeB_newchart_score.py     # = routeB_newchart_score.txt
```

**The V2w seed certificate** takes about a minute and needs numpy, scipy, mpmath and python-flint (see
`requirements.txt`):
```
python research/lattice-bridge-20261214/v2w_seed_certificate.py
```
It rewrites `v2w_seed_tets.txt` and `v2w_seed_vertices.txt`. Their SHA-256 must equal those in
`v2w_seed_certificate.json`.

**The heavy reruns** of the original certificates take hours and are listed in `SOURCE-AND-REPLAY.md`, in the LaTeX
archive. They are not needed to check the theorem.

## What the code does not do

The theorem is proved on paper; no spectrum is computed for it. The finite-mesh certificates are context, not inputs to
the proof.
