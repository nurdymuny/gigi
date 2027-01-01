# Can I forget which sector paid the bill?

1 January 2027 | Computational registration | **Not run at deposit**

In [The Global Floor at the Berger Field](https://doi.org/10.5281/zenodo.25819639)
I let the side variables move as much as they liked while I held the three middle
coordinates fixed. I could bound how much energy they took away without knowing
the sector. I still used the fact that a block with two sides had more energy
to give than a block with one.

What happens if I forget even that? I predict a change at **5/2**.
That is a prediction about a way of checking the floor. The floor itself is known.

## Exactly what I will forget

I take the gauge-fixed operator and the conventions of (1)-(11) of that paper.
I work on $9/4\le t\le9/2$, so the attained floor is the sector-zero twist
$\lambda_t(0)$, including the tie at the right endpoint. I subtract it first.
The candidate plane, twists and blocks without a centre stay as in the paper.
I test only blocks with a centre and at least one side.

Write $j=p+r>0$, charge $(p-r)/2$, with $p,r$ nonnegative integers. In (4)
the middle matrix is

$$
 K(R)=4tE+4\operatorname{diag}(t,1,t)+(R-b)I,\qquad
 b=16/t,\qquad R=4pr+2j+(p-r)^2/t .
$$

Here $E=T^*T$ with rows of $T$ equal to $(1,-1,0)$ and $(0,-1,1)$.
Let $C_{pr}$ be the **actual** sum of the side costs after completing the
squares, not the upper bound (9). For a given choice of middle matrix $K$
I test $K-C_{pr}$ on all three coordinates together.

The least available $R$ is $R_0=2+1/t$, at $(1,0)$ and its reflection.
I replace every centre by $K(R_0)$ and leave each side intact. This asks
whether one matrix $B$ can sit above every total cost and below every centre.
It is an exact test for that question: such a $B$ exists if and only if
$K(R_0)$ itself works, since one block actually has that centre. I do not
allow a different basis, rescaling or bound for each sector.

## Why I chose 5/2

Along $p=r=n$, the side pivot in (6) divided by $u=n(n+1)$ tends to $4I$.
Each link contributes a factor $\sqrt{8tu}$. Together the two costs tend
to $4tE$. On the middle coordinate $e=(0,1,0)$ the remaining energy with
the common centre therefore tends to

$$
 4+R_0-b=6-15/t .
$$

This already rules out the common matrix below 5/2 in the infinite family.
It does **not** tell me how soon a finite block will object, or rule out a
finite obstruction at or above 5/2. I am recording this calculation before
writing the test. It is motivation, not a blind prediction.

## Predictions

1. **P1. A finite witness.** At each registered stretch below 5/2 I expect
   a strictly negative $e$ entry of $K(R_0)-C_{nn}$ on the balanced list
   below. I will report the first sampled $n$ that does it. The true
   centre at that same block must still pass.
2. **P2. The boundary.** At and above 5/2 I predict that $K(R_0)-C_{pr}$
   is positive definite for every finite block tested. At 5/2 I expect
   strict positivity at every finite size despite zero limiting margin.
   A negative direction refutes sufficiency. A zero refutes my strict
   prediction but does not refute a nonnegative lower bound.
3. **P3. Is the balanced limit the whole price?** On the entire grid I
   predict that even $K(b-4)-C_{pr}$ is positive definite. Here I replace
   $R$ by exactly the scalar needed by the limiting middle coordinate.
   This is a separate, stronger prediction about the required budget. It
   can fail without moving the proposed boundary. I will keep the failures.

## Test fixed before collection

- Stretches, as exact rationals: $9/4,12/5,49/20,249/100,5/2,251/100,8/3,3,7/2,4,9/2$.
- All ordered $(p,r)$ with $1\le p+r\le32$, including both charge signs.
  Add $(n,n)$ for $n=32,64,128,256,512,1024$. The balanced list is all the
  balanced blocks in this design, ordered by $n$. No adaptive extension.
- Use rational arithmetic in (4) and (6), squaring the link factors.
  Check positive pivots before inversion. Use all seven nonempty principal
  minors of each real symmetric centre remainder: all positive means
  positive definite, all nonnegative with a zero means singular nonnegative,
  otherwise a negative direction. No tolerance on a decision.
- **Control 1.** The unmodified centre must give strict positivity throughout.
  Keeping just the distinction between one and two sides must also work:
  use $R_0$ for one side and $8$ for two. These checks replay (10)-(11).
- **Control 2.** At every stretch and $1\le j\le6$, use all the same charges
  in the repository's [direct assembly](../../scripts/ricci_su2_charge_block_direct.py)
  at revision `4737d48c`. Eliminate the noncentral coordinates in the shifted
  operator. Compare the three ordered eigenvalues of the unmodified Schur
  complement against the rational route, to absolute error at most $10^{-8}$.
  The two replacements are scalar shifts. This is a numerical cross-check,
  not the sign decision.
- **Control 3.** Check that a matrix with positive diagonal but a negative
  direction, a singular nonnegative matrix and a positive matrix are
  distinguished. Reject a missing block or a duplicate. A failed control,
  unsupported pivot or incomplete grid blocks interpretation.
- I will push this note first. Then I will save the code revision, raw
  rational comparisons and numerical controls before scoring the predictions.
  I will keep full local receipts, publish the reproducible test and a compact
  record including exact witnesses, and file any amendment separately.
  A finite pass does not prove a claim about all sectors or intermediate
  stretches. A single exact negative witness suffices to disprove the specified
  comparison there. It does not disprove the published floor or exclude other
  ways of certifying it.
