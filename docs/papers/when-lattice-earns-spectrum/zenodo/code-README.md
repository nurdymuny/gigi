# *When the Lattice Earns the Spectrum*: code and data

Version 2 · Bee Rosa Davis · Davis Geometric

**The pin.** Every file is pinned to `nurdymuny/gigi` commit `77fff8c07da93ff14089935d2d1c3b58895a7052`, exactly as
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
It rewrites `v2w_seed_tets.txt` and `v2w_seed_vertices.txt`. Their SHA-256 over canonical LF text must equal
those in `v2w_seed_certificate.json`.

**New in version 2: the quadrature records.**
```
python research/routeB-quadrature-20261219/replay/replay.py               # about a minute
python research/routeB-quadrature-20261219/replay/rule_identity.py        # seconds
python research/routeB-quadrature-20261219/w4-split/w4_split.py OUT.json          # about three minutes
python research/routeB-quadrature-20261219/w4-split/w4_split_outward.py OUT.json  # the outward-rounding audit
```
- **The replay** must print `tests: 10 of 10 ok`, and report the exact fields identical to the archived
  `results.json` and `metric_results.json`.
- **The W4 split** must meet P1, P2 and P3 and pass its controls. The archived audit copy rounds three float
  conversions outward; its original receipt differs from the registered receipt only by one unit in the last
  place in two bounds. The builder checks the published bounds and the original mesh and sample fingerprints.
- **Binary64 diagnostics and regenerated rule hashes** can vary with the numerical library build. Even the endpoints
  of a certified enclosure can vary when the floating-point candidate used to construct its witness differs. The
  builder requires overlap with the original enclosures and containment in the published bounds, and prints both
  rule hashes. A different regenerated rule is not a byte-for-byte replay of the original stored nodes and weights.

**The heavy reruns** of the original certificates take hours and are listed in `SOURCE-AND-REPLAY.md`, in the LaTeX
archive. They are not needed to check the theorem.

## What the code does not do

The theorem is proved on paper; no spectrum is computed for it. The finite-mesh certificates are context, not inputs to
the proof.
