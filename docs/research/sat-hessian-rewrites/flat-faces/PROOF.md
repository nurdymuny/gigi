# Flat faces and the geometry of low-violation paths

The [fixed-endpoint problem](../fixed-endpoints/barriers.tex) concerns a path between two specified corners. A single solution can have many free moves that cannot be made together. I ask how many simultaneous directions survive, and what connectivity information a partial assignment retains.

## 1. The measurement

For $m=\lfloor4.2n\rfloor$ independent clauses, each on three distinct variables sampled uniformly with independent fair signs, set
$$
u_{Ci}=(1-a_{Ci}s_i)/2,\qquad E(s)=\sum_C\prod_{i\in C}u_{Ci}^2,
\qquad K(s)=n^{-1}\sum_{i<j}|\partial_{ij}E(s)|.
$$
At a Boolean corner $x$, $E(x)=V(x)$, the number of violations. In the full cube, $E=0$ means each clause has a literal fixed true at a boundary coordinate. The zero set is a union of faces, not merely a set of corners. At any such point $K=0$, because every mixed term retains a factor from every variable of its clause. The converse need not hold: $K$ measures interaction, not satisfaction.

The distinction in [Fixed endpoints, §§1-2](https://github.com/nurdymuny/gigi/blob/62e8c281/docs/research/sat-hessian-rewrites/fixed-endpoints/barriers.tex) is decisive. Even for a single equality triple with exact peak $1/6$ and integrated cost $4/5$, the set-to-set integrated cost between the two attraction regions is zero. The endpoint problem is a different question.

## 2. A simultaneous flat-face bound

**Proposition.** With probability tending to one, every Boolean vertex with $V\le10^{-4}n$ lies on a face with at least $0.0018n$ freely varying *occurring* coordinates. On that face the failed clause indices are unchanged at every corner, $E$ and every mixed Hessian entry are constant, and the Hessian annihilates the free coordinate directions throughout. At a solution, the whole face has $E=K=0$.

Moreover every cube edge with both ends in this sublevel is contained in a face obtained by varying at least $0.0018n$ additional occurring coordinates alongside the edge coordinate. For each fixed position along the edge, the same statements about constancy and annihilation hold in the additional coordinates. All parallel copies of the original edge have the same endpoint failure sets, energy profile and interaction profile.

**Proof.** Use the uniform free-variable bound of [Component size, §1](https://github.com/nurdymuny/gigi/blob/774b3710/docs/research/sat-hessian-rewrites/component-size.md#1-every-solution-has-many-moves): at every such vertex more than $0.018n$ variables support no clause. The unused fraction tends in probability to $e^{-12.6}<0.000004$ by the absent-variable calculation in [Three, §2](https://github.com/nurdymuny/gigi/blob/62e8c281/docs/research/sat-hessian-rewrites/random-3sat/three.tex). The degree-square sum is at most $172n$ with high probability by [One peak is enough](https://github.com/nurdymuny/gigi/blob/2eeea411/docs/research/sat-hessian-rewrites/peak-and-width.md), so the largest clause degree is at most $\sqrt{172n}$.

At a vertex, remove unused coordinates and all coordinates in any violated clause. For an edge start at one endpoint and additionally remove the edge coordinate and every coordinate sharing a clause with it. This removes at most $1+2\sqrt{172n}$ more; any new failure at the second endpoint involves the edge coordinate. The remaining set contains at least $q=\lfloor0.017n\rfloor$ coordinates for all sufficiently large $n$. Choose any $q$ of them.

To choose simultaneously movable directions, form the simple graph on these $q$ coordinates joining pairs sharing a clause. The following uniform bound does not condition on the choice. Put $p=0.017$. For any fixed $q$-set let $Y$ be the number of its pairs in a random clause. It takes values $0,1,3$. Sampling without replacement gives $\Pr(Y=1)\le3p^2$ by a union bound on the three positions and $\Pr(Y=3)\le p^3$. Therefore
$$
\mathbb E 9^Y\le1+24p^2+728p^3.
$$
Independence across clauses and a union bound over sets give
$$
\Pr\{\exists Q,\ |Q|=q,\ \sum_C Y_C(Q)\ge0.07n\}
\le\exp\{n[H(p)+4.2(24p^2+728p^3)-0.07\log 9]\},
$$
where $H$ is binary entropy in nats. This uses $H(q/n)\le H(p)$ and $\log(1+z)\le z$. The exponent per variable is below $-0.023$: $H(p)<0.0862$, the middle term is below $0.0442$, and $0.07\log9>0.1538$. Thus every such graph has fewer than $0.07n$ edges with high probability.

In a uniformly random ordering, retain a vertex when it precedes all its neighbors. This is an independent set of expected size $\sum_i1/(1+d_i)$, at least $q^2/(q+0.14n)$ by Cauchy--Schwarz. The ratio to $n$ tends to $0.017^2/(0.017+0.14)>0.0018$. Take an independent set $I$ at least this large.

Every clause touching $I$ touches only one of its coordinates, was satisfied at the starting vertex, and cannot have that coordinate as its only true literal. Thus another fixed literal stays true, even along the chosen edge since all edge neighbors were removed. The term vanishes identically on the face, as do every mixed derivative of that term and every Hessian column indexed by $I$. The other clauses do not depend on $I$. This proves the assertions simultaneously, with no independence assumption between the formula and the chosen vertices, edges or free sets. Diagonal entries at fixed coordinates need not be constant. The free subspace can change from edge to edge. QED.

## 3. What the projection must preserve

At integer budget $k$, a partial assignment is admissible if its fixed true literals cover all but at most $k$ clauses. Its completions form a cube entirely in $V\le k$. Keep just the inclusion-maximal such cubes. Join two when their partial assignments conflict on at most one variable.

**Exact connectivity.** The graph of these cubes has precisely the same connected-component relation on covered corners as the single-flip graph at $V\le k$. Every low corner is covered because it is itself an admissible full assignment. Two cubes with no conflict intersect; with one conflict they have neighboring completions, obtained by agreeing everywhere else. Their internal graphs are connected. Conversely, for any single-flip edge, any cubes covering its ends have at most one conflict. This proves both directions. Requiring literal overlap alone would lose one-flip transitions. At $k=0$ a single satisfying edge is itself covered by one admissible cube, since each clause keeps a fixed true literal.

The face result supplies large cubes through every low vertex for $k\le10^{-4}n$. It does not bound the number of maximal cubes or prove that they are joined. For an edge at $k>0$ its full face can leave more than $k$ clauses *unguaranteed* even when all its corners have $V\le k$. The exact graph argument does not assume that every edge belongs to one admissible cube.

This is a reformulation, not an efficient algorithm. The issue is whether the overlap structure can be controlled probabilistically. Compare [Gopalan et al., §3, common witnesses](https://arxiv.org/pdf/cs/0609072) and [Hirahara and Ohsaka, §1, maxmin reconfiguration](https://arxiv.org/pdf/2508.00276). No priority claim is made.


## 4. A finite guarantee

For every multiple of five $n\ge10^6$, the probability of failure of the simultaneous vertex and edge conclusion is less than $10^{-90}$. This concerns the independent clause model, not a conditional law given satisfiability. Here are the finite estimates.

1. In [Component size, §1](../component-size.md), use $t=4.4$ and $m=4.2n$ exactly. The Poisson conditioning mass is at least $e^{-n[\alpha\log(\alpha/t)+t-\alpha]}/(e\sqrt m)$ by the factorial upper bound $m!\le e\sqrt m(m/e)^m$ (equivalently use the usual Stirling upper bound with $e^{1/(12m)}$). Thus the uniform failure probability is at most $6\sqrt n\,e^{-0.00024n}$, using the strict exponent in the rational check.
2. For $p=0.0001$, at least $pn$ unused variables requires some set of $\lceil pn\rceil$ variables to be avoided. For fraction $z=\lceil pn\rceil/n$, the union bound is $\exp[n(H(z)-12.6z)]$. The exponent decreases for $z\ge p$, and $H(p)<0.00103$, so this is at most $e^{-0.00023n}$.
3. A degree has binomial mean $12.6$. With $d=0.00025n\ge250$, a union bound over vertices and sets of $\lceil d\rceil$ incident clauses gives $n(12.6e/d)^d\le ne^{-d}$ since $12.6e^2<250$. On the good event, removal of unused variables, failed-clause variables and the edge neighborhood leaves more than $0.018n-0.0001n-0.0003n-0.0005n-1>0.017n$ candidates.
4. The pair bound from §2 fails with probability at most $e^{-0.023n}$. At these sizes $q/n\ge0.016999$, and $q^2/(q+0.14n)>0.0018n$.

The sum of the four bounds is at most $(6\sqrt n+2+n)e^{-0.00023n}$, decreasing in this range and less than $10^{-90}$ at $10^6$. No asymptotic remainder is needed. This does not say how likely a formula is to have solutions. It bounds the probability that there exists a low vertex or edge without the stated face.

## 5. Exact dimensions for a stronger, clausewise condition

Fix a corner $x$, or an edge with endpoints $x,y$ and pivot $i$. For a corner use $y=x$ and no pivot. Let $I$ be a set of additional varying coordinates, excluding unused variables and the pivot. For every clause failing at either end, exclude all its variables from $I$. For every clause satisfied at both ends, let $T_C$ be its literals true at both ends, identified by their variables. This set is nonempty: a single flip cannot transfer satisfaction from one literal to a different one.

The condition is precisely $T_C\not\subseteq I$ for each such clause, in addition to the exclusions. This is necessary and sufficient for each failing clause to be independent of the additional directions and for each other clause to have a fixed true literal. For necessity, a clause with no fixed true literal can be made false at some corner by choosing the values on its distinct free variables. The result is a hypergraph independent-set problem, not necessarily a graph independent-set problem. Restricting to disjoint co-clause pairs is sufficient but can lose dimensions. No claim of optimality for flatness through cancellation is made.

In particular, at a solution this is the exact maximum dimension of a zero-energy face using occurring variables. A clause touching an additional coordinate has a fixed true literal outside those directions, so its squared term, mixed entries and free columns vanish. All other terms are independent of those coordinates. This proves constancy for the whole continuum without sampling. On an edge the failure set can change along the pivot; it is preserved between parallel copies, not necessarily between the two ends.
