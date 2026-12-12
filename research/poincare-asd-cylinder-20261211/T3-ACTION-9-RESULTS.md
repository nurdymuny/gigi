# With all nine entries free, the t=3 action solve returned to the plane

2026-12-11. One minimization started from the original generic smoothstep
with the one prescribed off-plane nudge of peak kinetic norm `1e-3`.
All nine homogeneous entries could move (`5,030` free nodal values).
The exact endpoints and `M_00(0)=1/2` clock condition were the only fixed
values. The optimizer used kinetic and magnetic action, not the first-order
ASD equation, and it never projected onto the two-coordinate plane.

Seven accepted steps reduced the normalized action from
`1.482029177713097` to `1.1547005383792506`, the same stored binary64 value
as the two-coordinate run. The free gradient infinity norm was
`6.914e-13` (limit `5e-12`), with all fixed values intact. No lower action
was resolved. At matched physical times in the original frame:

| Diagnostic | Maximum sampled value | Time |
| --- | ---: | ---: |
| Distance to the two-coordinate plane | `3.291e-11` | `-2.61` |
| Distance to the saved planar path | `3.293e-11` | `-2.62` |

Distances use the Berger kinetic metric. The second did not fit a time
shift, a speed, or a color rotation. The first is a fixed-frame diagnostic,
not a gauge-invariant distance.

| Maximum timed ASD residual | Saved planar control | All nine entries | Frozen limit |
| --- | ---: | ---: | ---: |
| Absolute | `2.909e-10` | `2.909e-10` | `1e-9` |
| Relative, field norm at least `1e-5` | `3.106e-9` | `2.471e-7` | `1e-6` |

The pinned planar control reproduced its two maxima exactly without
another minimization. The nine-coordinate path passed both residual gates:
4,201 absolute samples and 1,886 eligible relative samples, zero misses.
The absolute maximum remained at the imposed finite-time flat endpoint
`tau=20`. The eligible relative maximum was at `tau=-7.6`, near the
field-norm cutoff; it was worse than the planar control but inside the
unchanged limit. The largest derivative jump at an element knot was
`6.341e-12` at `tau=0`. All derivatives came from the exported polynomials.

This tests one nudge, one finite interval, and the homogeneous nine-mode
space. It shows that the optimization recovered the planar path despite
allowing the extra directions. It does not establish that other seeds
return there, that the minimum is global, or that a larger field space
has no transverse instability.

The [spec](T3-ACTION-9-SPEC.md) was frozen first. All 14 tests passed;
dropping one magnetic curvature square killed the planar-restriction
control. No ASD integration, sweep, publishing, or push.

[Timed nine-coordinate path](action-t3-full/timed-path.csv) ·
[Chebyshev coefficients](action-t3-full/action-path.json) ·
[Per-point residuals](action-t3-full/residuals.csv) · [Receipt](action-t3-full/receipt.json)

Receipt SHA-256:
`7457c02eb84e2da6bfae83cea81a06e6f68ef48ed0234bb0f0ccd27350544ae8`.
