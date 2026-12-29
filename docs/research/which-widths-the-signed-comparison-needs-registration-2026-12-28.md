# Which widths does the signed comparison need? Registration

*28 December 2026. On the route to Statement 35 (H2): map 02, box (D.13); map 03, route D.11. Numbering as in the [407-page working revision](../papers/ym-theory-statement/2026-12-27/the-lowest-note.pdf). This registers a test before it is run. It follows [The shell form of the signed comparison](the-shell-form-of-the-signed-comparison-2026-12-27.md).*

## The question

Proposition D.11 needs its covariance bound uniformly in the cutoff. Theorem D.16 shows that the free frequency list cannot supply one: a single cell whose width drifts with the cutoff brings a fifth state below the edge. For the trace, Proposition D.15 needs bounded widths only at bounded frequency. For the derivative form that D.11 uses, I have not checked how far that extends.

So I ask two things:
- Which widths does a hypothesis have to control?
- How does the admissible coupling depend on the bound?

The model is the paper's cell family (D.38). This is the same kind of obstruction as a dilation family in an optimal-recovery problem: the drifting width carries a fixed bump into the limit $g\downarrow0$. The response there is to declare the class that prices the dilation, and measure the rate in its constant.

## Setting, fixed before running

- **The cells.** As in the shell-form note: cells meet at the root. Each is the unit-frequency single-plaquette cell (`cell_sector` with $z=2u$, $a=1$, $b=2$), and cell $k$ runs at $\omega_kL(\lambda_ky)$.
- **The slow cells.** Two slow cells at $\omega=1$, $\lambda=1$ give the three retained excitations at gap 2. Their dynamics stay fixed, as in D.16.
- **Time and allowance.** The explicit time is $\tau=40\log2$ with $v=1$. The whole (D.13) allowance is $a_\ast/4=2^{-90}$.
- **Drops.** The drop of a shell is $\tau\int_0^g[\Delta X_m]_-\thinspace dy$, with $X$ from `X_of` in `scripts/lowest_note_d11_shells.py` (energy cut 5, conjugation spins up to 4, radial basis 700).
- **Integration variable.** For a cell of width $\lambda$ I integrate in its own variable $u=\lambda y$, so that a large width cannot hide the compression between grid points: $\tau\int_0^g[\Delta X]_-\thinspace dy=\tau\int_0^{\lambda g}[\Delta X_u]_-\thinspace du$, where $\Delta X_u$ uses $u$-slopes and the other cells sit at $y=u/\lambda$.

## Inputs computed before registration

These are exploratory: one evaluation per point on a grid in $u$.
- The unit cell's radial singlet gap falls from 2 (oscillator limit) to a minimum $\Delta_{\min}=1.55399$ near $u=0.600$, then grows (48 at $u=4$).
- Its lowest conjugation-spin-one level starts at 1 and rises; it does not compress.
- One `X_of` call with three cells takes 0.025 s.

## Why there should be a threshold

At the explicit time, a cell's excitation enters $X$ as its gap slope times its Boltzmann weight, and the weight at $2\tau$ is the square of that at $\tau$. While the gap compresses, $\tau$ times the negative part of $\Delta X_u$ is the rate at which that weight grows. So a shell's drop is about the total rise of its weight during compression. That rise is bounded by the weight at the bottom of the compression, $2^{-40\omega\Delta_{\min}}$, whatever the width.

In allowance units, the worst case over all widths should be
$$W(\omega)=2^{\,90-40\,\omega\Delta_{\min}} .$$
This is 1 at $\omega_c=2.25/\Delta_{\min}=1.4479$. Cells above $\omega_c$ cannot use up the allowance at any width; cells below it can.

## Predictions

- **P1 (worst case over widths).** For one cell of frequency $\omega$ added to the two slow cells, the shell drop with $g=U/\lambda$ and $\lambda\to\infty$ (in practice $\lambda=10^4$), once $U$ passes the minimum, agrees with $W(\omega)$ within 25%. This holds for $\omega$ in $[1.30,1.60]$.
- **P2 (threshold).** The measured worst-case drop crosses one allowance within $\pm0.02$ of $\omega_c=1.4479$.
- **P3 (saturation, a check on my 27 December table).** At $f=(\sqrt{33}-3)/2$ and $g=0.3$:
  - the $f$-shell drop for $\lambda=4$ and for $\lambda=16$ agree within 10%, once converged in the integration grid;
  - both agree with $W(f)\approx26$ within 25%.
  - The shell-form note reported 27 and 39 from a 61-point grid in $y$.
- **P4 (negative control, Theorem D.16's mechanism).** Put $\lambda=\Lambda$ on the cell at $f$ and let $g_1(\Lambda)$ be the coupling at which the $f$-shell drop first reaches one allowance.
  - $\Lambda\thinspace g_1(\Lambda)$ is constant within 2% for $\Lambda=16, 64, 256, 1024$, and within 10% at $\Lambda=4$.
  - So at every fixed $g>0$ the drop exceeds the allowance once $\Lambda$ is large: no bound is uniform over these cutoffs.
- **P5 (positive control: safe cells at any width).** The $f$ cell is absent.
  - Give the cells at $\omega=2, 2.5, 3, 4, 5$ widths $\lambda\in\{1,10^2,10^4,10^6\}$, all at once in each run. Their total drop for $g\le0.3$ stays below $10^{-6}$ allowances.
  - The cell at $\omega=1.5$, alone with the slow cells, stays below one allowance at every width tested (prediction $W(1.5)\approx0.11$).
- **P6 (positive control: a bounded dangerous width).** With $\lambda_f\le L$, the $f$-shell drop stays below one allowance for $g<u_1/L$, where $u_1=\lim\Lambda g_1(\Lambda)$ from P4. Test $L=1, 4, 16$.

## Pass and fail

Each prediction passes or fails on its own tolerance. I will report every outcome, including failures. Anything beyond these six is exploratory and labelled so. If P3 fails in the direction of my table, the table was right and the saturation argument is missing a compressing level. I will then find which one.

## What a pass would mean

In this model, the derivative form of D.11 needs a width bound only on the cells whose levels can reach the allowance energy. At the explicit time that means frequencies below about 1.45, a finite set for any admissible frequency list; every other width is free. The admissible coupling for a bound $L$ on those cells is $u_1/L$.

The hypothesis to carry to the refinement route would be:

> **(W)** There is $L$ such that, at every cutoff, every mode whose level can reach the allowance energy has width at most $L$.

Theorem D.16 would then be the statement that (W) cannot be dropped. A pass would not touch the coupled Berger computation; it says what that computation has to control.
