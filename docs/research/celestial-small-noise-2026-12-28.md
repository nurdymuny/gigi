# How a little shared noise moves the best reading

*28 December 2026. An exploratory study for [Two Windows, One Curve](../papers/celestial-memory/two-windows.pdf), Section 11. Theorems 11.1 to 11.3 are in the committed draft. Theorem 11.4 (the noise window) is in my 33-page review revision, which is not yet in the repository; I quote its certified numbers. The study answers the small-noise question of my working hypothesis "The Fold, Not Yet a Rival". It was not registered: every number below was computed after the question was posed, and the one prediction I wrote down first turned out wrong (Section 4).*

## In short

The question: at fixed record length (widths 1 to 6) and $p=1$, does an arbitrarily small common noise radius $\eta$ change only what it takes to be exactly optimal, or does it change what an observer should measure?

**Both, at different orders.**
- **What to measure changes at first order.** The best reading is still, to within a few millionths in the range I tested, one compensated pair
  $$W_a=\frac{6\thinspace I_a-a\thinspace I_6}{6-a}.$$
  Its inner width slides inward from 3 as
  $$a(\eta)=3-5.1158\thinspace\eta+O(\eta^2).$$
  That is 2.53 at $\eta=0.1$ (ratio 2.37) and 2.16 at $\eta=0.2$ (ratio 2.78).
- **Keeping the noiseless pair costs a quadratic amount.** Widths 3 and 6 cost
  $$\Delta(\eta)=\tfrac{27}{8}N'(3)^2\eta^2=1.9386\thinspace\eta^2 .$$
  That is about 2% of the optimal error at $\eta=0.1$ and 6% at $\eta=0.2$.
- **Exact optimality changes only at exponentially small order.** Theorem 11.3 says no finite list is optimal once $\eta>0$. What a finite list misses is a smoothing of the moved jump, worth about $e^{-c/\eta}$. At the tested noise levels it is below a few millionths.
- **So the limit $\eta\to0$ is regular.** One width moves linearly, and the error changes quadratically. The singular part, that no finite list attains the optimum, is real but exponentially small.
- **It meets Theorem 11.4 exactly.** For every $p$ I tested (0.3, 0.5, 0.7, 1) the sliding pair reaches the core edge $a=1$ at the $x\to1$ candidate of the lower edge, $\kappa(p-1/5)/(V(1)-\bar V)$, to all twelve printed digits.
  - The certified lower edges sit just above: 0.46513 against 0.46438 at $p=1/2$.
  - In that thin gap the optimum leaves the pair family before locking onto the endpoint rule.
  - The noise window is where the slide hits the wall.
- **The reflection half of the hypothesis is correct, and already in the paper** (Section 8).

## 1. The question

Keep the sixfold record fixed and take $p=1$. In normalized widths the noiseless optimal rule uses widths 3 and 6 and has worst-case error $2/3$ (Theorem 11.1). Call its weight $W_\star$: $1$ on $(0,3)$, $-1$ on $(3,6)$, $0$ beyond.

For any positive common noise radius, no finite list attains the continuum optimum (Theorems 11.3 and 11.4, since $1>p_\ast$). Theorem 11.3 gives a concrete reason: split the jump of $W_\star$ at 3 into two half jumps. The bias rises by $O(h^2)$ while the squared noise norm falls by order $h^2\log(1/h)$. So the noiseless rule always loses. The open question was how much it loses, and how the best weight differs from it. I measure this by the regret of keeping the noiseless rule:
$$\Delta(\eta)=\Bigl[\tfrac23+\eta N(W_\star)\Bigr]-\mathcal E_1(\eta).$$

## 2. Setting

Everything is in the normalization $M=U_0=1$, record $[1,6]$.
- **The objective** is Theorem 11.2: $\mathcal E_p(\eta)=\min_W\lbrace b_p(W)+\eta N(W)\rbrace$ over even $W$ with $W=1$ on $(-1,1)$, $W=0$ off $[-6,6]$ and $\int W=0$.
- **The bias** is the running-maximum integral $b_p(W)=\int_1^\infty R_W(s)\thinspace p s^{-p-1}\thinspace ds$, with $R_W(s)=\operatorname{ess\thinspace sup}_{0<u<s}\lvert1-W(u)\rvert$. For step weights this is the cell form (11.5).
- **The noise norm** comes from the jump formula: for a step weight with jumps $d_i$ at $x_i$, $\pi^2N^2=\sum_{i>j}d_id_j\thinspace m_{ij}^2\log m_{ij}$ with $m_{ij}=\lvert x_i-x_j\rvert$.
- **$W_\star$** has jumps $-1,2,-2,1$ at $-6,-3,3,6$. So
  $$N(W_\star)^2=\frac{108\log(27/16)}{\pi^2},\qquad N(W_\star)=2.392852084 .$$
  The same formula gives the paper's $N(W_0)=0.9086596966$ for the endpoint rule. Both are in the `controls` log.

## 3. The noiseless optimum is unique

Write $D=1-W$ and $r(t)=\inf\lbrace s:\lvert D(s)\rvert>t\rbrace$, the first width at which the discrepancy exceeds the level $t$. By the layer-cake formula,
$$b_p(W)=\int_0^\infty r(t)^{-p}\thinspace dt .$$
Compensation reads $\int_1^6D=6$, and $\int_1^6\lvert D\rvert\le\int_0^\infty(6-r(t))_+\thinspace dt$.

So each level $t$ chooses either:
- a finite $r\in[1,6]$, which costs $r^{-p}$ and supplies area $6-r$; or
- $r=\infty$, which costs nothing and supplies nothing.

With a multiplier $\mu$ for the area, the cost $r^{-p}+\mu r$ of a finite level is strictly convex. So every finite level of an optimum sits at the same $r$. The area constraint then fixes $r=6p/(p+1)$ and the height, which for $p=1$ are $r=3$ and height 2. Equality in the layer-cake bound forces $D=0$ on $(1,3)$ and $D=2$ on $(3,6)$.

Hence $W_\star$ is the unique noiseless minimizer, up to null sets. The standard first-order argument then gives $\mathcal E_1(\eta)=2/3+\eta N(W_\star)+o(\eta)$: the regret is $o(\eta)$. The question is the next order.

## 4. Two directions that cost no bias at first order

**(a) Smoothing the jump at 3.** Replace the jump by a monotone profile of half-width $h$ and zero mean about 3. The level $t$ is then crossed at $3+h\psi(t)$, where $\int_0^2\psi=0$ keeps the area.
- **Bias.** $b=\int_0^2dt/(3+h\psi(t))=2/3+(2\sigma^2/27)\thinspace h^2+O(h^3)$, where $\sigma^2$ is the profile's variance: 1 for the split, 1/3 for a linear ramp.
- **Noise.** The smoothed jump at each of $\pm3$ gains a self-energy $d^2\sigma^2h^2\log h$ in the jump formula, with $d=2$. So $N$ falls by $(4\sigma^2/\pi^2N_\star)\thinspace h^2\log(1/h)$.
- **Balance.** The variance cancels between the two, so the exponent does not depend on the profile:
  $$\Delta_{\rm local}(\eta)\asymp\exp\Bigl(-\frac{\pi^2N_\star}{27\thinspace\eta}\Bigr)=e^{-0.8747/\eta},\qquad h(\eta)\asymp e^{-0.4373/\eta}.$$
- **Check.** The computed slopes of $\log(\Delta/\eta)$ against $1/\eta$ are $-0.8748$ for the split and $-0.8747$ for the ramp, and that of $\log h$ is $-0.4374$. These are at $1/\eta$ from 12.5 to 16.7, in the `restricted` log.

**My first prediction stopped here** and said the regret is exponentially small, with the optimum differing from $W_\star$ only in a thin layer at 3. That was wrong.

**(b) Sliding the pair.** The pair family $W_a=(6I_a-aI_6)/(6-a)$ keeps compensation automatically.
- **Bias.** $b(W_a)=6/(a(6-a))$, which is stationary at $a=3$: with $a=3-\delta$, $b=2/3+(2/27)\delta^2+O(\delta^4)$.
- **Noise.** The noise norm has a nonzero slope there:
  $$N'(3)=0.757895646,\qquad N(W_a)\ \text{falls as }a\text{ decreases}.$$
- **Trade-off.** Minimizing $(2/27)\delta^2-\eta N'(3)\delta$ gives
  $$\delta(\eta)=\tfrac{27}{4}N'(3)\thinspace\eta=5.115796\thinspace\eta,\qquad\Delta(\eta)=\tfrac{27}{8}N'(3)^2\eta^2+o(\eta^2)=1.938620\thinspace\eta^2 .$$

**Why I missed (b).** Moving the jump at a fixed shell level breaks compensation, and raising the shell level to restore it costs bias at first order. I treated those as two separate costs. Along the pair family they cancel exactly, because $a=3$ is the point where they balance.

## 5. Numbers

**The sliding pair** (`family` log). These are exact for the family, to 40 digits.

| $\eta$ | $a(\eta)$ | ratio $6/a$ | shell level | regret of $W_\star$ | $\Delta/\eta^2$ | error of the pair |
|---|---|---|---|---|---|---|
| 0.005 | 2.97448 | 2.0172 | −0.98313 | 4.8366e−5 | 1.9346 | 0.678583 |
| 0.01 | 2.94907 | 2.0345 | −0.96661 | 1.9305e−4 | 1.9305 | 0.690402 |
| 0.02 | 2.89868 | 2.0699 | −0.93466 | 7.6864e−4 | 1.9216 | 0.713755 |
| 0.05 | 2.75190 | 2.1803 | −0.84723 | 4.7281e−3 | 1.8912 | 0.781581 |
| 0.1 | 2.52679 | 2.3746 | −0.72751 | 0.018308 | 1.8308 | 0.887643 |
| 0.12 | 2.44464 | 2.4544 | −0.68759 | 0.025983 | 1.8044 | 0.927826 |
| 0.15 | 2.33013 | 2.5750 | −0.63493 | 0.039673 | 1.7633 | 0.985921 |
| 0.2 | 2.16143 | 2.7759 | −0.56308 | 0.067727 | 1.6932 | 1.077510 |
| 0.3 | 1.89405 | 3.1678 | −0.46129 | 0.14012 | 1.5569 | 1.244406 |
| 0.5 | 1.54278 | 3.8891 | −0.34613 | 0.33146 | 1.3258 | 1.531632 |

The ratio $\Delta/\eta^2$ tends to the predicted 1.9386 as $\eta\to0$.

**All step weights** (`unrestricted` log). This is an exploratory discretization: 316 cells, spacing 0.005 on $[2.4,3.6]$ and 0.05 elsewhere, started from $W_\star$, solved with SLSQP using the epigraph form of the running maximum. Not all nodes are reachable by legal ratio-two and ratio-three calls.

| $\eta$ | regret, all step weights | regret, sliding pair | shell level, all step weights | shell level, pair |
|---|---|---|---|---|
| 0.10 | 0.0183085 | 0.0183084 | −0.727496 | −0.727508 |
| 0.12 | 0.0259833 | 0.0259830 | −0.687607 | −0.687593 |
| 0.15 | 0.0396690 | 0.0396733 | −0.635171 | −0.634934 |
| 0.20 | 0.0677301 | 0.0677274 | −0.563397 | −0.563082 |

The unrestricted optimum is the sliding pair. Its first negative cell sits at the pair's inner width, to within the grid spacing: 2.532 against 2.527 at $\eta=0.1$, and 2.447 against 2.445 at $\eta=0.12$. Its shell level matches the pair's to $10^{-5}$ where the jump falls in the fine part of the grid ($\eta=0.1$, $0.12$), and to $3\times10^{-4}$ where it falls in the coarse part ($\eta=0.15$, $0.2$). The two regrets agree to within $4.3\times10^{-6}$, the level of the grid and the solver. The grid cannot place a jump at an arbitrary width in its coarse part, which explains the small differences of either sign. SLSQP stopped on its line-search tolerance after 105 to 535 iterations.

**Local smoothings of the jump at 3** (`restricted` log). For comparison, these regrets are far smaller than the slide's at every $\eta$. For example, at $\eta=0.1$:

| family | best half-width | regret |
|---|---|---|
| split into two half jumps | 0.0595 | 2.99e−5 |
| linear ramp | 0.106 | 3.19e−5 |
| sliding pair | (moves the jump to 2.527) | 0.0183 |

## 6. Where the slide ends: the tie to Theorem 11.4

For general $p$ the pair family has $b(W_a)=6/(a^p(6-a))$, stationary at the noiseless width $a=6p/(p+1)$ for $p\ge1/5$. As $\eta$ grows the best pair slides inward and reaches the core edge $a=1$ when $\eta=-b'(1)/N'(1)$. This is the same as the $x\to1$ candidate in the quotient that defines the lower edge of Theorem 11.4 (`edge` log):

| $p$ | pair reaches $a=1$ at $\eta=$ | Theorem 11.4 candidate at $x=1$ | certified lower edge $\eta_-(p)$ |
|---|---|---|---|
| 0.3 | 0.154791925564 | 0.154791925564 | (0.15480009, 0.15480010) |
| 0.5 | 0.464375776693 | 0.464375776693 | (0.46513221, 0.46513222) |
| 0.7 | 0.773959627821 | 0.773959627821 | (0.77567843, 0.77567844) |
| 1 | 1.23833540451 | 1.23833540451 | none, since $1>p_\ast$ |

**Why it is an identity.** The derivative of $N$ along the pair family at $a=1$ is the first variation of $N$ at the endpoint rule $W_0$ in the direction "move the core jump". By the variation formula behind (11.7), that is
$$N'(1)=\frac{12\thinspace(V(1)-\bar V)}{25\pi^2N(W_0)} .$$
It does not depend on $p$, while $-b'(1)=\tfrac{6}{25}(5p-1)$. Dividing gives the candidate. I have sketched this argument, and it is confirmed to twelve digits at four values of $p$.

**What it explains.**
- **The endpoint-only test is exactly the condition that the slide has not yet reached the wall.** This is why that test, at the ceiling $\eta_+=1.2045935$, would allow $p$ up to about $0.97820$: that is the $p$ for which the pair arrives at $a=1$ exactly at $\eta_+$.
- **The true cutoff is slightly lower.** It is $p_\ast\in(0.97687875,0.97687876)$, because the tail test binds just inside the first width ($x=1.0087$ at $p_\ast$), not at it.
- **There is a thin gap between the pair's arrival and the certified window.** For $1/5<p<p_\ast$ it runs from the arrival to $\eta_-(p)$, for example $[0.46438,0.46513]$ at $p=1/2$. In it the optimum is neither the pair nor the endpoint rule. It must carry structure near width $1.008$ before it locks onto $W_0$ at $\eta_-(p)$, and it stays there up to $\eta_+$.
- **For $p=1$ the pair would reach the core only at 1.2383,** above the ceiling. For $p>p_\ast$ it never locks.

**The whole picture.** For $p\ge1/5$, the best reading starts as the noiseless pair at ratio $1+1/p$ and slides toward the endpoint rule as the noise grows. The noise window of Theorem 11.4 is the stretch where it rests against the core edge and the full tail test holds.

## 7. What this means for an observer

- **Measure one pair, and choose its inner width by the noise level.** For $p=1$ on the sixfold record, use $a(\eta)\approx3-5.1\eta$ at small $\eta$, with exact values in the table. For general $p$ with an interior noiseless width $a_\ast=6p/(p+1)$, the leading order is
  $$a(\eta)=a_\ast-\eta\thinspace\frac{N'(a_\ast)}{b''(a_\ast)}+o(\eta),\qquad\Delta(\eta)=\eta^2\frac{N'(a_\ast)^2}{2\thinspace b''(a_\ast)}+o(\eta^2).$$
- **Legal access.** The width $a(\eta)$ must be reached by ratio-two and ratio-three chains. As in Section 11's $p=2$ example, a nearby pair is reachable by continuity, not necessarily exactly.
- **The singular part is not worth measuring.** The smoothing a finite list misses is below a few millionths of the error for $\eta\le0.2$.

## 8. The reflection half of the hypothesis

The hypothesis also proposed reflection-induced blindness as the strongest link to the Helike twist.
- **It is correct.** Let $R$ reverse time. A centered window sees only $(c+Rc)/2$, so the odd sector, which carries the signed first moment, is invisible at every centered width. Recording longer does not help; a sign-keeping comparison of the two halves of an interval does.
- **It is already in the paper.** Section 11 opens with "A symmetric window removes the odd-in-time component". Sections 2 and 3 already measure the first moment with odd windows.
- **The link to the Helike twist is an analogy.** It amounts to an involution that splits the space into sectors. The cover $u\mapsto\lvert u\rvert$ is untwisted, and the optimum at each $\eta$ is unique (Theorem 11.2). So there is no second branch to exchange order with, and no rival in my sense.
- **This study points the same way.** The optimal reading is one continuous branch, the sliding pair, with no exchange.

I would give the reflection one sentence in the paper at most.

## 9. Status of each claim

- **Proved here, in short form:**
  - the uniqueness of $W_\star$ (Section 3);
  - the exact second-order bias expansions in both directions;
  - the identity between the pair's arrival at $a=1$ and the $x\to1$ candidate (first-variation argument, sketched above).
- **Computed:**
  - the regret coefficient $\tfrac{27}{8}N'(3)^2=1.938620$ and the slide $5.115796\thinspace\eta$; the formulas are exact, and the table shows the convergence;
  - the agreement of the unrestricted optimum with the sliding pair at four noise levels;
  - the local-smoothing exponents.
- **Open:**
  1. A proof that nothing other than the slide contributes at order $\eta^2$. This needs the sharp first-order growth of the bias in every direction other than the two above.
  2. The shape of the optimum in the thin gap before $\eta_-(p)$.
  3. The unrestricted comparison above $\eta=0.2$, approaching the ceiling.
  4. Other $p$, in particular $p\ge1$ near $p_\ast$.

## 10. What I would add to Two Windows

A short subsection after the noise window, "How noise moves the best pair". It would contain:
- **A proposition:** the second-order expansion of $\mathcal E_p(\eta)$ for an interior noiseless width, with the slide and the quadratic regret (Section 7). The upper bound is explicit from the pair family; the lower bound needs item 1 above.
- **An identity:** the pair reaches the core edge at the $x\to1$ candidate. This explains the gap between the endpoint-only test (0.97820 at the ceiling) and the certified $p_\ast$.
- **One sentence** on reflection blindness, with a pointer to the odd windows of Sections 2 and 3.

## Files

- `scripts/celestial_small_noise.py`, with stages `controls`, `restricted`, `family`, `edge` and `unrestricted`.
- `research/celestial-small-noise-20261228/`: one log per stage, the unrestricted optimal weights as CSV, and a README with SHA-256 hashes.
