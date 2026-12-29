# Which widths the signed comparison needs

*28 December 2026. On the route to Statement 35 (H2): map 02, box (D.13); map 03, route D.11. I registered this test before running it ([registration](which-widths-the-signed-comparison-needs-registration-2026-12-28.md); its SHA-256, recorded at 00:04 UTC on 29 December, is in `research/d11-widths-20261228/registration.txt`). All six predictions passed. Numbering as in the [407-page working revision](../papers/ym-theory-statement/2026-12-27/the-lowest-note.pdf).*

## In short

- **Only the cells that can reach the edge need a width bound.** At the explicit time, the most a cell of frequency $\omega$ can add to the drops, at any width, is the Boltzmann weight at the bottom of its compression:
$$W(\omega)=2^{\,90-40\,\omega\Delta_{\min}}\ \text{allowances},\qquad \Delta_{\min}=1.55298 .$$
  Here $\Delta_{\min}$ is the smallest radial singlet gap the paper's one-loop cell reaches. The formula holds within 0.3% from $\omega=1.30$ (607 allowances) to $\omega=1.60$ (0.0015).
- **The threshold is $\omega_c=1.4488$.**
  - In the complexes of Theorem D.16, with the paper's free list at $t=3$, the only labels below it are the slow pair, which the paper already holds fixed, and the three lowest fast labels at $(\sqrt{33}-3)/2=1.372$.
  - The four labels at $3/2$ can use at most $0.11$ allowances each, at any width.
  - Every label from 2 up can use at most $5\times10^{-11}$.
- **A bound $L$ on the dangerous widths buys the coupling range $g<u_1/L$, with $u_1=0.4968$.**
  - Theorem D.16's drift is the case $L=\infty$: the drop reaches one allowance at $g=u_1/\Lambda$, so no bound holds uniformly over the cutoffs.
  - The crossing is sharp: 0.56 allowances at $0.98\,u_1/L$, 1.77 at $1.02\,u_1/L$.
- **A correction to my 27 December table.** Its $\lambda=16$ entry (39) came from a 61-point grid in $y$, too coarse for a large width. Integrated in the cell's own variable, $\lambda=4$ and $\lambda=16$ both give 26.99, the saturation value $W(f)=27.00$.

## The restated input

Proposition D.11 asks for a covariance bound uniform in the cutoff. Theorem D.16 shows that the free frequency list cannot supply one. These measurements say exactly what has to be added in the cell family:

> **(W)** There is $L$ such that, at every cutoff, every cell whose lowest reachable level lies below the allowance energy has width at most $L$.

At the explicit time the allowance $a_\ast/4=2^{-90}$ is the Boltzmann weight at energy $2.25v$, just above the edge $2.2v$. So (W) concerns exactly the cells that could bring a fifth state down, and no others.

In the cell family every number in the tables below obeys
$$\sum_m\tau\int_0^g[\Delta X_m]_-\thinspace dy\ \le\ \sum_{\omega_k<\omega_c}D_k(\lambda_kg)\ +\ \sum_{\omega_k\ge\omega_c}W(\omega_k).$$
Here $D_k(u)$ is the drop of cell $k$ alone, in its own variable: at most $W(\omega_k)$, and zero for small $u$. Under (W) the first sum vanishes for $g<u_1/L$, whatever the other widths do. For the $t=3$ list the second sum is at most $0.44+10^{-8}$ allowances. The three fast labels share what is left of the allowance after the four at $3/2$, so the range for all of them together is $g<0.469/L$. I computed that after the registered runs, so it is exploratory. Each label's drop reaches its share, 0.186 allowances, at $u=0.4688$. With all three at width 16 the three shells add exactly: 0.31 allowances at $0.98$ of that coupling and 0.99 at $1.02$, before the 0.44 of the labels at $3/2$.

**What (W) asks of the coupled computation.** The dressed couplings of the slow pair and the three lowest fast labels must stay bounded uniformly in the cutoff. Every mode above $1.45v$ is free, whatever its own width does. Theorem D.16 shows that (W) cannot be dropped.

This is the refinement route's open input, one physical coupling that works on all meshes, needed here for five modes rather than the whole tower. In a coupled refinement the high shells act on those five through the dressing. So (W) is a statement about dressed couplings, and this test does not reach the dressing.

## Why the bound is a Boltzmann weight

At the explicit time a cell's excitations enter $X$ as their gap slopes times their Boltzmann weights. The weights at $2\tau$ are the squares of those at $\tau$ and do not matter here.

While a gap compresses, $\tau$ times the negative part of the cell's increment, in its own variable, is the rate at which that weight grows: $\tau[\Delta X_u]_-=\tfrac{d}{du}e^{-\tau\omega G(u)}$. So a shell's drop is the total rise of its weights during compression. That rise is bounded by the weight at the bottom, $e^{-\tau\omega\Delta_{\min}}=2^{-40\omega\Delta_{\min}}$, which is $W(\omega)$ in allowance units.

Once $\lambda g$ passes the bottom at $u=0.591$ the drop saturates, because beyond it the gap rises again and rises are free. The measured ratios of 0.997 to 0.9997 show that nothing else enters at this precision.

## Results

The setting is the cell family (D.38): two slow cells at $\omega=1$, $\lambda=1$; the explicit time $\tau=40\log2$; drops in units of the whole (D.13) allowance $2^{-90}$. The engine is `X_of` from `scripts/lowest_note_d11_shells.py`, integrated in each cell's own variable $u=\lambda y$.

| | Registered prediction | Result | |
|---|---|---|---|
| P1 | Worst case over widths equals $W(\omega)$ within 25%, for $\omega\in[1.30,1.60]$ | ratios 0.9971 to 0.9997 | PASS |
| P2 | Crossing within $\pm0.02$ of $\omega_c$ | 1.44880 (refined prediction 1.44883) | PASS |
| P3 | $\lambda=4$ and $\lambda=16$ at $g=0.3$ agree within 10%, and match $W(f)$ within 25% | 26.988 and 26.988; $W(f)=27.000$ | PASS |
| P4 | $\Lambda g_1(\Lambda)$ constant within 2% for $\Lambda\ge16$, within 10% at $\Lambda=4$ | 0.496828 for $\Lambda=4,\dots,1024$; spread 0.002% | PASS |
| P5 | Cells at $\omega=2,\dots,5$ with widths up to $10^6$: total below $10^{-6}$. The cell at 1.5: below 1 | $4.7\times10^{-11}$; 0.110 | PASS |
| P6 | With $\lambda_f\le L$: below one allowance for $g<u_1/L$ | 0.556 to 0.563 at $0.98\,u_1/L$, for $L=1,4,16$ | PASS |

**What moved after registration.**
- The registration used $\Delta_{\min}=1.55399$, read off a grid with step 0.02 in $u$. A golden-section refinement gives $1.552982$ at $u=0.59087$. P1 and P2 pass with either value; with the registered one the P1 ratios are 1.037 to 1.043.
- Below the cell argument $0.005$ the radial basis cannot resolve the oscillator, so the script takes the levels there and scales the slopes linearly to zero. Moving that point to $0.01$ changes the worst-case drop of the cell at $f$ by 0.02% (26.9857 against 26.9922).
- Halving the integration step changes no drop by more than $10^{-4}$ of itself. Extending $\lambda g$ from 3 to 10 changes nothing.

**The 27 December table, converged.** The $f$ shell at $g=0.3$ reads 26.99 at $\lambda=4$ and at $\lambda=16$. The 61-point grid in $y$ reproduces my old entries (27.4 and 39.4), so the difference is the grid. A width of 16 crosses the whole compression in about four grid steps, and the trapezoid overshoots. The conclusion of that table stands: the drifting width fails at its own shell, by about 27 allowances, and nowhere else.

## What this does not show

- **The cells do not interact.** In the coupled problem the high shells change the low modes' couplings. (W) is about dressed couplings, and this test does not reach the dressing.
- **The threshold depends on the cell and the time.** It depends on the cell shape through $\Delta_{\min}$, and on the explicit time through the allowance energy 2.25. The rule does not: a mode is dangerous exactly when its lowest reachable level falls below the allowance energy.
- **Nothing here proves (D.13)** for the coupled Hamiltonian of Statement 35.

## Files

- `scripts/lowest_note_d11_widths.py`: stages `inputs`, `p1`, `p3`, `p4`, `p5` and `p6` (`p6` reruns `p4` first).
- `research/d11-widths-20261228/`: the registration hash, one log per stage, `joint_three_labels.log` (the exploratory joint range), and a README with SHA-256 hashes.
