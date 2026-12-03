# The observer can delay her loss, not prevent it

Bee Rosa Davis · 2 December 2026 · Research note. The proof is
[registered here](positive-x-loses-gauge-invariantly-proof-prereg-2026-12-02.md), with
[its checks here](positive-x-loses-gauge-invariantly-results-2026-12-02.md).

**FELT / PROVED / COMPUTED.**

## The worry

Once I knew the gauge was an observer, one sentence in *By Enough* began to bother me: *for $x>0$ the twist is not the
floor of every sector.* That theorem is proved for $H+GG^*$, the gauge-fixed reading. Today showed that this reading
always sees Helike's competitors a little low. So a loss proved in the gauge-fixed reading might be partly the
observer's doing. And the band inequality runs the wrong way to help: the gauge-invariant band contains the
gauge-fixed one, not the reverse.

The computation made the worry concrete. At $(t,y,x)=(8,\sqrt8,0.1)$ the gauge-fixed reading loses Helike at sector 4.
The gauge-invariant reading keeps her through sector 69. Was the loss real, or only the reading?

## Why the paper's witness had to be moved

The paper's proof uses a single trial state $e$: the top weight $m=l$ of type $(1,-1)$, with charge $l$, one notch
below Helike's $l+2$. Its energy in the gauge-fixed reading, measured from Helike's, is
$$
\Phi(l)=-\frac{8lx}{\sqrt t}-4\sqrt t\,x+4y^2-\frac{8x}{\sqrt t},
$$
which falls without bound in $l$ when $x>0$. But $e$ is not gauge-orthogonal: $\lVert G^*e\rVert^2=y^2$. To use it in
the gauge-invariant Hessian I have to project it onto $\ker G^*$, and projecting can raise its energy. The question is
by how much.

## How much the projection costs

**PROVED (Lemma A).** The gauge component of $e$ is at most $y/\sigma_l$, where $\sigma_l$ is the smallest singular
value of the gauge map on charge $l$. Split the gauge map as $G=D+\mathrm{Ad}$.
- **The derivative part is exact.** It acts only on the sphere's representation, and
  $$D^*D=4\Big(\tfrac{J_0^2}{t}+J_1^2+J_2^2\Big)=4\Big(l(l+1)-\big(1-\tfrac1t\big)m^2\Big).$$
  A charge-$l$ gauge parameter has weight $m=l$ or $l-1$, nothing else. So
  $$\sigma_{\min}(D)^2=4\min\!\big(l+\tfrac{l^2}{t},\;3l-1+\tfrac{(l-1)^2}{t}\big)\sim\frac{4l^2}{t}.$$
- **The background part is bounded:** $\lVert\mathrm{Ad}\rVert\le\sqrt{x^2+2y^2}$, whatever $l$ is.
- **So, by Weyl,**
  $$\sigma_l\;\ge\;2\sqrt{\min\!\big(l+\tfrac{l^2}{t},\;3l-1+\tfrac{(l-1)^2}{t}\big)}-\sqrt{x^2+2y^2}\;\approx\;\frac{2l}{\sqrt t}.$$

The faster the mode turns over the sphere, the harder it is for a gauge transformation to imitate it. That is the
whole idea.

**PROVED (Lemma B).** Write $Ae=\lambda_e e+r$ for the gauge-fixed operator $A$, and $\varepsilon=y/\sigma_l$. The
projected state's energy exceeds $e$'s by at most
$$
\Theta(l)=\frac{2\varepsilon\lVert r\rVert+\varepsilon^2\lVert A-\lambda_e\rVert_{(l)}}{1-\varepsilon^2}.
$$
The paper's block rows say what each piece does as $l$ grows.
- **$\lVert r\rVert$ grows like $\sqrt l$.** At the top weight, only the lowering ladder $2\sqrt{2l}$ reaches $e$.
- **$\lVert A-\lambda_e\rVert$ grows like $l$.** The block's diagonal differences are linear in $l$, because the
  $l^2$ terms cancel.
- **$\varepsilon$ shrinks like $1/l$.**

So $\Theta(l)=O(l^{-1/2})$: **the cost of making the witness gauge-invariant vanishes.**

**PROVED (Theorem C).** The gauge-invariant gap in sector $2l$ is at most $\Phi(l)+\Theta(l)$. For $x>0$, $\Phi$ falls
linearly and $\Theta$ goes to zero, so the gap goes negative. **For every $x>0$, Helike loses in the gauge-invariant
Hessian too.**

## What the numbers said

**COMPUTED** (registered checks, all passed).
- **The paper's identity** is reproduced from its rows to $6\times10^{-13}$.
- **Lemma A** is never violated; the smallest margin is 0.61.
- **The whole bound chain** holds at all 1,792 point-and-sector pairs I could compute, with the smallest margin 1.31.
- **The predicted rate** is right: $\lVert r\rVert$ grows like $l^{0.47}$, the derived $\sqrt l$.
- **The theorem is conservative:** at $(8,\sqrt8,0.1)$ it guarantees an undercut by sector 285; the computation finds
  one at 70.

## What I take from it

- **The loss was real.** The gauge-fixed reading did not invent it; it only saw it early. The gauge-invariant
  Hessian holds Helike for dozens of sectors longer, and then loses her for the same reason. A faster-turning
  disturbance of charge $l$ undercuts her once the field along her circle turns *with* her ($x>0$).
- **The observer can delay her loss, not prevent it.** That is the shape of the whole day. The observer shifts edges
  by an amount it controls: $c/\alpha$ at the band's ends, and $\Theta(l)$ in the high sectors. It cannot change what
  is invariant. Helike's eigenvalue never moved, and now her loss at positive $x$ does not either.
- ***By Enough*'s band is a gauge-invariant object on both sides.** It is one interval, wider than the gauge-fixed
  reading showed, bounded below by the sector-0 rival and above by high sectors, for every observer.

**Remaining, stated plainly.**
- **The explicit guaranteed sectors** come from evaluating $\Theta$ on a grid. A monotone bound on $\Theta$ for large
  $l$ would make each explicit sector rigorous; the existence statement does not need it.
- **The block rows** are the ones *By Enough* verified symbolically, and the proof takes them as given.

## Sources

- *By Enough, But Not Too Much*: [doi:10.5281/zenodo.24472820](https://doi.org/10.5281/zenodo.24472820), Theorem
  *x > 0 loses* and its block rows.
- The gauge as an observer, the slice as the orbit-space Hessian, and nesting:
  [Helike does not see the gauge; her edges do](helike-does-not-see-the-gauge-2026-12-02.md).
- Weyl's inequality for singular values: R. Horn and C. Johnson, *Matrix Analysis*, 2nd ed. (Cambridge University
  Press, 2013), Ch. 7.
- Receipt: [`research/gauge-observer-20261202/sigma.py`](../../research/gauge-observer-20261202/sigma.py).

**Correction after review (later the same day).** The guaranteed sectors above (for example 285 at
$(8,\sqrt8,0.1)$, and 536, 515 and 971) come from evaluating a sufficient bound on a sampled grid. They are estimates,
not certified tail cutoffs. The existence statement does not use them. A decreasing tail bound is in the
[v2 review draft of *By Enough*](https://github.com/nurdymuny/gigi/blob/6c68edc5/docs/papers/by-enough/paper.pdf).
The receipt also holds 1,811 eligible point-sector checks, not 1,792.
