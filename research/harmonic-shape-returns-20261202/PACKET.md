# Evidence packet: harmonic shape returns

Companion to [The shape comes back before the arrow does](../../docs/research/the-shape-comes-back-2026-12-02.md).
Both experiments use the public archive of Di Giusto, Bergougnoux and
Guazzelli (CC BY 4.0), [JFM 1017 A41](https://doi.org/10.1017/jfm.2025.10421).
Only the derived data, plots, source hashes and small replay tools are kept
here. The raw AVIs are fetched from the pinned source for replay.

| Reading | Specification | Result and replay | Output and verification |
| --- | --- | --- | --- |
| Above camera | [2D spec](SPEC.md) | [74 of 75 candidate descriptor returns passed](README.md) | [Per-return JSON](results.json), frame CSVs for [1](measured-1.csv), [2](measured-2.csv), [3](measured-3.csv), [4](measured-4.csv), [5](measured-5.csv); [receipt](verification.json) |
| Paired cameras | [Stereo spec](stereo/SPEC.md) | [No 3D verdict; all 74 windows held](stereo/README.md) | [Clock, shape blocks and fit outcomes](stereo/stereo-results.json); [extracted observations for run 1](stereo/pair-1-observations.npz); [receipt](stereo/verification.json) |
| Exact model | [Normal slice in Six Shapes](MODEL_BRIDGE.md) | Proof of the displaced round point and the parity controls, separate from the lab experiment | [Focused controls](test_audit.py) |

Figures: [the two projected returns](shape-loop.png), [animation](two-returns.gif),
[motion and descriptor-space curvature](motion-and-curvature.png),
[the camera clock check](stereo/stereo-clock.png), and
[diagnostic (not accepted) spatial trajectory](stereo/stereo-turn.png).

The two verification receipts describe procedural replay and file integrity,
not confirmation of the 3D hypothesis. The camera figures are derivatives of
the archive with contours and fitted arrows added.

The matrix named q in the preserved model receipt is the scaled matrix p = gq
in the paper's notation. The note follows the paper's notation.

## Observer follow-ups

- [Same motion, moved observer](observer/README.md): an exact projection
  control and a coordinate relabelling check on the recorded 2D trace.
  The experimental 3D verdict remains unresolved.
- [Independent recorded rotation](tum-rgbd-candidate/README.md): timestamp
  coverage and turn diagnostics from TUM's motion-capture reference.
- [A component zero versus an unresolved axis](zero-control/README.md):
  the measured TUM pose drives rendered views; a planted head-on view is
  the exact zero control. Not a reconstruction of the original experiment.
