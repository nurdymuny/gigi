# Does the measured shape return with its axis reversed?

## Question and fixed source

Measure a projected silhouette as it moves, then ask whether an oriented major axis can follow a nearly repeated projected shape without changing sign. Separate this from material rotation, 3D orientation, field dynamics, and from any claim that a time trace is holomorphic.

Source: Di Giusto, Bergougnoux and Guazzelli, *Orientation of flat bodies of revolution in shear flows at low Reynolds number*, JFM 1017 (2025), A41. Public [experimental recordings](https://huggingface.co/datasets/ddg93/LeRing_JFM_experiments), CC BY 4.0, snapshot `95e8b244330ed81db4b37be5c242706c6f2ea080`. Analyze all five `ELL_r06/experiments/Rep_0p02/above/outpy_9_{1..5}.avi` files (laboratory camera recordings, not synthetic training images). Pin file bytes to repository LFS SHA-256. Treat paired side view as out of scope unless frame alignment and camera geometry are validated. Use native frame order; seconds, if shown, are AVI playback time only, not a calibrated acquisition clock.

## Measurement and certificate

1. Decode each frame in file order. Use the centered second moments of the connected silhouette in camera coordinates (up is positive). For covariance entries `a,b,c` form `w=(a-c+2i*b)/(a+c)`. Its magnitude is the relative eigengap; its argument is twice the axis angle. A circle has no distinguished long axis. Area and covariance trace remain separate; do not call equal anisotropy identical silhouettes.
2. Frozen from the run 1 contact sheet, before numerical winding results: grayscale thresholds 75, 100 (baseline), 125 of 255; largest four-connected foreground component and fill its holes. Require at least 80 pixels, at most 65% of the frame, at least 95% of foreground in the component (before filling holes), and no filled pixel within two pixels of the border. If any threshold fails, interrupt the trace. Never bridge missing frames. Record all five trials and all interrupted intervals.
3. Candidate recurrences are consecutive same-direction crossings of the positive real ray, determined from the baseline polygon (skips of intervening opposite crossings are not allowed). Require the two interpolated endpoints to differ in normalized anisotropy by at most 0.04 and in covariance trace by at most 10% relative to their mean. Close explicitly by their short chord; inspect and report its length. This tests recurrence of a second-moment descriptor, not exact return of the physical body.
4. Each candidate needs an unambiguous axis: each segment, including the chord, must stay outside the origin by more than the maximum threshold-ensemble variation at its endpoints plus a fixed 0.02 dimensionless margin. Additionally refuse baseline phase steps of 60 degrees or more. These gates certify stability for the stated polygon error model, not that the threshold envelope covers every optical error or that real motion cannot turn between frames.
5. Count winding by summed signed edge angles and cross-check with independent ray crossing count. Odd winding flips the lift. Carry the square root continuously, without assuming a measured time path is holomorphic. Broken and near-round paths return a refusal, not zero winding.
6. Keep turning rate and curvature distinct. Use signed turn per arclength via a three-point circumcircle on the path in normalized second-moment space, with explicit stride and sensitivity. Refuse tiny chords. This is not the curvature of the particle boundary, a field, or physical space.

## Gates

- Exact controls: positive and negative one-turn, double turn, offset no-winding loop, translation/scale invariance in pixel measurement, and the breathing/round refusal. Independently count winding; do not infer it from endpoint agreement or an apparent arrow reversal.
- Deliberate failures: deleted frame, origin-crossing edge, large phase step, uncertainty tube reaching zero, and a false recurrence with incompatible endpoint trace.
- Real-data check: all five source trials, original laboratory images with the measured contour/axis, full diagnostic traces, measured recurrence selection (or explicit no-go), and time-order and stride controls. No intervention to force a positive result.
- A positive result establishes sign reversal on a measured projected loop after explicit closure, plus its mathematical lift. It does not establish a holomorphic physical evolution law, Yang-Mills correspondence, or a calibrated between-frame dynamics claim. Do not use or change GIGI production unless it adds a separately verified measurement.
