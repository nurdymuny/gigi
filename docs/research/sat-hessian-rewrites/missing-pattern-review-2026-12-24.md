# Review: one peak, component size, and the missing-pattern test

December 24, 2026. Independent review of
[`peak-and-width.md`](https://github.com/nurdymuny/gigi/blob/2eeea411/docs/research/sat-hessian-rewrites/peak-and-width.md)
("One peak is enough") and
[`component-size.md`](https://github.com/nurdymuny/gigi/blob/62882695/docs/research/sat-hessian-rewrites/component-size.md)
on `research/sat-hessian-rewrites`, plus an attack on the missing step.

How it was done:

- Proof work, literature reading and exact arithmetic only. No experiments, solver runs or spectra.
- The numerical inequalities were rebuilt with outward-rounded interval arithmetic in [`rebuild_component_bounds.py`](../../../research/sat-missing-pattern-review-20261224/rebuild_component_bounds.py), written from scratch; its output is [`rebuild_component_bounds.log`](../../../research/sat-missing-pattern-review-20261224/rebuild_component_bounds.log).
- The pinned checker `component_bounds.py` was not imported.

## Verdict

| Claim | Verdict |
|---|---|
| Peak-to-integral inequality $D\ge n^2M^3/(12S)$ | Correct. Re-derived. |
| $W_{F_0}\ge H_0^3/(3S)$ and $D\ge\frac{32}{3125}(B-R')_+^3/(nS)$ | Correct. |
| Intrinsic potential $\Phi=d_H(\cdot,A)$ with a band of width $B^2/(4S)$ | Correct. |
| Degree moment $S/n\to3\alpha+9\alpha^2=171.36$, with $\mathrm{Var}\,S=O(n)$ | Correct. Exact value $4284/25$. |
| Equivalence of the three existence statements | Correct. |
| $Z>e^{0.008n}$ w.h.p.; partners farther than $0.001n$ | Correct. The margin is $1.19\cdot10^{-5}$ per variable. |
| Tilted Poisson count at $t=4.4$, with the plus-sign correction back to exactly $m$ clauses | Correct. Exponent $-0.000242113$, against the claimed $<-0.00024$. |
| Minimum degree implies at least $2^{0.018n}$ solutions per component | Correct. |
| Literal-imbalance bound $Z\le e^{0.131n}$ | Correct. $E\lvert\cdot\rvert\le2.80367<2.81$; $\ge3.15717>3.15$; exponent $0.130875$. |
| Use of Achlioptas–Vorobyev Theorem 1.1 at 4.26 | Correct. The model is identical, and the quantifiers are valid for families measurable with respect to $F$ (§3). |
| **Missing-pattern identity and the survival bound $(1-q)^k$** | **Incorrect.** $q$ is the probability that a fresh clause rejects *no* member. The rejection probability is $\kappa_1$, which counts only frozen coordinates. Corrected statement and proof in §4. |
| "$q(\mathrm{Sol}(F))=o_P(1)$" | **Not established.** What is proved is $\kappa_r(\mathrm{Sol}(F))=o_P(1)$ for every fixed $r$. |
| The missing step, existence of a component with a deficit | **Open.** §6 gives the corrected target, a conditional theorem, the control, and the obstacles. |
| Premise | **A genuine barrier can separate two components that realize almost every pattern.** §7 gives an explicit 3-CNF construction. |

---

## 1. One peak is enough

**Lipschitz bound.** Only clauses incident to changed coordinates change status, so $\lvert V(x)-V(y)\rvert\le\sum_{x_i\ne y_i}d_i\le\sqrt{S\,d_H(x,y)}$.

**Intrinsic band.** Let $A$ be the component of $a$ in $\{V<B\}$ and $x\notin A$ with $\Phi(x)=k$. The last vertex of a shortest path to $A$ lies on the outer boundary of $A$, where $V\ge B$, at distance $k-1$ from $x$. Hence $V(x)\ge B-\sqrt{S(k-1)}$. Then $\Phi(b)\ge1+B^2/S$, and levels $1,\dots,\lfloor B^2/(4S)\rfloor$ have $V\ge B/2$. $\Phi$ is 1-Lipschitz.

**Discrete integral.** Walking backwards from a vertex with clean violation count $V_0\ge H_0$, the vertex $j$ steps earlier has $V_0\ge H_0-\sqrt{Sj}$. At least $H_0^2/S$ such steps precede the peak. Each contributes the step by which it was reached, and these steps are distinct. Hence $W_{F_0}\ge\int_0^{H_0^2/S}(H_0-\sqrt{St})\,dt=H_0^3/(3S)$. Multiplying by $\tfrac{96}{3125}$ gives $\tfrac{32}{3125}$.

**Continuous integral.** For the entry $a_ia_ju_iu_ju_l^2$:

- the derivative in a coordinate of the pair is at most $\tfrac12$;
- the derivative in the third coordinate is at most $1$;
- so changing one coordinate moves the clause's three entries by at most $2$ in total.

After assembly,
$$\lvert K(s)-K(t)\rvert\le\tfrac2n\sum_id_i\lvert s_i-t_i\rvert\le C\sqrt{\lVert s-t\rVert_1},\qquad C=\tfrac{2\sqrt{2S}}n,$$
using $\lvert\Delta_i\rvert\le2$. $K$ vanishes at satisfying corners, since every entry carries every factor of its clause. So each side of a peak of height $p$ has arc length at least $(p/C)^2$ and contributes at least $p^3/(3C^2)$. The total is $2p^3/(3C^2)=p^3n^2/(12S)$. Taking infima, $D\ge n^2M^3/(12S)$. ✓

**Degree moment.** $S=3m+2\sum_{j<k}\lvert C_j\cap C_k\rvert$ and $\mathbb E\lvert C_j\cap C_k\rvert=9/n$ exactly. Terms sharing one index are uncorrelated: condition on the shared triple, and both conditional means are $9/n$. Each variance is at most $27/n$. Then $S/n\to4284/25=171.36$, so $S\le172n$ w.h.p. and $D/n\ge M^3/2064$. ✓

**Counting argument.** $0.06\log(8/7)-0.008=+1.19\cdot10^{-5}$ and $H(0.001)-0.008=-9.27\cdot10^{-5}$ (interval-certified). The margin is positive but tiny, so the probability bound $e^{-1.19\cdot10^{-5}n}$ becomes meaningful only for $n$ well above $10^5$. Asymptotically the statement holds.

The "Distinctions" section correctly identifies four errors in my [escape note](escape-or-margin-2026-12-24.md). They are listed in §5 and recorded in the note's [errata](escape-or-margin-2026-12-24.md#errata).

## 2. Component size

**§1 (tilted count).**

- Poisson splitting at mean $tn$ gives $V(x)\sim\mathrm{Pois}(tn/8)$ and $U(x)\sim\mathrm{Bin}(n,e^{-3t/8})$, independent. The supports of distinct variables use disjoint clause types.
- The Chernoff bounds are used in the correct direction ($r=0.018<q=0.19205$).
- Conditioning on exactly $m$ clauses divides by $\Pr[N=m]=\exp\{-n[\alpha\log(\alpha/t)+t-\alpha]+O(\log n)\}$, so the correction enters with a **plus** sign, as stated.

The exponent's pieces are:

- $I(r\Vert q)=0.14897$;
- correction $+0.0046159$;
- Poisson tail term $0.00096125$;
- total $-0.000242113<-0.00024$.

The minimum-degree lemma is classical and correctly proved: split on a varying coordinate, and each side loses at most one neighbour per vertex. Also $0.018\log2-0.01247=+6.6\cdot10^{-6}$. ✓

**§2 (imbalance).**

- Without conditioning, the limiting literal counts at a coordinate are independent $\mathrm{Pois}(6.3)$, $\mathrm{Pois}(6.3)$.
- Given that a specified assignment satisfies the formula, the true and false counts are $\mathrm{Pois}(7.2)$, $\mathrm{Pois}(5.4)$, since 4 of the 7 satisfying patterns make a given literal true.
- Interval-certified: $\mathbb E\lvert X-Y\rvert\le2.80367$ and $\ge3.15717$.
- Replacing a clause moves $T$ by at most 6, so the bounded-differences exponent is $2s^2/(36m)$.
- $\log2+\alpha\log\tfrac78-2(0.33)^2/(36\alpha)=0.130875<0.131$. ✓

## 3. Achlioptas–Vorobyev at 4.26

- **Model.** Their $\Phi_k(n,m)$ consists of $m$ independent clauses, each on $k$ distinct uniform variables with independent fair signs, with $m=\lfloor\alpha n\rfloor$. This is exactly the model here. Theorem 1.1(i) gives satisfiability w.h.p. for every $\alpha<\alpha_{\rm SAT}(3)=4.266784\ldots$, so 4.26 is covered.
- **The augmented formula.** $F$ plus $k=\lfloor4.26n\rfloor-\lfloor4.2n\rfloor$ fresh clauses has exactly the law $\Phi_3(n,\lfloor4.26n\rfloor)$.
- **Quantifiers.** Any family $A$ chosen from $F$ (a component, the solution set, any rule that looks at $F$) is independent of the fresh clauses. Conditional bounds given $F$ are therefore valid, and so are union bounds over all components. The argument would fail only if the family were chosen after seeing the fresh clauses, and nobody does that.
- **Rates.** The theorem gives no rate, but none is needed: $\Pr[\text{bad}]\le\Pr[F\wedge G\text{ unsat}]+(\text{conditional bound})\to0$.
- **No cluster information.** Their satisfiability proof plants messages, then uses concentration and deletion. They state that the argument "does not need a correspondence between message assignments and clusters of solutions." So no structural fact about clusters or frozen variables can be imported from it.

## 4. The missing-pattern identity (main correction)

A fresh clause on a triple $J$ with signs $\sigma$ forbids exactly one pattern $p_\sigma$ on $J$. Two different probabilities appear:

- It rejects **no** member of $A$ iff $p_\sigma\notin\pi_JA$. Hence
  $$q(A)=\frac{1}{8\binom n3}\sum_J\bigl(8-\lvert\pi_JA\rvert\bigr)=\Pr[\text{fresh clause rejects no member of }A].$$

- It rejects **every** member iff all members show $p_\sigma$ on $J$, that is, $J$ lies inside the set $\mathrm{Fr}(A)$ of coordinates that are constant on $A$, and the signs match. Hence
  $$\kappa_1(A)=\frac{\binom{\lvert\mathrm{Fr}(A)\rvert}{3}}{8\binom n3}.$$

**Counterexample to $(1-q)^k$.** Take $A=\{0^n,1^n\}$. Then $q(A)=3/4$ and $\kappa_1(A)=0$. The true probability that $A$ survives $k$ fresh clauses is $1-(1-(7/8)^k)^2$. At $k=200$ that is $5.0\cdot10^{-12}$, against $(1-q)^k=3.9\cdot10^{-121}$ ([`rebuild_component_bounds.log`](../../../research/sat-missing-pattern-review-20261224/rebuild_component_bounds.log)).

**Corrected statement.** Let $\kappa_r(A)$ be the probability that $r$ independent fresh clauses reject every member of $A$.

**Theorem 1.** Fix $\alpha$ and $\Delta>0$ with $\alpha+\Delta<\alpha_{\rm SAT}(3)$ (for instance $4.2$ and $0.06$), $r\ge1$ and $\delta>0$. For $F=\Phi_3(n,\lfloor\alpha n\rfloor)$:

1. $\Pr[\kappa_r(\mathrm{Sol}(F))\ge\delta]\to0$. For $r=1$ this says the backbone $\lvert\mathrm{Fr}(\mathrm{Sol}(F))\rvert$ is $o_P(n)$.
2. With high probability, either some solution-containing component of $\{V<\varepsilon n\}$ has $\kappa_r(S_C)<\delta$, or there are at least $e^{\delta\Delta n/(2r)}$ of them.
3. With high probability, every component with $S_C\ne\emptyset$ and $\kappa_r(S_C)\ge\delta$ misses some solution. If such a component exists, then for some $a\in S_C$ and $b\notin C$ we have $B_F(a,b)\ge\varepsilon n$, $\mathcal M(a,b)\ge3(\varepsilon n-R')_+/(16n)$ and $\mathcal D(a,b)\ge n^2\mathcal M^3/(12S)$.

*Proof.*

- **Monotonicity.** $\kappa_r$ is monotone: $A'\subseteq A$ implies $\kappa_r(A')\ge\kappa_r(A)$.
- **Block survival bound.** Split the $k$ fresh clauses into $\lfloor k/r\rfloor$ blocks of $r$. Given $F$ and the earlier blocks, the surviving subfamily $A_t\subseteq A$ is killed by the next block with probability $\kappa_r(A_t)\ge\kappa_r(A)$. Hence $\Pr[A\text{ survives}\mid F]\le(1-\kappa_r(A))^{\lfloor k/r\rfloor}$.
- **Part 1.** Take $A=\mathrm{Sol}(F)$ and use Theorem 1.1 at $\alpha+\Delta$.
- **Part 2.** A union bound over the solution-containing components.
- **Part 3.** Follows from part 1 and the transfer bounds of the two notes. $\square$

What survives from the note:

- Agreement of a component's solutions on $\rho n$ coordinates still separates it from other solutions, with $\kappa_1\ge\rho^3/8-o(1)$; the note had $\tfrac78$ for $q$.
- The alternative in §3 of the note holds with $\kappa_r$ in place of $q$.

What does not survive:

- **$q(\mathrm{Sol}(F))=o_P(1)$.** Clauses that are implied by every solution never kill one. So satisfiability of the augmented formula cannot bound $q$, and that statement needs a different proof.
- **"Detects forbidden patterns without any individual coordinate fixed".** By the formula for $\kappa_1$, a single clause certifies a deficit **only through coordinates that are frozen** in the family. Losing patterns without freezing any coordinate contributes nothing to $\kappa_1$. It can contribute for $r\ge2$. For example, if every member is constant on a set $P$ of size $\rho n$ (taking both constants), two clauses forbidding $000$ and $111$ on triples inside $P$ kill everything, so $\kappa_2\gtrsim\rho^6/32$.

## 5. Corrections to my escape note

These five corrections now appear as errata E1–E5 at the top of [the note](escape-or-margin-2026-12-24.md#errata), with markers at each affected passage.

The first four are from "One peak is enough", and I accept all of them. The fifth is new.

1. $\mathcal M$ is a **pseudo-ultrametric on satisfying corners**. It vanishes between solutions joined at zero cost. On a nonsatisfying corner, $\mathcal M(x,x)=K(x)$ can be positive.
2. The support-loss function is **not submodular**. Take $X=\{i,j\}$ and $Y=\{i,l\}$ for one support $(i;j,l)$: both cost $0$, $X\cup Y$ costs $0$, but $X\cap Y=\{i\}$ costs $1$. The claim must be withdrawn. Lemma W does not use it.
3. "Two-true and three-true classes never block" was an observation about the measured random instances, using greedy upper bounds. It is not universal: the $C_9$-only control has $B=1$.
4. Track E's $\mathbb E\log$ of a count that can vanish needs a regularization, for instance $\log(1+Z)$, a truncation, or conditioning, together with control of its removal.
5. §8 of my note conditions on every variable being supported. At 4.2 no such solution exists w.h.p.: the first-moment exponent is $-0.0638$, and §1 of the component note gives the same conclusion. That computation describes an event of vanishing probability and should be read only as a conditional statement.

## 6. The missing step, attacked

### 6.1 The corrected target

> **(MS$_r$).** There are $\varepsilon,\delta>0$ and a fixed $r$ such that w.h.p. some component $C$ of $\{V<\varepsilon n\}$ has $S_C\ne\emptyset$ and $\kappa_r(S_C)\ge\delta$.

For $r=1$ this says: some low-violation component whose solutions all agree on at least $\rho n$ coordinates. By Theorem 1, (MS$_r$) implies a linear barrier.

### 6.2 Three facts that constrain any proof

1. **Cluster projections are connected.** Let $Q$ be a connected component of the exact solution graph and $W\subseteq[n]$. Then $\pi_W(Q)$ is connected under single flips, because projecting a single flip moves at most one coordinate of $W$. In particular, if $x_i=x_j$ for all $x\in Q$, or $x_i\ne x_j$ for all $x\in Q$, then both coordinates are constant on $Q$. So the equality-type deficit that $\kappa_2$ detects without freezing cannot live inside a single solution cluster. In a low-violation component it needs at least two clusters joined through nonsolutions.
2. **No counting route to fragility.** Every component has $Z_C>2^{0.018n}$, and
   $$0.018\log2-(\alpha_{\rm SAT}-4.2)\log\tfrac87=0.003559>0 .$$
   So for every component, the Markov bound $Z_C(7/8)^{\Delta n}$ on survival under $\Delta n$ fresh clauses exceeds 1 at every $\Delta$ below the threshold. Any proof that a component dies before the threshold must use correlation structure inside $S_C$, not its size.
3. **No fully supported solutions** (exponent $-0.0638$). Every solution has at least $0.018n$ free variables. Free variables are never frozen in the component, so $\lvert\mathrm{Fr}(S_C)\rvert\le0.982\,n$, and frozen sets must sit inside the supported part.

### 6.3 What would suffice: a robust core

**Theorem 2 (internal rigidity implies frozen component implies barrier).** Let $\sigma\in\mathrm{Sol}(F)$ and $K\subseteq[n]$ with $\lvert K\rvert\ge\rho n$. Let $F[K]$ be the clauses whose three variables lie in $K$. Suppose that for some $s\ge1$:

- **(R1)** every nonempty $X\subseteq K$ with $\lvert X\rvert<s$ violates a clause of $F[K]$ when flipped in $\sigma$;
- **(R2)** every $X\subseteq K$ with $\lvert X\rvert=s$ violates at least $\varepsilon n$ clauses of $F[K]$ when flipped in $\sigma$.

Then $K\subseteq\mathrm{Fr}(S_C)$ for the component $C$ of $\sigma$ in $\{V<\varepsilon n\}$, so $\kappa_1(S_C)\ge\rho^3/8-o(1)$. By Theorem 1, w.h.p. there is a solution $b\notin C$ with $B_F(\sigma,b)\ge\varepsilon n$.

*Proof.* Let $\tau\in S_C$ differ from $\sigma$ on $K$, and let $X_\tau=\{i\in K:\tau_i\ne\sigma_i\}$. Since $\tau$ satisfies $F[K]$, (R1) forces $\lvert X_\tau\rvert\ge s$. A walk inside $\{V<\varepsilon n\}$ changes $\lvert X_t\rvert$ by at most one per step, so it passes a vertex with $\lvert X_t\rvert=s$. The clauses of $F[K]$ depend only on the coordinates in $K$, so whatever happens outside $K$, $V\ge\varepsilon n$ there, by (R2). That is a contradiction. $\square$

(R1) and (R2) are conditions on the subformula $F[K]$ and $\sigma|_K$ alone. They rule out every detour, because they bound $V$ for every completion outside $K$. In effect they form a one-level band on the potential $d_K(\sigma,\cdot)$.

For a whitening core $K$, (R1) holds with $s=2$ automatically: a single core flip breaks its protecting support. By Lemma R, any nonempty core has more than $0.0161n$ variables. The open part is (R2) at a linear level.

### 6.4 Where the joint action enters, and the control

(R2) counts every clause of $F[K]$: the supports of $\sigma$ inside $K$ (dual-Horn in flip coordinates) and the two-true and three-true clauses inside $K$ (Horn).

- If the whitening core of $\sigma$ is empty, the Lemma W walk visits every level of every $d_K$ with zero support violations. So (R2) must then be carried by the Horn clauses.
- If $K$ is a nonempty core, supports can contribute.

Either way, (R2) is a statement about the joint system on $K$. It is exactly what "ruling out every cheap detour" requires.

**Control: the one-violation escape** (the $A\wedge C_9$ block, and its chains).

- (R1) holds with the largest possible $s$: the only other solution is the complement.
- (R2) fails at every level: the explicit path has $V=1$ throughout.
- At level $V<1$ each solution is its own component, with $\kappa_1=1/8$.
- At any level $\varepsilon n>1$ the component is $\{T,F\}$, with $\kappa_1=0$ and $\kappa_2=1/32$.

So exact-solution isolation does not give freezing at positive level. A positive deficit of the *whole* solution set is possible here only because the formula is not uniformly random. The input from the random ensemble (Theorem 1, part 1) is what converts a component's deficit into a second component.

### 6.5 Status

- Cores are frozen at level 0 (classical).
- Nonempty cores are macroscopic (Lemma R).
- Planted solutions have trivial cores at $k=3$ for every satisfiable density (Achlioptas and Ricci-Tersenghi).
- The solutions measured earlier all had empty cores.
- Physically, survey propagation's nontrivial fixed point (clusters with frozen variables, counted at $m=0$) is predicted below the threshold. So (MS$_1$) is plausible, but nothing rigorous supplies it, and Achlioptas–Vorobyev disclaim any cluster correspondence.
- No first-moment or counting argument can prove it (6.2, item 2, and §8 of the [escape note](escape-or-margin-2026-12-24.md)).

## 7. Challenging the premise

**Yes: a linear barrier can separate two components that realize almost every three-variable pattern.**

**Theorem 3.** Let $G$ be a cubic graph on $N$ vertices with algebraic connectivity $\lambda_2$. At each vertex $v$ put variables $a_v,b_v,c_v,d_v,t_v$, and on each edge $e=vw$ a variable $u_e$. Impose the 3-XOR constraints
$$a_v\oplus c_v\oplus t_v=0,\qquad t_v\oplus b_v\oplus d_v=0,\qquad a_v\oplus a_w\oplus u_e=0,\qquad u_e\oplus b_v\oplus b_w=0,$$
each written as its four 3-clauses. This gives $n=6.5N$ variables and $m=20N$ clauses. Then:

1. Every solution has a common phase $\varphi=a_v\oplus b_v=c_v\oplus d_v$ at all vertices. For fixed $\varphi$, the solutions are parametrized by free $(a_v,c_v)$, with $2^{2N}$ per phase.
2. For $6<\varepsilon n\le\lambda_2N/4$ there are exactly two solution-containing components, one per phase. Moves within a phase cost at most 6 violations at a time. For example, flip $a_v$, then $t_v$, then $b_v$, then the three $u_e$.
3. Between the phases, $B_F\ge\lambda_2N/4$. Let $S(x)=\{v:a_v\oplus b_v=1\}$. On a cut edge the two link constraints disagree in parity, so one of their clauses fails, and $V\ge\lvert\partial_GS\rvert$. A single flip changes at most one $a_v\oplus b_v$, so every walk passes $\lvert S\rvert=N/2$, where Fiedler's inequality gives $\lvert\partial S\rvert\ge\lambda_2N/4$. On an expander this is linear in $n$.
4. In each component **no coordinate is frozen**: every variable, including $t_v=a_v\oplus c_v$ and $u_e=a_v\oplus a_w$, takes both values.

   Every coordinate is an affine function of the free parameters $(a_v,c_v)$. Three coordinates whose linear parts are linearly independent realize all 8 patterns, because the map onto $\mathbb F_2^3$ is surjective. Dependence requires two coordinates to share a parameter, that is, the same gadget or adjacent ones. There are only $O(n)$ such pairs, hence $O(n^2)$ triples, so $q(S_C)=O(1/n)$.

   For fixed $r$, the $3r$ coordinates of $r$ fresh clauses have pairwise disjoint parameter sets with probability $1-O(r^2/n)$. Then some solution of the phase avoids all $r$ forbidden patterns, so $\kappa_r(S_C)=O(r^2/n)\to0$.

The phase is carried by local parities spread over $\Theta(n)$ bounded neighbourhoods, so no coordinate is fixed. The auxiliaries are chosen to be non-phase partial parities: $t=a\oplus c$, not $a\oplus b$. That is what keeps them unfrozen.

One caveat concerns the continuous peak. The four clauses of a 3-XOR share their pairs, with sign products of both signs. Every pair repeats and coherence fails, so the transfer's lower bound does not apply. The separation of components, the discrete object in the question, holds regardless.

**What the measurement misses.** $q$ and $\kappa_r$ average over uniform random triples, and a uniform triple is almost never local. These measurements therefore see only:

- frozen coordinates ($\kappa_1$);
- projections onto linear-size sets taking a bounded number of patterns ($\kappa_r$).

They cannot see order carried by local structure, and the physics picture of random 3-SAT at 4.2 (unfrozen dominant clusters) suggests that is the generic case.

**Replacements.**

- **For certification:** separating potentials built from local order parameters. In Theorem 3 that is $\Phi=\lvert S(x)\rvert$, which is 1-Lipschitz and fits the band theorem directly. In general it would be the directional or marginal-weighted potentials of my Track C, or the intrinsic potential of "One peak is enough".
- **For detection:** local pattern profiles over neighbourhoods of the factor graph. Pure states differ in their local marginals.
- **For proof:** a global input that sees local structure. The threshold theorem controls only uniform fresh clauses, so it cannot. The natural candidate is an interpolation bound on a regularized two-replica count with a local or directional overlap.

## 8. The precise lemma still missing

> **Lemma M (robust frozen component at 4.2).** There are $\varepsilon,\rho>0$ such that w.h.p. some solution $\sigma$ and some $K$ with $\lvert K\rvert\ge\rho n$ satisfy $K\subseteq\mathrm{Fr}(S_C)$ for the component $C$ of $\sigma$ in $\{V<\varepsilon n\}$.

A sufficient condition is (R1)–(R2) for $F[K]$ (Theorem 2). A more general sufficient form is (MS$_r$) for some fixed $r$. Either yields a linear barrier through Theorem 1.

Lemma M cannot come from:

- support-only reasoning when the core is empty (Lemma W);
- component size (6.2, item 2);
- a first moment;
- the threshold theorem's satisfiability statement.

And Lemma M is only sufficient. By Theorem 3, separation can occur between unfrozen, pattern-complete components, which no fixed-$r$ deficit sees. If that is the situation at 4.2, the lemma that is actually missing is the general one: two solution-containing components of $\{V<\varepsilon n\}$, certified by a potential built from local or directional structure.

## 9. Algorithmic inference, kept separate

None of this concerns algorithms.

- The constructions with linear barriers (Theorem 3, the cubic-block family) are solved by linear algebra or propagation in polynomial time.
- A proved barrier between two endpoints would be a geometric statement about one relaxation. It would not be a lower bound for any algorithm, and would not touch P versus NP.

## Reproduction

From [`research/sat-missing-pattern-review-20261224/`](../../../research/sat-missing-pattern-review-20261224/):

```sh
python3.11 -I rebuild_component_bounds.py > rebuild_component_bounds.log   # mpmath, standard library
```

It rebuilds every numerical inequality in the two notes, the two-point counterexample, the full-support first moment and the fragility comparison. The logic of Theorems 1–3 is checked by hand above. No experiments were run.
