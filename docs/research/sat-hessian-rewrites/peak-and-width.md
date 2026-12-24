# One peak is enough: comparing the escape and the separator at 4.2

This note compares the fixed-endpoint results and proves a quantitative relation between the two costs.
The two source pins are [the original escape](https://github.com/nurdymuny/gigi/blob/d25b0e02/docs/research/sat-hessian-rewrites/joint-support/RESULTS.md) and [the independent analysis](https://github.com/nurdymuny/gigi/blob/60031306/docs/research/sat-hessian-rewrites/escape-or-margin-2026-12-24.md), especially §§2, 4, 9 and 12. The [independent review](https://github.com/nurdymuny/gigi/blob/60031306/docs/research/sat-hessian-rewrites/escape-or-margin-review-2026-12-24.md) checks the probability certificate separately.

## What the one-violation escape means

The 16-variable A and C9 block has exactly two solutions. The verified path between them carries one violation for all 15 interior vertices, so the integer peak is exactly one. The interpolated path has peak 3/16 and integral 65/12, both upper witnesses, not asserted optima. Chaining the blocks gives a bounded integrated cost and a peak of order 1/n. The endpoints are isolated and disagree everywhere. This is a counterexample to a proposed mechanism, not a typical random formula.

The independent analysis agrees on that example. Its main additional result is that a support-only test can fail even more completely. Fix a solution a. A support is a clause with one true literal at a. If iterative whitening removes all variables, there is an order in which each variable's supports already have a flipped partner when it flips. This gives a zero-support-violation walk to the complement. Reversing the restricted whitening order on variables that must return to a gives a walk to any other solution. This is a statement about a subformula. The complement may fail many other clauses; the reported full-formula excursions at n=1000, 2000 and 4000 are not evidence of zero full cost. Conversely a greedy walk with positive cost is an upper witness, not a lower bound. The support-only control makes that distinction observable.

## The measurement

Let F have m clauses, each on three distinct variables. Signs are a_Ci in {-1,+1}. Set u_Ci=(1-a_Ci s_i)/2, E=sum_C (product_i u_Ci)^2, and K=(1/n) sum_{i<j} |H_ij| for H the Hessian of E. Absolute values follow assembly. For satisfying corners a,b let M be the least achievable peak of K and D the infimum of its integral against L1 arc length. Paths are absolutely continuous and can reverse. V(x) counts violations at a Boolean vertex. B is the minimum of the largest V over all single-flip walks from a to b. W minimizes the sum, over steps, of the sizes of the unions of the two endpoint failure sets.

Let R' count clauses having a repeated variable pair anywhere in F. Remove these clauses to obtain F0. The improved rounding constants from §2 of the independent analysis give

$$
 \frac{3(B-R')_+}{16n}\le M\le \frac{3B}{n},
 \qquad D\ge \frac{96}{3125}\frac{W_{F_0}}{n}.
$$

The factors follow from uniform thresholds in [-c,c]. At a crossing, a clause failing at either end has u_i at least (1-c)/2 for every literal. The three mixed entries have magnitudes at least ((1-c)/2)^4. The peak uses c tending to zero; the integral uses the crossing density 1/(2c) and c=1/5. The upper peak is the maximum on an interpolated walk bounded by 3B/n. These comparisons require no spectral approximation.

## New reduction: the peak creates its own width

Write d_i for the number of clauses containing i and S=sum_i d_i^2. Assume m>0. For any Boolean vertices x,y,

$$
 |V(x)-V(y)|\le\sum_{i:x_i\ne y_i}d_i\le\sqrt{S\,d_H(x,y)} .
$$

Only clauses incident to changed coordinates can change status. The second inequality is Cauchy–Schwarz.

**Proposition.** For B>0 let A be the component of a in the cube induced by V<B. Then the intrinsic potential

$$
 \Phi(x)=d_H(x,A)
$$

is 1-Lipschitz on edges, vanishes at a, and is at least B²/S at b. For every integer k with 1<=k<=B²/(4S), every vertex of level k has V>=B/2.

**Proof.** Every vertex on the outer boundary of A has V>=B; a lower vertex there would belong to A. Take a shortest path from x outside A to A. Its last vertex before entering A is on that boundary and is at distance Phi(x)-1 from x. Consequently

$$
 V(x)\ge B-\sqrt{S(\Phi(x)-1)}.
$$

For x=b this gives Phi(b)>=1+B²/S. The claimed band follows. A distance to a set changes by at most one across an edge by the triangle inequality. No assumption about a shell centered at a was used. QED.

In particular the band exists whenever the peak is linear and S=O(n). Its potential depends on the component itself. This proves equivalence of the existence statements, not an efficient certificate for finding the component.

A second quantitative bound avoids rounding the band width or subtracting a separate error term at every step. Put H0=(B-R')_+. Every walk in the clean formula reaches V0>=H0. Choose a vertex with V0>=H0 and walk backwards along the same walk. j steps earlier the value is at least (H0-sqrt(S j))_+. There are enough steps: the starting value is zero and reaching H0 requires at least H0²/S steps. Each of those vertices contributes to the step union by which it was reached. The sum dominates the integral of the decreasing function from 0 to H0²/S. Thus

$$
 W_{F_0}\ge H_0^3/(3S),\qquad
 D\ge \frac{32}{3125}\frac{(B-R')_+^3}{nS}.
$$

The argument also applies to a path that backtracks. At each earlier position it bounds the distance by the number of intervening steps, not by the number of distinct variables changed.

## Independent continuous proof

There is an even more direct proof that does not use the Boolean cut or discard any clauses. For one clause and one pair, the mixed entry is

$$
 a_i a_j u_i u_j u_l^2.
$$

Its derivative in a coordinate of the pair has magnitude at most 1/2. In the remaining coordinate it is at most 1. Summed over the three unordered pairs, changing any one coordinate therefore costs at most 2 times the size of the change. By the triangle inequality, after assembly,

$$
 |K(s)-K(t)|\le\frac2n\sum_i d_i |s_i-t_i|
 \le \frac{2\sqrt{2S}}n\sqrt{\|s-t\|_1}.
$$

The last step uses |s_i-t_i|<=2. At a satisfying corner every clause has a zero factor, so K=0. Take any path with peak p, parametrized by L1 arc length. A distance l in arc length from a peak point costs at least (p-C sqrt(l))_+ in density, where C=2 sqrt(2S)/n. Each side of the peak has length at least (p/C)^2 because both endpoints have zero density. The integral on each side is at least p³/(3C²). Taking infima yields

$$
 \boxed{D\ge n^2 M^3/(12S).}
$$

This is a statement about the original assembled observable, not a separate absolute-value sum introduced to avoid cancellation. No minimizing trajectory needs to exist.

## What is rigorous at 4.2

Draw m=floor(4.2n) independent uniform triples with independent fair signs. Count triple intersections by

$$
 S=3m+2\sum_{j<k}|C_j\cap C_k|
$$

where C_j here is the unsigned set. The expected size of a pair intersection is 9/n. Two different pair-intersection terms are independent if they use disjoint clause indices and uncorrelated if they share one index: condition on the shared triple and both conditional means are 9/n. Each variance is at most 27/n because the intersection is between zero and three. Thus Var(S)=O(n) and

$$
 S/n\ \longrightarrow\ 3\alpha+9\alpha^2=171.36
$$

in probability. The repeated-pair bound E[R']<=18m(m-1)/(n(n-1)) gives R'/n tending to zero in probability. Both estimates concern the entire formula, hence hold simultaneously for all pairs selected after seeing it.

With probability tending to one, S<=172n. Thus for every pair D/n>=M³/2064. In particular, the following three **existence statements** are equivalent, with potentially different positive constants:

1. With high probability, some satisfying pair has B>=epsilon n.
2. With high probability, some satisfying pair has M>=c and D>=c' n.
3. With high probability, some satisfying pair admits a 1-Lipschitz potential with a band of order n consecutive integer levels, each of which has all assignments violating at least a fixed positive fraction of n clauses.

For 1 implies 2 use the two-sided peak transfer and the continuous estimate. For 2 implies 1 use M<=3B/n. For 1 implies 3 use the intrinsic potential. For 3 implies 1 every walk must cross the band. In particular a proof of a linear peak need not establish a second independent width lemma. This does **not** assert that D alone implies a linear peak, or that one of these equivalent statements has been proved at 4.2.

## A separate existence check: many endpoints are available

The [Achlioptas–Vorobyev threshold preprint, Theorem 1.1](https://arxiv.org/pdf/2612.21251) places 4.26 below the threshold. Using that theorem, add independent clauses up to floor(4.26n). If the original solution count is Z, the conditional probability of retaining any solution is bounded above by Z(7/8)^(floor(4.26n)-floor(4.2n)). On Z<=exp(0.008n) this tends to zero exponentially, because 0.06 log(8/7)>0.008. The augmented instance is satisfiable with high probability, so Z>exp(0.008n) with high probability. A Hamming ball of radius floor(0.001n) has at most exp(n H(0.001)) vertices, with H(0.001)<0.008 in natural units. Hence every solution has a partner farther than 0.001n with high probability. The implication is about distance alone. It supplies no evidence that these partners lie in different low-violation components.

## Distinctions and the next mathematical question

- The peak satisfies the strong triangle inequality on satisfying corners but can vanish between distinct solutions. It is a **pseudoultrametric** there. Quotient by the zero relation before calling it an ultrametric. On arbitrary nonsatisfying corners a constant path has peak K(x), possibly positive. The discrete tree is not necessarily the exact continuous tree: the transfer compares heights with constants and a deletion error.
- The support violation function is **not submodular**. For one support (i;j,l), sets X={i,j} and Y={i,l} each have cost zero. Their union has cost zero and intersection {i} costs one, violating the submodular inequality. Union closure of the zero set is different. The whitening proof does not use submodularity and remains valid.
- A single truth class is not universally harmless. The C9-only control has two true literals per clause at the all-true endpoint and B=1. The zero hits on some measured subformulas are specific observations, not a universal theorem. In the full-core first-moment calculation the failure terms for the two- and three-true clauses assume independent Poisson splitting; a positive first-moment exponent cannot certify a typical escape.
- An unconditional expected log of a count that can be zero is not a finite entropy. Any proposed two-replica entropy must specify a truncation, conditioning or a regularized partition function, and control removal of that regularization.

The precise missing step is to show that, for some epsilon>0, the solution set meets at least two components of {V<epsilon n} with high probability, or prove that all its solutions lie in one component for every fixed epsilon>0. The latter would rule out a linear peak. A way to approach the positive direction is to bound the number of solutions reachable below a fixed energy level from a typical solution by exp(s n), with s strictly below the independently certified total entropy lower bound. For a useful negative result, construct explicit paths that allow arbitrary detours, rather than just checking individual Hamming levels. Neither claim follows from knowing that the support system is connected.

The problem is now to prove separation or prove escape. It is not a claim about the runtime of an unrestricted algorithm.
