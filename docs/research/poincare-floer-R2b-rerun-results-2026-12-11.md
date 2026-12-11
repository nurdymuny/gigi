# R2′ passes: β's spectrum, level by level, and ρ(β) = 97/15

Bee Rosa Davis · 11 December 2026 · Scored against
[`poincare-floer-R2b-rerun-prereg-2026-12-11.md`](poincare-floer-R2b-rerun-prereg-2026-12-11.md) (f3534c72), registered
**after** R2's first run. Code `r2b_rerun.py` was committed before the run. Receipt: `r2b_rerun.json`.

**R2′ passes.** Its confirmation value is limited to the two corrected checks; the values were known from R2.

| Check | Result |
| --- | --- |
| C-θ, C-α (corrected $k=0$ term), C-η (R1's η values exactly), C-0 | all pass |
| R2b: $\rho(\beta)=97/15\equiv97/15\pmod{16}$ | pass |
| **R2a at $J_K=50$**, window $\lvert\lambda\rvert\le12.5$: 8 predicted levels against 8 found, values and multiplicities | **pass**, max deviation $1.9\times10^{-7}$ |
| R2a at $J_K=44$ and $J_K=36$ (record) | pass ($5.4\times10^{-7}$; $1.6\times10^{-4}$) |

**A correction to R2's note.** The $J_K=36$ shortfall there was the window edge cutting the $-12$ level, not
truncation. R2′ finds the full level at all three truncations.

## Literature, checked as promised

- **Auckly** (arXiv:math/9712222) computes $\rho_{\Sigma(2,3,5)}(\alpha)=28/15+3=73/15$ and $\mathrm{SF}(\theta,\alpha)=1$. He
  does **not** compute $\beta$.
- **Boden–Herald–Kirk–Klassen** (Geom. Topol. 5, 2001) compute ρ invariants for the $\mathbb C^2$ representation, not
  the adjoint one used here.
- **But $\rho(\beta)=97/15$ is implicit in the known literature.** Auckly's Lemma 1, quoted exactly, is
  $$\mathrm{SF}(\alpha_0,\alpha_1)=8(\mathrm{CS}(\alpha_1)-\mathrm{CS}(\alpha_0))+\tfrac12(\rho(\alpha_1)-\rho(\alpha_0)-h(\alpha_1)-h(\alpha_0)).$$
  With Fintushel–Stern's grading of $\beta$ and its Chern–Simons value, it returns $97/15$.
- **What is new here** is the route: the value read independently from the spectrum through Galois-twisted rooms, and
  the descended field's full low spectrum confirmed level by level.
