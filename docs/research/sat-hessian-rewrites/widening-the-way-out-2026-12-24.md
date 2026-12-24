# Widening the Way Out

*Bee Rosa Davis · Additions to [How Wide Is a Way Out?](face-transport.md) (efcd9132) · Random 3-SAT at density 4.2*

[How Wide Is a Way Out?](face-transport.md) shows that a low walk is a chain of flat faces, and that a cut must remove at least $2^r/[4(R+1)]$ low corners before it can separate those faces. Here I widen that bound in four ways:

1. **Sharper dimensions.** The face dimension rises from $R=0.0018n$ to $0.00217n$, and the handoff dimension from $r=0.0001n$ to $0.000255n$. Both are certified in interval arithmetic and hold asymptotically. The cut threshold's exponent multiplies by $2.55$.
2. **A local cut lemma.** Harper's edge-isoperimetric inequality removes the factor $R$ from the threshold. It also makes the count local: what matters is how many corners of each **face** a cut removes, not how many it removes in total.
3. **How much room there really is.** On actual solutions and actual low walks for $n$ up to 8000, faces have about $0.05n$ dimensions, and handoffs keep about $0.03n$ directions.
4. **The joint action, made rigorous.** The auxiliary cores of Wang, Yin, Yu and Zhang turn the joint action of support and Horn clauses into a separation proof at large $k$. Their machinery is deterministic and compatible with faces. Only the count of "witnesses" depends on $k$.

## 1. Sharper face dimensions

The face guarantee rests on two first-moment lemmas, each with a fixed tilt $9^{Y}$. Optimizing the tilt, and using asymptotic removal sizes, gives the following ([certificate](../../../research/sat-widening-way-out-20261224/logs/sharpen_constants_certified.log), [script](../../../research/sat-widening-way-out-20261224/sharpen_constants.py)). All of it is asymptotic in $n$; the finite-$n$ guarantee of the flat-face proof keeps its own constants.

| step | the note | sharpened | how |
|---|---|---|---|
| free variables at every low corner | $0.018n$ | $0.018n$ (the method's maximum is $0.01809n$) | the tilted count is already optimal |
| candidates after removals | $0.017n$ | $0.0176n$ | failed-clause variables $\le3\cdot10^{-4}n$; unused $<3.4\cdot10^{-6}n$; the pivot neighbourhood is at most $2\log n=o(n)$ |
| co-clause pairs among candidates | $<0.07n$ (tilt $9$) | $<0.0625n$ (tilt $e^{2.04}$) | exponent $-0.002449$ |
| safe face dimension $R$ (Caro–Wei) | $0.0018n$ | $0.00217n$ | $q^2/(q+2c_1)=0.0021722n$ |
| pairs inside any $2R$-set | $<0.015n$ (sets of $0.004n$) | $<0.0123n$ (sets of $0.00434n$, tilt $e^{2.94}$) | exponent $-0.001647$ |
| handoff dimension $r$ | $0.0001n$ | $0.000255n$ | $\theta c_2/(R-\theta)=0.0016379<R-2\theta=0.00166$ |

Even with the note's own constants ($R=0.0018n$, $c_2=0.015$), the handoff inequality already allows $r$ up to $0.000161n$.

The maximum degree is at most $\log n$ with high probability: $n(12.6e/d)^d\to0$ at $d=\log n$. So an edge's pivot neighbourhood is sublinear.

## 2. A local cut lemma

**Lemma A (face loss).** Let $F$ be a $d$-dimensional face and $D$ a set of corners with $b=\lvert D\cap F\rvert<2^{d/2}/d$. Then $F\setminus D$ has a unique component larger than $2^{d-1}$, and fewer than $3b$ corners of $F$ lie outside it, counting the deleted ones.

*Proof.* By the edge-isoperimetric inequality of Harper and Bernstein, every $P\subseteq\{0,1\}^d$ has $\lvert\partial_EP\rvert\ge\lvert P\rvert(d-\log_2\lvert P\rvert)$.
- Every boundary edge of a component $P$ of $F\setminus D$ ends in $D\cap F$. Each deleted corner carries $d$ face edges, so $\sum_P\lvert\partial_EP\rvert\le db$.
- Suppose a component with $\lvert P\rvert\le2^{d-1}$ had $\lvert P\rvert\ge2^{d/2}$. Then $\lvert\partial_EP\rvert\ge2^{d/2}>db$, which is impossible.
- So every component of size at most $2^{d-1}$ has $\lvert P\rvert<2^{d/2}$ and $\lvert\partial_EP\rvert>\lvert P\rvert d/2$. Their total size is therefore below $2b$.
- If no component exceeded $2^{d-1}$, the survivors would total $2^d-b<2b$, which contradicts $b<2^{d/2}/d$. $\square$

An exhaustive check on cubes of dimension 2–4, and random deletion sets in dimensions 5–10, never cut off a corner with fewer than $d$ deletions ([harper_check.log](../../../research/sat-widening-way-out-20261224/logs/harper_check.log)). The bound $3b$ is conservative.

**Theorem B (local cut lemma).** Let $C$ be a component of $G_k$ with $k\le10^{-4}n$, and let $D\subseteq C$. Suppose every safe face of dimension $R$ or $2r$ at a corner of $C$ meets $D$ in fewer than $2^r/(2r)$ corners. Then the giant pieces of all the safe $R$-faces at corners of $C$ lie in one component of $C\setminus D$.

*Proof.* Follow the chains of §1 of the note. Consecutive faces share at least $2^r$ corners. By Lemma A they lose fewer than $3(b_F+b_{F'})<2^r$ of them, so a shared corner survives in both giant pieces. For a $2r$-face the hypothesis of Lemma A is exactly $b<2^r/(2r)$. For an $R$-face it is weaker, because $2^{R/2}/R\gg2^r$. Faces matched across a flip share $2^R$ matched pairs, and again fewer than $2^R$ of them are lost. $\square$

**Corollary C.** Any $D$ with $\lvert D\rvert<2^r/(2r)$ qualifies. The threshold $2^r/[4(R+1)]$ of the note improves by a factor of $2(R+1)/r$, about $17$ with the new constants. Between any two safe $R$-faces in one component there are at least $\lceil2^r/(2r)\rceil$ vertex-disjoint low paths.

**Corollary D (transversal separation test).** Let $\Phi$ be an integer potential that changes by at most one per flip. Suppose $\Phi(a)<\ell-R$ and $\Phi(b)>\ell+R$, and let $\Lambda=\{x:V(x)\le k,\ \Phi(x)=\ell\}$. If every safe $R$- or $2r$-face meets $\Lambda$ in fewer than $2^r/(2r)$ corners, then $a$ and $b$ lie in different components of $G_k$.

What Corollary D asks is **transversality** rather than sparsity. The level may contain many low corners, as long as no low face crosses it substantially. A face that crosses the level with large parts on both sides meets it in at least the vertex boundary of the smaller part. This is the precise version of the note's closing question about counting faces rather than points.

## 3. How much room there is in practice

On random formulas at density 4.2, I took two independent probSAT solutions $\sigma,\tau$. I measured greedy safe sets at $\sigma$, and the common safe dimension of every edge along a greedy low walk from $\sigma$ to $\tau$. These are exploratory and unregistered lower witnesses, not maxima ([`faces_*.txt`](../../../research/sat-widening-way-out-20261224/logs/)).

| quantity | $n=1000$–$8000$, 11 instances | certified guarantee |
|---|---|---|
| free and occurring variables at $\sigma$ | $0.075$–$0.096n$ | $0.018n$ |
| greedy safe-face dimension at $\sigma$ | $0.045$–$0.054n$ | $R=0.00217n$ |
| overlap of a second safe set chosen to avoid the first | $0.021$–$0.028n$ | — |
| balanced handoff added on each side | $0.012$–$0.017n$ | — |
| total handoff overlap (overlap plus handoff) | about $0.033$–$0.04n$ | $r=0.000255n$ |
| common safe dimension on every edge of the low walk (walk peaks $0.0003$–$0.022n$) | at least $0.040$–$0.047n$ | — |

Along real walks, the way out is about $2^{0.03n}$ wide. The worst-case union bound over all low corners costs about a factor of 100 in the exponent. Its weak point is the rare low corner with few free variables, not the typical one.

## 4. The joint action, made rigorous: auxiliary cores

[Wang, Yin, Yu and Zhang (arXiv:2611.05981)](https://arxiv.org/abs/2611.05981), Theorem 1.4, prove the following for large $k$. Between the reconstruction and rigidity thresholds, solutions split into regions of exponentially small mass. These regions are at linear Hamming distance, and every single-flip path between them has linear energy. Meanwhile every variable of a typical solution can still be reversed in $O(\log n)$ satisfying flips. So separation without freezing, which the parity construction of the [review](missing-pattern-review-2026-12-24.md#7-challenging-the-premise) exhibits by design, occurs in random $k$-SAT itself.

Their proof is the joint action of supports and Horn clauses, written as mathematics:
- **The forcing digraph** $H$ has an edge $v\to w$ when a clause forcing $v$ (its unique true literal) contains $w$. This is my support digraph.
- **A clause is exceptional** when all its true literals, and all three of its variables, lie among the unforced and changed variables. These are the Horn interactions.
- **The auxiliary core** $W_{\rm aux}$ of a forced disagreement set $W$ is what remains after trimming acyclic cascades, keeping the variables of exceptional clauses.
- **Lemma 8.5** (energy-nonincreasing trimming), **Lemma 8.7** (DAG trimming) and **Lemma 8.4** (component localization) are deterministic.

The incidence hypothesis of Lemma 8.4 holds at $k=3$, since degrees are at most $\log n$. The only input that needs large $k$ is the planted first-moment bound showing that no low-energy *witness* exists.

**Face compatibility.** $W_y$ excludes variables unforced at the reference solution $x$, and so does $W_{\rm aux}$. Hence the auxiliary-core size is constant along every flat face of $x$ in the note's sense, since safe directions are unforced. It is the face-aware potential that §3 of the note asks for. It is not 1-Lipschitz, because a step can attach a large acyclic cascade. Lemma 8.4 handles exactly those jumps, with witnesses playing the role of the low corners on the separating level.

**Auxiliary cores at $k=3$** (exploratory; [`aux_*.txt` and `auxv_*.txt`](../../../research/sat-widening-way-out-20261224/logs/)). I took independent probSAT solutions. $W$ is the set of disagreements outside the unforced variables of the first solution, about $0.18$–$0.33n$.

| pairs | WYYZ core / $W$ | exceptional set / $W$ | support-cycle core / $W$ (no exceptional exemption) | refined core / $W$ (only used Horn clauses) |
|---|---|---|---|---|
| 14 pairs $0.21$–$0.36n$ apart, $n=1000$–$8000$ | $0.90$–$0.99$ | $0.60$–$0.88$ | — | — |
| 9 of those pairs, $n\le4000$ | $0.90$–$0.99$ | $0.60$–$0.87$ | $0.73$–$0.90$ | $0.84$–$0.97$ |
| one close pair, $0.059n$ apart | $0.36$ | $0.16$ | $0.16$ | $0.18$ |

At $k=3$ a clause has all three variables inside a set of about a third of the variables far more often than at large $k$. So the coarse exceptional set covers most of $W$. But it is not what makes the core large:
- With no exceptional exemption at all, cyclic support dependence alone holds $0.73$–$0.90$ of $W$.
- The refined set keeps only the clauses with two or three true literals whose three variables all change, which are the Horn clauses the second solution actually uses. It holds $0.84$–$0.97$.

Between distant solutions at $k=3$, the auxiliary core is large and mostly cyclic. A large core is the input to their localization lemma, not a barrier by itself. What turns it into a barrier is the absence of low witnesses.

## 5. Next steps

1. **The witness first moment at $k=3$, with the refined exceptional set.** Compute the planted first moment of low witnesses in exact arithmetic, for the $(6/7,\varepsilon,\kappa)$ windows of Wang, Yin, Yu and Zhang, and in a face-quotient version that counts witness sets rather than corners. *Done in [Counting Witnesses at k = 3](witness-count-k3-2026-12-24.md): the first-moment bound is positive at every level. That note gives the cause (rotations) and the observed structure of distant disagreements.*
2. **Calibrating the gap.** Measure the minimum free-variable count over all corners met by actual low walks, against the worst case $0.018n$. The gap is where a conditional or second-moment argument could widen $R$.
3. **A transversal potential.** Test Corollary D with $\Phi$ built from the forced disagreement set, which is constant on the reference faces, instead of from Hamming distance.
