# Does positive x lose gauge-invariantly? Results

Bee Rosa Davis · 2 December 2026 · Results of
[the registration](does-positive-x-lose-gauge-invariantly-prereg-2026-12-02.md) (committed before this computation).

**COMPUTED.**
- **The gates all passed.** Every registered gate (P0 to P4) passed.
- **Read them with one caveat: the scored points mostly did not test the mechanism.** At most of them the twist is
  already undercut in sector 0 or 1.
- **The points that do test it support the gauge-invariant claim:**
  - two field points where the gauge-invariant band survives every low sector, and then loses to sector 70 or 71;
  - the slice gap's slope matching $-8x/\sqrt t$ to five digits;
  - the gauge component of the trial state shrinking as $l$ grows.

  "Positive $x$ loses" holds gauge-invariantly wherever the computation reaches, and the proof sketch's ingredients
  hold. It is not yet a proof.

## Registered gates

| Gate | Result |
| --- | --- |
| **P0**, interlacing in every sector; the paper's bound | pass at all scored points |
| **P1**, the slice also undercuts, with $j_S\ge j_A$ | pass at all 17 scored points |
| **P2**, $j_S-j_A\le20$ | pass at all scored points |
| **P3**, the slice slope on $l\in[20,40]$ | $(3,1.5,0.5)$: $-2.3094$ against $-8x/\sqrt t=-2.3094$; $(2.7,1.3,0.5)$: $-2.4343$ against $-2.4343$. **Pass** |
| **P4**, growth of $\sigma_l$ | exponents **0.935** and **0.940** (registered $\ge0.9$). **Pass** |

## The caveat

At 15 of the 17 scored points $j_S=j_A\in\{0,1\}$. Those points lie outside the sectors-$j\le12$ edges, so sector 0 or 1
already undercuts the twist in both operators. The registration chose its points from the paper's high-sector bound,
$2l_A\le60$, not from where the low sectors still let the twist survive. So P1 and P2 mostly passed for a reason
unrelated to the high-sector mechanism. I report that plainly.

## The points that test the mechanism (registered as reported only, not scored)

| $(t,y,x)$ | inside the $j\le12$ slice band? | $j_A$ | $j_S$ | paper bound |
| --- | --- | --- | --- | --- |
| $(8,\sqrt8,0.1)$ | yes (slice edge $+0.138$) | 4 | **70** | 218 |
| $(8,\sqrt8,0.2)$ | no | 1 | 4 | 105 |
| $(12,\sqrt{12},0.2)$ | yes (slice edge $+0.329$) | **71** | **71** | 195 |
| $(12,\sqrt{12},0.5)$ | no | 1 | 1 | 71 |
| $(8,\sqrt8,0.05)$, $(12,\sqrt{12},0.05)$, $(12,\sqrt{12},0.1)$ | yes | none $\le80$ | none $\le80$ | 444 to 819 |
| $(3,1.5,0.05)$ | no | 0 | 0 | 74 |

- **$(8,\sqrt8,0.1)$ is the case the question was about.** The gauge-fixed operator loses already at $j=4$. The
  gauge-invariant one survives every sector up to $j=69$, then loses at $j=70$, well before the paper's trial-state
  bound of 218. Projecting cost 66 sectors here, far more than P2's 20 (that point was not scored). **Positive $x$
  loses gauge-invariantly here too, but much later.**
- **$(12,\sqrt{12},0.2)$:** both operators lose first at $j=71$. The true minimum falls faster than the trial state's
  bound (195).
- **Three points need $j>80$ in both operators.** They are unresolved by this computation; nothing failed there.

## The proof sketch, with its ingredients measured

Let $e$ be the trial state, $\Pi$ the projector onto $\ker G^*$, and $g=e-\Pi e$. Then
$$
\lVert g\rVert\le\frac{\lVert G^*e\rVert}{\sigma_l}=\frac{y}{\sigma_l},
$$
and
$$
\frac{\langle\Pi e,H\Pi e\rangle}{\lVert\Pi e\rVert^2}-\lambda_{2l}
=\underbrace{\Big(-\tfrac{8lx}{\sqrt t}+O(1)\Big)}_{\text{paper, for }H+GG^*}
-y^2+O\!\big(\lVert g\rVert\,\lVert He\rVert\big)+O\!\big(\lVert g\rVert^2\lVert H\rVert\big).
$$
With $\lVert He\rVert=O(l)$, $\lVert H\rVert=O(l^2)$ on the block, and $\sigma_l\gtrsim l^{\gamma}$, the corrections
are $O(l^{1-\gamma})$ and $O(l^{2-2\gamma})$. **Any $\gamma>1/2$ keeps both below the linear term**, so the projected
trial state falls below the twist at a finite $l$. That means positive $x$ loses gauge-invariantly, at every $x>0$.

**Measured:** $\gamma\approx0.94$ on $l\in[10,40]$ at both points, well above $1/2$. Also, the slice gap's slope equals
the trial slope to five digits, so the near-top state really is the minimiser asymptotically.

**What would make it a proof:** a lower bound $\sigma_l\ge c\,l^{\gamma}$ with $\gamma>1/2$, for the charge-$l$ block
of $G$ at the near-top weights. $G$ there contains the derivative $\rho/\sqrt g$, whose singular values on high-weight
states are of order $l$, so I expect $\gamma=1$ with an explicit $c$ from the block rows. That is a finite symbolic
computation of the kind the paper already does for its $e_\pm$ identities.

## What it says for *By Enough*

- **The qualitative claim survives the change of observer, as far as the computation reaches.** Helike's
  gauge-invariant band is bounded on the positive side too. The mechanism is the same (high sectors, charge $l$), but
  it can take many more sectors to arrive: 70 against 4 at $(8,\sqrt8,0.1)$.
- **The gauge-fixed operator reaches the conclusion much sooner,** because it reads the competitors low. That is the
  observer again, now in the high sectors.

**Next.** Prove the $\sigma_l$ bound symbolically, and the theorem becomes gauge-invariant. The three unresolved
points need sectors above 80, or the theorem.

Receipt: [`research/gauge-observer-20261202/xpos.py`](../../research/gauge-observer-20261202/xpos.py) → `xpos.json`.
