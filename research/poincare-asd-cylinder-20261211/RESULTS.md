# The saved Poincare path follows the ASD direction on the scored samples

2026-12-11. The [frozen spec](SPEC.md) used 63 stored interior coordinates
from the alpha-to-theta path on the radius-one Berger Poincare quotient.
The driver kept only `kind=path` in `stage1_plane.json` at `204e7b14`.
It did not score an energy-landscape grid, a beta NEB band, or the endpoints.
No ODE, spectral solver, or original path generator was imported or run.

## What was checked

On the product cylinder with time component of the connection zero,
`F_4 = d tau wedge dA/dtau + F_A`. Thus ASD requires `dA/dtau = -star_Y F_A`.
The spatial orientation here is opposite to the volume of the ordered
left-invariant coframe, so the archived downward direction is ASD;
reversing that orientation calls it SD. In the diagonal plane the ASD
vector is `(2 sqrt(t)(b^2-a), 2 b(a-1)/sqrt(t))`. The driver computes it
from all nine left-invariant curvature components with the Berger Hodge
star, not from the path generator or the saved action.

The JSON has positions but not the physical time of each sample. We
estimated a tangent `T` from neighboring saved points and removed the
unknown speed by minimizing `||qT - B||` in the Berger metric, where
`B = -star_Y F_A`. We separately required positive `q`, since the wrong
direction can have zero perpendicular residual. This checks the *shape
and direction* of the path, not its original speed or the full timed ASD
equation. The samples were originally taken from an ASD ODE solution, so
this is a check of the saved trajectory and conventions, not a separate
existence result or an independent numerical solution.

## Scored interior

| Berger t | Max relative residual, five-point center (%) | Three-point on same center (%) | Three-point including shoulders (%) |
| ---: | ---: | ---: | ---: |
| 0.4 | 0.0292 | 0.4646 | 1.1697 |
| 0.4822 | 0.0389 | 0.3632 | 0.9675 |
| 0.6 | 0.0375 | 0.2483 | 0.6811 |
| 1 | 1.28e-13 | 9.52e-14 | 9.52e-14 |
| 1.5 | 0.0649 | 0.1916 | 0.5419 |
| 2 | 0.1372 | 0.3277 | 0.9266 |
| 2.1117 | 0.1534 | 0.3527 | 0.9957 |
| 2.5 | 0.2078 | 0.4274 | 1.1958 |
| 3 | 0.2713 | 0.5006 | 1.3768 |

All 27 primary scores passed the frozen 1% threshold and pointed forward.
The largest primary residual is at `t=3`, `(a,b)=(0.298584,0.436551)`:
absolute `0.00147752`, relative `0.271257%`. The coarser stencil also
pointed forward on all 45 scores, but reached `1.37680%` at the low-`a`
shoulder, `t=3`, `(a,b)=(0.172162,0.308412)`. Its largest residual on just
the common center samples was `0.500565%`. These comparisons expose
sampling sensitivity and do not enclose the residual between samples.
To score the original timed equation, the missing input is saved
`(tau,a,b)` samples (or a saved dense-output representation) in temporal
gauge. Time inferred from the same equation would not check the old clock.

Four planted tests passed. Substituting the round metric at all `t` and
reversing the orientation each killed its designated control. The
[receipt](receipt.json) contains all scored coordinates and residuals.

```powershell
python -B -m unittest test_asd_residual -v
python -B asd_residual.py --output replay.json
```

Receipt SHA-256:
`418927b7bd3a45736dd826f0909d1b0fade9d36a8dd9585762a6719cc9af97d5`.
