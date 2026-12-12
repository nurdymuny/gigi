# The tighter t=3 replay passed both timed ASD residual gates

2026-12-11. One new DOP853 integration at `rtol=3e-14, atol=3e-16`;
the original was `rtol=1e-12, atol=1e-14`. The seed, radius-one Berger
metric, temporal gauge, RHS and terminal event were unchanged. The
[original run](TIMED-T3-RESULTS.md) remained the control: read-back and
re-scoring reproduced its sample counts, maxima and two misses exactly,
without integrating it again.

| Diagnostic | Original maximum | Tighter maximum | Frozen limit | Improvement |
| --- | ---: | ---: | ---: | ---: |
| Absolute residual | 1.900569e-9 | 7.339857e-11 | 1e-9 | 25.89x |
| Relative, field norm at least 1e-5 | 4.536544e-6 | 3.366256e-7 | 1e-6 | 13.48x |

Both gates passed with zero misses. The tighter interpolant had 176
segments versus 115 for the original. It was scored at 4,881 evaluations,
including 4,001 uniform physical-time points and both sides of interior
knots, with 4,295 eligible for the relative gate. The largest ungated
relative residual was `5.138225e-7`; the largest knot derivative jump was
`1.696e-16`. The absolute maximum was at `tau=6.978705` and the gated
relative maximum at `tau=1.233060`. All scores used the derivative of
the saved dense coefficients, with no fitted speed.

The replay matched the seven archived arc-length coordinates within
`2.027e-11`, under the `1e-10` provenance gate. The exported interpolant
matched SciPy's 4,001 sampled values exactly, and the time series CSV
round-tripped exactly. On 4,001 matched physical times through the earlier
stop, the two residual comparisons give the same ordering (absolute
`1.900569e-9` vs `7.339857e-11`; relative `4.536547e-6` vs `3.366256e-7`).
The largest matched-time coordinate difference was `2.320e-8`, without
any time shift or fit. The sampled residual gates are not interval bounds
or evidence about independently constructed trajectories.

The [spec](TIMED-T3-TIGHT-SPEC.md) was frozen first. Eight tests passed;
substitution of the original tolerances failed the new solver-configuration
control. There was one new solve, no sweep and no publication.

[Timed coordinates](timed-t3-tight/timed-path.csv) ·
[Dense coefficients](timed-t3-tight/dense-interpolant.json) ·
[Per-point residuals](timed-t3-tight/residuals.csv) · [Receipt](timed-t3-tight/receipt.json)

Receipt SHA-256:
`1a4b440ee2ee896712d371e0f27c1897e926fcc02173ca0eea6811aa1c6b2d9b`.
