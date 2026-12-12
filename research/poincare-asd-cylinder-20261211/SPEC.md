# Saved-path ASD cylinder check

Frozen locally on 2026-12-11 before extracting path coordinates or scoring.
Use only `kind=path` rows in the existing Stage 1 plane JSON at commit
`204e7b14`. It was built with seven interior samples per Berger parameter;
the writer retained `(t,a,b)` but discarded the integration time. The
P0.4 flow receipt likewise retained endpoints and action, not a time series.
Do not substitute the alpha-to-beta NEB band, an energy grid, an ODE right
hand side for a measured tangent, or any newly integrated trajectory.

## Orientation and residual

Use `A = M_ia theta^i e_a`, `[e_a,e_b] = 2 eps_abc e_c`,
`g_t = diag(t,1,1)` in the left-invariant coframe, radius 1, and the product
cylinder in temporal gauge. Evaluate spatial curvature without importing
the path generator: in cyclic `(k,i,j)`, `F_ij = 2(M_i cross M_j - M_k)`.
Choose the orientation on the spatial slice opposite to `theta^1 theta^2
theta^3` so that the archived descending alpha-to-theta path is ASD in
the `d tau`-first product orientation. Then `B = -star_Y F_A` has coordinate
row `B_k = sqrt(g_kk) F_ij / sqrt(g_ii g_jj)`. With the opposite orientation
the same forward path is SD. State the convention; do not infer orientation
from the action or fit a sign from the sample scores.

In the archived diagonal plane `M=diag(a,b,b)`, use the metric norm
`||(v_a,v_b)||^2 = v_a^2/t + 2 v_b^2`. Orient the curve by decreasing `a`,
require `a,b` strictly decreasing with `0<a,b<1`, and set `s=-a` and
`T=dM/ds=diag(-1,-db/da,-db/da)`. Obtain `db/da` from saved coordinates,
via the derivative of a local polynomial at the central sample. At each
point compute `q=<T,B>/||T||^2` and the full orthonormal-coframe residual
`R=qT-B`, with relative score `||R||/||B||`. Refuse a vanishing field
(`||B||<=1e-12`), retain the speed sign separately, and report absolute
and relative residuals. A reverse flow has the same transverse error but
fails the positive-speed requirement. This is the locally best residual
over speeds, not a residual at the original archived physical time.

## Samples and decision

- Scores at exactly the nine saved parameters `0.40, 0.4822, 0.60, 1,
  1.5, 2, 2.1117, 2.5, 3`, seven points each. Sort by decreasing `a`.
- Primary: centered five-point interpolation at sorted indices 2, 3, 4
  (zero-based). Report all 27 scores and per-parameter maxima. Require
  positive `q` and relative error at most 0.01 at each of these observations
  for qualitative ASD-direction agreement on the central samples only.
  This is a numerical threshold, not an interpolation-error certificate.
- Sensitivity: centered three-point interpolation at indices 1, 2, 3, 4,
  5. Report all 45 scores, including the two additional shoulder samples,
  and the change in score where both stencils apply. Do not retune the
  score, interpolate in physical time, or extrapolate to the flat ends.
- Before scoring, test nonuniform-node polynomial differentiation, the
  round analytic flow with its known speed and its reversal, independently
  planted anisotropic curvature/metric values, a nonzero misalignment on
  the anisotropic diagonal, and refusal of wrong/incomplete samples.

Pinned SHA-256:

- `stage1_plane.json`: `23d167599945b6ad8b179eb173073925822630fdc7d93a4a52781b2c1cb2948f`
- `stage1.py`: `ba18cc6cda80af8befa831ebf9d743375bfe4e5a8449fde859f09dd6caf44bf8`
- `p04_flow.py`: `842ba3a77d2dcbf7e8ae71736a06287b9714bbaa93b1a6ef58d93703482f7b4f`
- `p04_flow.json`: `15f669ba36abb3548333492303e2ca467aeb4fb9b03196b4f20937a2f751ed28`

No invocation or import of the original generators, new solver, physical
time reconstruction, continuum certification, or publication.
