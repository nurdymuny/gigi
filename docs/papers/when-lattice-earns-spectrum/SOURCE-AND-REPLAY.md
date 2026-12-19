# Source and replay guide

Research record, 17 December 2026. Base `nurdymuny/gigi` commit
`84fbe1d1ebd43a6d692ed2dccb8f860f96f06128` on main, with the post-review note
corrections `d457de81` merged into this branch at `985c6760` (version 1 of the
manuscript; see `REVISIONS.md`). The branch
`docs/lattice-spectrum-convergence` adds the supplementary H6 proof,
manuscript, literature audit, validation and evidence index. The original
evidence is already tracked in the repository and is retained without
modification or duplication. `EVIDENCE-BLOBS.txt` gives the exact pinned
Git object IDs. No new research runs are necessary to check the theorem.

## Proof chain

Within `docs/research/`:

| File suffix (all `lattice-routeB-...md`) | Provenance and scope |
|---|---|
| `L1-crime-registration-2026-12-17` / `L1-crime-results-2026-12-17` | `a50a9ac0`, `c417e805`, `12f33a3e`, correction `feb26763`: original endpoint-lift comparison, registered failure and control miss retained. |
| `L1-crime2b-registration-2026-12-17` / `L1-crime2b-results-2026-12-17` | `f4a4a290`, `8af2acb8`: changed only the lift, positive result on those meshes. |
| `L1-midpoint-consistency-2026-12-17` | `0b9271a0`: local geometric, edge, face and quadrature estimates. |
| `C1-gauge-lift-registration-2026-12-17` / `C1-gauge-lift-2026-12-17` | `618d183f`, `0d0a35b1`, correction `d900e353`: arbitrary-scalar gauge lift and rejection of the twisted Poincaré route. |
| `C2-hodge-poisson-registration-2026-12-17` / `C2-hodge-poisson-2026-12-17` | `d900e353`, `2373119a`, correction `a4f494b7`: compactness with ordinary projections, fixed quadrature caveat. |
| `assembly-registration-2026-12-17` / `assembly-2026-12-17` | `a4f494b7`, `011a2c2a`, correction `ab0799e3`: shifted coercivity, inside-slice approximation, spectral min–max; ambient graph space correction. |
| `H6-refinement-registration-2026-12-17` / `H6-refinement-2026-12-17` / `H6-refinement-proof-2026-12-17` | `d4871f4c`, `84fbe1d1`: the geometric obligation, Amendment 1 and refinement proof; the supplementary note gives the base-degree argument and alternative packing bound. |
| post-review corrections | `d457de81`: the lift as a proof device (assembly note), the Licht v2 dependency chain read against the PDF (C2 note), V2w stated according to receipt W0a with its limits (H6 note), W4 discussed as quadrature truncation (step 2 results). The manuscript qualifies this last interpretation: the leading coefficient and separate rounding contribution were not enclosed. |
| `newchart-results-2026-12-16` | `1da7b02f`, outward corrections `17af8e97`, `de2541de`: finite counts, not a proof input. |

`docs/research/lattice-incidence-exact-registration-2026-12-17.md` and the
exact-action result (`cedd755a`) contain the geometry-action checks, not
an exact convex-hull certificate. The archived W0a volume/orientation is
in `routeB_L1_crime.json` below; the field-level operator bounds remain
separate.

## Key records in `research/lattice-bridge-20261214/`

- `routeB_m2.py` (frames, signed face curl and log coupling), `routeB_m2c.py` (sphere metric, rule and exact target definition), `routeB_m2_cert.py`, `routeB_m2c_cert.py` (operator bound builders).
- `routeB_L1_crime.py`, `routeB_L1_crime.json`, `routeB_L1_crime_score.log`, `routeB_L1_crime_prep.json`, `routeB_L1_crime_gates_merged.json`: original independent reference and certification. `runs["2w_sh"].W0a` is the pinned V2w cone/volume receipt for the new degree argument. `coherent_orientation` in the runner checks exact signed incidence of the supplied tet list. The archived fine total-volume interval is printed in the H6 proof; the proof uses the much wider `[19,20]`. The old per-cell working arrays are not tracked in the original repository and have not been fabricated here. The tetrahedron list itself is regenerated at run time by a binary64 convex hull, and no hash of it is recorded (manuscript Remark 7.3).
- `routeB_L1_crime2b.json`, `routeB_L1_crime2b_score.log`, `routeB_L1_crime2b_gates.json`, `routeB_L1_crime2b_prep.json`: full five-mesh result, reproduction and certificate metadata. The lower and upper limits are the worst-cell relative energy/mass discrepancies over arbitrary local fields, not percentages or eigenvalue errors.
- `routeB_L1_midpoint_checks.py/.json/.log`: proof checks (the monomial check uses rational arithmetic on the rule's binary64 values; edge comparisons are floating point).
- `routeB_C1_gauge_check.py/.json/.log`: floating diagnostic, not the arbitrary-field proof.
- `incidence_exact.py/.json/.log`: exact vertex recipes and group action on prescribed signed incidences.
- `routeB_newchart_level1_c.json/.log`, `routeB_newchart_level2w_c.json`, `routeB_newchart_level2w_c_replay.json/.log`, `routeB_newchart_score.txt`, `routeB_newchart.py`: both meshes for the sphere-metric implementation. The original V2w (c) log was truncated by a duplicate launcher; the JSON is the original and the labelled replay is the clean log. Use the outward-corrected score, not the old inward-rounded table. The replacement-basis/sign verifier is `research/lattice-reduced-basis-20261216/basis_budget.py`.
- `smooth_round.py/.json`, `stageD_sweep.py::smooth_predictions`, `crossing_smooth.py`, `docs/research/lattice-bridge-curl-crossing-2026-12-14.md` (analytic reduction and smooth labels): round classical reference at `s=0.50`. On the smooth gauge slice the known expression is `2*(ell*(ell+1)+r*(r+1)-1)`, ell=j/2, with allowed right spin r, surviving copy count and representation dimension from the gauge-sliced decomposition. The smooth doublet at 6 is not a new result. See Volkov, Phys. Rev. D 54 (1996), Sec. V, doi:10.1103/PhysRevD.54.5014. Do not count merged mirrors or irrep dimensions as independent line labels.
- `stageB_measure.py`, `stageD_level2.py` and supporting scripts implement geometry and the archived builders. Full research directories for this lattice investigation and the replacement-basis review are included as existing source, not new findings.

## Inspection and replay commands

Run from the repository root. These three
score commands re-read existing JSON only (do not generate spectra; their
stdout can be compared with the archived score text). Python 3.11 was used
for research, but the score scripts use only its standard library.

```sh
python research/lattice-bridge-20261214/routeB_L1_crime_score.py
python research/lattice-bridge-20261214/routeB_L1_crime2b_score.py
python research/lattice-bridge-20261214/routeB_newchart_score.py
```

The following are **optional, not authorized for this review by default**.
They regenerate existing diagnostics, geometry or certificates if the author
later requests a replay. Do not overwrite recorded receipts. Work in a
scratch directory and install only the pinned/compatible dependencies of
the original environment (Python 3.11, NumPy/SciPy, mpmath, python-flint).
The newchart and full crime jobs may take hours; they are unnecessary for
the proof review. A fresh rerun need not have identical floating timings.

```sh
python research/lattice-bridge-20261214/smooth_round.py scratch-smooth.json
python research/lattice-bridge-20261214/incidence_exact.py scratch-incidence.json
python research/lattice-bridge-20261214/routeB_L1_midpoint_checks.py scratch-midpoint.json
python research/lattice-bridge-20261214/routeB_C1_gauge_check.py mesh 1 scratch-c1-level1.json
python research/lattice-bridge-20261214/routeB_newchart.py scratch-chart-level1-c.json 1 c
python research/lattice-bridge-20261214/routeB_newchart.py scratch-chart-v2w-c.json 2w c
```

Full per-cell reconstruction (heavy, not executed; see the runner's CLI):

```sh
mkdir -p scratch-step2 scratch-step2b
python research/lattice-bridge-20261214/routeB_L1_crime.py prep step2-prep.json
cp step2-prep.json scratch-step2/prep.json
python research/lattice-bridge-20261214/routeB_L1_crime.py launch scratch-step2 13
python research/lattice-bridge-20261214/routeB_L1_crime.py gates scratch-gates.json
python research/lattice-bridge-20261214/routeB_L1_crime.py combine scratch-step2 scratch-gates.json scratch-step2.json
python research/lattice-bridge-20261214/routeB_L1_crime.py prep2b scratch-step2b/prep.json step2-prep.json
python research/lattice-bridge-20261214/routeB_L1_crime.py launch2b scratch-step2b 13
python research/lattice-bridge-20261214/routeB_L1_crime.py gates2b scratch-gates2b.json
python research/lattice-bridge-20261214/routeB_L1_crime.py combine2b scratch-step2b scratch-gates2b.json scratch-step2.json scratch-gates.json scratch-step2b.json
```

For the manuscript alone: run `pdflatex -interaction=nonstopmode -halt-on-error paper.tex` twice in the manuscript directory. `VALIDATION.md` records the checks and `EVIDENCE-BLOBS.txt` identifies the archived source and receipts. No Zenodo action, new spectrum, or changes to the earlier paper were made here.

## Line endings

The receipts' recorded hashes, for example `verifier_sha256` in the replacement-chart JSON, are hashes of the files as
stored in Git, with LF line endings. On Windows, even `git archive` can apply the local end-of-line configuration.
To obtain the fingerprinted seed files with their canonical bytes, use:

```sh
git -c core.autocrlf=false -c core.eol=lf archive --format=zip -o v2w-seed.zip ff87d8e4 research/lattice-bridge-20261214/v2w_seed_tets.txt research/lattice-bridge-20261214/v2w_seed_vertices.txt
```

The extracted files match the receipt SHA-256 values. A copy converted to CRLF will not match.

## The V2w seed certificate

- **Registration:** `docs/research/lattice-routeB-V2w-seed-certificate-registration-2026-12-17.md` (`69f099e5`).
- **Results:** `docs/research/lattice-routeB-V2w-seed-certificate-2026-12-17.md` (`ff87d8e4`).
- **Files** in `research/lattice-bridge-20261214/`:
  - `v2w_seed_certificate.py`;
  - `v2w_seed_certificate.json` and `.log`;
  - `v2w_seed_tets.txt` and `v2w_seed_vertices.txt`, the hashed files. Their SHA-256 are in the JSON.

To replay, run `python research/lattice-bridge-20261214/v2w_seed_certificate.py`, which takes about 30 s and needs
python-flint. It rewrites the two hashed files; compare their SHA-256 with the receipt. This is geometry only.


## Version 2 records

The records come from `research/routeb-quadrature-note`, merged at `7b517690`:
- **The quadrature note:** `docs/research/lattice-routeB-V2w-quadrature-2026-12-19.md`, with its prototype and
  original receipts in `research/routeB-quadrature-20261219/`.
- **The independent replay:** `research/routeB-quadrature-20261219/replay/`.
- **The W4 split:** `docs/research/lattice-routeB-W4-split-registration-2026-12-19.md` and
  `docs/research/lattice-routeB-W4-split-results-2026-12-19.md`, with `research/routeB-quadrature-20261219/w4-split/`.

Replay, from the repository root:
```
python research/routeB-quadrature-20261219/replay/replay.py          # about a minute; the exact fields must be identical
python research/routeB-quadrature-20261219/replay/rule_identity.py   # the pinned rule against routeB_m2c
python research/routeB-quadrature-20261219/w4-split/w4_split.py OUT.json   # about three minutes
python research/routeB-quadrature-20261219/w4-split/w4_split_outward.py OUT.json   # the outward-rounding audit, same time
```
The binary64 diagnostics depend on the NumPy and SciPy versions; the exact fields and the W4 enclosures do not.
