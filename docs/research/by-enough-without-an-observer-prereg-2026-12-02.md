# By Enough without an observer: registration

Bee Rosa Davis · 2 December 2026 · Pre-registration, committed before the computation. Square 1 of
[Helike does not see the gauge; her edges do](helike-does-not-see-the-gauge-2026-12-02.md).

## The question

By Theorem 0 of that note, the gauge-orthogonal compression $S$ is the Hessian on the orbit space: the
gauge-invariant second variation. So *By Enough*'s band can be stated with no gauge choice, as the set $B_S$ of fields
on which Helike's copy (the twist) is the floor of every sector of $S$. Theorem 2 guarantees $B(1)\subseteq B_S$,
where $B(1)$ is the band of $H+GG^*$. It does not say which sector bounds $B_S$, whether $B_S$ is still one interval,
or how far it reaches.

The archive already has $B_S$'s **upper** edges (`research/su2-floor-family-20261119/exact_edge.json`) and the Berger
onsets $t_A=2.7311222782$ and $t_*=2.6980269405$, both set by sector 4's charge-0 state. Its **lower** edges, and the
band as a whole, have never been computed.

## Method (fixed now)

- **Fields:** the circle-symmetric family $M=(xe_0,\,ye_1,\,ye_2)$ on the Berger sphere $(t,1,1)$, at the archive's
  27 points: $t\in\{2,2.5,3,4,5,6,8,10,12\}$ and $y\in\{0.5,1.5,\sqrt t\}$.
- **Operators:** sectors $j\le12$, with the hash-checked builder.
  - $S$ is formed per charge block: $H$ compressed to the block's part of $\ker G^*$.
  - $A(1)=H+GG^*$ is formed per charge block.
  - The twist blocks, charges $\pm(l+2)$, are excluded from the competitors.
- **The scan:** $\varphi_O(x)=\min_j[\text{lowest non-twist eigenvalue of }O_j-\lambda_{{\rm tw},j}]$ for $O=S$ or
  $A(1)$, on $x\in[-12,2]$ in steps of 0.05. Every sign change is refined by bracketed root finding to $10^{-12}$.
  The band is $\{\varphi_O\ge0\}$. Holes narrower than the scan step would be missed; that is the stated resolution.
- **The Berger path** $y=\sqrt t$, $x=(2-t)/\sqrt t$. The onset $t(\alpha)$ of $A(\alpha)=H+\alpha GG^*$ is found for
  $\alpha\in\{1,2,4,16,64,128\}$, and the onset $t_*$ of $S$, by bracketed root finding in $[2.6,2.9]$.

## Controls (must pass)

- **C1.** At the three $t=3$ points, the computed upper slice edges reproduce `exact_edge.json`'s `edge_S` to
  $10^{-9}$: $-0.3180610190$, $-0.3515803053$ and $-0.3551872087$. The $A(1)$ upper edges reproduce `edge_A` to the
  same tolerance.
- **C2.** On the Berger path, $t(1)$ reproduces $t_A=2.7311222782$ and the slice onset reproduces
  $t_*=2.6980269405$, both to $10^{-9}$.

## Predictions

- **R1 (Theorem 2, checked).** At all 27 points, $B(1)\subseteq B_S$: both slice edges lie outside, or on, the
  $A(1)$ edges.
- **R2 (one interval).** At all 27 points, $B_S$ is one interval with no holes at the scan's resolution. *By Enough*
  found this for $B(1)$ at 241 points; here it is predicted for the gauge-invariant band.
- **R3 (who sets the lower edge, a guess).** At every point, sector 0's charge-±1 rival sets the slice lower edge, as
  it does for $A(1)$. The setting sector is reported for every edge.
- **R4 (the Berger path, retrodiction plus rate).**
  - **Monotone:** $t(\alpha)$ decreases monotonically from $t_A$ toward $t_*$.
  - **The rate:** $t(\alpha)-t_*\approx-c/(\alpha\,\partial_t\Delta_S)$, with $c=-v^*CK^{-1}C^*v$ the Schur
    coefficient of sector 4's charge-0 competitor at $t_*$, and $\Delta_S$ that competitor's slice gap to the twist
    along the path.
  - **The gate:** the Richardson value from $\alpha=64,128$ agrees with $-c/\partial_t\Delta_S$ to 2%.
- **R5 (report).**
  - **The observer's share at every point:** the slice band, the $A(1)$ band, and the widths added at each edge.
  - **The family view:** *By Enough*'s claims restated as gauge-invariant statements about $B_S$.

**What would count against me.**
- **Against the theorem or the code:** an R1 failure.
- **Against the prediction:** a hole in $B_S$ (R2). That would mean the gauge-invariant band is not one interval,
  even though the gauge-fixed one was. R3 failing just tells who sets the edge.

Results will go in a separate note.
