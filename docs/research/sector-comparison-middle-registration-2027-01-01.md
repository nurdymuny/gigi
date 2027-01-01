# Is it the middle coordinate that sets the price?

1 January 2027 | Second registration | **Not run at deposit**

In [the first test](sector-comparison-results-2027-01-01.md) I tried to
replace the centre of every competing block by the smallest one available.
The comparison broke below $5/2$. At and above $5/2$ I found no failure.
A grid could easily miss one.

I want to know why that particular number appeared. If I move only the
middle coordinate, two balanced sides in the limit leave $6-15/t$. Can a
mixture of the three coordinates do worse? I predict **no**. In fact I
think I can put a price on moving either of the other two.

## What I am predicting

I keep the gauge-fixed blocks, coordinates and shift of
[the first registration](sector-comparison-registration-2027-01-01.md).
This addresses P2 and P3, using (4)-(11) of
[The Global Floor at the Berger Field](https://doi.org/10.5281/zenodo.25819639).
Nothing about the floor itself is under test. Only the comparison changes.

Take $9/4\le t\le9/2$ and all integers $p,r\ge0$ with $p+r>0$.
Let $C_{pr}$ be the actual total side cost and put

$$
 N_{pr}=K(16/t-4)-C_{pr},\qquad P=\operatorname{diag}(1,0,1).
$$

1. **M1. A cost for mixing.** I predict $N_{pr}\succ \frac43(t-1)P$
   on the entire interval, for every finite block. I do not claim the
   factor is best. If this holds, even a sequence of unit centre vectors
   driving the remainder to zero at $5/2$ must lose both outer components.
2. **M2. Throw away one more distinction.** From $5/2$ to $9/2$ I predict
   the same estimate will pass even when I combine the weakest separate
   bounds on each side, whether they occur together or not. This tests a
   route to M1. Failure of that route need not mean failure of M1.

The common remainder equals $N_{pr}+(6-15/t)I$. Thus M1, if certified,
would settle both earlier questions, including the endpoint. In the other
direction the balanced limit already rules out a common centre below $5/2$.
I am not asking whether all ways of proving a lower bound need these data.

## What I will check

Write $F$ for the two by two matrix of ones, $D=2I-F$, and
$T x=(x_1-x_2,x_3-x_2)$. I allow each side the same matrix

$$
 Q=2tI+\tfrac23(t-1)D.
$$

I want $8tu M^{-1}\prec Q$ for the side pivot $M$ in (6).
The swap in the link preserves $Q$. Two sides can then spend at most
$4t\|Tx\|^2+\tfrac43(t-1)|x_1-x_3|^2$. The centre before those costs
is $4tT^*T+4(t-1)P$. This is where the proposed reserve comes from.
I will check strictness separately on $\ker T$.

Test $M-8tuQ^{-1}$ in the normalized sum and difference basis. Drop the
nonnegative $(p-r)^2/t$ and bound the coefficient of $F$ below by $ct$.
Write $m$ for a lower bound on $u$. The proposed lower matrix is

$$
 L(c,m)=\begin{pmatrix}
 g+2ct & 2(1-t)\\
 2(1-t)& g+8m(t-1)/(5t-2)
 \end{pmatrix},\qquad g=2+2t-16/t.
$$

- For M1 use $(c,m)=(4,1)$ if the side has no outer layer, and
  $(4/3,2)$ if it has one. Apply the same rule after reflection.
- For M2 use just $(4/3,1)$, starting at $5/2$.
- As a negative control, use that last combination at $9/4$.
  I expect a negative determinant there. It is a bound, not a real block.

I used the known limit and hand estimates at the left endpoints to choose
this split and reserve. The old grid is exposed. The prospective test is
the uniform inequality, not a new sample or a blind estimate of the threshold.

## Exact decision and stop rule

- Before testing I will push this note, then the program. I will collect
  and hash its polynomial coefficients before scoring. No fitted constants.
- For each of the three rows above put $t=l+z$, where $l$ is its own
  left endpoint. Expand $t L_{11}$ and $t^2(5t-2)\det L$ over the rationals.
  I predict positive constant terms and no negative coefficients.
  The factors cleared are positive on the stated intervals.
- Independently rebuild the side subtraction by inverting $Q$ in the
  original two coordinates. Check the basis change and recover both
  polynomials at $z=0,1,2,3,4,5$ exactly. Their degrees are at most 2
  and 5. These are identity checks, not extra physical stretches.
- Check the sign scorer on a positive polynomial, a zero constant and a
  negative interior coefficient. Check the artificial determinant above.
  A missing row, a duplicate, a failed control or disagreement between
  routes invalidates the run.
- Replay the stronger M1 inequality on all 6,226 frozen first-run rows
  using all seven principal minors, with zero tolerance. Use the original
  blocks.csv, SHA-256
  `b4135df81bf1a8f368b14c6a7f7642b8c2b9ef8a29ba353750260ba30ce5f58c`.
  A genuine nonpositive direction refutes strictness. The replay cannot
  certify a continuum.
- A negative coefficient fails the coefficient prediction. It does not by
  itself disprove positivity. If that happens I will leave that route open,
  not change the origin, split the interval or fit a new reserve in this run.
  I will report the three rows separately, keep the receipts and return to
  the original comparison. No wider spectral claim is part of the test.
