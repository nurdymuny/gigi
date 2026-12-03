# The lattice hand-off: results

Bee Rosa Davis · 2 December 2026 · Results of [the registration](the-lattice-hand-off-prereg-2026-12-02.md)
(74695b1, committed before any spectrum off Square 3's five backgrounds).

**Every registered gate passed.** The symmetric circle has four hand-offs, and at each one the gauge-fixed edge moves
into the gauge-blind band at the predicted rate, to $2\times10^{-5}$ or better.

**One fix before scoring.** The first launch crashed before writing any number: a LAPACK SVD did not converge inside a
worker. I replaced that SVD with an equivalent construction of the same subspace:
- the projector onto $\ker G^*$, taken from the SVD of $G$ already used in Square 3;
- intersected with the non-blind components by a symmetric eigenproblem.

The two pieces of the split come out at 0 and 1 to $8\times10^{-15}$ at every grid point. No registered quantity
changed.

| Gate | Result |
| --- | --- |
| **H0**, a hand-off exists | **4**, at $s_h=3.764859,\ 4.070731,\ 6.929269,\ 7.235141$. **Pass** |
| **H1**, nesting on the grid | the blind-floor set is the same 187 of 199 points at every $\alpha$ and in the slice, so it is nested trivially. The edge shifts are smaller than the grid step. **Pass** |
| **H2**, the edge rate | Richardson $\alpha(s(\alpha)-s_h)$ against $-c/\Delta_S'$: $-1.830666$ vs $-1.830664$ ($\times10^{-3}$; $1.1\times10^{-6}$); $+2.73682$ vs $+2.73688$ ($1.9\times10^{-5}$); and the mirror pair the same. Every edge moved into the blind band. **Pass** |
| **H3**, critical hand-offs | none of the four is critical ($\lVert\nabla S\rVert=23.9$ and $15.7$), so the gate is vacuous. The critical points are $s=0,\tfrac12,5$, and none hosts a hand-off. **Pass (vacuous)** |
| **H4**, the floor's value | at every refined gauge-fixed edge, the floor of $A(\alpha)$ equals the slice's gauge-blind floor to $\le3\times10^{-13}$ relative. **Pass** |

## The two windows

The floor belongs to a gauge-blind mode everywhere on the circle except two windows:
$$
3.764859<s<4.070731\qquad\text{and}\qquad 6.929269<s<7.235141 .
$$
They are mirror images under $s\mapsto11-s$, which is the $s\mapsto1-s$ symmetry seen in Square 3, taken mod 10.

| edge | rival multiplet | $c$ | $\Delta_S'$ | edge shift at $\alpha=1$ | first-order prediction |
| --- | --- | --- | --- | --- | --- |
| 3.764859 (left) | 9-fold, in a 36-dim component | $-2.7615\times10^{-4}$ | $-0.1508$ | $-0.001646$ | $-0.001831$ |
| 4.070731 (right) | 8-fold, in a 24-dim component | $-2.9770\times10^{-4}$ | $+0.1088$ | $+0.001939$ | $+0.002737$ |

- **Inside the windows the background is badly unstable** (floor about $-1.9$ to $-2.1$). The unstable direction
  there meets the gauge, and two different non-blind multiplets hold the floor at the two ends.
- **At $\alpha=1$ the gauge-fixed reading widens each window,** by $0.0036$ in $s$ out of $0.306$ (about 1%). At
  large $\alpha$ the widening vanishes as $1/\alpha$.

Receipts: [`research/gauge-observer-20261202/handoff.py`](../../research/gauge-observer-20261202/handoff.py) →
`handoff.json`.

**Correction after review (later the same day).** These backgrounds are not stationary points of the action. A
negative slice floor here is a direction of negative curvature at a non-critical field. It is not the instability of
a solution, and "a lattice Helike" overstates it: at the sampled backgrounds the blind eigenvalue is the floor and does
not move with the penalty. The $s\mapsto1-s$ mirror is now proved (vertex inversion followed by a gauge transformation;
*What the Gauge Cannot Reach*, v0.3, Proposition on the exact reflection).
