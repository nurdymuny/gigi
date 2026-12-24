# How many solutions fit in a low-violation component?

At density 4.2, an absolute counting argument has to clear a higher floor than the one obtained by adding random clauses. In fact every component containing a solution already contains exponentially many solutions. I give a uniform lower bound, an upper bound, and a different sufficient test for separation that only measures which three-coordinate patterns are missing. The estimates do not prove that the required separation occurs.

## Setup

Take $m=\lfloor 4.2n\rfloor$ independent clauses on uniform triples of distinct variables with independent fair signs. Write $V(x)$ for the number of failed clauses at a Boolean vertex $x$, and $Z$ for the total number of satisfying assignments. For a fixed $\varepsilon>0$, take the graph of $\{x: V(x)<\varepsilon n\}$ with edges for single flips. For a component $C$ let $S_C$ be its satisfying vertices and $Z_C=|S_C|$. All claims about components are simultaneous, and allow the choice of component to depend on the formula.

The geometric motivation and the connection between a discrete barrier and the assembled curvature are in [One peak is enough](https://github.com/nurdymuny/gigi/blob/2eeea411b240eb8372f91180559231ffa3b513cd/docs/research/sat-hessian-rewrites/peak-and-width.md). The [escape analysis](https://github.com/nurdymuny/gigi/blob/60031306/docs/research/sat-hessian-rewrites/escape-or-margin-2026-12-24.md) distinguishes a walk through a support subformula from a walk through the full formula. Here the counting uses the full formula.

## 1. Every solution has many moves

A clause supports $i$ at $x$ if its only true literal is at $i$. Let $U(x)$ be the number of variables with no supporting clause. Flipping one of these cannot create a failure, because the only clauses that can become false have exactly one true literal before the flip. At a solution, $U(x)$ is exactly its degree in the graph of satisfying assignments. The claim below is not an assertion that these flips can all be made simultaneously.

**Proposition.** With probability tending to one, every $x$ with $V(x)\le10^{-4}n$ has $U(x)>0.018n$.

**Proof.** First let the clause count be Poisson with mean $tn$ for $t=4.4$, not 4.2. The change of mean is only a device for the proof. Fix an assignment. A clause fails with probability $1/8$ and supports a particular variable with probability $3/(8n)$. These categories are disjoint. By Poisson splitting,

$$
V(x)\sim\operatorname{Pois}(tn/8),\qquad
U(x)\sim\operatorname{Bin}(n,q),\quad q=e^{-3t/8},
$$

independently. Write $\mu=t/8$, $r=.018$, $\eta=.0001$ and $I(r\Vert q)=r\log(r/q)+(1-r)\log((1-r)/(1-q))$. Chernoff's inequality bounds the probability of $V(x)\le\eta n$ and $U(x)\le rn$ by

$$
\exp\{n[-\mu+\eta(1+\log(\mu/\eta))-I(r\Vert q)]\}.
$$

Conditioning on exactly $m$ clauses gives the original law. By Stirling, the conditioning probability is $\exp\{-n[\alpha\log(\alpha/t)+t-\alpha]+O(\log n)\}$ with $\alpha=4.2$. Thus the union bound over the $2^n$ assignments has exponent per variable at most

$$
\log2-\mu+\eta(1+\log(\mu/\eta))-I(r\Vert q)
+\alpha\log(\alpha/t)+t-\alpha+o(1).
$$

The constant is below $-0.00024$. The correction has a **plus** sign because we divide by the probability of the specified count. With this correction the bound still tends to zero. QED.

**Consequence.** A nonempty induced subgraph of a Boolean cube with minimum degree $d$ has at least $2^d$ vertices. For $d>0$ split on any coordinate that varies. Each nonempty side loses at most one neighbor per vertex, so induction gives at least $2^{d-1}$ on each side. For $d=0$ there is nothing to prove.

Apply this first to any connected component of the exact solution graph. Each contains more than $2^{0.018n}$ solutions. Each $C$ with $Z_C>0$ contains an entire such component. Also for $0<\varepsilon\le10^{-4}$ every nonempty low-violation component, even one not containing a solution, has at least this many vertices by the same minimum-degree argument. The last assertion counts **vertices**, not necessarily solutions.

This puts the earlier $e^{0.008n}$ total lower bound in perspective: the local lower bound $2^{0.018n}>e^{0.01247n}$ is already stronger. Another consequence is a zero-violation path of length at least $\lfloor0.018n\rfloor$ starting at any solution and never flipping a variable twice. Until that many steps have been taken, at least one free coordinate has not yet moved. Thus even after ignoring unused coordinates in the count, one can move linearly far: the unused fraction converges to $e^{-12.6}$, so at least $0.017n$ of these steps can be required to use variables that occur.

## 2. An upper bound and why it does not close the question

The ordinary expectation $2^n(7/8)^m$ gives an entropy upper bound of about $0.13232$. Conditioning on an observable of the formula improves it slightly. Let $L_i^+,L_i^-$ be the two literal occurrence counts and put $T=\sum_i|L_i^+-L_i^-|$. Under the original law, the counts at one coordinate converge jointly to independent Poisson variables of means $6.3,6.3$. Conditional on a **specified** assignment satisfying the formula, the counts of its true and false literals instead have limiting means $7.2,5.4$. Indeed each clause then has one of seven equally likely patterns, with four true and three false possibilities at a specified position. Each clause remains independent. The convergence of the expected absolute difference follows from the bounded second moments of the total count at one coordinate.

The two limiting expectations of $T/n$ are respectively below $2.81$ and above $3.15$. Replacing a clause changes $T$ by at most six. The bounded-differences inequality therefore gives $T\le2.82n$ with high probability in the original law. In the conditional law the probability of that same event is at most $\exp[-(2\cdot .33^2/(36\alpha)+o(1))n]$. This follows by applying the one-sided inequality to $m$ independent inputs, each of sensitivity six. Summing over the assignments,

$$
\mathbb E[Z\mathbf1_{\{T\le2.82n\}}]\le
\exp\{n[\log2+\alpha\log(7/8)-2\cdot .33^2/(36\alpha)+o(1)]\}.
$$

The exponent is below $.131$. Markov's inequality gives $Z\le e^{.131n}$ with high probability. Combining both bounds, every solution-containing component satisfies

$$
e^{.01247n}<Z_C\le Z\le e^{.131n}.
$$

The upper bound is **global**, not a proof of a smaller entropy inside one component. In particular, these inequalities permit $Z_C=Z$. They also bound the number of components meeting the solutions by $e^{(.131-.01247)n}$, not from below.

## 3. A relative test instead of counting every solution

For a nonempty family $A$ of Boolean assignments define its missing-pattern fraction

$$
q(A)=\frac{1}{8\binom n3}\sum_{|J|=3}(8-|\pi_J A|),
$$

where $\pi_J$ restricts a vertex to the three coordinates in $J$.

The [original §3](https://github.com/nurdymuny/gigi/blob/62882695/docs/research/sat-hessian-rewrites/component-size.md#3-a-relative-test-instead-of-counting-every-solution) reversed the event. The [independent review](missing-pattern-review-2026-12-24.md) identified the error. A clause forbids exactly one pattern on its triple. If that pattern is missing from the projection of a nonempty family $A$, the clause rejects **nobody** in $A$. To reject **everybody**, the projection must consist of just the forbidden pattern. Thus if $f$ coordinates are constant on $A$, the probability of eliminating $A$ in one clause is

$$
\kappa_1(A)=\frac{\binom f3}{8\binom n3}.
$$

For $A=\{0^n,1^n\}$, $q=3/4$ but $\kappa_1=0$. The exact survival probability after $k$ independent clauses is $2(7/8)^k-(3/4)^k$: each clause excludes at most one of the two assignments. In particular it is at least $(7/8)^k$, not bounded above by $(1/4)^k$.

I withdraw the original proposition in §3, the survival estimate using $q$, and the inference that a positive missing-pattern fraction alone separates a component. The assertion $q(\mathrm{Sol}(F))=o_P(1)$ is not established by that argument. This correction does not change the size estimates in §§1-2.

### What the extension argument does prove

Let $\kappa_r(A)$ be the chance that $r$ fresh clauses jointly eliminate $A$. In each independent block of $r$ clauses, the family still alive is a subset of $A$. The block eliminates it with probability at least $\kappa_r(A)$. Thus survival after $k$ clauses has probability at most
$(1-\kappa_r(A))^{\lfloor k/r\rfloor}$.

For fixed $r$, append $k=\lfloor4.26n\rfloor-\lfloor4.2n\rfloor$ clauses to the original random formula. By [Achlioptas and Vorobyev, Theorem 1.1](https://arxiv.org/pdf/2612.21251), the extension is satisfiable with probability tending to one. On the event that the original solution family is nonempty and has $\kappa_r\ge\delta>0$, the conditional survival probability tends uniformly to zero. Hence that event has probability tending to zero. No component selection needs to be independent of the original formula.

For a fixed positive sublevel $V<\varepsilon n$, with high probability any solution-containing component with $\kappa_r(S_C)\ge\delta$ misses another solution. Indeed otherwise $S_C$ is the entire solution family. This gives a discrete peak of at least $\varepsilon n$ between the two solutions. Agreement of all exact solutions in one component on $\rho n$ coordinates suffices, since $\kappa_1\ge\rho^3/8-o(1)$. This is a sufficient condition, not a necessary one. Existence of such a component at 4.2 remains open here.

## Arithmetic checks and status

The accompanying [rational check](component_bounds.py) uses the positive series for the exponential and the series for $2\operatorname{atanh}z$ for logarithms, with geometric remainder bounds. For the imbalance it sums the Poisson probabilities with both counts below 40, using $\mathbb E[X\mathbf1_{X\ge40}]=\lambda\Pr(X\ge39)$ for the tail. The script verifies the strict exponent inequalities, not random instances. The local counting and conditional upper estimates are independent of the threshold theorem. The corrected elimination test uses its satisfiability conclusion at 4.26.

The next task is to find a separating potential that sees local structure, or to give a uniform escape argument. A projection deficit alone is insufficient.
