# Fragment-explanation first gates: review packet

Bee Rosa Davis · 7 December 2026

Source workbench commit: `dba93f6`, branch `feat/fragment-explanation`, in the
local `voracity-casmi26` repository. These files make the new implementation and
receipts accessible alongside GIGI's research notes. They are not changes to
GIGI's native engine or a standalone redistribution of the CASMI assets.

- `source_snapshot/`: exact first-gate modules, runners, controls and tests;
- `f0-parity.json`: complete baseline replay;
- `rejected-loader-audit.json`: preserved initial spectrum-selection failure;
- `f1-census.json`: label-blind graph sample and eligibility refusals;
- `f1-graphs/`: all 200 graph receipts, each with three penalties and every method;
- `f1-summary.json`, `audit.json`: continuation gate and independently replayed checks;
- `implementation-freeze.json`: source/input/census hashes and numerical versions;
- `controls/`: 27 source diffs, executed assertion failures, intact/restored results;
- `full-tests.txt`: all 113 workbench tests passing;
- `REPRODUCTION.md`: commands, dependencies, protected inputs and remaining work;
- `THIRD_PARTY_NOTICES.md`: original asset attribution and redistribution boundaries.

The code snapshot is a review export from the workbench. The runners depend on
its existing `scripts/build_rank_features.py` loader and authorized upstream
assets. Follow the reproduction instructions inside that workbench; do not treat
this snapshot alone as a self-contained molecular dataset. Standard-library and
SciPy assignment code can be inspected independently of those assets.

No raw spectra, pretrained weights, fingerprints, candidate mass tables or
derived full explanation graphs are included. Those remain in the original
local cache. The fresh validation/test reservation remains sealed.

The older sibling `fragment-explanation-spec-20261207` is the original design
audit. Its tiny absolute-penalty algebra receipt remains historical; the new
peak-relative fixture and actual removal campaign are recorded here.
