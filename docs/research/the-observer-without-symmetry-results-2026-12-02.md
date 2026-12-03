# The observer without symmetry: results

Bee Rosa Davis · 2 December 2026 · Results of [the registration](the-observer-without-symmetry-prereg-2026-12-02.md)
(f31b935, with a correction before computing in b9b555b).

**The conjecture's content held: in a generic background nothing is protected, and protection returns like
$\lVert\nabla S\rVert^2$ as the background flows toward a critical point. Three of five registered gates failed, all
on choices I made in the registration. Post-hoc checks, labelled, show what each one was. The failed gates stay
failed.**

Setting: the engine's `cubic` graph ($D=4$, $L=4$: 1,024 links, 1,536 plaquettes) and the buckyball (90 links, 32
faces); SU(2) Wilson action on the faces; heatbath backgrounds; the gradient flow from the first T4 configuration.

## As registered

| Gate | Result |
| --- | --- |
| **M0**, controls | $\lVert G^*\nabla S\rVert/\lVert\nabla S\rVert\le2.4\times10^{-16}$; $HG=0$ exactly at the trivial background; gradient against finite differences $3\times10^{-8}$. Hessian against second differences: $3.7\times10^{-7}$ on C60, but **$5.2\times10^{-6}$ on T4**, against $10^{-6}$. **Fail** |
| **M1**, the rate per mode (1%) | within $0.05\%$ at 3 of 4 thermal T4 backgrounds; $2.4\%$ at the fourth; $2\%$ to $53\%$ on the buckyball; $0.05\%$ to $114\%$ along the flow. **Fail** |
| **M2**, the coupling bounds | every scored mode, every background. **Pass** |
| **M3**, no protection without symmetry | at every thermal background, every scored low mode has $\lvert c\rvert\ge0.007$ of the slice scale (T4), and $\ge0.26$ of it (buckyball). **Pass** |
| **M4**, protection near criticality | the bound $\lvert c\rvert\le\kappa\lVert\nabla S\rVert^2$ holds at every sample. The fitted slope over the last four samples is **2.35**, against $[1.7,2.3]$. **Fail** |

The flow ran 2,162 steps (flow time 21.6) to reach $10^{-4}$ of the starting gradient, well inside the cap.

## What the failures were (post hoc, `modewise_posthoc.py`)

The replay reproduces every background exactly; the script asserts this.

- **M0 was round-off, not the Hessian.** On T4 the finite-difference error *grows* as the step shrinks:
  $4.6\times10^{-8}$ at $10^{-3}$, $5.2\times10^{-6}$ at $10^{-4}$, $4.6\times10^{-4}$ at $10^{-5}$. That is
  cancellation in action differences of size $10^3$. The registered step was too small for that action. At $10^{-3}$
  the check passes by a factor of 20.
- **M1 was pre-asymptotic, not a wrong formula.** The rate law is a statement about $\alpha\to\infty$, and
  $\alpha=64,128$ was not large enough on these backgrounds. Following $\alpha\,(\lambda_A-\lambda_S)$ from the exact
  Schur complement to second order:
  - every failing mode converges to its predicted $c$, to $10^{-8}$ by $\alpha=10^9$. The asymptotic regime begins
    around $\alpha\sim10^3$–$10^5$ here.
  - Where it fails, the regime parameter $\rho=(\lVert H_{QQ}\rVert+\lvert\lambda\rvert)/(\alpha\sigma_{\min}^2)$ is not
    small. At flow step 1,305, $\rho=25.7$, and at $\alpha=128$ the shift even has the wrong sign. On the buckyball
    $\sigma_{\min}^2\approx0.15$ and $\rho\approx0.1$–$0.3$.
  - **My isolation threshold was too weak.** On two buckyball backgrounds, the second-order expansion itself misses
    the direct value at $\alpha=64$ (by 59% and 170%). One of them has a neighbour $4.7\times10^{-3}$ away, closer than
    $\lvert c\rvert/\alpha$, so the modes mix. "Isolated" has to mean a gap large compared with $\lvert c\rvert/\alpha$,
    not $10^{-6}$ relative.
- **M4 was an early, steep stretch.** Decade by decade, the slope of $\lvert c_{\rm floor}\rvert$ against
  $\lVert\nabla S\rVert$ is $0.81$, $2.03$, $2.86$ and then **$2.00$**. The floor is the same mode after the first
  decade (overlaps $0.89$, $0.95$, $0.999$).

| flow step | $\lVert\nabla S\rVert$ | $\sigma_{\min}(G)$ | $\lvert c_{\rm floor}\rvert$ | slice floor |
| --- | --- | --- | --- | --- |
| 0 | 74.8 | 1.47 | $4.77\times10^{-2}$ | $-2.36$ |
| 162 | 7.47 | 0.530 | $7.35\times10^{-3}$ | $-0.185$ |
| 515 | 0.748 | 0.150 | $7.02\times10^{-5}$ | $-0.0307$ |
| 1,305 | 0.0748 | 0.0174 | $9.68\times10^{-8}$ | $-4.9\times10^{-4}$ |
| 2,162 | 0.00747 | 0.00174 | $9.58\times10^{-10}$ | $-4.9\times10^{-6}$ |

**Something I did not predict.** $\sigma_{\min}(G)$ falls exactly in proportion to $\lVert\nabla S\rVert$ in the last
three decades. The flow is approaching a flat connection with an abelian stabilizer, so a gauge direction is becoming
a symmetry. That makes $\kappa\propto\lVert\nabla S\rVert^{-4}$, and the registered bound, though true, becomes vacuous
near the end. The floor nonetheless decouples like $\lVert\nabla S\rVert^2$: it stays away from the emerging
stabilizer direction.

## The observer's share in generic backgrounds

At $\alpha=1$ the gauge-fixed reading of the floor sits below the slice by $0.03$–$0.27$ on T4 thermal backgrounds,
and by $0.35$–$1.08$ on the buckyball. For comparison, the floor itself is $-1.7$ to $-3.8$. Without symmetry, the
gauge-fixed reading of a thermal configuration's lowest mode is not the physics. The share shrinks like
$\lVert\nabla S\rVert^2$ under flow: $0.035$, $0.0070$, $8.6\times10^{-5}$, $2.2\times10^{-7}$, $2.2\times10^{-9}$.

## What it means

- **The selection rule is the exact edge of a smooth law.** With symmetry, a gauge-blind mode has $c=0$ exactly. Without
  symmetry nothing does, but every mode's $c$ shrinks like $\lVert\nabla S\rVert^2$ as the background approaches a
  critical point. The observer's reach is set by how far the background is from being a solution.
- **For engine computations,** a gauge-fixed spectrum of a rough configuration can be off by a large fraction of its
  floor. After flow it converges to the gauge-invariant one quadratically in the residual gradient.
- **A practical warning I learned the hard way:** the $c/\alpha$ law needs $\alpha\sigma_{\min}^2\gg\lVert H_{QQ}\rVert$,
  and gaps large compared with $\lvert c\rvert/\alpha$. Near a background with an emerging stabilizer, $\sigma_{\min}\to0$,
  and no fixed $\alpha$ is in the asymptotic regime.

**Correction carried out.** As promised in the registration, the claim "the engine's lattice has no symmetry group"
is corrected in the lattice note and in the paper (v0.2).

Receipts: [`research/gauge-observer-20261202/modewise.py`](../../research/gauge-observer-20261202/modewise.py) →
`modewise.json`; `modewise_posthoc.py` → `modewise_posthoc.json`.
