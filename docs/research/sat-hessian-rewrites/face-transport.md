# How Wide Is a Way Out?

*Bee Rosa Davis · Random 3-SAT at density 4.2*

Suppose I find a solution halfway between two other solutions. Can I get there from either one?

That’s the question I should have asked. A halfway point tells me where an assignment is. It doesn’t tell me which moves I can make to get to it. In [the 12-variable example, seed 631701](joint-support/RESULTS.md), I can find a solution at every distance from the first endpoint out to the second and still have no satisfying walk between them.

I went back to the [flat faces](flat-faces/PROOF.md). If I can move several coordinates together without changing the cost, how much room do I have to change **which** coordinates I’m moving? It turns out I can do that along an entire low-cost walk. And that gives me a way to rule out an escape even when the halfway point exists.

Here I draw $m=\lfloor4.2n\rfloor$ independent clauses, each on a uniform triple of distinct variables with independent fair signs. I count the failed clauses at assignment $x$ by $V(x)$. My graph $G_k$ keeps the assignments with $V\le k$ and joins neighbors differing in one bit. I allow detours and reversals. The peak $B_F(a,b)$ is the least possible maximum of $V$ along a walk from $a$ to $b$.

**What I prove.** At this density a low walk between sufficiently distant solutions needs exponentially many low assignments on each interior level. In the other direction, I can turn a chain of partial assignments into a walk even when successive assignments disagree on more than one fixed bit. Neither result decides whether the barrier is linear at 4.2. This note is a proof, not a new numerical run.

## 1. Changing direction

Set $R=\lfloor0.0018n\rfloor$ and $r=\lfloor0.0001n\rfloor$. With probability tending to one the following assertions hold simultaneously for all integer $0\le k\le10^{-4}n$.

Call a set of directions at a corner $x$ safe when the variables occur in the formula, none supplies the only true literal of a clause at $x$, none appears in a failed clause, and no two share a clause. Varying them gives a cube with the same failed clause indices at all corners. In the continuous cube the squared energy and assembled mixed derivatives are constant, with zero Hessian columns on the moving directions. [The flat-face proof](flat-faces/PROOF.md#2-a-simultaneous-flat-face-bound) gives a safe set of size $R$ at every low corner. For every low edge $xy$ it also gives the **same** $R$ directions at both ends, avoiding the flipped variable and its neighbors. Their two faces are matched by $2^R$ single flips.

Now suppose I arrive at $x$ with one set of free directions and leave with another. What if they have nothing in common? I need a way to make the change without spending another violation. For that I need a bound on *smaller* sets than I used before. With high probability every set of at most $\lfloor0.004n\rfloor$ variables spans fewer than $0.015n$ co-clause pairs. Indeed, extend a smaller set to that size and put $p=0.004$. The number $Y$ of pairs in one random clause is 0, 1 or 3. Sampling without replacement gives $\Pr(Y=1)\le3p^2$ and $\Pr(Y=3)\le p^3$. Thus $\mathbb E9^Y\le1+24p^2+728p^3$. Applying Markov’s inequality to $9^{\sum_C Y_C}$ and counting the choices of the set gives the following bound. The exponent per variable is at most
$$
H(p)+4.2(24p^2+728p^3)-0.015\log 9<0.027+0.002-0.030<0.
$$
Here $H(p)=-p\log p-(1-p)\log(1-p)\le p(1+\log(1/p))$ in natural units, $\log250<5.6$ and $\log9>2$. The estimate counts occurrences, so it bounds distinct pairs as well. It is uniform over sets selected after seeing the formula.

Let $I,J$ be any two safe $R$-sets at the same corner. If $|I\cap J|\ge r$ their faces share at least $2^r$ corners. Otherwise both differences have size at least $R-r$. Select the $r$ members of $I\setminus J$ with fewest neighbors in $J\setminus I$. Together they have at most
$$
\frac{0.015nr}{R-r}<R-2r
$$
neighbors there for all sufficiently large $n$; the limiting left side divided by $n$ is $0.015/17<0.0009$, below $0.0016$. Thus we can choose $r$ members of $J\setminus I$ avoiding all those neighbors. The two selections together form a safe set: within either selection there were no conflicts, and the cross-conflicts were removed. The resulting $2r$-dimensional face meets each original face in at least $2^r$ corners.

**The handoff.** I can now follow a whole walk without insisting that the free directions stay the same. Within a corner the handoff uses one intermediate face at most. Across a flip the two parallel faces are joined by a matching. All these faces have dimension at least $r$. The failure set is constant on each face separately; it can change across a flip. Conversely such a chain gives a low walk by moving inside faces and then using the indicated flips. This is an exact connectivity statement, not a claim that every maximal admissible partial assignment is large.

## 2. A cut cannot be thin

Here is the question I wanted to ask of that chain. How many assignments would I have to take away before I could break it? Put $L=2^r/[4(R+1)]$. In any one component of $G_k$, delete an arbitrary set of $b<L$ corners. All the safe $R$-faces in that component still have their largest surviving pieces in **one and the same** surviving component. The same holds for the $2r$-faces used in the handoffs.

To see this, in a $d$-cube any set of size at most $2^{d-1}$ has at least its size in boundary edges. For a set $A$, expand its indicator in the orthonormal Walsh characters under uniform measure. The unnormalized cube Laplacian has eigenvalue $2|S|$ on character $S$. Its quadratic form on the indicator, divided by $2^d$, is the edge boundary divided by $2^d$. The nonconstant characters contribute at least twice the variance, so the boundary is at least $2|A|(1-|A|/2^d)$. If every surviving piece had size at most half, summing this inequality would give $2^d-b\le db$, because all boundary edges lead to deleted vertices. That is impossible for $d=R$ or $2r$. There is a unique piece of size above half, and the same argument for the smaller pieces shows that at most $(d+1)b$ original corners are outside the large piece, including the deleted ones.

Thus two faces meeting in at least $2^r$ corners have a common surviving corner in their large pieces: the combined losses are at most $2(R+1)b<2^r$. For the two matched faces at an edge, at least one matched pair survives in the two large pieces by the same count. Follow the chain from §1. This proves the assertion even for an arbitrarily long walk; there is no error multiplied by the walk length.

The conclusion is about **faces**, not individual corners. An individual solution may itself be removed or isolated cheaply. It would be wrong to claim exponentially many disjoint paths starting at a single vertex of degree at most $n$.

## 3. A sufficient test for separation, and its limitation

Let $a,b$ be solutions and $\Phi$ any integer-valued potential changing by at most one per flip, with $\Phi(a)<\ell-R$ and $\Phi(b)>\ell+R$. If $a,b$ are joined in $G_k$, then
$$
\#\{x:V(x)\le k,\ \Phi(x)=\ell\}\ \ge\ \frac{2^r}{4(R+1)}.
$$
Otherwise delete that entire level. The $R$-faces through the endpoints are on opposite sides, since moving inside either changes the potential by at most $R$. The surviving large pieces cannot be joined, contradicting §2. The same argument works with any separating set disjoint from the endpoint faces. Even a deletion set allowed to include endpoint-face vertices cannot separate the two faces with fewer than $L$ deletions. For disjoint endpoint faces the vertex version of Menger’s theorem therefore gives at least $\lceil L\rceil$ mutually vertex-disjoint paths **between the faces**.

In particular, for a specified pair with $d_H(a,b)>2R+2$, every integer Hamming level strictly between $R$ and $d_H(a,b)-R$ must contain this many low assignments if escape is possible. The conclusion holds simultaneously for all pairs and all such potentials. A low shell need not be empty to prove separation. For example, an upper bound of $2^{cn}$ with a fixed $c<10^{-4}$ on one interior shell suffices for large $n$. For $k=\lfloor\varepsilon n\rfloor$, $0<\varepsilon\le10^{-4}$, this would force a linear peak. The [peak comparison](https://github.com/nurdymuny/gigi/blob/2eeea411/docs/research/sat-hessian-rewrites/peak-and-width.md) would then give the continuous barrier with high probability.

I have to be careful here. The [earlier pair count](random-3sat/three.tex) does not give an upper bound small enough to use this test. And a single low corner on a Hamming level can already generate many others by free flips, even without a path crossing it. For example, if an $R$-face contains a corner of that level and half its directions increase the distance while the other half decrease it, the same level contains $\binom R{R/2}$ corners of that face alone. One cannot infer a path from abundance. The next question is whether I can count the faces that can actually pass a set of directions to their neighbors, rather than count every point on the level.

## 4. A complementary sufficient test for escape

What if the faces don’t meet and one flip won’t do it? For partial assignments $P,Q$ guaranteeing at least $m-k$ clauses each, let $c(P,Q)$ count mutually contradictory fixed coordinates. This is the minimum Hamming distance between their completion cubes, attained by agreeing at every other coordinate. If $c\le t$, join closest completions by flipping those $c$ coordinates. At step $j$ the number of failures is bounded by $k$ plus the smaller of the total clause degrees of the first $j$ flips and of the last $c-j$ flips. Only a clause containing a changed coordinate can have changed its status. Comparing with both ends gives the smaller of the two bounds. Hence every step has at most
$$
k+\tfrac12\sqrt{St},\qquad S=\sum_i d_i^2,
$$
violations: the smaller sum is at most half the total, and the total is at most $\sqrt{Sc}$ by Cauchy–Schwarz. Inside a completion cube no extra budget is needed. For a chain of such cubes the bound is a maximum, not a sum.

With high probability $S\le172n$ by [One peak is enough](https://github.com/nurdymuny/gigi/blob/2eeea411/docs/research/sat-hessian-rewrites/peak-and-width.md). Thus any chain joining faces containing the two solutions, with $k=o(n)$ and $t=o(n)$, gives a path with sublinear peak. Conversely every sublinear path gives such a chain with $t=1$ by [the one-conflict rule](flat-faces/PROOF.md#3-what-the-projection-must-preserve). This permits coarse jumps, but offers no estimate that the needed chains exist. Neither a large individual face nor many marginal witnesses show that.

## 5. What I know at 4.2

The [threshold theorem of Achlioptas and Vorobyev, Theorem 1.1](https://arxiv.org/pdf/2612.21251) gives satisfiability with high probability. It does not give me the components. The [single-variable connectivity theorem](https://arxiv.org/abs/2611.05981) is for sufficiently large fixed clause width, not width three.

I can at least get the endpoints far enough apart to ask the question. By [the component-size bound](component-size.md#1-every-solution-has-many-moves), with high probability I can start at any solution and take $\lfloor0.018n\rfloor$ satisfying steps without flipping a variable twice. That already gives a pair farther apart than $2R+2$, **with zero barrier**. Distance alone doesn’t tell me which pair to choose.

What I still need is either a cut that’s too small for the faces to pass, or a way to link every pair of solutions with a sublinear budget. I have not proved either one. And even a linear barrier here would be a statement about these paths, not a lower bound on every algorithm for SAT.

### Where the checks are

The [flat-face study](flat-faces/RESULTS.md) checked the entire component partition in 44 small cases and budgets. The one-conflict rule matched every time. Requiring intersection alone missed connections in 26. On the larger archived examples I checked seven solutions and 827 incident satisfying edges; one endpoint search reached its cap. Those are finite checks of the earlier geometry, not evidence that the asymptotic cut bound is attained. The [earlier local-pair test](local-pairs/RESULTS.md) found no new separator in 17 eligible random cases. I keep that negative result alongside the proof.
