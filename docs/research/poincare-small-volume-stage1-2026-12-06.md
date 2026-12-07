# Small-volume Yang–Mills on the Berger–Poincaré sphere: Stage 1, first evaluation

Bee Rosa Davis · 6 December 2026 · Results under the frozen registration
([`poincare-small-volume-prereg-2026-12-06.md`](poincare-small-volume-prereg-2026-12-06.md), frozen in d2f7e74
before any of this ran). Scripts and receipts: `research/poincare-small-volume-20261206/stage1*`.

**Status.**
- C1 and C2 pass.
- $V_1$ is computed on the instanton plane at every grid $t$, with uncertainties.
- C3 is not done.
- The off-plane directions are now evaluated too (second derivatives, checked at finite distance).
- $\rho>1.3$ is certified on a tube around the plane.

Every $V_1$ value here is **computed, not certified**, as registered.

## What I computed

$$V_1(M)-V_1(\theta)=\tfrac12\sum_{j\ge12}m_0(j)\Big[\operatorname{tr}\sqrt{(H+GG^*)_j}-\operatorname{tr}\sqrt{(G^*G)_j}\Big]\Big|_\theta^M,$$

$\zeta$-regularised at $\mu=1/R$, in paper units (the holonomy paper's frequencies, $R=1$).

- **Operators.** The builder's formulas, assembled sparsely (`stage1_ops.py`).
  - The circle symmetry of $\operatorname{diag}(a,b,b)$ splits each sector into charge blocks of size at most 9. A
    sector $j=500$ takes 0.2 s.
  - The spectra agree with the hash-checked dense builder to $2\times10^{-12}$ in sectors 0, 12, 20 and 24.
- **Regularisation** (`stage1.py`).
  - The Mellin integral is split at $T$. Above $T$ I use the spectra in all Poincaré sectors up to
    $j_{\max}=\lceil\sqrt{40\max(1,t)/T}\rceil$, which is 283 to 490.
  - Below $T$ I use the identity term of the heat trace. Its $s^{1/2}$ coefficient $c_2$ is from Gilkey's $a_2$.
    $c_3$ and $c_4$ are fitted to the spectral heat trace on $[T,4T]$.
  - The $j=0$ modes' Taylor series is subtracted exactly.
- **Main run.** $T=5\times10^{-4}$.

## Controls

- **C1 (registered tolerance $10^{-9}$): pass.**
  - $V_1(\alpha)-V_1(\theta)=-173/90$ at $t=1$, to $3\times10^{-13}$.
  - At all thirteen replay values of $t$ (0.45–4), it equals $\mathcal E_\alpha(t)-(\sqrt{t+8}-\sqrt t)$, taking
    $\mathcal E_\alpha$ from the replay file. The largest deviation is $2.4\times10^{-12}$.
  - This checks the vector-minus-ghost bookkeeping, the $j=0$ exclusion and the zero modes against an independent
    closed-form route.
- **C2 (registered tolerance $10^{-6}$): pass.**
  - At four non-flat points the $\log\mu$ coefficient $c_2/\Gamma(-\tfrac12)$ equals
    $-\frac{b_0}{8\pi^2}E_{\rm cl}$, with $b_0=22/3$, to $10^{-16}$. Here $E_{\rm cl}$ is the coefficient of $1/g^2$ in
    the classical energy.
  - Reported as well: a fit of $c_2$ from the actual spectral heat trace agrees with Gilkey's to $6\times10^{-8}$.
    So the heat-coefficient formula, and with it the one-loop $\beta$ function, is confirmed by the spectra, not
    assumed.
- **C3: not done.** I have not read off van den Heuvel's valley coefficients. Per the registration it is reported as
  not done, not as a gate.

## Uncertainty (registered rule)

The registered rule is to rerun at $T\in\{2.5,5,10\}\times10^{-4}$ and take the spread, with the sector cutoff and
fit window following $T$. I did this at 27 points: a path point, $(0.5,0.25)$ and $(1,0)$ at each $t$
(`stage1_conv.json`).

| $t$ | 0.40 | 0.4822 | 0.60 | 1.0–3.0 |
|---|---|---|---|---|
| largest spread | $1.4\times10^{-4}$ | $2.5\times10^{-5}$ | $2\times10^{-6}$ | $\le1.5\times10^{-8}$ |

- The spread grows as $t$ falls. That is the expected signature of the dropped nonidentity deck terms, which go like
  $e^{-d^2/4s}$ with displacement $d\ge\min(1,\sqrt t)\,\pi/5$.
- The $c_2$ fit shows the same pattern: $3.5\times10^{-5}$ at $t=0.4$, below $10^{-6}$ from $t=0.48$ up.
- **The fit error, reported separately.** The spread measures sensitivity to the tested split points. It does not
  bound the fit error by itself, so I report both, as the registration asks (`stage1_fiterr.py`,
  `stage1_fiterr.json`).
  - The standard error of $c_3$ comes from each point's window residuals:
    $\sigma^2=\mathrm{rms}^2\,n/(n-2)$ and $\mathrm{SE}(c_3)=\sigma\sqrt{(X^TX)^{-1}_{00}}$.
  - Times $T$, its largest value per $t$ is $3.4\times10^{-8}$ ($t=0.4$), $9.5\times10^{-10}$ ($t=0.4822$), and at
    most $1.3\times10^{-9}$ for $t\ge0.6$.
  - The fit error this puts on $V_1$, through $c_3T+c_4T^2/2$, is at most $4\times10^{-9}$.
  - The standard error assumes the window model is adequate, so it is an estimate, not a bound. It is below the
    spread at every $t$.

| $t$ | 0.40 | 0.4822 | 0.60 | 1.0 | 1.5 | 2.0 | 2.1117 | 2.5 | 3.0 |
|---|---|---|---|---|---|---|---|---|---|
| spread | $1.4\times10^{-4}$ | $2.5\times10^{-5}$ | $2.0\times10^{-6}$ | $1.8\times10^{-9}$ | $9.6\times10^{-10}$ | $5.1\times10^{-10}$ | $1.2\times10^{-9}$ | $5.1\times10^{-9}$ | $1.5\times10^{-8}$ |
| $\mathrm{SE}(c_3)\,T$ | $3.4\times10^{-8}$ | $9.5\times10^{-10}$ | $6.9\times10^{-10}$ | $4.2\times10^{-10}$ | $3.4\times10^{-10}$ | $2.9\times10^{-10}$ | $2.7\times10^{-10}$ | $4.6\times10^{-10}$ | $1.3\times10^{-9}$ |
| **quoted (larger)** | $1.4\times10^{-4}$ | $2.5\times10^{-5}$ | $2.0\times10^{-6}$ | $1.8\times10^{-9}$ | $9.6\times10^{-10}$ | $5.1\times10^{-10}$ | $1.2\times10^{-9}$ | $5.1\times10^{-9}$ | $1.5\times10^{-8}$ |

## Results on the instanton plane

There are 657 points (`stage1_plane.json`):
- an eighth-step grid on $\mathcal R_t$;
- seven points along each $t$'s $\alpha\to\theta$ instanton.

Along the instanton, from near $\alpha$ to near $\theta$, $V_1(M)-V_1(\theta)$ is:

| $t$ | $V_1(\alpha)$ | along the path (7 points, $\alpha\to\theta$) |
|---|---|---|
| 0.40 | −2.3184 | −1.750, −1.249, −0.832, −0.505, −0.268, −0.114, −0.029 |
| 0.4822 | −2.2180 | −1.671, −1.189, −0.788, −0.473, −0.247, −0.101, −0.024 |
| 0.60 | −2.1147 | −1.592, −1.133, −0.749, −0.448, −0.230, −0.092, −0.021 |
| 1.0 | −1.9222 | −1.456, −1.043, −0.696, −0.420, −0.219, −0.088, −0.019 |
| 1.5 | −1.8066 | −1.379, −0.999, −0.677, −0.417, −0.224, −0.094, −0.022 |
| 2.0 | −1.7386 | −1.337, −0.979, −0.672, −0.422, −0.232, −0.101, −0.026 |
| 2.1117 | −1.7267 | −1.330, −0.976, −0.671, −0.423, −0.234, −0.103, −0.026 |
| 2.5 | −1.6915 | −1.310, −0.967, −0.671, −0.427, −0.239, −0.107, −0.028 |
| 3.0 | −1.6557 | −1.289, −0.958, −0.671, −0.432, −0.246, −0.112, −0.030 |

What this shows:

- **The tower pulls toward $\alpha$ at every sampled point of the path.** At all nine $t$, the seven sampled values
  are negative and decrease toward $\alpha$. This claim covers those samples only; it is not a statement about the
  continuous path. The holonomy paper's $-173/90$ at $t=1$ is not confined to the well.
  - A quarter of the path's length from $\alpha$, $V_1$ is still about half the well value: $-1.04$ against $-1.92$
    at $t=1$.
  - The sampled values then fall off toward $\theta$.
  - In Stage 2 this term competes with the nine modes' zero-point preference for $\theta$,
    $+(\sqrt{t+8}-\sqrt t)$ in paper units.
- **Off the path, the tower is not always attractive.** Near the reducible line $b=0$, $V_1$ turns slightly
  **positive** for $t\ge2.5$, reaching $+0.097$ at $(1,0)$ at $t=3$. So the valley's one-loop landscape is not
  simply a deepened copy of the classical one.

## Off the plane (second derivatives)

**Method.** At each plane point I compute the full quadratic part of $V_1$ on the gauge slice (`stage1_offplane.py`,
`stage1_offplane.json`; 207 points, all nine $t$).
- **Five directions.**
  - In the plane: $V_{aa}$, $V_{bb}$ and $V_{ab}$, along $E_{00}$ and $E_{11}+E_{22}$, raw coordinates.
  - Two transverse curvatures, each along a unit vector in the kinetic metric $|X|_G^2=\sum\sqrt t\,g^{ii}X_{ia}^2$:
    - $\kappa_1$ along the charge-1 normal $n_1\propto t\,b\,E_{01}+a\,E_{10}$, which is orthogonal to the colour
      orbit;
    - $\kappa_2$ along the charge-2 normal $n_2\propto E_{11}-E_{22}$.
- **Why that is complete.** Colour rotations and the Berger circle are symmetries, and charge conservation removes
  every other cross term. So these coefficients are the whole quadratic part.
- **How.** The second derivative of each trace comes from the Daleckii–Krein formula in the charge-block eigenbasis,
  for the energy function and for the 25 window heat kernels. The $j=0$ part and $c_2$ are handled by exact central
  differences.

**Checks** (`stage1_offplane_validate.json`, `stage1_offplane_check.json`).
- **Per sector.** The Daleckii–Krein formula matches dense finite differences of the traces to $3\times10^{-5}$
  relative. That is the roundoff level of those finite differences.
- **Full $V_1''$ in the plane.** It matches the plane code's finite difference to $4\times10^{-6}$.
- **Built-in symmetry checks.**
  - At $t=1$, $\kappa_1=\kappa_2$ at every point of the diagonal, as the extra symmetry there requires.
  - At $\theta$ the Hessian factors as a frame matrix times the identity on colour. The computed values obey this
    exactly; for example $\kappa_1(\theta)=\sqrt t\,V_{aa}(\theta)$.
- **How far the quadratic part holds.** Dense evaluation at finite distance, at $T=2\times10^{-3}$, at three points
  and along both normals. The relative error of $\tfrac12\kappa\delta^2$ is at most $1.0\%$ at $\delta=0.1$, $4.0\%$
  at $0.2$ and $9.4\%$ at $0.3$.

**At the wells** (paper units; raw coordinates in the plane, $G$-unit normals off it):

| $t$ | 0.4 | 0.4822 | 0.6 | 1 | 1.5 | 2 | 2.1117 | 2.5 | 3 |
|---|---|---|---|---|---|---|---|---|---|
| $\theta$: $V_{aa}$ | -1.880 | -1.590 | -1.283 | -0.681 | -0.299 | -0.070 | -0.030 | +0.086 | +0.201 |
| $\theta$: $V_{bb}$ | -0.402 | -0.634 | -0.880 | -1.361 | -1.658 | -1.827 | -1.855 | -1.935 | -2.010 |
| $\theta$: $\kappa_1$ | -1.189 | -1.104 | -0.994 | -0.681 | -0.366 | -0.099 | -0.044 | +0.136 | +0.349 |
| $\theta$: $\kappa_2$ | -0.318 | -0.456 | -0.568 | -0.681 | -0.677 | -0.646 | -0.638 | -0.612 | -0.580 |
| $\alpha$: $V_{aa}$ | +0.032 | +0.131 | +0.236 | +0.450 | +0.592 | +0.682 | +0.698 | +0.747 | +0.797 |
| $\alpha$: $V_{bb}$ | -0.878 | -0.803 | -0.697 | -0.368 | -0.021 | +0.275 | +0.336 | +0.533 | +0.760 |
| $\alpha$: $V_{ab}$ | -0.919 | -0.984 | -1.063 | -1.268 | -1.448 | -1.584 | -1.611 | -1.694 | -1.786 |
| $\alpha$: $\kappa_1$ | +1.300 | +1.185 | +1.103 | +1.084 | +1.203 | +1.353 | +1.387 | +1.506 | +1.658 |
| $\alpha$: $\kappa_2$ | +4.211 | +3.280 | +2.416 | +1.084 | +0.482 | +0.212 | +0.172 | +0.066 | -0.022 |

**What this shows.**
- **$\theta$ is a local maximum of $V_1$ in most directions.** The tower softens the trivial well.
- **$\alpha$ is curved upward transversally.** $\kappa_1$ is between $+1.08$ and $+1.66$. $\kappa_2$ falls from
  $+4.2$ at $t=0.4$ to about $0$ at $t=3$.
- **Along the path** (three sampled points per $t$):
  - $\kappa_1$ changes sign at $t\le1.5$ and is positive at all three points for $t\ge2$.
  - $\kappa_2$ is positive at all three points for $t\le0.6$, changes sign at $t=1$ and $1.5$, and is negative at all
    three for $t\ge2$.
  - So the fast modes reshape the valley's cross-section differently on the two sides of the crossings, as well as
    along it.

## Separation off the plane (certified)

`p05_tube_cert.py` and `p05_tube_cert.json` certify $\rho>1.3$ on a tube
$\{P+D\}$. Here $P\in\mathcal R_t$, $D=d_1E_{01}+d_2E_{10}+d_3(E_{11}-E_{22})+d_4(E_{12}+E_{21})$ with
$|D|_F\le r$, and the tube includes all its colour and Berger-circle images.
- The operators are exactly quadratic in $(a,b,d)$. So the change from the plane is bounded by exact coefficient
  norms: $r\sqrt{\sum_k(\cdots)^2}+r^2\lambda_{\max}(N)$.
- The quadratic model is checked at a mixed point to $10^{-20}$.
- Sectors 12 and 20 are numeric. Every $j\ge24$ uses the analytic floor, with row norms enlarged by $r$ and $|F|$
  enclosed over the tube.

The largest radius in the ladder $\{0.5,0.4,\dots,0.01\}$ that certifies:

| $t$ | 0.40 | 0.4822 | 0.60 | 1.0 | 1.5 | 2.0 | 2.1117 | 2.5 | 3.0 |
|---|---|---|---|---|---|---|---|---|---|
| certified $r$ | 0.075 | 0.1 | 0.15 | 0.25 | 0.15 | 0.1 | 0.1 | 0.075 | 0.01 |

- These radii are what a norm bound can prove, not where separation fails. The bound treats the change as first
  order, but charge conservation makes the first-order shift of every eigenvalue vanish. A second-order bound with a
  gap would give much larger radii.
- $t=3$ is the tightest, because its plane margin is the thinnest: certified $\rho\ge1.31$ against the cut $1.3$.

## The coupling scale: a problem for Stage 2 as registered

Two independent estimates say the registered couplings $g^2\in\{0.01,\dots,0.5\}$ are outside the regime this
reduction can serve.

1. **Wavefunction width.** With $G=120g^2$, the harmonic ground state around $\theta$ has variance $G/2=60g^2$ per
   coordinate, so $\sigma\approx0.77$ at $g^2=0.01$. That is as wide as the valley itself.
   - Keeping less than $10^{-3}$ of the weight outside a transverse tube of radius $r$ needs $r\gtrsim4.3\sigma$
     (four transverse dimensions).
   - With the radii certified here that means $g^2\lesssim5\times10^{-5}$ at best ($t=1$). Even an ideal certificate
     to $r=1$ would need $g^2\lesssim9\times10^{-4}$.
   - The wavefunction around $\theta$ also extends to $a,b<0$, which $\mathcal R_t$ does not include.
2. **One-loop against tree curvature at $\theta$.**
   - The tree curvature is $1/G$ per coordinate (BVQ units).
   - $V_1$'s curvature there is about $-\tfrac12\times(0.3$ to $2.0)$ in BVQ units.
   - They are equal at $g^2\approx0.008$–$0.05$, depending on $t$ and the direction.
   - Above that, the one-loop term is not a correction around $\theta$. It overturns the tree curvature in some
     directions.

So under the frozen validity cut, no point of the registered grid can count. The natural amendment is a coupling grid
near $g^2\sim10^{-5}$–$10^{-4}$, where the two wells are deep, tunnelling is tiny and the reduction is under
control. With it, a larger certified region is needed: second-order tube bounds, and negative $a,b$. That choice
belongs to me, as an amendment before Stage 2. The physics is clear either way: the factor 120 that makes the
tunnelling action small also makes the nine-mode wavefunctions wide. The same factor cuts both ways.

## Not yet done, before Stage 1½ and Stage 2

1. **The coupling grid** (above). This needs an amendment before Stage 2.
2. **A larger certified region** for the amended grid: second-order tube bounds, and negative $a,b$.
3. **C3.** Read van den Heuvel's coefficients and convert schemes, or leave it reported as not done.
4. **Stage 1½** now has what it needs at the wells: the full Hessian of $V_1$ at $\theta$ and $\alpha$ (table above),
   with the nine-mode cubic and quartic terms.
