# Small-volume Yang–Mills on the Berger–Poincaré sphere: Stage 1, first evaluation

Bee Rosa Davis · 6 December 2026 · Results under the frozen registration
([`poincare-small-volume-prereg-2026-12-06.md`](poincare-small-volume-prereg-2026-12-06.md), frozen in d2f7e74
before any of this ran). Scripts and receipts: `research/poincare-small-volume-20261206/stage1*`.

**Status.**
- C1 and C2 pass.
- $V_1$ is computed on the instanton plane at every grid $t$, with uncertainties.
- C3 is not done.
- The off-plane directions Stage 2 needs are not yet evaluated.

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

## Not yet done, before Stage 1½ and Stage 2

1. **Off-plane evaluation.** The nine-mode wavefunctions in Stage 2 have weight off $\operatorname{diag}(a,b,b)$.
   Once colour is removed, the evaluation set has five dimensions at $t\ne1$. Off the plane the circle symmetry is
   lost, so the charge-block speed-up goes and the cost per point rises. I would evaluate a quadratic, and then
   quartic, expansion of $V_1$ in the four transverse directions along the valley, as van den Heuvel does, and check
   it at sampled off-plane points.
2. **Separation off the plane.** Stage 2 needs $\rho>1.3$ certified wherever its wavefunctions have weight. This is
   the amendment the frozen registration requires before Stage 2.
3. **C3.** Read van den Heuvel's coefficients and convert schemes, or leave it reported as not done.
4. **Stage 1½.** The order-$g^2$ well energies need $V_1$'s curvature at both wells. The curvature along the plane is
   available from these data. The transverse curvature needs item 1.
