# The gauge reads a rough field low

Bee Rosa Davis · 2 December 2026 · Research note for the mode-by-mode test. It was
[registered first](the-observer-without-symmetry-prereg-2026-12-02.md); the scored record is
[here](the-observer-without-symmetry-results-2026-12-02.md). Follows
[Where the observer shows, on a lattice](where-the-observer-shows-on-a-lattice-2026-12-02.md), and is now §3.3 of
*What the Gauge Cannot Reach* (v0.3).

**PROVED / COMPUTED / OPEN.**

## The question

On the 600-cell, the selection rule did its work through a symmetry. The 298 gauge-blind directions lived in
representations the sites could not carry, so the gauge-fixing weight could not touch them. But the backgrounds there
were chosen to keep the whole symmetry group, and a real lattice computation does not get to choose.

First, a correction to myself. I had written that the engine's lattice "has no symmetry group." It does. The
periodic cubic lattice, the cubed sphere and the buckyball are all highly symmetric. What has no symmetry is the
*field* on them: a heatbath configuration, or one partway along a smoothing flow, is invariant under nothing. So the
question is about generic fields. When nothing protects any mode, what decides how much the gauge-fixing weight
moves it?

## What the algebra says

**PROVED.** Take a slice mode $v$ (an eigenvector of the gauge-orthogonal Hessian) and write $w=Q^*Hv$ for its
coupling to the gauge range.
- **The mode's rate.** A gauge-fixed reading shifts it by $c/\alpha$ with
  $$c=-w^*K^{-1}w,\qquad \frac{\lVert w\rVert^2}{\sigma_{\max}(G)^2}\le-c\le\frac{\lVert w\rVert^2}{\sigma_{\min,+}(G)^2}.$$
  If $w=0$ the mode is exact at every $\alpha$, with or without a symmetry.
- **The coupling comes from not being a solution.** The action is gauge invariant, so $G^*\nabla S=0$ at every field.
  Differentiating that identity gives
  $$G^*HX=-(\partial_XG)^*\nabla S .$$
  So the coupling is bounded by the residual gradient: $-c\le\lVert\partial G\rVert^2\lVert\nabla S\rVert^2/\sigma_{\min,+}^4$.
  At a solution it vanishes, which is the decoupling the paper proves at critical points. Away from one, it is
  quadratic in how far off you are.

In words: the gauge can only reach a mode through the part of the field that is not yet settled.

## What the engine's lattices did

**COMPUTED** (registered; SU(2) Wilson action on the engine's $D=4$, $L=4$ cubic graph and on the buckyball).

- **Nothing was protected.** At every heatbath field, every low slice mode I scored had a rate of at least $0.007$ of
  the slice scale on the cubic graph, and at least $0.26$ on the buckyball.
- **The reading is off by a lot.** At $\alpha=1$ the gauge-fixed floor sat below the gauge-invariant floor by
  $0.03$ to $0.27$ on the cubic graph and by up to $1.08$ on the buckyball, against floors of $-1.7$ to $-3.8$. These
  fields are not solutions, so a negative floor is a direction of negative curvature, not an instability.
- **Smoothing brings the readings together, quadratically.** Along the gradient flow:

| flow step | $\lVert\nabla S\rVert$ | the floor's $\lvert c\rvert$ | gauge-fixed minus slice, at $\alpha=1$ |
| --- | --- | --- | --- |
| 0 | 74.8 | $4.8\times10^{-2}$ | $-0.035$ |
| 162 | 7.47 | $7.4\times10^{-3}$ | $-0.0070$ |
| 515 | 0.748 | $7.0\times10^{-5}$ | $-8.6\times10^{-5}$ |
| 1,305 | 0.0748 | $9.7\times10^{-8}$ | $-2.2\times10^{-7}$ |
| 2,162 | 0.00747 | $9.6\times10^{-10}$ | $-2.2\times10^{-9}$ |

  The last decade has slope $2.00$. The registered gate fitted the last four samples, got $2.35$, and failed. The
  earlier decades are steeper.

**Something I did not predict.** Near the end of the flow, the gauge map's smallest singular value fell in proportion
to the gradient. The field is approaching a flat connection with a continuous stabilizer, so one gauge direction is
turning into a symmetry. That makes my bound vacuous there, and yet the floor's coupling still shrank like the square
of the gradient. The floor stays away from the direction that is becoming a symmetry. I do not know why yet.

## Where I got it wrong

Three of the five registered gates failed. They stay failed, and each one taught me something about doing this
properly.
- **A finite-difference check.** The error grew as I shrank the step: that is round-off in differences of an action
  of size $10^3$, and my step was too small for it. The Hessian was right.
- **The $c/\alpha$ law needs a large $\alpha$, and "large" depends on the field.** It needs $\alpha\sigma_{\min,+}^2$
  to dominate the gauge block of $H$. At $\alpha=64$ and $128$ it did not on the buckyball, or late in the flow; at one
  flow sample the shift even had the wrong sign. Followed to larger $\alpha$ through the Schur complement, every
  failing mode approaches its predicted $c$, starting around $\alpha\sim10^3$ to $10^5$.
- **"Isolated" has to mean isolated compared with $\lvert c\rvert/\alpha$.** I registered a fixed relative gap of
  $10^{-6}$. On the buckyball, two modes closer than $\lvert c\rvert/\alpha$ mixed, and no single-mode formula can
  describe that.

## What I take from it

- **The selection rule is the exact case of a smooth law.** On a symmetric background, the modes the gauge cannot
  carry have $c=0$ exactly. On a generic field nothing is exact, but the gauge's reach is set by the residual
  gradient, and in these runs it vanished like its square.
- **For the engine:** a gauge-fixed spectrum of a rough configuration can be wrong by a sizeable fraction of its
  floor, and the error has a definite sign: it always reads low. After smoothing, the error is quadratic in what is
  left of the gradient. So smooth before reading a floor, or read it on the slice.
- **A warning that cost me three gates:** near a field that is gaining a symmetry, the gauge map degenerates. No fixed
  $\alpha$ is then large enough for the $1/\alpha$ picture, and the slice is the only reading that does not depend on
  the choice.

**What stays open.**
- **Why the floor decouples from an emerging stabilizer** like $\lVert\nabla S\rVert^2$, even though the bound fails
  there.
- **Larger lattices.** These runs used $L=4$ and the buckyball. The engine's $L=12$ target needs sparse methods for the
  slice.
- **A continuum identification.** Nothing here connects these lattice modes to Helike by a continuum limit.

Receipts: [`research/gauge-observer-20261202/modewise.py`](../../research/gauge-observer-20261202/modewise.py) →
`modewise.json`; `modewise_posthoc.py` → `modewise_posthoc.json`.
