# Timed ASD replay at t=3: path reproduced, residual gates missed

2026-12-11. One DOP853 solve on the Stage 1 alpha-to-theta path at `t=3`,
with the original seed, tolerance and terminal event. The seven archived
arc-length coordinates replayed to a maximum component difference of
`4.075e-14` (limit `1e-10`). The time series runs from `tau=0` to
`tau=20.72369652867019`, where the event fires at `b=1e-6`. This is the
finite archived-run interval, not the entire infinite-time orbit.

The driver differentiated the **read-back dense polynomial coefficients**
and independently evaluated `B = -star_Y F_A`. It scored the full
`R = dM/dtau - B` without fitting a speed. There were 4,576 evaluations:
4,001 uniform physical-time points plus three interior and two boundary
evaluations per segment (including both sides of shared knots). The 115
segments reproduced SciPy's values at all 4,001 times exactly. The last
polynomial's step was `0.459988` but only its first `0.0661834` was valid
after clipping at the terminal event; differentiation used the original step.

| Frozen diagnostic | Observed maximum | Limit | Outcome |
| --- | ---: | ---: | --- |
| Absolute residual | `1.900569e-9` | `1e-9` | Miss: 12 evaluations, all in segment 28 (zero-based) |
| Relative residual where `||B|| >= 1e-5` | `4.536544e-6` | `1e-6` | Miss: 62 of 4,005 evaluations, in segments 2 and 3 |

The absolute maximum is mid-path at `tau=8.211765`, where `||B||=0.401069`
and the relative error is `4.739e-9`. The gated relative maximum occurs
near alpha at `tau=1.279688`, where `||B||=1.1492e-5` and the absolute
residual is `5.214e-11`. The ungated relative maximum is `4.982e-6`.
The biggest one-sided derivative jump at a knot is `1.696e-16` in the
same Berger norm. A post-run check expanded the saved alternating
representation into ordinary polynomial coefficients and differentiated
those. It agreed with the saved derivatives to `1.11e-16`. It used no
new solve and did not change the gates or scores.

The miss concerns the numerical interpolant at the original tolerances,
not existence or orientation of the underlying ASD path. No tighter
solve or second `t` was run. The tests passed (six); substituting the
clipped duration for the original step failed the designated control.

[Frozen spec](TIMED-T3-SPEC.md) · [Timed coordinates](timed-t3/timed-path.csv) ·
[Dense coefficients](timed-t3/dense-interpolant.json) ·
[All residuals](timed-t3/residuals.csv) · [Receipt](timed-t3/receipt.json)

Receipt SHA-256:
`379f0667e526c7a86d7889e1921fa5dad23ca44ab3161e898d18b57bae0a8a9c`.
