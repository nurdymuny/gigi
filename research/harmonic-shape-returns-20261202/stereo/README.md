# Two views, one unanswered 3D return

**Result: unresolved.** The 2D winding is still measured and valid under the prior audit. The archived clips do not clear the specified whole-pair synchronization and reconstruction gates. This is not evidence of a 3D reversal, and it is not evidence against one. Nothing was staged to make a favorable 3D example.

## Synchronization

[Di Giusto, Bergougnoux & Guazzelli (2025), §2.2 and Fig. 2](https://doi.org/10.1017/jfm.2025.10421) state that a light signal synchronized the two cameras at the start of capture, at 7.5 fps; the cameras observe the flow-gradient and flow-vorticity planes. The deposited videos are processed clips. Their container clocks are regular, starting at zero, but are not the raw camera trigger records. We verified the pixel signal independently before attempting to assign 3D parity.

| Run | Above frames | Side frames | Timing decision | Previously accepted 2D returns held from 3D |
| --- | ---: | ---: | --- | ---: |
| 1 | 345 | 345 | Zero lag wins but last-third margin too small | 10 |
| 2 | 362 | 358 | Frame map absent; counts differ | 11 |
| 3 | 309 | 301 | Frame map absent; counts differ | 9 |
| 4 | 595 | 586 | Frame map absent; counts differ | 19 |
| 5 | 813 | 808 | Frame map absent; counts differ | 25 |

Run 1's zero-lag correlation is 0.98878 over the whole file and 0.98921, 0.99649, 0.98426 across the three thirds. Zero lag is best in each; its advantages over the runner-up are 0.02885, 0.02650, **0.01213** in the thirds. The frozen requirement is at least 0.015 in each. This does not establish a dropped frame, lag, or clock drift; it means the archive did not rule out the alternatives at the specified margin. The first-third rerun was a **local diagnostic**, not a replacement gate: the combined first two projected returns lie in that third, and all four local lag score checks favor zero with margins exceeding 0.023. No capture-level sub-frame synchronization is claimed.

## What the picture shows, and why it is not a verdict

`stereo-turn.png` is a diagnostic geometric lift from both measured silhouettes, not a physical trajectory certificate. The arrows indicate the projected 3D symmetry normal (the **minor** axis of an oblate silhouette, a quarter-turn from the previous study's projected major axis). Mint outlines are extracted contours. The gold arrow is not a marked particle pole. Global reflection/sign conventions do not affect the line return test.

| Same previously selected interval | Projected turn count | 3D line endpoint gap in one diagnostic fit | Why it is not a 3D result |
| --- | ---: | ---: | --- |
| Frame 20.961 to 50.657 | -1 | 10.91 degrees | View residual reaches 0.1585 versus 0.10; closure also lies between the fixed 10 and 15 degree thresholds |
| Frame 50.657 to 79.734 | -1 | 32.02 degrees | Open in nominal fit, but octant stress permits odd or open; the nominal fit cannot settle the sign |
| Frame 20.961 to 79.734 | -2 | 29.68 degrees | Residual again exceeds the gate and variants disagree |

Using the fitted angle alone would conflate two different events: seeing the same silhouette direction again, and returning to the same line in physical space. A genuinely closed 3D line loop whose projection is defined throughout has the same parity as its projected loop. The proof is to project its continuous lifted vector and normalize it: the projected lift ends with exactly the same sign change. Thus an odd observed projection can be an odd 3D return, or it can be the projection of a **nonclosing 3D path**. The two-frame endpoint confusion is why the report plots the whole sequence.

The stereo fit uses an orthographic spheroid approximation and independently estimated second moments; threshold/aspect/octant variants are a sensitivity check, not an exhaustive interval certificate for optical distortion. A verified per-frame map (including any crop/drop indices), plus calibrated camera geometry or the authors' 3D axis trace matched to these exact exports, would let us repeat the test without guessing. For no-go rows no count mismatch was patched by truncating or shifting a clip.

## Reproduce

Use the adjacent 2D packet and the [pinned side-camera clips](https://huggingface.co/datasets/ddg93/LeRing_JFM_experiments/tree/95e8b244330ed81db4b37be5c242706c6f2ea080/ELL_r06/experiments/Rep_0p02/side), named `side-1.avi` to `side-5.avi`. Use the same Python/FFmpeg dependencies. Camera footage is CC BY 4.0 from the authors' archive; added contours and vectors are from this audit.

```text
python -m unittest test_stereo -v
python paired.py
python figures_stereo.py
python verify_stereo.py
```

`stereo-results.json` retains all 74 projected windows, all five file checks and clock metadata, lag margins, and the separate diagnostic fits and sensitivity trials. No GIGI engine changes, commit or deployment.
