# Counting Witnesses at k = 3

*Bee Rosa Davis · Follow-up to [Widening the Way Out](widening-the-way-out-2026-12-24.md) (452f2a8b) · Random 3-SAT at density 4.2*

In [Widening the Way Out](widening-the-way-out-2026-12-24.md#5-next-steps) I listed the next step: the witness first moment of [Wang, Yin, Yu and Zhang](https://arxiv.org/abs/2611.05981) at $k=3$, with the refined exceptional set. Here it is, with the fixes it called for and what they turned up.

1. **The localization machinery carries over to $k=3$.** With single flips and the refined exceptional set, their trimming, source and localization lemmas hold, and the jump case leaves only $O(\log n)$ sources (§1).
2. **The first-moment bound on witnesses is positive at every level.** I computed an asymptotic upper bound on the planted first moment at energy $0$ for levels $0.002\le s\le 0.4$. Three fixes shrink it: counting only the used unforced flips (their own device), counting only the needed ones, and treating Horn clauses as dependencies instead of exemptions (the *Horn core*). Matching the forcing profile of solver solutions nearly halves it again at small levels. It stays positive (§2). A positive upper bound proves nothing about existence, but it means the first-moment method cannot rule witnesses out here. §3 shows that the structures dominating it do occur on instances.
3. **The reason is a real structure: rotations.** A directed cycle of forced variables, with finite repair trees ending at unforced variables, is a fully supported flip set that flips at peak energy $1$. On instances, unions of rotations reach $0.0035$–$0.024n$ at solver solutions and $0.076$–$0.093n$ at planted solutions, always at peak energy $1$ (§3).
4. **What distinguishes distant solutions is a closure class.** Inside the disagreement of two distant solutions, every repair closure I computed is either a small rotation or one giant class holding $60$–$100\%$ of the forced disagreement, never in between. On 14 distant pairs and 5,600 seeds, none landed between $10\%$ and $60\%$. The one close pair splits into rotations and is joined at peak energy $1$ (§4).

Everything numerical here is exploratory and unregistered. The first moments are asymptotic upper bounds in double precision, checked against closed forms. Receipts are in [`research/sat-witness-count-k3-20261224/`](../../../research/sat-witness-count-k3-20261224/README.md).

## 1. The localization lemma at k = 3

Fix a 3-CNF $\Phi$ and a solution $x$. A clause has *class* $t$ if it has $t$ true literals under $x$. A class-1 clause *forces* its true variable, $U_x$ is the set of unforced variables, and the forcing digraph $H$ has an edge $v\to w$ when a clause forcing $v$ contains $w$. For a flip set $F$:

- a class-1 clause forcing $v$ is violated by $x\oplus F$ exactly when $v\in F$ and neither other variable is in $F$;
- a class-2 clause is violated exactly when both of its true variables are in $F$ and its false variable is not;
- a class-3 clause is violated exactly when all three variables are in $F$.

**Refined exceptional set.** Let $W\subseteq[n]\setminus U_x$ and $B\subseteq U_x$. A class-2 clause is *exceptional* under $(W,B)$ if its two true variables lie in $W\cup B$ and its false variable lies in $W$. Let $W^{r}$ be the set of $W$-variables of exceptional clauses. As in their Definition 8.3, $W_{\rm aux}$ is the largest $K\subseteq W$ in which every vertex outside $W^{r}$ has an in-edge from $K$ in $H[W]$. Their coarse set at $k=3$ exempts every clause with all three variables in $U_x\cup W$. That covered $0.60$–$0.88$ of $W$ in [Widening the Way Out](widening-the-way-out-2026-12-24.md#4-the-joint-action-made-rigorous-auxiliary-cores). The refined set exempts only the Horn clauses that the flip actually uses.

**Lemma 1 (trimming).** Let $A\subseteq W\setminus W_{\rm aux}$ be outgoing-closed in $H_0=H[W\setminus W_{\rm aux}]$, and put $S=W_{\rm aux}\cup A$. Then:

- $E(x\oplus(S\cup B))\le E(x\oplus(W\cup B))$;
- $S^{r}=W^{r}$, with $S^{r}$ taken under $(S,B)$;
- $\mathrm{src}(H[S])\setminus S^{r}\subseteq\mathrm{src}(H_0[A])$.

*Proof.* $S$ is outgoing-closed in $H[W]$. Suppose a clause $C$ is satisfied before trimming and violated after. Then all true variables of $C$ lie in $S\cup B$, and some false variable $v\in W\setminus S$ was its satisfying literal.

- If $C$ has one true variable $u$, then $C$ forces $u$. So $u\in S$ (as $B\subseteq U_x$), and the edge $u\to v$ contradicts outgoing-closure.
- Otherwise $C$ has exactly two true variables, both in $S\cup B\subseteq W\cup B$, and $v\in W$. So $C$ is exceptional and $v\in W^{r}\subseteq W_{\rm aux}\subseteq S$, a contradiction.

An exceptional clause under $(W,B)$ has its $W$-variables in $W^{r}\subseteq S$, so it is exceptional under $(S,B)$. The converse holds because $S\subseteq W$. The source inclusion follows as in their Lemma 8.5. $\square$

**Lemma 2 (sources created by a step).** For a step $(W,B)\to(W',B')$, put $Q=(W'\cup B')\setminus(W\cup B)$. Let $A_0$ be the smallest outgoing-closed subset of $H_0$ containing $(W'_{\rm aux}\cap W)\setminus W_{\rm aux}$. Then $|W_{\rm aux}\cup A_0|\ge|W'_{\rm aux}|-|Q|$, and every source of $H_0[A_0]$ lies in a clause incident to $Q$.

*Proof.* A source $z$ of $H_0[A_0]$ lies in $(W'_{\rm aux}\cap W)\setminus W_{\rm aux}$, so $z\notin W^{r}$, and there are two cases.

- If $z\in W'^{r}$, its exceptional clause under $(W',B')$ is not exceptional under $(W,B)$. So one of its variables was newly flipped, and the clause meets $Q$.
- Otherwise $z$ has an in-edge from some $u\in W'_{\rm aux}$. Then $u\notin W_{\rm aux}$, by outgoing-closure, and $u\notin A_0$, since $z$ is a source. So $u\in Q$.

The size bound is as in their Lemma 8.6. $\square$

The one change from their version is that $Q$ also counts newly flipped unforced variables. The refined set depends on $B$, so flipping an unforced variable can enlarge the core.

**Lemma 3 (localization, single flips).** Suppose every variable lies in at most $\Delta$ clauses. Let $0<\varepsilon<1$, $\ell=\lceil\log_2(1/\varepsilon)\rceil$, and $\varepsilon n\ge1$. Call $(S,B)$ a *witness at level $L$* if all three of these hold:

- $E(x\oplus(S\cup B))\le h$;
- $|\,|S|-L\,|\le\varepsilon n$;
- $|\mathrm{src}(H[S])\setminus S^{r}|\le2\ell\Delta$.

If no witness at level $L$ exists, then every $y$ in the component of $x$ in the single-flip graph on $\{E\le h\}$ has $|(W_y)_{\rm aux}|<L-\varepsilon n$.

*Proof.* Follow a path from $x$ to the first step at which the core reaches $L-\varepsilon n$. By monotonicity that step flips a new variable $z$, so $Q=\{z\}$.

- If the new core is at most $L+\varepsilon n$, it is a witness with no non-exempt sources (Lemma 1 with $A=\varnothing$).
- Otherwise the step jumps. Apply Lemma 2. The DAG $G=H_0[A_0]$ has at most $2\Delta$ sources (the other variables of clauses through $z$) and outdegree at most $2\Delta$, since a forcing clause gives at most two edges. Their DAG trimming (Lemma 8.7) with $M=L-|W_{\rm aux}|$ yields $A$, and $S=W_{\rm aux}\cup A$ is a witness by Lemma 1, applied to the state before the step. $\square$

With high probability $\Delta\le\log n$, so a witness has $O(\log n\cdot\log(1/\varepsilon))$ sources and their $\kappa$ can go to $0$. None of this used large $k$. What remains is to count witnesses.

[How Wide Is a Way Out?](how-wide/paper.pdf), Theorem 5.1, proves a stronger form of Lemma 3: a witness of exact size $j$, reachable inside the same component, under the two-true protection rule. Lemma 3 here is the windowed version with the refined exceptional set, which also requires the false variable to be forced.

## 2. The witness first moment

I computed the expected number of witnesses in the planted law at density $4.2$: clause classes $1,2,3$ in proportions $3{:}3{:}1$, and $1.8$ forcing clauses per variable. The bound has three parts:

- a Chernoff bound over the clause counts;
- the exact exponential rate for covering every vertex by its supports, through the Legendre dual $G(\zeta)=-\ln(e^\zeta-1)+e^\zeta\ln(1-e^{-\zeta})$ of the surjection rate;
- de-Poissonization through the clause-density tilt $P_m(E)\le P_\beta(E)/P_\beta(M=m)$.

Three checks pass ([log](../../../research/sat-witness-count-k3-20261224/witness_first_moment.log)). The dual reproduces $\ln(1-e^{-\mu})$ to eight digits. The surjection rate matches exact counts at $m=400$, as in $-0.5917$ against $-0.5895$. With coverage switched off, the bookkeeping returns the classical count of planted solutions at distance $d$ to six digits, in both the Poisson and the fixed-$m$ forms.

The five counts:

- **$(S,B)$:** witness pairs with the refined exceptional set, counting every flipped unforced variable.
- **$(S,R)$ used:** only the flipped unforced variables that lie in a clause forcing an $S$-vertex, or in an exceptional clause. This is their device in Lemma 8.13.
- **$(S,R)$ needed:** only those that repair a forcing clause that $S$ does not repair.
- **Horn core:** no exemptions. A class-2 clause whose two true variables are flipped becomes a hyperedge that supports its false variable, and the count covers sets in which every flipped variable is supported.
- **Horn, solver profile:** the forcing counts per variable taken from solver solutions of random formulas instead of Poisson(1.8). The measured profile has $p_0=0.079$ against the planted $0.164$ ([profiles](../../../research/sat-witness-count-k3-20261224/profiles.log)).

**Upper bound on the first-moment exponent $\frac1n\ln\mathbb E[\#\text{witnesses at level }s]$, energy $0$, exact clause counts** ([log](../../../research/sat-witness-count-k3-20261224/witness_first_moment.log)):

| count | $s=0.005$ | $0.02$ | $0.05$ | $0.1$ | $0.2$ | $0.3$ |
|---|---|---|---|---|---|---|
| $(S,B)$, refined exemptions | $+0.12748$ | $+0.13236$ | $+0.13909$ | $+0.14776$ | $+0.15595$ | $+0.14871$ |
| $(S,R)$, used $R$ | $+0.01131$ | $+0.03246$ | $+0.06412$ | $+0.10294$ | $+0.14997$ | $+0.16687$ |
| $(S,R)$, needed $R$ | $+0.01112$ | $+0.03124$ | $+0.06077$ | $+0.09709$ | $+0.14181$ | $+0.15902$ |
| Horn core | $+0.00536$ | $+0.02028$ | $+0.04540$ | $+0.07625$ | $+0.10932$ | $+0.11504$ |
| Horn core, solver profile | $+0.00302$ | $+0.01186$ | $+0.02856$ | $+0.05351$ | $+0.09162$ | $+0.11196$ |

Each row has a cause and a fix:

- **$(S,B)$.** The maximizing number of flipped unforced variables sits near $0.1n$, most of the unforced pool ($0.165n$), so this row counts the planted cluster's free flips. Counting $R$ instead of $B$ removes most of that.
- **$(S,R)$.** At $s=0.005$, $75\%$ of the coverage of $S$ comes from exemptions, and $65\%$ of the exempting clauses have both true variables unforced ([structure log](../../../research/sat-witness-count-k3-20261224/horn_structure.log)). Such an exemption is a Horn implication driven by unforced variables: an acyclic cascade that the trimming cannot touch, because it only unflips forced variables. The Horn core treats it as a dependency instead.
- **Horn core.** At $s=0.005$ the dominant sets have $1.02$ supports per vertex, and $1.87$ forcing clauses per forced vertex ([structure log](../../../research/sat-witness-count-k3-20261224/horn_structure.log)). That is the shape of a cycle with repair trees, the subject of §3.

At energy $0.001n$ every entry is larger, as it must be, since allowing violated clauses only adds witnesses ([log](../../../research/sat-witness-count-k3-20261224/witness_first_moment.log)).

## 3. Why the bound stays positive: rotations

**Lemma 4 (Horn core).** For a flip set $F$, call $v\in K$ *supported in $K$* if either of these holds:

- $v$ lies in a clause forcing another $K$-vertex;
- $v$ is the false variable of a class-2 clause whose two true variables are in $K$.

Let $\mathrm{Core}(F)$ be the largest fully supported $K\subseteq F$. Then:

1. Unflipping an unsupported vertex never raises the energy, so $E(x\oplus\mathrm{Core}(F))\le E(x\oplus F)$.
2. Every flipped variable in a clause that forces a core vertex is in the core, and so is every flipped Horn head whose two tails are in the core.
3. Every suffix of a peeling order, together with the core, is reached from $F$ by energy-nonincreasing unflips.

*Proof of 1.* Unflipping $u$ can only violate a clause in which $u$ is false and was the only true literal. Such a clause either forces a flipped variable, so it supports $u$, or is a class-2 clause with both true variables flipped, so it supports $u$ as well. $\square$

The jump case of Lemma 3 for the Horn core is still open. Closures under hyperedges can jump, so their DAG trimming does not apply as it stands.

**Lemma 5 (rotation).** Let $E(x\oplus F)=0$, and order $F$ as $f_1,\dots,f_r$ so that both of these hold:

- every Horn head in $F$ comes before the later of its two tails;
- at every time, at most one clause forcing an already-flipped variable has no flipped repair.

Then flipping in this order keeps the energy at most $1$.

*Proof.* Horn clauses are never open, by the first condition. A class-3 clause would need all three of its variables in $F$, which $E(x\oplus F)=0$ rules out. That leaves at most one open forcing clause. $\square$

A *rotation* satisfies the second condition. It is a directed cycle $v_1\to\dots\to v_\ell\to v_1$ of $H$ in which the other forcing clauses of each $v_i$ are repaired by trees ending at unforced variables. Flip each tree bottom-up and then its cycle vertex. The only open clause is then the cycle clause of the last cycle vertex flipped, and the next cycle vertex repairs it.

Two printed numbers ([log](../../../research/sat-witness-count-k3-20261224/witness_first_moment.log)) explain why rotations exist at density 4.2:

- The forcing digraph is supercritical. A forced variable has $3.6$ out-edges to forced variables in the planted law, and $3.92$ at the solver profile.
- Every forced variable has a finite repair tree. The AND-OR recursion "each forcing clause has a repairable other variable" has least fixed point $1$ in both laws. On instances whitening ends with nothing frozen, at depth $8$–$9$ for planted solutions and $22$–$62$ for solver solutions.

**Rotations on instances** ([summary](../../../research/sat-witness-count-k3-20261224/instances_summary.log)). From a solution $\sigma$, I grew $F$ by random cycles of $H$ and their repair closure, repairing with the variable of least whitening depth and adding Horn heads. Each accepted closure ended at an exact solution and was flipped in min-energy order.

| solutions | instances | union of accepted rotations | rotations accepted / closures rejected | peak energy | Horn core of $F$ |
|---|---|---|---|---|---|
| solver, random formulas, $n=2000$–$8000$ | 9 | $0.0035$–$0.0240n$ | 2–5 / $9{,}243$–$19{,}583$ | $1$ | all of $F$ |
| same, unguided repairs | 9 | $0$–$0.0090n$ | 0–3 / $8{,}469$–$19{,}579$ | $1$ (or none) | all of $F$ |
| planted, $n=2000$–$4000$ | 6 | $0.0762$–$0.0925n$ | 2–12 / $624$–$1{,}672$ | $1$ | all of $F$ |

These are lower witnesses, and my search was naive. Most attempted closures percolate: on the $n=2000$ instance, the first 40 rejected closures had grown to $1{,}756$–$1{,}800$ of the $2{,}000$ variables when a class-3 clause filled ([summary](../../../research/sat-witness-count-k3-20261224/instances_summary.log)). Even so, fully supported sets of size up to $0.024n$ sit in the energy-$1$ component of a solver solution. Each union along the way is fully supported, so it is a witness of Lemma 3 at its own level. Planted solutions are much looser: they have twice the unforced variables and shallower whitening.

So at $k=3$ the size of a core is not a separating potential at small levels. A core can grow at peak energy $1$ by rotations.

## 4. Closure classes of a disagreement

Rotations are local. The disagreement between two distant solutions is not ([summary](../../../research/sat-witness-count-k3-20261224/instances_summary.log)). Let $D=\Delta(\sigma,\tau)$. A repair closure inside $D$ never fails, because $\tau$ satisfies every clause:

- every forcing clause of a flipped variable has a repair inside $D$;
- every Horn head lies inside $D$;
- no class-3 clause fills.

For 400 seeds per pair, half single forced variables and half forcing cycles, I took the closure inside $D$ and recorded it as a fraction of the forced part of $D$:

| pairs | $\lvert D\rvert/n$ | closures below $10\%$ | between $10\%$ and $60\%$ | the rest | Horn core of $D$ / $\lvert D\rvert$ |
|---|---|---|---|---|---|
| 14 distant pairs, random formulas, $n=1000$–$8000$ | $0.21$–$0.36$ | 264 of 5,600 | **0** | one band per pair, mostly $[0.8,0.9)$ | $0.770$–$0.967$ |
| 6 pairs, planted $\sigma$, solver $\tau$ | $0.28$–$0.30$ | 127–205 of 400 each | 1 of 2,400 | band $[0.6,0.8)$ | $0.745$–$0.829$ |
| the close pair, $n=4000$ | $0.059$ | all closures at most 18 vertices | — | — | $0.096$ |

A distant disagreement is one giant closure class plus a few detachable rotations: the closure of any seed that touches the class takes in almost all of it. The close pair has no giant class. A walk of $228$ flat-face moves and $3$ small closures joins it at **peak energy $1$**, so the two solutions lie in one component of the single-flip graph on $\{E\le1\}$, by explicit construction.

The same walk on distant pairs spends $85$–$310$ flat-face moves and then meets the giant class as a single closure of $128$–$1{,}024$ vertices. Flipped in reverse order, that closure peaks at $0.024$–$0.083n$. This is a weaker upper bound than the plain closure walk of the [escape note](escape-or-margin-2026-12-24.md) ($0.021n$ on the same $n=2000$ pair). In both walks the cost sits in flipping the giant class.

The census of solutions found by perturbed restarts agrees ([census summary](../../../research/sat-witness-count-k3-20261224/instances_summary.log)). Near solutions ($|W|<0.01n$) have $0.62$ of their forced disagreement as sources, so they are cascades. Far ones ($0.31$–$0.32n$) have $0.076$, so they are cyclic.

## 5. What carries forward

- **Their localization machinery holds at $k=3$** (Lemmas 1–3), with single flips, refined exemptions and $O(\log n)$ sources. The obstruction is the witness count, not the deterministic part.
- **The level potential has to change.** Core size grows at peak energy $1$ by rotations, so it cannot separate at small levels. What distinguishes distant pairs, in every instance I ran, is the giant closure class $\Gamma$ of $\Delta(\sigma,\tau)$: no computed repair closure stops partway through it.
- **Next 1: isoperimetry of the giant class.** Every monotone path from $\sigma$ to $\tau$ flips half of $\Gamma$ at some moment. If no closed set stops at half of $\Gamma$, that moment costs energy. Measure the cheapest half-flip of $\Gamma$ on instances, with walks as upper bounds and a min-cut relaxation of the closure conditions as a lower bound for monotone paths. Then compute the isoperimetric first moment for random closure classes.
- **Next 2: the hypergraph DAG-trimming lemma**, which would give Lemma 3 for the Horn core.
- **Next 3: Corollary D of [Widening the Way Out](widening-the-way-out-2026-12-24.md#2-a-local-cut-lemma)** with $\Phi(y)=|\Delta(\sigma,y)\cap\Gamma|$, which changes by at most one per flip and is aimed at the giant class.

## Receipts

All in [`research/sat-witness-count-k3-20261224/`](../../../research/sat-witness-count-k3-20261224/README.md):

- [`witness_first_moment.py`](../../../research/sat-witness-count-k3-20261224/witness_first_moment.py) with its [log](../../../research/sat-witness-count-k3-20261224/witness_first_moment.log): the five counts, the three checks, repairability and branching;
- [`horn_structure.py`](../../../research/sat-witness-count-k3-20261224/horn_structure.py) with its [log](../../../research/sat-witness-count-k3-20261224/horn_structure.log);
- [`faces.c`](../../../research/sat-witness-count-k3-20261224/faces.c) with modes `census`, `rotate`, `dclosure` and `rotwalk`, and [`run_all.sh`](../../../research/sat-witness-count-k3-20261224/run_all.sh);
- the run logs in [`runs/`](../../../research/sat-witness-count-k3-20261224/runs/), summarized by [`summarize.py`](../../../research/sat-witness-count-k3-20261224/summarize.py) in [`instances_summary.log`](../../../research/sat-witness-count-k3-20261224/instances_summary.log).
