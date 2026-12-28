# Celestial spin memory: local numerical record

[Registration](../../docs/research/celestial-memory-registration-2026-12-28.md) |
[Results](../../docs/research/celestial-memory-results-2026-12-28.md) |
[Pre-run note](../../docs/papers/celestial-memory/memory-note.pdf)

The registration and note were pushed at c2ae48bc31ba2fc6a2e4602ecf4e6d0d55f9b4cf.
Both registered endpoints passed on the first study execution. The two
quadrature orders share a method and are not statistically independent.
All uncertainties in the tables are numerical comparisons, not confidence
intervals. The plotted readings are drawn from the CSVs, with no new solve.

## Replay from a full checkout

Use Python 3.12, NumPy, SciPy and a local GIGI binary supporting TRACK_MODE.
A.json and B.json pin the actual versions. B.json records the digest of the
existing native executable used here, not a claim of a bit-identical build
at the registration commit. To build the repo version use
`cargo build --release --bin gigi-stream`. The helper starts and stops
a local instance on a temporary store. Use an absent destination for search,
then that same folder for score and track. Do not overwrite archived rows.

```text
python -B scripts/celestial_memory.py search scratch-celestial
python -B scripts/celestial_memory.py score scratch-celestial
python -B scripts/celestial_memory.py track scratch-celestial --binary target/release/gigi-stream.exe
```

Omit the .exe suffix on Unix. Use the stated absolute tolerances rather
than byte identity across machines. The run used LF sources. To redraw
the archived plot, run `python -B scripts/celestial_memory_plot.py` with
Matplotlib (3.10.8 here).

## Files and conventions

- before-scoring.json pins the raw candidate and search tables before the
  formula was compared. The score step refuses changed inputs.
- search.csv lists each order and inner width. dc is the limiting G/U.
  minima.csv lists brackets, measured nu, reduced depth, both flanks and
  central-box removal control. The scan locates zeros of Z, not minima of
  the full kernel magnitude away from zero.
- zeros.csv groups by ratio and index. low and high are the extrema of
  six locations, not confidence limits. A.json gives the decision.
- angular.csv compares a unit-area soft test and oriented sharp circulation.
  The sign of this circulation reverses with orientation. In the packet
  table the unit magnetic coefficient is positive for the narrow profile.
- windows.csv compares tapered news, raw broad component and direct shear.
- planes.csv records both FFT grids. N is grid size, T is pulse width
  ratio. r = U = 0 flags non-window rows. raw mode disables the response
  (zero slots, not measured areas). full uses all-time areas. finite uses W.
  native_low/high are both principal sines from the native target cluster;
  lifted is the chart SVD, expected the continuum prediction. operator is
  the norm of the signed response-operator difference. B.json gives the
  decision, source and executable digests. No server binaries or telemetry
  are needed to read the tables.
