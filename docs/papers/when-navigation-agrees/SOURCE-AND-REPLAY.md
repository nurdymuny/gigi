# Source, evidence and manuscript reproduction

This standalone manuscript uses the completed three-study record, not new flights or new evaluations of the research algorithms. The evidence pin is `f2c15ca0ef352fc02fe11e90d18345ecd96bd5d6` on `research/icarus-nav-confidence`. [Pinned source directory](https://github.com/nurdymuny/gigi/tree/f2c15ca0ef352fc02fe11e90d18345ecd96bd5d6/docs/research/icarus-nav-confidence). `EVIDENCE-BLOBS.txt` enumerates every tracked source and evidence blob in that subtree at the pin. The original raw DataFlash logs remain local; their hashes, exported scientific channels and exact scoring observations are preserved in the public record. Do not confuse output replay with a new physical or SITL flight.

## Where the results came from

| Study | Registration before outcome | Result pin | Evidence directory under `docs/research/icarus-nav-confidence/` |
|---|---|---|---|
| I: confidence and GPS shared error | `3f77c10e`, amendments `1e2c63a6`, `ee527c20`, `93c8e476` (before collection) | `2d3ef4e7` | `evidence/` |
| II: independent geometry | `85b6894f` | `1106d1d5` | `independent-range/evidence/` |
| III: delay, anchors and frames | `2458945a` | `f2c15ca0` | `degraded-reference/evidence/` |

All tables derive from the `RESULTS.json` and individual CSV in the listed directories. Study I Figure 1 comes from `evidence/gps_bias-native.csv` (elapsed, error, residual, W2 and binary calls). Study III Figure 2 comes from `degraded-reference/evidence/nominal-combined.csv`, `gps_bias-frame_hidden.csv`, and `gps_bias-frame_audited.csv` at grid elapsed 17.2 s. The boxes are the recorded exact outward integer cm enclosures, drawn in metres; the report and SIM points shown come from those same CSV rows. The nominal-combined and the north-bias combined example calculations are in the corresponding CSVs at the same epoch. The pilot's concrete residual example comes from `evidence/gps_bias-native.csv` at 17.2 s; the independent-range example comes from `independent-range/evidence/gps_bias-honest.csv` and hidden comparison from `gps_bias-hidden_shared.csv` at that grid epoch. The controls and numbers of false or missing containment are in the Study III `RESULTS.json` checks and verdict counts, with exact row-level fields in the CSVs.

The simulator version and binary/default hashes are in each original `*-receipt.json`. The original native modules are `src/geometry/wasserstein.rs` at GIGI `ff87d8e484c922050f43a896e669f83d010c9db4` and `icarus-adapter/src/envelope.rs` at ICARUS `e4d81ee61dded78613cb583cac9e50948f2453d0`; their exact SHA256 hashes are in the original `evidence/source-pins.json` and the subsequent `prior-source-pins.json` receipts. The previous bridge, range witness and degraded witness are research adapters. See each study's `README.md` for the original independent scalar and native replay, along with recorded test output. Access to the pinned ICARUS checkout is necessary for rebuilding that particular native bridge; the public scalar check does not depend on it. The GIGI Rust module does not itself implement the new interval witnesses.

## Build the review manuscript (no research runner)

From this directory, with Python 3.12, Matplotlib 3.10.8 (the tested version), and a LaTeX installation with the shared `../dgstyle.tex` packages:

```sh
python make_artifacts.py
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
```

The script reads the three evidence SHA256 manifests and the corresponding archived JSON and CSVs. It checks hashes, recomputes only the tabulated counts from saved decision labels and true-error columns, checks the comparator ties and control totals, and draws two figures. It never calls the simulation, collection, bridge, experiment generators, or score runners. The output includes four row fragments and two PDF figures under `generated/`; these are part of the manuscript source. `paper.pdf` is the compiled review copy. Build scratch files should stay outside the repository. A fixed `SOURCE_DATE_EPOCH=1797724800` and `FORCE_SOURCE_DATE=1` were used for the review PDF. A manuscript rebuild is not a new research run.

The manuscript is not a Zenodo deposit or a claim of peer review. The house style, author details and links match the existing Davis Geometric papers. The prior literature and explicit scope are in `LITERATURE-REVIEW.md`.

## Interactive companion

Open [visualization.html](visualization.html) directly in a browser for the offline
teaching replay of all 3,795 archived scoring observations. The build and optional
browser regression check are documented in [companion/README.md](companion/README.md).
The companion imports the saved witness boxes and decision labels; it does not
run another simulation or calculate new witness outcomes.
