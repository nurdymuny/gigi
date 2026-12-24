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

where $\pi_J$ restricts a vertex to the three coordinates in $J$. This is exactly the probability that **one fresh uniform clause** rejects every member of $A$: for each triple there is one sign pattern for each possible forbidden assignment. This quantity measures a common restriction of a family, not the number of solutions in it.

**Proposition.** At density 4.2, $q(\operatorname{Sol}(F))=o_P(1)$. More generally, for any fixed $\delta>0$, with high probability either some solution-containing component has $q(S_C)<\delta$, or there are at least $\exp(0.05\delta n)$ solution-containing components. In particular, if any component has $q(S_C)\ge\delta$, then with high probability it cannot contain every solution.

**Proof.** Use the [Achlioptas–Vorobyev threshold preprint, Theorem 1.1](https://arxiv.org/pdf/2612.21251), which places 4.26 below the threshold. Append $k=\lfloor4.26n\rfloor-m$ independent clauses. A family $A$ determined by the original formula can survive only if none of the added clauses rejects all of it. Its conditional probability of survival is at most $(1-q(A))^k$. For the entire solution set, on the event $q(\operatorname{Sol}(F))\ge\delta$ this is at most $e^{-\delta k}$. Since the extended formula is satisfiable with probability tending to one, the original event has probability tending to zero. For the second assertion, if all solution-containing components have $q\ge\delta$ and there are fewer than $\exp(.05\delta n)$ of them, the conditional survival probability of the entire formula is at most $\exp(.05\delta n-\delta k)=o(1)$. This gives the stated alternative. QED.

If a component's exact solutions agree on at least $\rho n$ coordinates, then $q(S_C)\ge(7/8)\binom{\lceil\rho n\rceil}{3}/\binom n3$. Agreement on a positive fraction is therefore sufficient to separate that component from other solutions, with high probability. The same test can detect forbidden patterns without any individual coordinate fixed. It is enough to find **one** such component at a fixed positive sublevel. The property need not hold for all components.

This does not assume the whitening core is nonempty, and it does not equate a whitening core at one solution with agreement throughout a component. The condition is on the projection of *all exact solutions reachable within the sublevel*, allowing detours. It is not proved that any component at 4.2 has this property. Conversely, a family can have small projection deficit but still be very small; a zero deficit is not a connectivity certificate.

## Arithmetic checks and status

The accompanying [rational check](component_bounds.py) uses the positive series for the exponential and the series for $2\operatorname{atanh}z$ for logarithms, with geometric remainder bounds. For the imbalance it sums the Poisson probabilities with both counts below 40, using $\mathbb E[X\mathbf1_{X\ge40}]=\lambda\Pr(X\ge39)$ for the tail. The script verifies the strict exponent inequalities, not random instances. The local counting and conditional upper estimates are independent of the threshold theorem. The missing-pattern test uses its satisfiability conclusion at 4.26.

The next mathematical task is to prove a projection deficit for a component that can be specified without first enumerating it, or to give a uniform escape argument. Looking only at the number of variables that are free at a single solution cannot resolve either question.
