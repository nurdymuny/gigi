# E0.2: the sector-12 instability locus

Bee Rosa Davis · 7 December 2026 · Result for Stage E0.2 of the enlarged-slow-space registration
([`poincare-enlarged-slow-space-prereg-2026-12-07.md`](poincare-enlarged-slow-space-prereg-2026-12-07.md)).

Scripts and receipts (`research/poincare-small-volume-20261206/`):
- `e02_locus.py` and `e02_locus.json`: the ray survey;
- `e02_summarize.py` and `e02_summary.json`: the summary;
- `e02_certify.py` and `e02_certify.json`: the certified balls.

## Definition

$\Sigma_t$ is the set of $M$ in the nine-dimensional homogeneous family where the lowest eigenvalue of the **slice
Hessian** in sector 12 is zero. The slice Hessian is $H=A-GG^*$ compressed to $\ker G^*$, the directions orthogonal to
the gauge orbit. Past $\Sigma_t$ the Yang–Mills energy bends downward in a gauge-invariant sector-12 direction, and the
nine-mode picture ends.

## Method

- **Upper bounds (computed, floating point).** From each base point, march along 168 unit Frobenius directions: 8
  named and 160 random, the same random set for every base and $t$. Record the first radius where the slice
  minimum reaches zero, bracketed on a $0.1$ grid and refined by Brent's method, up to $r=6$.
  - **Base points:** $\theta$, $\alpha$, and three points along the $\alpha\to\theta$ instanton, at every grid $t$.
  - The smallest radius found is an upper bound on the distance from the base to $\Sigma_t$. A sampled direction
    can only overestimate it.
  - **Check:** at $t=1$ along $+\mathbb 1$ from $\theta$ the survey finds $5.6685$, which is
    $\tfrac{36}{11}\sqrt3$ to $10^{-9}$, as Theorem 1 of E0.1 requires.
- **Lower bounds (certified).**
  - **Statement.** No point of $\Sigma_t$ lies within a Frobenius ball of radius $R$ around $\theta$, or around
    $\alpha$, in all nine directions. Colour images follow by symmetry.
  - **Proof.** The Feynman operator $A$ is exactly quadratic in $M$, so
    $\lambda_{\min}(A)\ge\lambda_{\min}(A_0)-R\sqrt{\sum\|C_k\|^2}-R^2\lambda_{\max}(N)$, with ball-arithmetic
    assembly and an Ostrowski enclosure of $\lambda_{\min}(A_0)$. On $\ker G^*$ the slice Hessian equals $A$, so
    $A>0$ forces the slice Hessian $>0$.
  - The norm reductions are padded floating point, as in the earlier tube certificate, not end-to-end directed
    rounding.

## Results

Distance to $\Sigma_t$ in Frobenius norm: upper bounds from the survey, and certified lower bounds:

| $t$ | $\theta$ | path (near $\theta$) | path (middle) | path (near $\alpha$) | $\alpha$ | certified ball, $\theta$ | certified ball, $\alpha$ |
|---|---|---|---|---|---|---|---|
| 0.4 | 4.45 | 4.41 | 4.26 | 3.97 | 3.51 | 0.466 | 0.291 |
| 0.4822 | 4.53 | 4.48 | 4.32 | 4.06 | 3.60 | 0.522 | 0.325 |
| 0.6 | 4.63 | 4.55 | 4.39 | 4.15 | 3.71 | 0.585 | 0.362 |
| 1 | 4.81 | 4.57 | 4.37 | 4.21 | 3.94 | 0.704 | 0.434 |
| 1.5 | 4.42 | 4.23 | 4.05 | 3.90 | 3.70 | 0.602 | 0.375 |
| 2 | 4.13 | 3.97 | 3.80 | 3.66 | 3.55 | 0.530 | 0.334 |
| 2.1117 | 4.07 | 3.92 | 3.75 | 3.62 | 3.51 | 0.517 | 0.326 |
| 2.5 | 3.88 | 3.75 | 3.59 | 3.47 | 3.31 | 0.470 | 0.303 |
| 3 | 3.68 | 3.56 | 3.42 | 3.30 | 3.10 | 0.399 | 0.257 |

**The pattern.**
- The locus is closer to $\alpha$ than to $\theta$, by about $0.6$–$0.9$, and the distance falls steadily along the
  instanton from $\theta$ to $\alpha$.
- It is farthest at the round sphere and closer at both squashings. At $t=3$ it is $3.68$ from $\theta$ and $3.10$
  from $\alpha$.

**Which direction is nearest.**
- **From $\theta$:**
  - for $t\ge1$, along $+\operatorname{diag}(1,0,0)$, the Berger axis;
  - for $t<1$, a random direction does slightly better than any named one, so the nearest point there is off the
    symmetric axes.
- **From $\alpha$:**
  - for $t\le2$, straight on along $+\mathbb 1$, further out along the valley;
  - for $t\ge2.1117$, a random direction again.

**Sector 12 goes first.** On 32 rays from each of $\theta$ and $\alpha$ at every $t$, I also tracked sectors 20 and
24.
- On every one of those rays that reaches any instability within $r=6$ (482 rays in total), sector 12 goes unstable
  first.
- The other 94 checked rays reach no instability within $r=6$ in any of the three sectors.

So within this range $\Sigma_t$ is the first instability. Not every direction meets it within $r=6$: 141–162 of the
168 rays from each base do.

**Gauge.** The Feynman operator reaches zero first, by at most $0.36$ in radius. That is the expected ordering, since
the slice Hessian is the Feynman operator compressed to a subspace. It is why certifying $A>0$ is conservative.

**The gap between the bounds.** The certified radii, $0.26$–$0.70$, are an order of magnitude below the survey's
$3.1$–$4.8$. As with the earlier tube certificate, the gap comes from first-order norm bounds. Closing it needs
bounds that are second order in the displacement. That is the same tool Amendment A1.2 needs.

## What it means for the enlarged study

The nine-mode ground state at $\theta$ holds 99.9% of its weight within $3.72\sqrt G$, with $G=120g^2$. Setting that
equal to the computed distance to $\Sigma_t$ gives
$$
G_\Sigma(t)\approx\big(d_\theta(t)/3.72\big)^2,
$$
which runs from about $0.98$ at $t=3$ to $1.67$ at $t=1$. That is where the soft multiplet becomes dynamically
relevant to the $\theta$ well. At these values the tunnelling action $8\pi^2/G$ is about $47$–$80$, and it is lower
from the $\alpha$ side. So E2's coupling grid $G\in\{1,2,5,10\}$ starts just where the soft multiplet enters. This is
a scale estimate from harmonic widths and sampled distances, not a validity certificate. Validity still requires
$\rho_E>1.3$, from E1.

## Not claimed

- That the sampled minima are the true distances. They are upper bounds, from 168 directions in nine dimensions.
- Anything beyond $r=6$, or in sectors other than 12, 20 and 24.
- That $\Sigma_t$ is a smooth hypersurface. Rays give first crossings only.
