# The gauge is an observer: results

Bee Rosa Davis · 2 December 2026 · Results of
[The gauge is an observer: registration](the-gauge-is-an-observer-prereg-2026-12-02.md) (committed before this
computation).

**COMPUTED. Every registered gate passed.**
- **Helike does not move.** Her eigenvalue is the same for every gauge observer, in every sector, to rounding.
- **Her competitors do move.** They approach the gauge-orthogonal slice from below at order $1/\alpha$, with the
  coefficient predicted in advance to $10^{-4}$.
- **So her band's edges belong partly to the observer.** At *By Enough*'s gauge fixing ($\alpha=1$), the lower edge
  sits **0.477** in $x$ inside the slice edge, and the upper edge **0.020**.

## Gates

| Gate | Result |
| --- | --- |
| **GA0**, charges of the gauge range | largest charge exactly $l+1$ in all 13 sectors (1.0, 1.5, …, 7.0); the twist's projection onto the gauge range is at most $2\times10^{-15}$. **Pass** |
| **GA1**, the twist does not move | at $x=-4,-3,-1,0$ and every $\alpha$ from 0.5 to 128, the twist eigenvalue of $A(\alpha)$ equals the slice's and the closed form, to at most $9.4\times10^{-13}$ relative, in every sector. **Pass** |
| **GA2**, lower-edge competitor (sector 0, charge 1) | at the slice edge, the Schur coefficient is $c=-4.140682$ predicted against $-4.140309$ by Richardson ($\alpha=64,128$), $9\times10^{-5}$ relative. Below the slice at every $\alpha$. **Pass** |
| **GA2**, upper-edge competitor (sector 4, charge 0) | $c=-0.1794285$ predicted against $-0.1794278$, $4\times10^{-6}$. Below at every $\alpha$. **Pass** |
| **GA3**, lower edge | inside the slice edge and monotone in $\alpha$. Gap coefficient $-c/\lvert\partial_x\Delta_S\rvert=1.018185$ against Richardson $1.018166$. At $\alpha=1$: $-4.611584248322$, matching *By Enough*'s $-4.6115842483$. **Pass** |
| **GA3**, upper edge | inside and monotone; $0.0157562$ against $0.0157561$. At $\alpha=1$: $-0.371581725150206$, matching $-0.3715817251504504$. **Pass** |

**The lower edge, as the observer changes:**

| $\alpha$ | 0.5 | 1 | 2 | 4 | 16 | 64 | 128 | slice |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lower edge | −4.4965 | **−4.6116** | −4.7534 | −4.8831 | −5.0283 | −5.0730 | −5.0808 | **−5.0887** |
| upper edge | −0.7304 | **−0.3716** | −0.3604 | −0.3557 | −0.3526 | −0.3518 | −0.3517 | **−0.3516** |

## GA4: how much of the band is the observer

- **At $\alpha=1$.**
  - **The lower edge:** *By Enough*'s operator puts it at $-4.6116$; the gauge-orthogonal slice puts it at
    $-5.0887$. That is **0.477** in $x$, about 10% of the band, and all of it is the observer.
  - **The upper edge:** it moves by only **0.020**.
  - **Why the difference:** the lower-edge competitor couples to the gauge directions about 23 times more strongly
    ($c=-4.14$ against $-0.18$).
- **At small $\alpha$** the observer adds levels of its own. At $\alpha=0.5$, gauge-type eigenvectors (more than 70%
  of their weight in the gauge range) become the floor in sectors 2 to 12, near $x=0$ and $-1$. That is consistent
  with Theorem 2: such a band is merely smaller. It is also a warning that a weak gauge fixing puts the observer's own
  modes on the floor.

## What it says

- **Helike is gauge-invariant physics.** No observer in this family moves her eigenvalue, because her charge sits one
  step beyond anything a gauge direction can carry. That is a theorem, and it holds numerically to $10^{-12}$.
- **The edges are where the observer shows.**
  - **Why the edges move:** the gauge-fixed operator sees her competitors a little lower than the gauge-orthogonal
    slice does, by $-c/\alpha$ with $c$ a Schur complement.
  - **The size at *By Enough*'s gauge fixing:** at $\alpha=1$ this narrows the band by about half a unit of field
    strength at the bottom and a fiftieth at the top.
  - **The direction:** the band always narrows. Interlacing forbids it from widening.
- **The two published edges were both right.** They were two readings of the same physics. *By Enough*'s
  $H+GG^*$ edges and the floor tests' gauge-orthogonal edges differ by exactly the observer term, with the sign the
  theorem requires and the size the Schur coefficient predicts.

**For the papers.**
- ***By Enough*:** the band can be stated observer-free, as the slice band $[-5.089,-0.352]$ at $t=3$, $y=1.5$, and
  the $H+GG^*$ band is a nested, narrower reading of it.
- **The Floor Theorem:** Helike's floor statement is gauge-observer-invariant wherever she is the floor of the
  gauge-fixed operator at any $\alpha$.
- **The observer's selection rule:** this is the strongest case so far. The selection rule (charge counting) gave
  an exact invariance, and interlacing gave the sign. The Schur complement gave the rate.

**Not claimed.** Only the family $H+\alpha GG^*$ was tested. Other gauge-fixing observers (other gauge conditions or
metrics) are not covered by Theorem 1, although its charge argument applies to any equivariant gauge map.

Receipts: [`research/gauge-observer-20261202/gauge.py`](../../research/gauge-observer-20261202/gauge.py) writes
[`gauge.json`](../../research/gauge-observer-20261202/gauge.json). The Schur step was rewritten once before scoring,
because the first version took slice eigenvectors that mixed a degenerate $\pm$-charge pair and found none. The fix
builds the competitor's slice vector inside its own charge block, as the edge code already did. No gate, threshold
or registered quantity changed.
