# Where the observer shows, on a lattice

Bee Rosa Davis · 2 December 2026 · Research note. Test [registered first](the-lattice-hand-off-prereg-2026-12-02.md);
[results here](the-lattice-hand-off-results-2026-12-02.md). Follows
[What the gauge cannot reach, on a lattice](what-the-gauge-cannot-reach-on-a-lattice-2026-12-02.md).

**PROVED / COMPUTED / OPEN.**

## The question

Square 3 found a lattice Helike: on the 600-cell the floor was gauge-blind at every background I tried, so the
gauge-fixed reading got it exactly, and the observer had nothing to move. On the sphere, the observer showed at
Helike's band edges, where the floor passes from her to a rival the gauge can reach. So I wanted a lattice hand-off,
and a check that the observer shows there by the amount the sphere's theory says.

## The backgrounds are one circle

The selection rule needs the full symmetry $2I\times2I$. A link field $U_{g\to gh}=f(h)$ keeps it exactly when
$f(khk^{-1})=k\,f(h)\,k^{-1}$. For a shell element $h$ (a turn of $2\pi/5$ about an axis $\hat n_h$), that forces
$$
f(h)=\cos\theta\,I+\sin\theta\,(-i\hat n_h\!\cdot\!\sigma)=h^{s},\qquad \theta=\frac{s\pi}{5},\quad s\in[0,10).
$$
**PROVED.** There is no other symmetric background. Square 3 had looked at a fifth of this circle.

## The edge law, carried over

**PROVED / DERIVED.** Write $\lambda_B(s)$ for the gauge-blind floor and $\lambda_R^S(s)$ for the lowest slice mode
the gauge can reach, and let $\Delta_S=\lambda_R^S-\lambda_B$.
- **The blind floor is the same in every reading.** That is the selection rule.
- **Every reachable mode is read low,** below its slice value (Cauchy), and it rises with $\alpha$ (Weyl).
- **So the blind band shrinks in every gauge-fixed reading,** and the readings nest: $B(\alpha_1)\subseteq B(\alpha_2)\subseteq B_S$.
- **The edge law.** At a hand-off $s_h$, the rival is read low by $c/\alpha$, with
  $c=\lambda_{\min}(-V^*CK^{-1}C^*V)\le0$. So
  $$
  s(\alpha)-s_h=-\frac{c}{\alpha\,\Delta_S'(s_h)}+O(\alpha^{-2}),
  $$
  always into the band.

It is the sphere's Proposition 3, with the charge sector replaced by an isotypic component.

## What the lattice did

**COMPUTED** (every registered gate passed).
- **Four hand-offs, in two windows.** The floor is gauge-blind everywhere on the circle except
  $3.7649<s<4.0707$ and its mirror $6.9293<s<7.2351$. The two windows are images under $s\mapsto11-s$.
- **Inside the windows the background is badly unstable,** with the floor near $-2$. The unstable direction there
  is one the gauge can reach. Two different multiplets hold the floor, a 9-fold one at the left edge and an 8-fold one
  at the right.
- **The edges move exactly as the law says.** At every edge, the shift of the gauge-fixed edge, scaled by $\alpha$,
  matches $-c/\Delta_S'$:
  - $-1.830666$ against $-1.830664$ ($\times10^{-3}$) at the left edge;
  - $2.73682$ against $2.73688$ at the right edge.

  Every edge moved into the blind band.
- **The floor's value is not the observer's.** At each gauge-fixed edge, the floor of $A(\alpha)$ is the gauge-blind
  value to $10^{-13}$. The observer moved *where* the hand-off happens, never the value of the mode it cannot reach.

| | left edge | right edge |
| --- | --- | --- |
| slice (gauge-invariant) | 3.764859 | 4.070731 |
| $\alpha=1$ | 3.763213 | 4.072670 |
| $\alpha=128$ | 3.764845 | 4.070752 |

## What I take from it

- **The observer shows exactly at the hand-off, and nowhere else.**
  - Over the gauge-blind band it cannot move anything.
  - At the band's edges it moves the hand-off, by $c/\alpha$, toward the reachable side.
  - At $\alpha=1$ it widens each unstable window by about 1%.

  That is Helike's band on the sphere, in a setting with no continuous charge at all.
- **The structure is the same three pieces everywhere I have looked.**
  1. A floor the observer cannot reach.
  2. Rivals it reads low by a Schur complement.
  3. Edges that move inward by that amount over the slope.

  On the sphere the pieces were charges. In the plasma they were a spring and a trace. Here they are representations.
- **For a lattice computation this is a usable rule.**
  - **Before the run:** list the gauge-blind representations from a character table.
  - **During the run:** watch for where the floor changes component.
  - **Only there** can the gauge-fixing weight matter, and by an amount the slice predicts.

**What stays open.**
- **The mirror $s\mapsto11-s$** is observed to many digits in every quantity but not yet proved. I believe it is the
  gauge equivalence $h^{1-s}=h\cdot h^{-s}$.
- **The engine's lattice** has no symmetry group. The natural next step is a mode-by-mode version: track the overlap
  of the floor with $\operatorname{range}G$, and see whether $\alpha$-dependence switches on only where that overlap
  does.
- **Why $c$ is small here.** $|c|$ is about $3\times10^{-4}$, against $4$ at Helike's lower edge on the sphere. I have
  not worked out which features of the 600-cell's gauge coupling make it small.

Receipts: [`research/gauge-observer-20261202/handoff.py`](../../research/gauge-observer-20261202/handoff.py) →
`handoff.json`.

**Correction after review (later the same day).** These backgrounds are not stationary points of the action. A
negative slice floor here is a direction of negative curvature at a non-critical field. It is not the instability of
a solution, and "a lattice Helike" overstates it: at the sampled backgrounds the blind eigenvalue is the floor and does
not move with the penalty. The $s\mapsto1-s$ mirror is now proved (vertex inversion followed by a gauge transformation;
*What the Gauge Cannot Reach*, v0.3, Proposition on the exact reflection).
