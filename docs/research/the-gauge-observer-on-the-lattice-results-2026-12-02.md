# The gauge observer on the lattice: results

Bee Rosa Davis · 2 December 2026 · Results of
[the registration](the-gauge-observer-on-the-lattice-prereg-2026-12-02.md) (bab0e8d, committed before any Hessian
was built).

**The selection rule holds on the lattice.** Of 2,160 link directions on the 600-cell, 298 lie in representations a
gauge transformation cannot produce. On those, the spectrum is the same for every gauge-fixing weight, to
$10^{-15}$. Every other prediction passed. One registered gate, L1 at $s=0.8$, failed on a tolerance by
round-off; it is kept as failed.

## Scored as registered

| Gate | Result |
| --- | --- |
| **C0**, controls | symmetry commutators $1.5\times10^{-13}$; exact Hessian against second differences of the action $3.6\times10^{-8}$ relative; $\lVert HG\rVert=0$ at $s=0$ and $1.5\times10^{-13}$ at $s=1$. **Pass** |
| **L0**, the rule has content | 39 isotypic components: **17 gauge-blind** (298 dimensions) and 22 that meet the gauge. **Pass** |
| **L1**, the selection rule | spectrum on the gauge-blind components identical at every $\alpha$ to $\le1.4\times10^{-15}$ relative, invariant under $A(\alpha)$ to $\le7\times10^{-13}$, and equal to the slice's; $\lVert G^*B\rVert\le2\times10^{-13}$ at $s=0.2,0.35,0.65$ but **$7.0\times10^{-12}$ at $s=0.8$**, against $10^{-12}$. **Fail** (one tolerance, one point) |
| **L2**, nesting | never decreasing in $\alpha$ by more than $9\times10^{-13}$; never above the slice by more than $1\times10^{-12}$. **Pass** |
| **L3**, the rate | rival $c$: $-1.88261\times10^{-5}$ predicted, $-1.88261\times10^{-5}$ measured ($s=0.2$, $1.4\times10^{-6}$); $-5.72294\times10^{-4}$ predicted, $-5.72294\times10^{-4}$ measured ($s=0.35$, $8\times10^{-7}$); the same at $s=0.65$ and $0.8$. **Pass** |
| **L4**, the critical control | $s_*=0.5$ (to $10^{-14}$), $\lVert\nabla S\rVert=3\times10^{-12}$, $\lVert HG\rVert=8\times10^{-14}$, rival $c=-3\times10^{-30}$ (measured $-9\times10^{-11}$). **Pass** |

**The L1 failure, post hoc** (`lattice_posthoc.py`). I recomputed the gauge-blind block at $s=0.8$ with three fresh
random class-sum combinations. $\lVert G^*B\rVert$ came out $1.3\times10^{-13}$, $4.6\times10^{-13}$ and
$2.8\times10^{-12}$, about $10^{-13}$ relative to $\lVert G\rVert=3.95$. The number depends on the random combination,
not on the physics. It is the accuracy of eigenvectors from a 2,160-dimensional diagonalisation, and the absolute
$10^{-12}$ I registered was tighter than that. The spectral half of L1, the half that carries the claim, held to
$10^{-15}$ at every point.

## Reported

| $s$ | $\lVert\nabla S\rVert$ | slice floor | a gauge-blind mode is the floor? | $A(1)$ floor minus slice floor |
| --- | --- | --- | --- | --- |
| 0.2 | 0.441 | $+0.00703$ | **yes** | $4\times10^{-15}$ |
| 0.35 | 0.318 | $-0.04985$ | **yes** | $7\times10^{-16}$ |
| 0.65 | 0.318 | $-0.04985$ | **yes** | $3\times10^{-16}$ |
| 0.8 | 0.441 | $+0.00703$ | **yes** | $3\times10^{-15}$ |

- **There is a lattice Helike.** At every background, the floor of the whole slice is a gauge-blind mode. So the
  gauge-fixed reading gets the floor exactly, whatever $\alpha$ is. At $s=0.35$ and $0.65$ that floor is negative:
  the background is unstable, and the unstable direction is one no gauge choice can hide or create.
- **The rivals sit above and move.** They are the lowest modes that meet the gauge, with multiplicity 9 or 4, and
  they move by $c/\alpha$ from below with small $c$.
- **The spectrum is symmetric under $s\mapsto1-s$** (observed to $10^{-14}$), and the critical point sits exactly at
  $s_*=\tfrac12$. I believe this is a gauge equivalence, since $h^{1-s}=h\cdot h^{-s}$ and $U_{xy}=x^{-1}y$ is pure
  gauge, but I have not written the proof.

## What it means

- **The rule is about representations, not about a continuum charge.** On the sphere, Helike's charge was one notch
  beyond the gauge range. On the lattice, the gauge-blind modes are the representations that the 12-neighbour shell
  brings and the sites do not carry. The proof is the same three lines in both places: equivariance, absence, and
  so $GG^*=0$ there.
- **It answers in advance which lattice features are gauge artifacts.** Before any run, character theory says which
  298 directions cannot depend on the gauge-fixing weight. Everything else is read low by $c/\alpha$ off a critical
  point. At a critical point nothing moves at all, as the control at $s_*=\tfrac12$ shows.
- **The observer's share at the floor was zero here,** because the floor was gauge-blind at every background. On the
  sphere the share was half a unit at Helike's lower edge, because there the floor changed hands to a rival that
  meets the gauge. That is the difference between a floor the observer cannot touch and an edge it can.

**What stays open.**
- **The engine's lattice** has no symmetry group, so the rule cannot be applied there as stated. There it would have
  to become a statement about approximate symmetry, or be tested mode by mode.
- **The $s\mapsto1-s$ symmetry** needs its proof.
- **A background family where the floor changes hands** between a gauge-blind mode and a rival would give the lattice
  version of Helike's band edges, where the observer does show.

Receipts: [`research/gauge-observer-20261202/lattice.py`](../../research/gauge-observer-20261202/lattice.py) →
`lattice.json`; `lattice_posthoc.py` → `lattice_posthoc.json`.

**Correction after review (later the same day).** These backgrounds are not stationary points of the action. A
negative slice floor here is a direction of negative curvature at a non-critical field. It is not the instability of
a solution, and "a lattice Helike" overstates it: at the sampled backgrounds the blind eigenvalue is the floor and does
not move with the penalty. The $s\mapsto1-s$ mirror is now proved (vertex inversion followed by a gauge transformation;
*What the Gauge Cannot Reach*, v0.3, Proposition on the exact reflection).
