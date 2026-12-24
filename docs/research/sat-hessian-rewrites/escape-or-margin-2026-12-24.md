# What Supports Cannot Block

**Fixed-endpoint barriers in random 3-SAT at density 4.2: an exact transfer, a null support system, calibrated escape searches, and a program for the separation lemma that remains**

Bee Rosa Davis · Research note · December 24, 2026

> **Status.** Theorems, lemmas and propositions come with proofs, except Lemma C, which is marked as a sketch. Every number comes from a script in [`research/sat-escape-or-margin-20261224/scripts/`](../../../research/sat-escape-or-margin-20261224/scripts/) whose output is in [`research/sat-escape-or-margin-20261224/logs/`](../../../research/sat-escape-or-margin-20261224/logs/). All computation here is exploratory and unregistered. Conjectures are labelled as conjectures. Nothing here is a claim about algorithms or about P versus NP.
>
> **Builds on.** The fixed-endpoint note [`fixed-endpoints/barriers.tex`](fixed-endpoints/barriers.tex), the random 3-SAT note [`random-3sat/three.tex`](random-3sat/three.tex), and the registered joint-support study [`joint-support/RESULTS.md`](joint-support/RESULTS.md) (registration `261b2118`). The line-by-line review of the two notes is [`escape-or-margin-review-2026-12-24.md`](escape-or-margin-review-2026-12-24.md).

## Errata

Added December 24, 2026, after review. E1–E4 were identified in the "Distinctions" section of [One peak is enough](peak-and-width.md). E5 is from the [missing-pattern review](missing-pattern-review-2026-12-24.md). Markers in the text link here. None of these affects Lemma W, Lemma R, the two-sided transfer, the witness-system theorem or any measured number.

- **E1. Ultrametric.** Section 0, Corollary 4(1) and Section 3 call $\mathcal M$ an ultrametric on corners.
  - It is a pseudo-ultrametric on satisfying corners. The strong triangle inequality holds, but $\mathcal M$ vanishes between distinct solutions joined at zero cost, so the barrier tree lives on solutions modulo that zero relation.
  - On a nonsatisfying corner the constant path has peak $K(x)$, so $\mathcal M(x,x)$ can be positive.
  - The discrete and continuous trees agree only up to the transfer constants and the deletion error $R'$.
- **E2. Submodularity.** Section 4.1 says the support loss $L$ is a directed-hypergraph cut and hence submodular, and Section 4.3 says submodularity is lost once Horn clauses are added. Both are wrong: $L$ is not submodular. For one support $(i;j,l)$, the sets $\{i,j\}$ and $\{i,l\}$ cost $0$, their union costs $0$, and their intersection $\{i\}$ costs $1$. Lemma W does not use submodularity and is unaffected.
- **E3. Single clause classes.** Sections 0 and 9.3 say clauses with two true literals, or three, never block on their own. That is an observation about the measured random instances, from greedy upper bounds, not a theorem. The $C_9$-only control of the joint-support study has two true literals per clause at its all-true endpoint and $B=1$.
- **E4. Regularization.** Track E defines $\phi_w$ through $\mathbb E\log$ of a count that can be zero, which is $-\infty$ with positive probability. A usable version needs a regularization, together with control of its removal: for example $\log(1+\cdot)$, a truncation, or conditioning on an event of positive probability.
- **E5. The full-core first moment.** Section 8 conditions on every variable having a support. At $\alpha=4.2$, with high probability no solution has that property.
  - The first-moment exponent is $-0.0638$ ([receipt](../../../research/sat-missing-pattern-review-20261224/rebuild_component_bounds.log)). The same follows from the bound $U(x)>0.018n$ of the [component-size note](component-size.md).
  - Section 8 is therefore a conditional statement about an event of vanishing probability, not evidence about actual cores. Its conclusion that a first moment cannot certify a band should be read with that in mind.

---

## Contents

- [Errata](#errata)

0. [Summary](#0-summary)
1. [The question](#1-the-question)
2. [The relaxation is the energy barrier](#2-the-relaxation-is-the-energy-barrier)
3. [Null directions and the barrier tree](#3-null-directions-and-the-barrier-tree)
4. [Flip coordinates: supports are dual-Horn, the rest is Horn](#4-flip-coordinates-supports-are-dual-horn-the-rest-is-horn)
5. [Rigid blocks and whitening cores are macroscopic](#5-rigid-blocks-and-whitening-cores-are-macroscopic)
6. [Chains are local and cannot see two-true clauses](#6-chains-are-local-and-cannot-see-two-true-clauses)
7. [The two-support obstruction, verified](#7-the-two-support-obstruction-verified)
8. [The joint first moment](#8-the-joint-first-moment)
9. [What the instrument measured](#9-what-the-instrument-measured)
10. [Where k = 3 stands in the literature](#10-where-k--3-stands-in-the-literature)
11. [The strongest objection](#11-the-strongest-objection)
12. [The lemma that remains](#12-the-lemma-that-remains)
13. [The way forward: mathematics built for the instrument](#13-the-way-forward-mathematics-built-for-the-instrument)
14. [Algorithmic inference, kept separate](#14-algorithmic-inference-kept-separate)
15. [Reproduction](#15-reproduction)
16. [References](#16-references)

---

## 0. Summary

**The question.** Take a random 3-CNF formula with $m=\lfloor \alpha n\rfloor$ independent uniform clauses at $\alpha=4.2$. Use the normalized squared violation energy of my January manuscript and its curvature density $K$: unordered pairs, with absolute values taken after the Hessian is assembled. For two satisfying corners $a,b$, let $\mathcal M(a,b)$ be the smallest possible peak of $K$ along a path from $a$ to $b$, and $\mathcal D(a,b)$ the smallest possible integral of $K$ against $\ell^1$ arc length. Do there exist, with high probability, solutions $a,b$ with $\mathcal M(a,b)\ge c$ and $\mathcal D(a,b)\ge cn$?

**What I can now prove.**

1. **The relaxation is the energy barrier.** Let $B_F(a,b)$ be the least possible maximum number of violated clauses along a single-flip walk, and $R'$ the number of clauses that contain a repeated variable pair ($R'=O_P(1)$). Then
   $$\frac{3\,(B_F-R')_+}{16\,n}\ \le\ \mathcal M(a,b)\ \le\ \frac{3\,B_F}{n}.$$
   The lower constant improves my earlier $3/256$ sixteenfold. The upper bound is the segment estimate of the joint-support study. For the integral, $\mathcal D\ge \frac{96}{3125}\,W_{F_0}/n$. So the continuous question is the discrete energy-barrier question of shattering theory, up to a factor of 16; the relaxation neither creates nor removes an obstruction. $\mathcal M$ is an ultrametric, and its barrier tree is the invariant quotient ([Section 2](#2-the-relaxation-is-the-energy-barrier)). *([Erratum E1](#errata).)*
2. **Separating sets.** $B_F(a,b)$ is the maximum, over vertex sets $S$ that separate $a$ from $b$ in the cube, of $\min_S V$. Projected Hamming shells are one admissible choice. Any potential that changes by at most 1 across an edge works ([Proposition 5](#25-separating-sets-and-potentials)).
3. **Supports are null (Lemma W).** In flip coordinates around a solution $a$, clauses with one true literal are dual-Horn, and clauses with two or three true literals are Horn. If the whitening core of $a$ is empty, some walk from $a$ to any other solution never violates a support clause of $a$. So no certificate built from supports alone can be positive, for any projection, band, weighting or chain structure ([Section 4](#4-flip-coordinates-supports-are-dual-horn-the-rest-is-horn)).
4. **Rigid blocks and cores are macroscopic (Lemma R).** With high probability every set of at most $n/(2e^2\alpha)$ variables spans fewer clauses than it has variables. Hence no such set is rigid, and every nonempty whitening core has more than $0.0161\,n$ variables at $\alpha=4.2$ ([Section 5](#5-rigid-blocks-and-whitening-cores-are-macroscopic)).
5. **Witness systems (Lemma 8, Theorem 9).** Take internally rigid blocks linked along a graph $G$. Then $V\ge \lvert\partial_G S\rvert/\Delta$, and a certified spectral gap of $G$ gives a certified linear barrier. This generalizes the cubic-block family of the joint-support study. It also gives a family at exactly $\alpha=4.2$ with a certified linear barrier (Proposition 10). By Lemma R it cannot apply to uniform random 3-SAT with bounded blocks.
6. **Bounded chains cannot see two-true clauses** (Lemma C, a sketch based on local tree-likeness, confirmed by measurement).
7. **The two-support obstruction is correct.** I rebuilt every bound independently, and they agree to every printed digit. The one-support analogue fails; that is the control where the mechanism breaks.

**What I measured** (exploratory, $n\le 32000$, local CPU).

- The support system of every solution I tested has an empty whitening core. An explicit walk crosses it with **zero** support violations at $n=1000,2000,4000$. The cost of that walk sits entirely in clauses with two or three true literals.
- Clauses with two true literals, or three, never block anything on their own. *([Erratum E3](#errata).)* In the expander control, supports alone give 2, two-true clauses alone give 2, and together they give about $0.10n$. A margin can only be joint.
- Around solver solutions at $n=2000$, Hamming shells hold assignments with at most two violated clauses at every distance. At $n=4000$ the probe's bounds rise to 7, but it reports the same values right next to exact solutions.
- Path heuristics overestimate. On 3-XORSAT at $\gamma=0.7$, the greedy sweep reports about $0.055n$. An explicit peeling-basis walk shows the truth is at most $48$ at $n=8000$, which is $0.006n$. On the support system alone the heuristics report about $0.01n$ where the truth is $0$. So the linear-looking walk peaks of $0.005$–$0.019\,n$ between solver solutions at density 4.2 are upper bounds, not evidence of a barrier.

**What remains.** A separation lemma: two solutions on either side of a band, of width $\delta n$ in some potential $\Phi$, in which every assignment violates at least $\varepsilon n$ clauses. Lemmas W and R and the measurements rule out the easy forms. It is not support-only, not a Hamming shell around a typical solution, not provable by a first moment, and not made of bounded rigid blocks. What is left must be global and directional, or must start from frozen endpoints whose existence at 4.2 is itself open ([Section 12](#12-the-lemma-that-remains)).

**The way forward** ([Section 13](#13-the-way-forward-mathematics-built-for-the-instrument)). Five tracks, each pairing new mathematics with what the instrument already certifies:

- (A) witness systems with certified expansion, including a certified positive control at density 4.2;
- (B) frozen endpoints, using Lemma R as a filter;
- (C) directional potentials weighted by cluster marginals;
- (D) calibrating heuristics against exact barriers;
- (E) a rigorous interpolation route.

A registration-ready protocol for the next study closes the note.

---

## 1. The question

### 1.1 The relaxation

A 3-CNF formula $F$ has $m$ clauses on $n$ variables, with three distinct variables per clause. Literal $i$ of clause $C$ has sign $a_{Ci}\in\{-1,+1\}$, and true is $+1$. On the cube $Q=[-1,1]^n$,
$$u_{Ci}(s)=\frac{1-a_{Ci}s_i}{2},\qquad p_C(s)=\prod_{i\in C}u_{Ci}(s),\qquad E(s)=\sum_C p_C(s)^2 .$$
This is equation (12) of my January manuscript. At a corner, $E$ counts violated clauses. At an interior point, $p_C$ is the probability that $C$ fails under independent rounding with means $s_i$. For distinct $i,j,l$ in a clause,
$$\partial_i\partial_j\,p_C^2 \;=\; a_{Ci}a_{Cj}\,u_{Ci}u_{Cj}u_{Cl}^2 .$$
The curvature density is
$$K(s)=\frac1n\sum_{i<j}\bigl\lvert \partial_i\partial_j E(s)\bigr\rvert ,$$
with absolute values after assembly. This is equation (50) of the manuscript, with unordered pairs. For satisfying corners $a,b$, taking infima over absolutely continuous paths $\gamma:[0,1]\to Q$ from $a$ to $b$,
$$\mathcal D(a,b)=\inf_\gamma\int_0^1 K(\gamma)\,\lVert\dot\gamma\rVert_1\,dt,\qquad \mathcal M(a,b)=\inf_\gamma\max_t K(\gamma(t)).$$
Equation (51) of the manuscript takes the infimum over paths between *basins*. That is degenerate: if two basins have touching closures, the set-to-set infimum is zero. The six-clause triple already shows this, since its two basins meet at the origin. Fixed endpoints repair it.

### 1.2 The discrete objects

$V(x)$ is the number of clauses violated at a corner $x$. A walk is a sequence of corners joined by single flips, and reversals are allowed. Then
$$B_F(a,b)=\min_{w}\max_j V(v_j),\qquad W_F(a,b)=\min_w\sum_j \bigl\lvert \mathcal V(v_{j-1})\cup\mathcal V(v_j)\bigr\rvert ,$$
where $\mathcal V(x)$ is the set of indices of violated clauses. A clause is *clean* if none of its three pairs occurs in another clause, and $F_0$ is the formula of clean clauses. Let $r_{ij}$ count the clauses containing the pair $ij$. Put $R=\sum_{i<j}r_{ij}\mathbf 1\{r_{ij}\ge2\}$ and let $R'\le R$ be the number of clauses containing at least one repeated pair. For independent uniform triples, $\mathbb E R\le 18m(m-1)/(n(n-1))\to 18\alpha^2$, which is $317.52$ at $\alpha=4.2$. So $R=O_P(1)$. At finite size this is not negligible: the bound is $0.159\,n$ at $n=2000$ ([`logs/arith.log`](../../../research/sat-escape-or-margin-20261224/logs/arith.log)).

### 1.3 The exact mode

Take the six clauses on $x,y,z$ whose sign patterns are mixed. They forbid every nonconstant assignment. Between the constant corners, $\mathcal D=4/5$ and $\mathcal M=1/6$, and the diagonal is the only minimizer for the integral. I checked every identity symbolically ([`logs/verify_triple.log`](../../../research/sat-escape-or-margin-20261224/logs/verify_triple.log)). The pointwise calibration $K\ge k(t)+\tfrac{13}{768}D$ is sharp. Its ratio $(K-k)/D$ has minimum $0.01693=13/768$ over $2\cdot10^6$ random points. That minimum is approached on the face where the largest coordinate is 1, the other two are equal, and $\lvert t\rvert\approx 1/8$, which is where all three inequalities in its proof become equalities ([`logs/verify_extra.log`](../../../research/sat-escape-or-margin-20261224/logs/verify_extra.log)). The triple is the "exact mode" of this problem: a path we can draw and prove optimal. The question is what rules out every cheaper path at scale.

### 1.4 The target

> With probability tending to one, there exist satisfying assignments $a,b$ of the random formula with $\mathcal M(a,b)\ge c$ and $\mathcal D(a,b)\ge cn$.

This is existential in the pair. It is not a statement about all pairs, nor about a conditioned ensemble.

---

## 2. The relaxation is the energy barrier

### 2.1 Sharper rounding

**Proposition 1.** Let $F$ be any 3-CNF with distinct variables per clause, and let $a,b$ be satisfying corners. For every $c\in(0,1)$,
$$\mathcal M(a,b)\ \ge\ 3\Bigl(\frac{1-c}{2}\Bigr)^4\frac{B_{F_0}}{n},\qquad \mathcal D(a,b)\ \ge\ \frac{3c(1-c)^4}{8}\,\frac{W_{F_0}}{n}.$$
Hence $\mathcal M(a,b)\ge 3B_{F_0}/(16n)$, and, taking $c=1/5$, $\mathcal D(a,b)\ge \frac{96}{3125}\,W_{F_0}/n$.

*Proof.* First let $\gamma$ be polygonal. Draw thresholds $\theta_i$ independently and uniformly on $[-c,c]$, and round coordinate $i$ to $+1$ above $\theta_i$ and to $-1$ below. Almost surely no threshold is hit at a vertex of the polygon, no constant segment lies on a threshold, and no two crossings coincide. The rounded path is then a walk from $a$ to $b$, since $\lvert\theta_i\rvert<1$ leaves the corners fixed.

Take a crossing of coordinate $i$ between corners $v$ and $v'$, and a clean clause $C$ violated at $v$ or at $v'$. Every non-moving literal $l$ of $C$ is false on both sides, so $a_{Cl}\gamma_l<a_{Cl}\theta_l\le c$. The moving literal, if it lies in $C$, sits at its threshold, so $a_{Ci}\gamma_i=a_{Ci}\theta_i\le c$. Hence all three $u_{Cl}\ge(1-c)/2$, and each of the three mixed entries of $C$ has magnitude at least $((1-c)/2)^4$. Clean clauses own their entries, so
$$nK\ \ge\ 3\Bigl(\tfrac{1-c}{2}\Bigr)^4\,\bigl\lvert\mathcal V_0(v)\cup\mathcal V_0(v')\bigr\rvert .$$

*Peak.* Some corner of the rounded walk has at least $B_{F_0}$ clean violations, and it is entered at a crossing. Since $c$ is arbitrary, the peak bound with $3/16$ follows by letting $c\to0$; $\mathcal M$ is a fixed number that exceeds every such bound.

*Integral.* On a segment, the expected sum of $K$ over the crossings of coordinate $i$ equals $\int K(\gamma)\,\mathbf 1\{\lvert\gamma_i\rvert\le c\}\,\lvert\dot\gamma_i\rvert\,dt/(2c)$, by substitution in the uniform density $1/(2c)$. Sum over coordinates and segments. By linearity of expectation, which needs no independence between repeated crossings,
$$3\Bigl(\tfrac{1-c}{2}\Bigr)^4\frac{W_{F_0}}{n}\ \le\ \mathbb E\sum_{\text{steps}}K\ \le\ \frac{1}{2c}\int K\,\lVert\dot\gamma\rVert_1 .$$
Finally, interpolate an absolutely continuous path on partitions of vanishing mesh. The interpolants converge uniformly, their derivatives converge in $L^1$, and $K$ is bounded and uniformly continuous on $Q$, so both costs converge. Maximizing $c(1-c)^4$ gives $c=1/5$. $\square$

The constants against the earlier $3/256$: $3/16$ is sixteen times larger, and $96/3125$ is $8192/3125\approx2.62$ times larger ([`logs/verify_triple.log`](../../../research/sat-escape-or-margin-20261224/logs/verify_triple.log)). The same argument with the coherent-pair weights of the joint-support study (weight $w_C$ = number of pairs of $C$ whose sign product is the same in every occurrence) gives
$$\mathcal M\ \ge\ \frac{B_w}{16n},\qquad \mathcal D\ \ge\ \frac{32}{3125}\,\frac{W_w}{n}.$$

### 2.2 The segment upper bound

**Proposition 2** (joint-support study). Interpolating a walk one flip per segment gives $\mathcal M\le 3B_F/n$ and $\mathcal D\le(6I+8S/3)/n\le 6W_F/n$. Here $I$ and $S$ sum, over steps, the sizes of the intersection and the symmetric difference of the two failure sets.

*Proof.* On the segment flipping coordinate $i$, a clause satisfied at both ends keeps a true literal on another variable, so all its mixed entries vanish identically. A clause violated at both ends contributes at most 3. A clause violated at exactly one end has its other two literals false throughout. With $u$ the moving literal's false factor, its three entries sum to $2u+u^2\le3u$. Summing before taking absolute values,
$$nK\ \le\ 3\lvert\mathcal V\cap\mathcal V'\rvert + 3u\lvert\mathcal V\setminus\mathcal V'\rvert+3(1-u)\lvert\mathcal V'\setminus\mathcal V\rvert\ \le\ 3\max\bigl(V(v),V(v')\bigr).$$
For the integral, $\int_0^1(2u+u^2)\,2\,du=8/3$. $\square$

### 2.3 The two-sided transfer

**Theorem 3.** For any 3-CNF and satisfying corners $a,b$,
$$\frac{3\,(B_F-R')_+}{16\,n}\ \le\ \mathcal M(a,b)\ \le\ \frac{3\,B_F}{n}.$$

*Proof.* Removing the $R'$ clauses that contain a repeated pair lowers every $V(x)$ by at most $R'$, so $B_{F_0}\ge B_F-R'$. Combine Propositions 1 and 2. $\square$

### 2.4 Consequences

**Corollary 4.**

1. $\mathcal M$ is an ultrametric on corners, $\mathcal M(a,c)\le\max\{\mathcal M(a,b),\mathcal M(b,c)\}$, and $\mathcal D$ is a pseudometric. Concatenate near-optimal paths. *([Erratum E1](#errata).)*
2. The relaxation neither creates nor removes obstructions: $\mathcal M(a,b)\ge c$ holds if and only if $B_F(a,b)\ge c'n$, up to the factor 16 and the additive $R'$.
3. The target of Section 1.4 is equivalent to this: with high probability, two solutions lie in different connected components of
   $$G_\varepsilon=\bigl(\{x: V(x)<\varepsilon n\},\ \text{single flips}\bigr).$$
   This is exactly condition 4 in the shattering definition of Achlioptas and Coja-Oghlan: every path between distinct regions has height at least $\theta n$, where height is the largest number of violated constraints along it.

### 2.5 Separating sets and potentials

**Proposition 5.** For distinct corners $a,b$,
$$B_F(a,b)=\max_{S}\ \min_{x\in S}V(x),$$
where $S$ ranges over vertex sets meeting every walk from $a$ to $b$. If $S_1,\dots,S_w$ are pairwise disjoint such sets, then $W_F(a,b)\ge\sum_k\min_{S_k}V$.

*Proof.* Every walk meets $S$, so its maximum is at least $\min_S V$. For the reverse inequality, let $\beta=B_F(a,b)$ and let $A$ be the component of $a$ in $\{V\le\beta-1\}$. Then $b\notin A$. Let $S$ be the outer vertex boundary of $A$, which contains $b$ if $b$ is adjacent to $A$. Every walk from $a$ to $b$ leaves $A$ through $S$, and every vertex of $S$ has $V\ge\beta$. For the integral, the first entry into each $S_k$ is a distinct step, and its cost is at least $\min_{S_k}V$. $\square$

A **potential** is any $\Phi:\{\pm1\}^n\to\mathbb R$ with $\lvert\Phi(x)-\Phi(x')\rvert\le1$ across every edge. Its slabs $\Phi^{-1}[k,k+1)$, for integers $\Phi(a)<k\le\Phi(b)-1$, are disjoint separators, because a step can never jump over a slab.

**Corollary 6 (band theorem, final form).** Let $\Phi$ be a potential, $l\le r$ integers with $\Phi(a)<l$ and $r+1\le\Phi(b)$, and $h=\min\{V(x): l\le\Phi(x)<r+1\}$. Then
$$\mathcal M(a,b)\ \ge\ \frac{3\,(h-R')_+}{16\,n},\qquad \mathcal D(a,b)\ \ge\ \frac{96}{3125}\,\frac{(r-l+1)\,(h-R')_+}{n}.$$

Projected Hamming distance $d_T(a,x)=\#\{i\in T: x_i\ne a_i\}$ is the special case of the random 3-SAT note. Weighted projections $\Phi_w(x)=\sum_i w_i\mathbf 1\{x_i\ne a_i\}$ with $0\le w_i\le1$ are also potentials. The shell form is sufficient. The separator form is necessary and sufficient, up to the factor 16.

---

## 3. Null directions and the barrier tree

A *null direction* is a move that costs nothing. Several kinds are proved or measured:

- **Unused variables.** The fraction of variables absent from the formula tends to $e^{-3\alpha}$, which is $3.372\cdot10^{-6}$ at $\alpha=4.2$ ([`logs/arith.log`](../../../research/sat-escape-or-margin-20261224/logs/arith.log)). Flipping all of them is a zero-cost move.
- **Free variables.** At the four solver solutions measured, $7.5$–$8.2\%$ of variables have no support clause and flip at zero cost ([`logs/runs/sp_*.txt`](../../../research/sat-escape-or-margin-20261224/logs/runs/)).
- **Pure literals.** For $\alpha\le1.63$, pure-literal elimination empties the formula with high probability (Broder, Frieze and Upfal), and every pair of solutions is joined at zero cost.
- **Peak-1 chains.** About one in five singly supported variables starts a repair chain that reaches a new solution with one violation at a time (Section 6).
- **The whole support system,** whenever the whitening core is empty (Lemma W, Section 4).

**The barrier tree.** Because $\mathcal M$ is an ultrametric, the right invariant object is its tree. *([Erratum E1](#errata).)* For each height $h$, take the components of $\{x:V(x)<h\}$ that contain solutions, and record where they merge as $h$ grows. This is the disconnectivity graph of energy-landscape theory. Up to the factor 16, $\mathcal M(a,b)$ is the merge height of $a$ and $b$ divided by $n$. The question is whether the tree splits at height $\varepsilon n$.

A projection $T$, or a potential $\Phi$, captures the obstruction exactly when one of its levels separates two branches at that height. Variables outside $T$ remain free in the minimization, as they must. Null directions are precisely what the tree collapses at height zero.

---

## 4. Flip coordinates: supports are dual-Horn, the rest is Horn

### 4.1 The classification

Fix a solution $a$ and write $z_i=\mathbf 1\{x_i\ne a_i\}$. Clause $C$ has true-literal set $S_C$ and false-literal set $F_C$ at $a$, with $t=\lvert S_C\rvert\in\{1,2,3\}$. It is violated at $x$ exactly when every literal of $S_C$ has flipped and no literal of $F_C$ has. As a clause in $z$,
$$C\ \equiv\ \bigvee_{i\in S_C}\neg z_i\ \vee\ \bigvee_{j\in F_C}z_j .$$

| $t$ at $a$ | clause in $z$ | type | measured share at solver solutions |
|---|---|---|---|
| 1 (a *support* of $i$) | $\neg z_i\vee z_j\vee z_l$ | dual-Horn (one negated literal) | 0.462–0.469 |
| 2 | $\neg z_i\vee\neg z_{i'}\vee z_l$ | Horn (one positive literal) | 0.402–0.414 |
| 3 | $\neg z_i\vee\neg z_{i'}\vee\neg z_{i''}$ | Horn (no positive literal) | 0.123–0.130 |

The shares come from [`logs/runs/sp_*.txt`](../../../research/sat-escape-or-margin-20261224/logs/runs/). Solutions of a dual-Horn formula are closed under coordinatewise OR, and solutions of a Horn formula under coordinatewise AND. So the support system $F_1(a)$ has union-closed solutions, while the two-true and three-true systems are intersection-closed. The support-loss functional of the random 3-SAT note,
$$L(X)=\#\{\text{supports }(i;j,l):\ i\in X,\ j,l\notin X\},$$
counts violated clauses of $F_1(a)$ at $a\oplus X$. It is a directed-hypergraph cut, and hence submodular. *([Erratum E2](#errata): this is false.)*

### 4.2 Whitening

A support $(i;j,l)$ of $a$ *protects* $i$ while neither $j$ nor $l$ has been whitened. Repeatedly whiten any variable with no protecting support. The variables never whitened form the **whitening core** of $a$. This is the coarsening fixed point of Maneva, Mossel and Wainwright, and does not depend on the order. Equivalently, the core is the largest set $K$ in which every $i\in K$ has a support with both other variables in $K$.

### 4.3 Lemma W

**Lemma W.** If the whitening core of $a$ is empty, then for every assignment $\tau$ satisfying $F_1(a)$, and in particular for every solution, some single-flip walk $a\to\bar a\to\tau$ violates no clause of $F_1(a)$ at any step.

*Proof.* Let $u_1,\dots,u_n$ be a whitening order: every support of $u_k$ has a head among $u_1,\dots,u_{k-1}$. Flip $u_1,u_2,\dots$ in turn. When $u_k$ flips, each of its supports already has a flipped head, and earlier variables stay covered because the flip set only grows. This reaches $\bar a$ with no support violation.

Now let $U=\{i:\tau_i=a_i\}$, and run whitening on $U$ using only the supports of $a$ whose three variables lie in $U$. Restricting can only remove protection, so this whitening also empties $U$, in some order $w_1,\dots,w_r$. Unflip $w_r,w_{r-1},\dots,w_1$. The flip set is then $X=\{i\notin U\}\cup\{w_1,\dots,w_k\}$. Consider a support $(i;j,l)$ with $i\in X$. If $i\notin U$, then $\tau$ satisfies the clause, so $j$ or $l$ lies outside $U$ and hence in $X$. If $i=w_t$, then its supports with both heads in $U$ have a head $w_s$ with $s<t\le k$, still flipped, and its other supports have a head outside $U$. No support fails. $\square$

**Corollary (no support-only certificate).** If the whitening core of $a$ is empty, then for every $T\subseteq[n]$ and every band $[l,r]$ with $r\le\lvert T\rvert$,
$$\min\{L_T(X): X\subseteq T,\ l\le\lvert X\rvert\le r\}=0 ,$$
where $L_T$ counts failing supports of $a$ that lie inside $T$.

*Proof.* Along the walk of Lemma W the projected flip set $X\cap T$ takes every size from $0$ to $\lvert T\rvert$, and $L_T(X\cap T)\le L(X)=0$. $\square$

So no strengthening of the support certificate can help: not three-body terms, weights, contracted chains or irregular support graphs. The "lowest admissible direction" of the support functional is zero in every direction. A certificate must involve the Horn clauses, and once they are included submodularity is lost, because a Horn body is an AND of two flips. *([Erratum E2](#errata).)*

### 4.4 Checked on instances

At $\alpha=4.2$ ([`logs/whiten.log`](../../../research/sat-escape-or-margin-20261224/logs/whiten.log)), every whitening core was empty, the explicit walk reached $\tau$, and it never violated a support:

| $n$ | flips in walk | peak $t{=}1$ violations | peak $t{=}2$ violations | peak $t{=}3$ violations (= all of them, at $\bar a$) |
|---|---|---|---|---|
| 1000 | 1787 | **0** | 279 | 514 |
| 2000 | 3386 | **0** | 533 | 1048 |
| 4000 | 7763 | **0** | 1062 | 2073 |

Planted 3-SAT solutions have a trivial coarsening fixed point with high probability at every satisfiable density (Achlioptas and Ricci-Tersenghi). So Lemma W applies with high probability to planted solutions.

**A full core is necessary for a support-only margin, not sufficient.** In every equality-triple graph, each variable has two supports and no variable is free, so whitening cannot start and the core is everything. Yet the prism has an $O(1)$ barrier and the cubic expander a linear one. The same holds for the joint-support block $A\wedge C_9$: its core is everything, it has exactly two solutions, and $B=1$.

---

## 5. Rigid blocks and whitening cores are macroscopic

Call a variable set $B$ **rigid** with respect to $a$ if every flip set $X$ with $\emptyset\ne X\subsetneq B$ violates a clause whose three variables lie in $B$. Equality triples and the 16-variable block $A\wedge C_9$ are rigid. Their rigidity is what the expander and cubic-block arguments exploit.

**Lemma R.** Fix $\alpha>0$ and put $\varepsilon_0=1/(2e^2\alpha)$. With high probability, every set of $s\le\varepsilon_0 n$ variables of the random formula spans at most $s-1$ clauses.

*Proof.* For $s\le2$ no clause fits. For $s\ge3$, a fixed set lies under a uniform triple with probability $q=\binom s3/\binom n3\le(s/n)^3$. The number of clauses inside it is Binomial with parameters $m\le\alpha n$ and $q$, so
$$\Pr[\ge s\text{ inside}]\le\binom ms q^s\le\Bigl(\frac{e\alpha n}{s}\Bigr)^s\Bigl(\frac sn\Bigr)^{3s}.$$
There are at most $(en/s)^s$ sets of size $s$, so the expected number of bad sets is at most $(e^2\alpha s/n)^s$. For $3\le s\le(\log n)^2$ each term is $O((\log n)^6/n^3)$. For $(\log n)^2<s\le\varepsilon_0 n$ the base is at most $1/2$, so each term is at most $2^{-(\log n)^2}$. The sum over all $s$ tends to zero. $\square$

At $\alpha=4.2$, $\varepsilon_0=0.016111$ ([`logs/lemma_r_constant.log`](../../../research/sat-escape-or-margin-20261224/logs/lemma_r_constant.log)).

**Corollary R1 (no small rigid blocks).** With high probability, for every assignment $a$, no set of at most $\varepsilon_0n$ variables (and at least two) is rigid.

*Proof.* Such a set spans fewer clauses than it has variables. Each internal support clause supports exactly one variable, so some variable $i$ has no internal support. Flipping $i$ alone violates no internal clause. $\square$

**Corollary R2 (cores are all or nothing).** With high probability, every nonempty whitening core, of any solution, has more than $\varepsilon_0n$ variables.

*Proof.* Each variable of a core has a protecting support inside the core, and these are distinct clauses. So a core of size $s$ spans at least $s$ clauses. $\square$

**Why this matters.** The designed families with linear barriers, the cubic expander of equality triples and the cubic-block graphs of the joint-support study, are built from bounded rigid blocks linked along an expander. Corollary R1 says uniform random 3-SAT contains no bounded rigid block at all. Corollary R2 says the only candidates for macroscopic rigidity are cores of size at least $0.016n$. There can be at most $1/\varepsilon_0\approx62$ disjoint ones, too few for a block-graph expansion argument. A separation in random 3-SAT must therefore be a global property of the formula, or must come from a giant frozen core.

---

## 6. Chains are local and cannot see two-true clauses

A **peak-1 chain** starts by flipping a variable $v$ with exactly one support $c_v$. To repair $c_v$ it flips one of its other two variables, then repairs the one clause that breaks, and so on. At most one clause is violated at a time. The chain succeeds when a flip breaks nothing, and fails when every branch would break two or more clauses.

**Measured** ([`logs/anatomy.log`](../../../research/sat-escape-or-margin-20261224/logs/anatomy.log); depth cap 12; $\alpha=4.2$):

| $n$ | singly supported | escape at peak 1 | blocked | mean extra flips | breaks | breaks of clauses with $\ge2$ true literals at $a$ |
|---|---|---|---|---|---|---|
| 2000 | 648 | 16.5% | 83.3% | 1.78 | 7129 | 25 (0.0035) |
| 8000 | 2583 | 20.1% | 79.3% | 2.26 | 30153 | 16 (0.00053) |
| 32000 | 10656 | 19.7% | 78.6% | 2.12 | 135977 | 26 (0.00019) |

**Lemma C (sketch).** Fix a depth $L$. With high probability the number of singly supported variables whose chains of depth at most $L$ ever break a clause with two or more true literals at $a$ is $O_P(1)$.

*Sketch.* Such a clause $C$ breaks only when every one of its true literals has been flipped by the chain. Take the first time this happens. All earlier chain clauses are supports, while $C$ is not, so the chain's path between two variables of $C$, closed by $C$, is a cycle of length at most $2L+2$ in the factor graph through a variable at distance at most $L$ from $v$. In a sparse random hypergraph at fixed density, the expected number of variables within bounded distance of a bounded cycle is $O(1)$. $\square$

So bounded chains are blind to two-true clauses, exactly as the measurements show: the absolute count stays at 16–26 while total breaks grow linearly. Chains fail because they reach multiply supported variables, not because of interference. Any margin drawn from two-true clauses must come from macroscopic rearrangements.

---

## 7. The two-support obstruction, verified

The random 3-SAT note proves the following. For $4\le\alpha\le4.27$, with high probability no nonempty $T$ carries an internally satisfying assignment in which at least $99\%$ of the variables of $T$ have two or more supports inside $T$. I checked the proof line by line ([`escape-or-margin-review-2026-12-24.md`](escape-or-margin-review-2026-12-24.md), Section 5):

- Poisson splitting: the signed clause types involved are disjoint, so the counts are independent;
- the anchor mean $\lambda=\tfrac{3\alpha}{8}\tfrac{(u-1)(u-2)}{(n-1)(n-2)}\le Cs^2$;
- the exemption bound $e^{uH(\varepsilon)}$, $g(x)\le x^2/2$, and $H(s)\le s(1-\log s)$;
- both small-set sums, and the $O(1/n)$ error in the binomial ratio;
- monotonicity on each interval;
- conditioning back to exactly $m$ clauses, using $\Pr[N=m]=\Theta(n^{-1/2})$.

**Independent rebuild** with outward-rounded interval arithmetic at 40 digits ([`logs/rebuild_obstruction.log`](../../../research/sat-escape-or-margin-20261224/logs/rebuild_obstruction.log)):

| quantity | rebuilt upper or lower end | note's receipt |
|---|---|---|
| small-set exponent at $s=1/2$ | $-0.0566291913$ | $-0.05662919$ |
| worst interval bound, mesh $1/128$ | $-0.1546038440$ at $j=99$ | $-0.15460384$, $j=99$ |
| near-pair exponent at $d=0.01$, $\alpha=4.27$ | $0.1608135128$ | $0.16081351$ |

The true maximum of the large-$s$ function on $[1/2,1]$ is $-0.18199$ at $s\approx0.780$. Finer meshes give $-0.1682$ at $1/256$ and $-0.1785$ at $1/1024$.

**Controls** (exploratory scans; [`logs/obstruction_controls.log`](../../../research/sat-escape-or-margin-20261224/logs/obstruction_controls.log)):

- **Where the mechanism fails.** The same first moment for one-support protection has supremum $+0.5276$ at $s\approx0.674$, and $+0.4855$ with no exemptions. Nothing excludes whitening-type cores. Lemma R adds that any such core is macroscopic.
- **Density.** At $99\%$ the obstruction holds at every scanned density from $\alpha=2.5$ to $4.27$. It is a sparsity effect: there are too few supports per variable for two-cores. It is not a near-threshold phenomenon.
- **Strength.** At $\alpha=4.2$ the scan allows exemptions up to $\varepsilon\approx0.067$, so no $T$ has $93.2\%$ or more two-supported variables. Certifying a round value such as $94\%$ needs the small-set split moved below $s=1/2$.

What it rules out is the regular two-support route, exactly as stated. Contracting one-support chains is not valid for arbitrary paths, since chains are peak-1 moves and contracting them freezes genuine escape directions. Lemma W makes the point moot whenever the core is empty.

---

## 8. The joint first moment

Could a first moment certify a band if supports, two-true and three-true clauses are all counted, starting from the most favourable endpoint? Take the Poisson model and an assignment $a$ in which **every** variable has a support, so the whitening core is everything. *([Erratum E5](#errata): at 4.2 no solution has this property.)* Count flip sets $X$ with $\lvert X\rvert=\theta n$ such that $a\oplus X$ violates nothing. Given $a$, the expected count has exponent
$$\psi(\theta)=H(\theta)+\theta\log\frac{e^{-\lambda(1-\theta)^2}-e^{-\lambda}}{1-e^{-\lambda}}-\frac{3\alpha}{8}\theta^2(1-\theta)-\frac{\alpha}{8}\theta^3,\qquad \lambda=\frac{3\alpha}{8}.$$
The terms come from the following counts:
- $H(\theta)$ counts the sets $X$.
- For a variable in $X$, its support count is Poisson($\lambda$) conditioned to be at least one. It must have no support with both heads outside $X$; each support has that property with probability $(1-\theta)^2$.
- Violated two-true types are Poisson with mean $\tfrac{3\alpha}{8}\theta^2(1-\theta)n$.
- Violated three-true types are Poisson with mean $\tfrac{\alpha}{8}\theta^3 n$.

Results ([`logs/joint_core_first_moment.log`](../../../research/sat-escape-or-margin-20261224/logs/joint_core_first_moment.log)):

| $\alpha$ | $\psi(0.1)$ | $\psi(0.3)$ | $\psi(0.5)$ | $\psi(0.7)$ | $\psi(0.9)$ | $\psi<0$ for |
|---|---|---|---|---|---|---|
| 4.000 | 0.0754 | 0.1703 | 0.1856 | 0.0947 | −0.1783 | $\theta\ge0.793$ |
| 4.200 | 0.0708 | 0.1573 | 0.1665 | 0.0716 | −0.2031 | $\theta\ge0.773$ |
| 4.267 | 0.0692 | 0.1530 | 0.1600 | 0.0639 | −0.2114 | $\theta\ge0.766$ |

The first moment excludes partners only beyond $0.773n$, near the complement, where three-true clauses dominate. It cannot certify any intermediate band, even with a full core and every clause class counted. *([Erratum E5](#errata).)* For the record, the planted first moment of exact solutions at distance $d$ is also positive at every $d\in[0.001,0.499]$, with minimum $0.0061$ ([`logs/planted_first_moment.log`](../../../research/sat-escape-or-margin-20261224/logs/planted_first_moment.log)). So is the pair first moment of the random 3-SAT note, $0.1608$ at $d=0.01$. Whatever certifies a band at $k=3$ must be a second-order estimate.

---

## 9. What the instrument measured

### 9.1 The instrument

[`scripts/barrier.c`](../../../research/sat-escape-or-margin-20261224/scripts/barrier.c) is one program with these modes:

| mode | what it computes | kind of bound |
|---|---|---|
| `greedy` | monotone and detour sweeps toward $\tau$ in both directions, $R$ restarts each, best peak reported | explicit walk, so an upper bound on $B_F$ |
| `relink` | hops between solutions with every state at $V\le p$, on a doubling grid of $p$ | explicit walk, upper bound |
| `closure` | grows the flip set by whole support closures | explicit walk, upper bound |
| `whiten` | the Lemma W walk, with peaks by clause class | explicit walk, exact for $F_1$ |
| `xorbasis` | 3-XORSAT: walks the peeling-basis decomposition of $\tau\oplus\sigma$ | explicit walk, upper bound |
| `subform` | greedy on the sub-formulas $t{=}1$, $t{=}2$, $t{=}3$ and their unions | explicit walks, upper bounds |
| `spectrum` | distances of solutions found from perturbed starts | existence witnesses |
| `fixdist` | least $V$ found at fixed Hamming distance | upper bound on the shell minimum |
| `anatomy` | peak-1 chain statistics | measurement |

The registered generator of the joint-support study ([`joint-support/run.py`](joint-support/run.py)) adds exact barriers for $n\le$ about 20. It sweeps level-set connectivity and certifies each value both ways, with a path and with a closed reachable set one level below. That closed set is a separator in the sense of Proposition 5. By Theorem 3, every exact $B$ it returns brackets $\mathcal M$ within a factor of 16, and every explicit walk from `barrier.c` bounds $\mathcal M$ from above by $3\cdot\text{peak}/n$.

### 9.2 Calibration: controls with known answers

| family | known truth | instrument | log |
|---|---|---|---|
| prism of equality triples, $n=90$–$1440$ | $B=O(1)$ | greedy $4$ at every $n$ | [`control_equality_graphs.log`](../../../research/sat-escape-or-margin-20261224/logs/control_equality_graphs.log) |
| cubic expander of equality triples, $n=90$–$1440$ | $B=\Theta(n)$ (expansion theorem) | greedy $\approx0.10n$ | same |
| random 3-SAT at $\alpha=1.5$ | $B=0$ (pure literals) | greedy $0$, relink $0$ | [`control_alpha1.5.log`](../../../research/sat-escape-or-margin-20261224/logs/control_alpha1.5.log) |
| 3-XORSAT at $\gamma=0.7$, below the core | explicit basis walk peaks 26, 33, 33, 48 at $n=1000$–$8000$ ($0.026n\to0.006n$) | greedy $0.048$–$0.072n$ ($0.053$–$0.059n$ for $n\ge1000$); relink $0.128n$ at $n=1000$ | [`xorbasis.log`](../../../research/sat-escape-or-margin-20261224/logs/xorbasis.log), [`relink_calibration.log`](../../../research/sat-escape-or-margin-20261224/logs/relink_calibration.log), [`runs/g_x70_*`](../../../research/sat-escape-or-margin-20261224/logs/runs/) |
| 3-XORSAT at $\gamma=0.9$, above the core | linear expected | greedy $0.084$–$0.102n$ | [`runs/g_x90_*`](../../../research/sat-escape-or-margin-20261224/logs/runs/) |
| support system $F_1$ of random 3-SAT at 4.2 | $0$ (Lemma W) | greedy $0.004$–$0.011n$; closure $0.0095n$ | [`runs/sf_*`](../../../research/sat-escape-or-margin-20261224/logs/runs/), [`closure.log`](../../../research/sat-escape-or-margin-20261224/logs/closure.log) |

The heuristics pass the easy controls. They fail the two hard ones, and in the same way: when the escape is non-monotone, either through intermediate solutions (XORSAT below its core) or through a global detour (the walk through $\bar a$ for $F_1$), they report a linear peak where the truth is sublinear or zero. **No barrier claim can rest on these heuristics.** Their outputs are upper bounds, and nothing more.

### 9.3 Random 3-SAT at density 4.2

**Walk peaks between independent solver solutions** (greedy with detours; [`logs/runs/g_r42_*`](../../../research/sat-escape-or-margin-20261224/logs/runs/)):

| $n$ | pairs at distance $0.21$–$0.33n$: peak / $n$ |
|---|---|
| 1000 | 0.005, 0.009, 0.015 |
| 2000 | 0.0105, 0.0125, 0.0165 |
| 4000 | 0.0105, 0.013, 0.0185 |

At $\alpha=3.5$, below the clustering transition, the same procedure gives $0.004$–$0.009n$ for $n=1000$–$4000$ ([`logs/runs/g_r35_*`](../../../research/sat-escape-or-margin-20261224/logs/runs/)). Neither decreases with $n$. By Section 9.2 that is consistent both with a linear barrier and with sublinear escapes that the heuristics cannot find.

**Clause classes** (greedy upper bounds; [`logs/runs/sf_*`](../../../research/sat-escape-or-margin-20261224/logs/runs/)). Clauses with two true literals alone, three alone, and the two together are crossed with zero violations at every size. *([Erratum E3](#errata).)* Supports alone give $0.004$–$0.0105n$, which is spurious since the truth is $0$. Supports with two-true clauses give $0.006$–$0.0175n$, and the full formula $0.005$–$0.0165n$. In the expander control at $n=1200$: supports alone $2$, two-true alone $2$, together $121$ ($0.10n$).

**Hamming shells** ([`logs/runs/sp_*`](../../../research/sat-escape-or-margin-20261224/logs/runs/), [`logs/fixdist.log`](../../../research/sat-escape-or-margin-20261224/logs/fixdist.log)):

- $n=2000$, first instance. Exact solutions were found at essentially every distance up to $0.30n$ from $\sigma$. The fixed-distance probe finds a solution at every grid distance except $0.28$, where it finds one violation.
- $n=2000$, second instance. The exact-solution spectrum has a gap from $0.064$ to $0.241$. The probe finds assignments with 1–2 violations at every distance from $0.10$ to $0.30$. Around these two $\sigma$, every shell band of width at least $0.02n$ has $h\le2$.
- $n=4000$, a third instance with a gappy spectrum. Exact solutions exist out to $0.082n$, at $0.1715n$, and from $0.223n$ to $0.323n$. The probe gives 1–3 at distances $0.10$–$0.18$ and 4–7 at $0.20$–$0.30$. But its values of 4–7 at grid distances $0.24$–$0.30$ lie within $0.01n$ of exact solutions. They track the probe's weakness, not a margin. Slow growth of $h$ with $n$ is not ruled out by this data.

### 9.4 What the measurements show and do not show

They show four things. Supports carry no margin at the measured solutions, exactly so. Clauses with two or three true literals carry none alone. Shells around solver solutions carry essentially none at $n=2000$. The heuristic escape searches are an order of magnitude too pessimistic on hard controls. They do not show either a barrier or an escape for the full formula at density 4.2.

---

## 10. Where k = 3 stands in the literature

- **Threshold.** Achlioptas and Vorobyev (arXiv:2612.21251, December 2026) determine $\alpha_{\rm SAT}(k)$ for every $k\ge3$, with $\alpha_{\rm SAT}(3)=4.266784294\ldots$. So formulas at $\alpha=4.2$ are satisfiable with high probability, and the endpoints exist. Their argument "does not need a correspondence between message assignments and clusters of solutions." Nothing geometric follows. The surrounding work of Carenini and Panchenko also concerns the threshold.
- **Shattering with energy barriers.** Achlioptas and Coja-Oghlan (FOCS 2008) define shattering with condition 4: every path between distinct regions has height at least $\theta n$. By Theorem 3, that is my target, with $\mathcal M\ge c$ between all pairs in distinct regions. It is proved for large $k$ only.
- **Cores.** Achlioptas and Ricci-Tersenghi (STOC 2006) prove that cores are nontrivial for $k\ge9$. For $k=3,4,5$ they show that the planted solution's coarsening fixed point is trivial with high probability throughout the satisfiable regime ($t_3^1=5.72$).
- **Overlap gaps.** Bresler and Huang (large $k$) and Kızıldağ (APPROX/RANDOM 2025, $k=\Omega(\ln n)$) prove overlap-gap results. Neither covers fixed $k=3$.
- **Physics.** Montanari, Ricci-Tersenghi and Semerjian (2008), Table I, give for $k=3$: $\alpha_d=\alpha_c=3.86$, with a continuous onset and "no d1RSB regime"; $\alpha_s=4.267$; and the freezing threshold is not given. Frozen variables occur only in low-entropy clusters, those with Parisi parameter $m<m_f$.
- **The three statements.**
  - *A gap for exact solutions:* not excluded by any first moment (Section 8).
  - *A gap for $\varepsilon n$-near solutions:* no $k=3$ result is known, and shells around solver solutions are full at $n=2000$.
  - *A particular pair with a linear barrier:* proved at large $k$ by Achlioptas and Coja-Oghlan, and open at $k=3$ as far as I can find.

---

## 11. The strongest objection

By Theorem 3, the target is the energy-barrier half of shattering at $k=3$, up to a factor of 16. Every route that proves it at large $k$ is closed here:

- pair and planted first moments are positive at every distance;
- the clustering transition at $k=3$ is continuous, with no d1RSB phase;
- planted and solver solutions have trivial cores, so Lemma W kills every support certificate;
- Lemma R forbids bounded rigid blocks;
- the joint first moment is positive on every intermediate band, even with a full core (see [Erratum E5](#errata));
- near-solutions fill the Hamming shells around solver solutions.

If a linear barrier exists, it is global (Lemma R), directional (not visible in shells), and carried jointly by dual-Horn and Horn clauses (Lemma W and the expander control). Otherwise it starts from atypical frozen endpoints, whose existence at 4.2 is itself unproven. None were observed.

---

## 12. The lemma that remains

> **Separation Lemma at $\alpha=4.2$.** There are $\varepsilon,\delta>0$ such that with high probability there exist solutions $a,b$ and a potential $\Phi$ with
> - $\Phi(a)<l\le r<\Phi(b)$ and $r-l\ge\delta n$;
> - $V(x)\ge\varepsilon n$ whenever $l\le\Phi(x)\le r$.

By Corollary 6 this gives $\mathcal M(a,b)\ge\tfrac{3\varepsilon}{16}-o(1)$ and $\mathcal D(a,b)\ge\tfrac{96}{3125}\,\delta\varepsilon\,n\,(1-o(1))$. In its separator form (Proposition 5) the condition is also necessary for $\mathcal M\ge c$.

What it cannot be, from this note:

| candidate | status |
|---|---|
| $\Phi$ = support loss of $a$ | identically zero when the core is empty (Lemma W) |
| $\Phi$ = Hamming distance to a typical $a$ | $h\le2$ at $n=2000$; unresolved at $n=4000$ |
| bounded rigid blocks with an expander | impossible (Corollary R1) |
| first-moment union bound, any clause classes | positive exponent on every intermediate band (Section 8; see Erratum E5) |
| bounded chains plus two-true clauses | blind with high probability (Lemma C) |

What remains open:

1. **A directional potential.** $\Phi=\Phi_w$ weighted by the marginals of $a$'s cluster, so that free directions weigh nothing.
2. **Frozen endpoints.** An $a$ whose whitening core $K$ is nonempty, hence of size above $0.016n$ by Corollary R2, with $\Phi=d_K(a,\cdot)$.

The probability estimate that remains for (2) has two parts. First, a lower bound $\Pr[\exists\text{ solution with core}\ge\kappa n]\to1$; the first moment ($+0.4855$) does not exclude it, and nothing proves it. Second, an internal expansion bound for the joint dual-Horn and Horn system inside the core that goes beyond the first moment, which fails by Section 8.

---

## 13. The way forward: mathematics built for the instrument

Each track below states mathematics in a form the instrument can check. The instrument issues three kinds of receipt:

1. **Upper receipts.** Explicit walks from any mode of `barrier.c`, at any $n$, give $\mathcal M\le 3\cdot\text{peak}/n$ by Proposition 2.
2. **Lower receipts.** Exact barriers with closed-cut certificates from the joint-support sweep at small $n$, and separator certificates (Proposition 5) at any $n$ when the level-set minimum can be certified.
3. **Probability receipts.** Interval-arithmetic certificates for Poisson first- and second-moment exponents, as in [`scripts/rebuild_obstruction.py`](../../../research/sat-escape-or-margin-20261224/scripts/rebuild_obstruction.py).

### Track A — Witness systems and certified expansion

**Definition 7.** A *witness system* for $(F,a)$ consists of:

- disjoint blocks $B_1,\dots,B_N\subseteq[n]$ with designated coordinates $t_v\in B_v$;
- a graph $G$ on $[N]$ with maximum degree $\Delta$;
- pairwise disjoint clause sets $I_v$ (variables inside $B_v$) and $L_e$ (variables inside $B_v\cup B_w$, for $e=vw$).

It must satisfy two conditions:

- (W1) If $x$ restricted to $B_v$ is neither $a$ nor $\bar a$ there, some clause of $I_v$ is violated.
- (W2) If, for some edge $vw$, $x$ agrees with $a$ on one block and with $\bar a$ on the other, some clause of $L_{vw}$ is violated.

Both conditions are local. Checking (W1) means enumerating the $2^{\lvert B_v\rvert}$ patterns of each block, and checking (W2) means evaluating each edge at its two opposite constant patterns. The instrument can verify them exhaustively.

**Lemma 8 (cut domination).** Let $S(x)=\{v: x_{t_v}\ne a_{t_v}\}$. Then $V(x)\ge\lvert\partial_GS(x)\rvert/\Delta$.

*Proof.* Let $P$ be the number of nonconstant blocks and $Q$ the number of edges joining constant blocks in opposite states. The clause sets are disjoint, so $V\ge P+Q$. Take a cut edge $vw$. If both blocks are constant, they are in opposite states, because $t_v$ flipped forces $B_v$ fully flipped and $t_w$ unflipped forces $B_w$ unflipped; such an edge is counted in $Q$. Otherwise one of its blocks is nonconstant, and a nonconstant block meets at most $\Delta$ cut edges. Hence $\lvert\partial S\rvert\le Q+\Delta P\le\Delta V$. $\square$

**Theorem 9 (certified band).** In the setting of Lemma 8, let $\lambda_2>0$ be the algebraic connectivity of $G$, and let $b$ be a solution with $S(b)=[N]$. For $0<\beta_1<\beta_2<1$ put
$$h=\frac{\lambda_2 N}{\Delta}\,\min\{\beta_1(1-\beta_1),\,\beta_2(1-\beta_2)\}.$$
Then every $x$ with $\beta_1N\le d_T(a,x)\le\beta_2N$, where $T=\{t_v\}$, has $V(x)\ge h$. Moreover
$$\mathcal M(a,b)\ge\frac{3(h-R')_+}{16n},\qquad \mathcal D(a,b)\ge\frac{96}{3125}\,\frac{(\lfloor\beta_2N\rfloor-\lceil\beta_1N\rceil+1)(h-R')_+}{n}.$$

*Proof.* Fiedler's inequality gives $\lvert\partial S\rvert\ge\lambda_2\lvert S\rvert(N-\lvert S\rvert)/N$. Since $d_T(a,x)=\lvert S(x)\rvert$, and $s(N-s)$ is concave so that its minimum over the interval is at an endpoint, Lemma 8 gives $V\ge h$ on the band. Apply Corollary 6 with $\Phi=d_T(a,\cdot)$. $\square$

**How the instrument certifies $\lambda_2$.** Exhibit $\lambda^\star$ and verify that $L_G-\lambda^\star(I-\tfrac1N J)$ is positive semidefinite by an exact rational $LDL^{\mathsf T}$ factorization. This is integer arithmetic with no floating point, the same style of certificate that has worked for spectral positivity elsewhere in my work.

**What it recovers.** With the 16-variable block $A\wedge C_9$ and the two link clauses per edge, Lemma 8 is exactly the cubic-block argument of the joint-support study, with $\Delta=3$ and $V\ge\lvert\partial S\rvert/3$.

Equality triples on a cubic graph $G$ need a different count, since each vertex triple serves three pairs of edges. Take single edge-variables as blocks, the line graph $L(G)$ as the block graph, and $S(x)$ the set of flipped edge-variables. A vertex whose three edges are not all equal violates exactly one of its six clauses and contributes exactly two cut pairs. Hence
$$V(x)=\tfrac12\,\lvert\partial_{L(G)}S(x)\rvert\qquad\text{exactly}.$$
This is a discrete counterpart of the fixed-endpoint note's expansion theorem, which uses a continuous signed-sum argument instead.

**Proposition 10 (a certified positive control at density 4.2).** Start from the cubic-block family on a random cubic graph with $b$ blocks: $n=16b$, $m=35b$, two solutions (all true and all false), and no repeated pair. Add $\lceil(\alpha-35/16)\,n\rceil$ independent clauses. Each is on three distinct uniform variables, with a sign pattern uniform among the six mixed patterns. The resulting formula has density $\alpha$ (for instance $4.2$), both constant corners remain solutions, and with high probability
$$\mathcal M\ \ge\ \frac{\lambda_2}{256}\min\{\beta_1(1-\beta_1),\beta_2(1-\beta_2)\}-o(1),\qquad \mathcal D=\Omega(n).$$

*Proof.* Mixed clauses are satisfied by both constant corners, and adding clauses can only raise $V$, so Lemma 8 still holds. The padding creates $O_P(1)$ repeated pairs, so $R'=O_P(1)$. With high probability a random cubic graph has $\lambda_2\ge3-2\sqrt2-o(1)$ (Friedman). Apply Theorem 9 with $N=b=n/16$ and $\Delta=3$: then $h/n=\lambda_2\min\{\cdot\}/48$, and $3h/(16n)=\lambda_2\min\{\cdot\}/256$. $\square$

This family has exactly the density in question and a certified linear barrier. It is a positive control for every statistic of random 3-SAT. A statistic that cannot tell it apart from uniform random 3-SAT at 4.2, such as clause density, the support distribution, or Hessian indices, cannot be what detects a barrier. Corollary R1 shows that uniform random 3-SAT contains no bounded rigid block, so its barrier, if any, needs the soft version below.

**Conjecture S (soft witness).** *Conjecture.* At $\alpha=4.2$, with high probability there is a solution $a$ and a family of blocks with the following property. Every flip pattern violates internal or link clauses in number at least a fixed fraction of the imbalance of the projected set $S$ across the edges of an expander. Rigidity is replaced by cost proportional to imbalance.

Lemma R forces such blocks to have unbounded size, or forces the soft condition to fail on small blocks. The instrument tests Conjecture S by searching for block partitions with large certified internal cost.

### Track B — Frozen endpoints

**Conjecture F.** *Conjecture.* At $\alpha=4.2$ there is $\kappa>0$ such that with high probability some solution has a whitening core of size at least $\kappa n$.

*Evidence.* The first moment of fully self-protecting, internally satisfying sets is exponentially large (exponent $0.4855$). Such a set lies inside the core of any solution extending it. In the physics picture, frozen variables exist in clusters with small Parisi parameter. Against it: no solver solution I have measured has a nonempty core, and planted solutions have trivial cores (Achlioptas and Ricci-Tersenghi).

*What it would give.* By Corollary R2, any such core has size above $0.016n$. It is the natural projection $T=K$, and Lemma W no longer applies. Supports become usable again, jointly with the Horn clauses inside $K$.

*Mathematics to do.* Let $Z_\kappa$ be the number of solutions with core size at least $\kappa n$. The second-moment ratio $\mathbb E Z_\kappa^2/(\mathbb E Z_\kappa)^2$ reduces, by Poisson splitting over signed clause types relative to a pair of assignments and their two cores, to a finite-dimensional optimization over overlap types. Its exponent can be certified by the interval pipeline used in Section 7. A plain second moment over all solutions is expected to fail beyond condensation, so the core constraint must be part of the count, not added after.

*Instrument.* A core-biased search that reweights toward solutions with fewer free variables, with `whiten` certifying the core of each solution found. Then explicit-walk upper bounds between frozen and unfrozen solutions, and internal-expansion probes of the core.

### Track C — Directional potentials

For a solution $a$ and weights $w\in[0,1]^n$, the function $\Phi_w(x)=\sum_iw_i\mathbf 1\{x_i\ne a_i\}$ is a potential, so Corollary 6 applies to it directly. Choose $w_i=\lvert\mathbb E_{\mathcal C(a)}[x_i]\rvert$, the absolute marginal of variable $i$ over the solutions near $a$ reachable at low cost. Free directions then weigh nearly nothing, and rigid directions weigh nearly one.

**Conjecture D.** *Conjecture.* At $\alpha=4.2$, with high probability there are solutions $a,b$ and such marginal weights that some $\Phi_w$-band of width $\delta n$ has minimum violation count at least $\varepsilon n$.

*Instrument.*
- Estimate the marginals by long walks at $V\le p$ from $a$ (relink with $p=0,1$).
- Generalize `fixdist` to constrain $\Phi_w(x)$ to a slab instead of Hamming distance.
- Calibrate on the Proposition 10 family, where a band is certified.

*Falsification.* If near-solutions with $O(1)$ violations appear at every $\Phi_w$-level for the solutions tested, Conjecture D fails for those endpoints.

### Track D — Calibrating the instrument

The joint-support sweep computes exact $B$ with a certified path and cut for $n\le$ about 20. A union-find implementation of the same sweep over corners sorted by $V$ should reach about $n=26$, which is $2^{26}\approx 6.7\cdot10^7$ corners. That is an estimate, not yet measured. The protocol:
- random formulas at $\alpha=4.2$, $n=16,18,\dots,26$;
- the maximum-distance pair, and the whole barrier tree;
- the upper bounds from `greedy`, `relink`, `closure` and `whiten` on the same pairs.

The output is an overestimate curve, the ratio of heuristic to exact barrier, as a function of $n$. Together with the large-$n$ XORSAT basis walks, this fixes how much any heuristic barrier at density 4.2 can be trusted. Small $n$ cannot decide linear versus constant growth by itself, since $B$ values are small integers. Its role is to calibrate.

### Track E — A rigorous probability route

The only rigorous tools I know that bound constrained ground states at fixed $k=3$ are the interpolation bounds of Franz–Leone and Panchenko–Talagrand. They are the same family of bounds that the threshold proof turned into certified numerics. The quantity is the constrained two-replica entropy
$$\phi_w(\ell,\varepsilon)=\lim_{n\to\infty}\frac1n\,\mathbb E\log\#\{(a,x):\ a\models F,\ \Phi_w(x)=\ell n,\ V(x)\le\varepsilon n\}.$$
*([Erratum E4](#errata): this needs a regularization.)*
An interpolation upper bound on $\phi_w$ below the solution entropy, over a range of $\ell$, gives a band around most solutions. Section 9 shows the overlap cannot be plain Hamming distance, because shells are full. It must be directional. For frozen endpoints (Track B) the natural choice is the core indicator $w=\mathbf 1_K$, which makes the constraint part of a Poisson-splitting computation.

### A registration-ready next study

**Title.** Frozen endpoints and directional bands at density 4.2. To be registered before any run; this text is a draft, not a registration.

- **Panel.** Fixed seeds. $n\in\{2000,4000,8000,16000\}$, eight formulas per $n$ at $\alpha=4.2$.
  - Positive control: Proposition 10 at $\alpha=4.2$, with a certified band.
  - Negative control: $\alpha=1.5$, with $B=0$ proved.
  - Calibration: 3-XORSAT at $\gamma=0.7$ with basis walks.
  - Reference: $\alpha=3.5$.
- **Measurements.**
  - (M1) Largest whitening core found by core-biased search, with the core recomputed by an independent implementation.
  - (M2) For each solution, marginal weights and the fixed-$\Phi_w$ minimum-violation profile.
  - (M3) Explicit-walk upper bounds between all found solutions.
  - (M4) The Track D overestimate curve at $n=16$–$26$.
- **Predictions, to be fixed at registration.** Whether nonempty cores appear, at what size relative to $0.016n$, and whether any $\Phi_w$-band shows a minimum growing with $n$ on the controls and on the target.
- **Stop rules.** One run. Misses are kept. Stop on any verifier mismatch. No cloud.

---

## 14. Algorithmic inference, kept separate

Nothing here bears on algorithms.
- The cubic-graph and cubic-block families have linear barriers between their two solutions and linear-time solvers.
- Solver solutions at density 4.2 sit in shells full of near-solutions.
- A geometric barrier between two endpoints, if one were proved, would not by itself bound any solver, and would not touch P versus NP.

---

## 15. Reproduction

From [`research/sat-escape-or-margin-20261224/`](../../../research/sat-escape-or-margin-20261224/). Python checks use Python 3.11 with SymPy, NumPy and mpmath; the C program needs a C compiler and libm.

```sh
python3 -I scripts/verify_triple.py           # six-clause identities, rounding constants
python3 -I scripts/verify_extra.py            # diagonal flow, sharpness of 13/768, Rayleigh identity
python3 -I scripts/rebuild_obstruction.py     # interval rebuild of the obstruction certificate
python3 -I scripts/obstruction_controls.py    # one-support control, density and strength scans
python3 -I scripts/planted_first_moment.py
python3 -I scripts/joint_core_first_moment.py
clang -O3 -march=native -o barrier scripts/barrier.c -lm
```

Usage: `./barrier MODE FAMILY n PARAM SEED [budget] [extra]`, with `FAMILY` one of `random`, `xorsat`, `expander` or `prism`. The logs come from:

```sh
for n in 2000 8000 32000; do ./barrier anatomy random $n 4.2 1 4e9 12; done        # anatomy.log
for n in 1000 2000 4000 8000; do ./barrier xorbasis xorsat $n 0.7 1; done          # xorbasis.log
for n in 1000 2000 4000; do ./barrier whiten random $n 4.2 1 4e9; done             # whiten.log
for n in 1000 4000; do ./barrier greedy random $n 1.5 1 1e9 6; done                # control_alpha1.5.log
for L in 30 60 120 240 480; do ./barrier greedy prism $((3*L)) 0 1 x 10; ./barrier greedy expander $((3*L)) 0 1 x 10; done
./barrier fixdist random 2000 4.2 1 4e9 4e6; ./barrier fixdist random 2000 4.2 2 4e9 4e6; ./barrier fixdist random 4000 4.2 1 4e9 4e6
./barrier relink xorsat 1000 0.7 1 1e9; ./barrier relink random 1000 4.2 1 2e9       # relink_calibration.log
./barrier closure random 2000 4.2 1 4e9 2; ./barrier closure expander 600 0 1 x 2; ./barrier subform expander 600 0 1 x 4
# logs/runs: greedy for {random 4.2, random 3.5, xorsat 0.9, xorsat 0.7} x n in {250,...,4000} x seeds 1-4 (budget, 6);
#            subform random n 4.2 seed (n in {1000,2000,4000}, seeds 1-3), random 2000 3.5, expander 1200;
#            spectrum random n 4.2 seed 4e9 8 (n in {2000,4000}, seeds 1-2)
```

The batch outputs in `logs/runs/` were produced by intermediate builds of the same source. The functions behind them are unchanged in the final `barrier.c`, and every regenerated log reproduced the earlier printed values exactly. `SHA256SUMS` in that folder lists every file in it. The 11-file review package these notes respond to has SHA-256 `0b18fbd22090d66982e62f4359b313adae510121016986210aa90f03fb1e5c94`. Its two TeX notes differ from the versions in this branch only in the author line and an added Floor Theorem citation.

---

## 16. References

- D. Achlioptas and A. Coja-Oghlan, *Algorithmic barriers from phase transitions*, FOCS 2008; [arXiv:0803.2122](https://arxiv.org/abs/0803.2122), Definition 2.
- D. Achlioptas and F. Ricci-Tersenghi, *On the solution-space geometry of random constraint satisfaction problems*, STOC 2006; [arXiv:cs/0611052](https://arxiv.org/abs/cs/0611052).
- D. Achlioptas and F. Vorobyev, *The random k-SAT threshold*, [arXiv:2612.21251](https://arxiv.org/abs/2612.21251) (v2, December 16, 2026).
- G. Bresler and B. Huang, *The algorithmic phase transition of random k-SAT for low degree polynomials*, FOCS 2021; [arXiv:2106.02129](https://arxiv.org/abs/2106.02129).
- A. Z. Broder, A. M. Frieze and E. Upfal, *On the satisfiability and maximum satisfiability of random 3-CNF formulas*, SODA 1993.
- B. R. Davis, *P ≠ NP under the Davis Information-Geometric Axioms*, January 2026, equations (12) and (50)–(52); [source](https://github.com/nurdymuny/davis-wilson-map/blob/07528ea9648743966c7f245507d1d45536b47e4c/docs/proofs/p_neq_np_geometric_separation.tex).
- B. R. Davis, *Floor Theorem*, [doi:10.5281/zenodo.25068716](https://doi.org/10.5281/zenodo.25068716).
- S. Franz and M. Leone, *Replica bounds for optimization problems and diluted spin systems*, J. Stat. Phys. 111 (2003).
- J. Friedman, *A proof of Alon's second eigenvalue conjecture and related problems*, [arXiv:cs/0405020](https://arxiv.org/abs/cs/0405020).
- E. C. Kızıldağ, *Sharp thresholds for the overlap gap property: Ising p-spin glass and random k-SAT*, APPROX/RANDOM 2025; [arXiv:2309.09913](https://arxiv.org/abs/2309.09913).
- E. Maneva, E. Mossel and M. J. Wainwright, *A new look at survey propagation and its generalizations*, J. ACM 54 (2007).
- A. Montanari, F. Ricci-Tersenghi and G. Semerjian, *Clusters of solutions and replica symmetry breaking in random k-satisfiability*, J. Stat. Mech. (2008); [arXiv:0802.3627](https://arxiv.org/abs/0802.3627).
- D. Panchenko and M. Talagrand, *Bounds for diluted mean-fields spin glass models*, Probab. Theory Related Fields 130 (2004).
