# Does positive x lose gauge-invariantly? Registration

Bee Rosa Davis · 2 December 2026 · Pre-registration, committed before the computation. The open question of
[By Enough without an observer: results](by-enough-without-an-observer-results-2026-12-02.md).

## The question

*By Enough*, Theorem *x > 0 loses* (§ "The region is bounded"), proves that for $x>0$ the twist is not the floor of
every sector of $H+GG^*$. In sector $j=2l$ the state $e_-$ (weight $m=l$, type $(1,-1)$, charge $l$) has
$$
\langle e_-,(H+GG^*)e_-\rangle-\lambda_{2l}=-\frac{8lx}{\sqrt t}-4\sqrt t\,x+4y^2-\frac{8x}{\sqrt t},
$$
which is negative for every $l$ above
$$
l_A=\frac{\sqrt t\,(4y^2-4\sqrt t\,x-8x/\sqrt t)}{8x}.
$$
The paper says the gauge-invariant version is supported but not proved, because $\lVert G^*e_-\rVert^2=y^2$: the
trial state is not gauge-orthogonal, and projecting it onto $\ker G^*$ can raise its Rayleigh quotient. Nesting
($B(1)\subseteq B_S$) runs the wrong way to help.

## The argument I expect to work (a sketch; part of what is tested)

Let $e=e_-$, let $\Pi$ be the orthogonal projector onto $\ker G^*$, and write $e=\Pi e+g$ with $g$ in the gauge range.
- **The gauge component is small.** $\lVert g\rVert\le\lVert G^*e\rVert/\sigma_l=y/\sigma_l$, where $\sigma_l$ is the
  smallest singular value of $G$ on $e$'s charge block.
- **It shrinks with $l$.** $G$ contains the derivative $\rho/\sqrt{g}$, which grows like $l$ on high-weight states. I
  expect $\sigma_l\gtrsim l$ for the near-top weights, so $\lVert g\rVert=O(1/l)$.
- **So projecting costs $O(1)$.** In the expansion
  $$
  \frac{\langle\Pi e,H\Pi e\rangle}{\lVert\Pi e\rVert^2}=\langle e,He\rangle-2\,\mathrm{Re}\langle g,He\rangle+\langle g,Hg\rangle+O(\lVert g\rVert^2\langle e,He\rangle),
  $$
  $\lVert He\rVert=O(l)$ and $\lVert H\rVert$ on the block is $O(l^2)$, so every correction is $O(1)$, while
  $\langle e,(H+GG^*)e\rangle-\lambda$ falls like $-8lx/\sqrt t$. Also $\langle e,GG^*e\rangle=y^2$ is
  $l$-independent.
- **The conclusion:** the projected trial falls below the twist at some finite $l_S$, so positive $x$ loses
  gauge-invariantly, at every $x>0$, in sectors above some $l_S(x,y,t)$.

## Test

Use the hash-checked builder. In sectors $j=0,\dots,80$, compute two sector spectra, the slice $S=P^*HP$ (with $P$ an
orthonormal basis of $\ker G^*$) and $A(1)=H+GG^*$, each with two copies of the twist eigenvalue removed. The test
points are:

| $(t,y)$ | $x$ values scored (paper threshold $2l_A\le60$) | reported only |
| --- | --- | --- |
| $(3,1.5)$ | 0.1, 0.2, 0.5, 1.0 | 0.05 |
| $(2.7,1.3)$ | 0.05, 0.1, 0.2, 0.5, 1.0 | |
| $(8,\sqrt8)$ | 0.5, 1.0 | 0.05, 0.1, 0.2 |
| $(12,\sqrt{12})$ | 1.0 | 0.05 to 0.5 |
| $(12,0.5)$ | 0.05 to 1.0 | |

For each point and operator, $j_O$ is the smallest $j$ at which the lowest non-twist eigenvalue lies below the twist.

## Predictions

- **P0 (controls).**
  - **Interlacing,** in every sector computed: the slice's lowest non-twist eigenvalue is at or above
    $A(1)$'s, to $10^{-10}$.
  - **The paper's theorem:** $A(1)$ undercuts by $j_A\le\lceil2l_A\rceil+1$ at every scored point.
- **P1 (the answer).** At **every** scored point the slice also undercuts within $j\le80$, so positive $x$ loses
  gauge-invariantly there. And $j_S\ge j_A$.
- **P2 (the cost of projecting is bounded).** At every scored point the slice falls behind by a **bounded** number of
  sectors: $j_S-j_A\le20$.
- **P3 (the slope).** At $(3,1.5,0.5)$ and $(2.7,1.3,0.5)$, fit the slice gap $g_S(l)$ (lowest non-twist minus twist)
  on $l\in[20,40]$ with $a+bl+c/l$. The predicted slope is $b\le-0.9\cdot8x/\sqrt t$: at least about as steep as the
  trial state's. The true minimum can only fall faster than a Rayleigh quotient.
- **P4 (the ingredient).** At the same two points, the gauge component $\lVert g\rVert$ of the charge-$l$ near-top
  trial falls like $1/l$. The bound $y/\sigma_l$ is used, with $\sigma_l$ the smallest singular value of $G$ on the
  charge-$l$ block, and a fit of $\log\sigma_l$ against $\log l$ on $l\in[10,40]$ must give an exponent $\ge0.9$.

**What would count against me.** A scored point where the slice never undercuts within $j\le80$ while $A(1)$ does well
inside that range (P1). That would mean projecting removes the paper's mechanism, and the gauge-invariant band could
genuinely extend to positive $x$. P4 failing ($\sigma_l$ not growing) would break the sketch even if P1 held
numerically.

Results will go in a separate note.
