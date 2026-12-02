# The shape returns before its arrow does

Real laboratory footage of an oblate spheroid turning in viscous shear flow. All five above-camera clips at particle Reynolds number 0.02 from a pinned release were measured in archive order. This packet distinguishes the exact geometry, the tracked projection and its sampling limits, and the separate *Six Shapes* calculation.

## Results

| Run | Decoded frames | Valid silhouettes | Candidate returns | Passed, all winding -1 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 345 | 345 | 10 | 10 |
| 2 | 362 | 362 | 11 | 11 |
| 3 | 309 | 309 | 10 | 9 |
| 4 | 595 | 595 | 19 | 19 |
| 5 | 813 | 808 | 25 | 25 |

- The first accepted return runs from frame 20.96054 to 50.65681 (interpolated crossing points). Its closure chord is 0.002747 in normalized anisotropy; covariance trace changes 0.936% of the endpoint mean. Its winding is -1 and its lifted axis changes by -180 degrees. Continuing to frame 79.73408 yields winding -2 and restores the arrow. This is approximate recurrence of a **projected covariance descriptor**, not exact return of the body, its center, or its entire silhouette.
- Run 3 refused one candidate: chord 0.0401559 exceeded the fixed 0.04 endpoint gate. Run 5 had five rejected silhouette frames, no bridging. Successful loops' minimum uncertainty-adjusted segment clearance ranged from 0.09478 to 0.49034 versus the fixed 0.02 margin. All 74 passed every-other-frame and reversed-order controls. All 74 refused every-fourth-frame on maximum phase step. Reversal changes the winding sign but not its parity. The repeats are not 74 independent experimental replicates.
- The diagnostic plot compares runs 1 and 4. Run 4's observed relative eigengap ranges from 0.0897 to 0.3574 against 0.4702 to 0.5388 in run 1. This is changing projected elongation, not evidence that the rigid body deformed. Rotational advance varies with frame. Curvature in descriptor space agrees broadly at four- and eight-frame strides for these runs; the displayed sixteen-frame stress control can reverse its sign because the three sample points wrap around the path. It is not a physical reversal. Do not use these curves as estimates of surface, spatial or Yang-Mills curvature. The packet uses frame order, not a calibrated experimental clock.

## Why the loop test is rigorous and what it does not cover

For a real symmetric covariance matrix with entries `(a,b;b,c)`, its major-axis angle satisfies `2 angle = arg(a-c+2ib)` modulo `2 pi`. The eigengap is `abs(a-c+2ib)`. Dividing by the positive trace makes the observation dimensionless without changing the angle. The lift is the complex square root; on small patches off zero its two components are harmonic in the complex shape coordinate. Its sign after a loop is determined by winding parity, not the apparent direction of a single frame.

On the measured polygon, a perturbed segment differs from its baseline segment by a convex combination of its endpoint errors. It lies within the larger endpoint error of the baseline. Because the baseline segment clears zero by more than that amount, the straight homotopy from baseline to the perturbed polygon avoids zero. Thus the polygon's winding is stable **within the stated vertex-error model**, including the closing chord. The used error is observed segmentation-threshold spread with a fixed margin, not a calibrated confidence interval or a bound on all optical errors. No finite samples here prove a bound on what happened between frames. No holomorphic time evolution, three-dimensional reconstruction, gauge-field dynamics, or quantitative model fit is claimed.

## Replay

With Python, NumPy, SciPy, Matplotlib, Pillow, and FFmpeg/FFprobe on PATH, place the [five pinned above-camera AVIs](https://huggingface.co/datasets/ddg93/LeRing_JFM_experiments/tree/95e8b244330ed81db4b37be5c242706c6f2ea080/ELL_r06/experiments/Rep_0p02/above) here as `run-1.avi` through `run-5.avi`. The analyzer refuses wrong source bytes.

```text
python -m unittest test_audit -v
python audit.py
python figures.py
python verify_receipt.py
```

See `results.json` for individual loop receipts, `measured-1.csv` through `measured-5.csv` for frame measures, `verification.json` for hashes and the direct eigensolver check, and `MODEL_BRIDGE.md` for the separate exact result including breathing and tilt. The baseline gate initially failed before the implementation was present; the hidden-gap curvature case separately failed against the naive implementation before being fixed. No GIGI engine, production service, or model code was changed.

Source: Di Giusto, Bergougnoux & Guazzelli (2025), [Orientation of flat bodies of revolution in shear flows at low Reynolds number](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/orientation-of-flat-bodies-of-revolution-in-shear-flows-at-low-reynolds-number/B66C5D71373A2DF5199B3AA399AE78C7); [camera data under CC BY 4.0](https://huggingface.co/datasets/ddg93/LeRing_JFM_experiments). Images in the packet are decoded views with added analytical overlays.
