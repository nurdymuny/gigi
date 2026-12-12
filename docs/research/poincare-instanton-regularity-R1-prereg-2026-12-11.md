# Registration REG-1: is the instanton regular against non-homogeneous perturbations?

Bee Rosa Davis · 11 December 2026 · **Registered before any code for this test is written or run.** It follows REG-0
([results](poincare-instanton-regularity-R0-results-2026-12-11.md)): in the homogeneous family, α has exactly one
unstable direction, and the instanton is unique there.

## The operator

The deformation operator of an ASD instanton on the cylinder, with Coulomb gauge fixing, is Floer's
$\mathcal D=\partial_\tau\mp K_{A(\tau)}$, with $K_a$ the operator of F2 and F2-cert, here on the Berger metric. Its
index is the spectral flow, which F2-cert proved is 1. Its kernel holds the instanton's deformations; its cokernel
holds the obstructions.

**The key simplification.** The instanton $A(\tau)$ is homogeneous at every time, so $K_{A(\tau)}$ preserves every
Peter–Weyl sector. $\mathcal D$ therefore splits into finite-dimensional ODE operators
$\mathcal D_j=\partial_\tau\mp K_j(\tau)$ on $L^2(\mathbb R,\mathbb C^{12(j+1)})$, one per sector, each entering
$\Sigma$ with multiplicity $m_j$.

**$K_j$ on the Berger metric.** Orthonormal frame $E_i=X_i/s_i$ with $s=(\sqrt t,1,1)$, $D_i=\rho_j(X_i)/s_i\otimes1+1\otimes
C(A_i)$, where $A_i=2M_i/s_i$ and $C(w)$ is the cross-product matrix. The blocks are $d=(D_i)$, $d^*=-\sum D_i$, and
$(*d\,b)_k=\sum\varepsilon_{ijk}D_ib_j-2\frac{s_k}{s_is_j}b_k$ for cyclic $(i,j,k)$.

## What is computed

- **The instanton.** Bee's planar ODE $\dot M=B(M)$, integrated from $\alpha$ along its unique unstable direction
  (REG-0), with the clock $M_{00}(0)=\tfrac12$, on $\tau\in[-20,20]$, at $t\in\{0.4,1,3\}$.
- **Kernel and cokernel in each sector $j$.**
  - $U$ = the solutions decaying as $\tau\to-\infty$, set up from the $\alpha$-end eigenspaces of $K_j$ and integrated
    forward to $\tau=0$ with re-orthonormalisation.
  - $S$ = the solutions decaying as $\tau\to+\infty$, set up from the $\theta$-end eigenspaces and integrated backward
    to $\tau=0$. In sector 0, $\theta$'s three zero modes are assigned by Floer's rule (counted as positive).
  - $\dim\ker=\dim(U\cap S)$, from the singular values of $[U\,S]$ (threshold $10^{-6}$ relative);
    $\dim\operatorname{coker}=n-\dim U-\dim S+\dim\ker$.
- **Sectors:** every surviving sector $j\le36$ ($0,12,20,24,30,32,36$).

## Controls (must pass before any sector is read)

- **C0:** at $t=1$ and $M=\lambda\mathbb 1$, $K_j$ equals F2's `operator(j, λ)` to $10^{-12}$.
- **C-trans:** the translation mode $y=(0,\dot A(\tau))$ in sector 0 satisfies $\dot y=\pm K_0(\tau)y$ to $10^{-6}$. **This
  fixes the sign $\mp$ in $\mathcal D$.** It is a convention calibration, fixed before any kernel count is read.
- **C-index:** for every sector, $\dim U+\dim S-n$ equals the sector's spectral flow: 1 for sector 0 and 0 for every
  sector $j\ge3$.

## Prediction (regularity) and reading

- **Prediction:** sector 0 has kernel $=1$ (the translation mode) and cokernel $=0$; every sector $12\le j\le36$ has
  kernel $=$ cokernel $=0$, at all three values of $t$.
- **A pass** means the instanton is regular, with only translation as a deformation, against every perturbation in
  sectors up to 36. Together with the index, that is local uniqueness against those perturbations.
- **A nonzero cokernel anywhere** is a genuine finding: an obstruction, possibly a nearby family. It would be reported
  in full, not explained away.
- **Not shown.** Sectors above 36 are not computed. For large $j$, $K_j(\tau)$ is dominated by $\rho_j$, with a gap
  growing like $j$, which suggests no obstruction, but that is not proved here. There is also no global uniqueness
  statement.

## Amendment 1 (11 December 2026, after a pre-run smoke test of the controls only, before any sector count)

**C-trans was ambiguous.** "To $10^{-6}$" did not say relative to what. The smoke test computed the per-point residual
relative to $\|\dot y(\tau)\|$. That ratio reached $3\times10^{-6}$ at $t=1$ and $7\times10^{-6}$ at $t=0.4$, but only at
early times ($\tau\approx-6$), where $\|\dot y\|$ is $10^{-4}$ to $10^{-5}$. The absolute residual is at most
$8.2\times10^{-10}$ at all three values of $t$, against a peak $\|\dot y\|$ of about 1.

**The gate is now the absolute residual, at most $10^{-6}$** (equivalently, relative to $\max_\tau\|\dot y\|$). Both
derivatives come from the flow itself ($A'=B(M)$, $A''=DB(M)[B(M)]$), not from differencing the interpolant. In an
earlier smoke test, double differencing of the interpolant produced 0.6% noise.

Nothing else changes. The sign it selects is unambiguous at every $t$: $+1$ (about $10^{-9}$) against $-1$ (about 2).

## Amendment 2 (12 December 2026): a faster integrator, with partial results already seen

**Run 2** (DOP853, adaptive; log `reg1-run2-dop853-partial.txt`) was stopped after about 30 CPU-hours. Sector 24 alone
took about 8 hours, because the explicit adaptive integrator is very slow on the stiff, larger sectors. Before
stopping it had completed $t=0.4$, sectors 0, 12, 20 and 24, all as predicted: sector 0 has kernel 1 and cokernel 0;
the others have kernel 0 and cokernel 0, with the smallest singular value of $[U\,S]$ at least 0.815, against the
$10^{-6}$ threshold. **I have seen these four results.**

**The change, numerics only.** The subspaces are propagated with fourth-order Magnus steps,
$Y\leftarrow\exp\!\big(\tfrac h2(K_1+K_2)+\tfrac{\sqrt3h^2}{12}[K_2,K_1]\big)Y$ at the two Gauss points, with $h=0.02$ and
QR re-orthonormalisation after each step. The quantities, gates, sectors, values of $t$ and prediction are unchanged.

**The control (new, gated):** the Magnus run must reproduce run 2's four completed results, with identical kernel,
cokernel and index, and smallest singular values within $10^{-4}$. Only then are its other results read.
