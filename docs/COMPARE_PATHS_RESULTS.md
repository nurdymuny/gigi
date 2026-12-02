# COMPARE_PATHS worked example: what the projection missed

The two strokes come from the same camera recording in [Madeo, Wagner and
Peres, Gesture Phase Segmentation](https://doi.org/10.24432/C5Z32C), UCI Machine
Learning Repository (CC BY 4.0). The application copies the original right-hand
coordinates and acquisition timestamps into GIGI. It does not fit a frame,
simulate a gesture, or reconstruct an unmeasured trajectory. Source units are
kept as published. Data row numbers below are zero-based, excluding the header.

| Native GQL comparison | Source rows, inclusive | Observed duration (ticks) | Polyline distance bounds | Verdict at tolerance 2 |
| --- | --- | --- | --- | --- |
| Close strokes, XYZ | 234-283 vs 890-903 | 1632 vs 433 | [0.62275471, 0.62275471] | within tolerance |
| Two other strokes, XYZ | 641-671 vs 890-903 | 1028 vs 433 | [3.22788626, 3.81016849] | different |
| Same pair, XZ only | 641-671 vs 890-903 | 1028 vs 433 | [1.41352485, 1.60835881] | within tolerance |

Bounds are rounded for display. On the middle row, even the larger *endpoint*
distance is only 1.61171748. The full-XYZ alignment witness reaches its upper
bound at source rows **655** and **897**. Their Y coordinates are 1.832968 and
5.587366 respectively. Those are matched points in a monotone alignment, not
simultaneous observations. The lower bound, not the witness alone, rules out
every monotone polyline alignment under the stated tolerance.

![Recorded strokes in the XZ projection and the individual Y time traces. Dots mark the full-XYZ witness pair.](evidence/compare-paths/c3-strokes.svg)

The full-dimensional query is:

```sql
COMPARE_PATHS hidden_axis TO short ON (rhx, rhy, rhz) ALONG timestamp
  CHART c3_camera_xyz UNIT source_coordinate CLOCK_UNIT source_tick
  TOLERANCE 2 MAX_GAP 100;
```

The actual trace crossing the acquisition break, rows 469-473, is refused:
`clock gap between 5359969 and 5400005 (approximately 40036) exceeds MAX_GAP 100`.
The verb does not bridge that interval or claim which route was taken there.

## Reproduce

The probe downloads the original ZIP when it is not already cached. It checks
the archive hash, starts a scratch GIGI process on 127.0.0.1, creates the four
bundles, and captures every GQL request and response. An independent breadth-first
threshold search over exact squared distances checks the engine's minimax result.
It also checks every matched sample against the original data and the reported
distance interval against the stored coordinates. Nothing is sent to production.

```powershell
cargo build --release --locked --bin gigi-stream
$scratch = Join-Path $env:TEMP 'compare-paths-example'
New-Item $scratch -ItemType Directory -Force
python e2e/probes/compare_paths_gesture.py --binary target/release/gigi-stream.exe --archive "$scratch/gesture-phase.zip" --output "$scratch/replay" --plot
python scripts/compare_paths_mutations.py --output "$scratch/mutants"
```

Use Python with NumPy and SciPy for the existing scratch-engine harness, and
Matplotlib for the optional figure. Keep the archive and output directories
outside the checkout when producing a gate receipt. The plot is adapted from
the cited CC BY 4.0 dataset; no source archive is bundled here.

These are selected descriptive examples, not a classifier, validation of the
sensor, or a conclusion about how often people take the same path.
