# *When the Lattice Earns the Spectrum*: code and data

Version 2 · Bee Rosa Davis · Davis Geometric

**The pin.** Every file is pinned to `nurdymuny/gigi` commit `7d92794c8006fed30a445868128898a875e3ff6c`, exactly as
stored in git, with LF line endings. The receipts' recorded hashes therefore match the files here. `EVIDENCE-BLOBS.txt`,
in the LaTeX archive, lists every file with its git blob ID.

## What is here

- **`docs/research/`:** the registered research notes behind the paper, with their registrations and results:
  - the midpoint consistency;
  - the gauge lift;
  - ordinary Hodge–Poisson compactness;
  - the spectral assembly;
  - the refinement family;
  - the V2w seed certificate;
  - new in version 2: the quadrature note, and the W4 split's registration and results.
- **`research/lattice-bridge-20261214/`:** the programs and receipts:
  - the Step 2 and Step 2b runners, with their certified score outputs;
  - the replacement-chart finite counts;
  - the smooth round-sphaleron reference;
  - the V2w seed certificate and its two fingerprinted files.
- **`research/routeB-quadrature-20261219/`, new in version 2:**
  - the quadrature note's prototype and its original receipts;
  - `replay/`, the independent replay;
  - `w4-split/`, the W4 split.
- **`research/lattice-reduced-basis-20261216/basis_budget.py`, `research/gauge-observer-20261202/` and
  `scripts/ricci_su2_*.py`:** supporting modules.

## Two notes on completeness

- **`IMPORT-CLOSURE.txt`** lists the supporting modules the replays import that the paper's evidence index omits. They
  come from the same pinned commit, and the list gives their blob IDs.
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

**New in version 2: the quadrature records.**
```
python research/routeB-quadrature-20261219/replay/replay.py               # about a minute
python research/routeB-quadrature-20261219/replay/rule_identity.py        # seconds
python research/routeB-quadrature-20261219/w4-split/w4_split.py OUT.json          # about three minutes
python research/routeB-quadrature-20261219/w4-split/w4_split_outward.py OUT.json  # the outward-rounding audit
```
- **The replay** must print `tests: 10 of 10 ok`, and report the exact fields identical to the archived
  `results.json` and `metric_results.json`.
- **The W4 split** must meet P1, P2 and P3, pass its controls, and reproduce the enclosures in
  `w4-split/w4_split.json`. The audit copy rounds three float conversions outward and must reproduce
  `w4_split_outward.json`; it differs from the registered receipt only by one unit in the last place in two bounds.
- **Binary64 diagnostics** in these logs vary with the NumPy and SciPy versions. The exact fields and the W4 enclosures
  do not.

**The heavy reruns** of the original certificates take hours and are listed in `SOURCE-AND-REPLAY.md`, in the LaTeX
archive. They are not needed to check the theorem.

## What the code does not do

The theorem is proved on paper; no spectrum is computed for it. The finite-mesh certificates are context, not inputs to
the proof.
