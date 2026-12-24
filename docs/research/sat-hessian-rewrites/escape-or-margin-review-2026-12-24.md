# Independent review: what actually blocks a path in random 3-SAT?

December 24, 2026. Review record for the fixed-endpoint note ([`fixed-endpoints/barriers.tex`](fixed-endpoints/barriers.tex)) and the random 3-SAT note ([`random-3sat/three.tex`](random-3sat/three.tex)). The research note that develops these findings is [`escape-or-margin-2026-12-24.md`](escape-or-margin-2026-12-24.md).

The review read the 11-file review package, SHA-256:

    0b18fbd22090d66982e62f4359b313adae510121016986210aa90f03fb1e5c94

Its two TeX notes differ from the versions in this folder only in the author line and an
added Floor Theorem citation. No package code was imported or run. Every computation
below is exploratory and unregistered. The scripts and their printed outputs are in
[`research/sat-escape-or-margin-20261224/`](../../../research/sat-escape-or-margin-20261224/)
(`scripts/` and `logs/`); file names in parentheses below refer to that folder.

## Verdicts

| Item | Claim | Verdict |
|---|---|---|
| 1 | Six-clause triple: D = 4/5, M = 1/6, diagonal minimizer, zero cost between touching basins | Correct. Sharp. The coefficient 13/768 is also sharp. |
| 2 | Transfer and projected-barrier theorems | Correct. The constants improve to 3/16 (peak) and 96/3125 (integral). The comparison is two-sided, so M equals the discrete energy barrier up to a factor of 16 (using the segment bound of the joint-support study). The shell hypothesis can be replaced by any separating family. |
| 3 | Null directions | Correct. The invariant quotient is the barrier tree, because M is an ultrametric. |
| 4 | Support certificate | The algebra is correct. New Lemma W: if the whitening core of a is empty, no certificate built from a's supports can be positive, for any T or band. That was the case at every solution measured. |
| 5 | Two-support obstruction | Correct. All three bounds were rebuilt independently and match to every printed digit. Controls: the one-support analogue fails (exponent +0.53). The two-support version holds for every scanned density down to α = 2.5. |
| 6 | Literature | I found no k = 3 theorem on robust separation. Achlioptas–Vorobyev is about satisfiability only. Condition 4 of Achlioptas–Coja-Oghlan shattering is exactly the target, but it is proved only for large k. |

The answer to the question, in one paragraph. Chains of singly supported variables and
clauses with two true literals can force a margin only together, and only through global
expansion. The expander control shows exactly this. Supports alone give a barrier of 2,
two-true clauses alone give 2, and together they give about 0.10n. At α = 4.2 the
picture is as follows.

- Supports give exactly zero, by Lemma W.
- Two-true and three-true clauses give zero on their own.
- Around solver solutions, Hamming shells show no margin. At n = 2000 they contain assignments with
  at most 2 violations at every distance. At n = 4000 the probe's bounds are weaker but look like
  probe weakness, not margin (Section on the question).
- No sublinear escape was found for the full formula between independent solver solutions.
- The path heuristics overestimate. Two calibrations show it, so their linear-looking
  numbers are not evidence of a barrier.

Neither possibility is established. Every support-only certificate is excluded. So is
every full-coordinate shell certificate at these endpoints.

---

## 1. The six-clause triple (`barriers.tex`, Theorem `one`)

The following were checked symbolically (`verify_triple.py`, `verify_extra.py`):

- the expansion of E;
- −8H_xy = (1+z²)(1−3xy) + 2z(x+y);
- both lines of (A);
- the identity (1+9q²)/2 − 3q(1−q)/2 = 13/32 + 3(8q−1)²/32;
- 3∫k = 4/5 and max k = 1/6;
- k = 1/6 − (3t²−1)²/24;
- H_xy = −k(t) on the diagonal;
- H = I/2 with zero gradient at both corners;
- the diagonal flow ṫ = t(1−t²)(3t²+1)/16.

The proof was also checked by hand:

- K ≥ A/24, by the triangle inequality;
- P ≤ (1−t)D/6, from 2(u−v)² ≥ 0 with r = u+v ≤ 1−t;
- ‖γ̇‖₁ ≥ 3|ṫ|;
- along any minimizer D ≡ 0, by the absolute-continuity argument on components of {D > 0}, and t is monotone because J is strictly increasing;
- every path meets t = ±1/√3, where K ≥ 1/6.

Sharpness of the deviation coefficient: the minimum of (K − k(t))/D over 2·10⁶ random
cube points is 0.01693, which is 13/768. It is approached on the face where the largest
coordinate equals 1, the other two are equal, and |t| ≈ 1/8. There all three inequalities
in the chain are equalities: every H_ij has the same sign, u = v with r = 1 − t, and t = 1/8.

Touching basins: correct. Diagonal points with 0 < t < 1 flow to b, and those with
−1 < t < 0 flow to a. So both closures contain the origin, and the set-to-set functional
(51) of the January paper is zero for this pair. The cube is forward invariant, because
∂ᵢE ≥ 0 at sᵢ = 1 and ≤ 0 at sᵢ = −1. Fixed endpoints are therefore the right repair.

## 2. Transfer and projected barrier (`barriers.tex` Theorem `transfer`, `three.tex` Theorem `proj`)

Checked:

- crossings are almost surely distinct (independent continuous thresholds, finitely many segments);
- repeated crossings are handled (W allows reversals, and the argument uses linearity of expectation, not independence);
- the polygonal approximation (uniform convergence and L¹ convergence of derivatives; K is bounded and uniformly continuous on Q);
- the per-segment upper bound: a clause satisfied at both ends keeps a true literal, so all its mixed entries vanish on the segment.

**Proposition A (sharper constants).** Draw the thresholds uniformly on [−c, c] instead of
[−1/2, 1/2]. At a crossing, every literal of a clause violated on either side has
aₗsₗ ≤ c. Hence u ≥ (1−c)/2, and each mixed entry is at least ((1−c)/2)⁴. The crossing
density is 1/(2c). So for every c ∈ (0,1):

M ≥ 3((1−c)/2)⁴ B_{F₀}/n,  D ≥ (3c(1−c)⁴/8) W_{F₀}/n.

Letting c → 0 gives **M ≥ 3B_{F₀}/(16n)**, which is 16 times the note's constant.
Taking c = 1/5 gives **D ≥ (96/3125) W_{F₀}/n**, about 2.62 times better. Theorem `proj`
improves in the same way:
M ≥ 3(h−R)₊/(16n) and D ≥ 96(r−l+1)(h−R)₊/(3125n).

**Corollary B (two-sided).** Let R′ ≤ R be the number of clauses containing a repeated
pair. Then B_{F₀} ≥ B_F − R′, so

3(B_F − R′)₊/(16n) ≤ M(a,b) ≤ 3B_F/n.

The upper bound is the segment estimate of [`joint-support/RESULTS.md`](joint-support/RESULTS.md): a clause violated at
exactly one end of a flip segment has mixed entries summing to 2u + u² ≤ 3u. The cruder
6B_F/n follows from the same segment argument without that chord estimate.
Up to a factor of 16 and an additive O(1), the continuous peak is the discrete energy
barrier. That is the "height" of Achlioptas–Coja-Oghlan. E R ≤ 18m(m−1)/(n(n−1)) → 18α²,
which is 317.52 at α = 4.2. So R = O_P(1), not merely o(n). At finite n it is not
negligible: this bound is 0.159·n at n = 2000 (`arith.log`).

Consequences:

1. The relaxation neither creates nor removes obstructions: M ≥ c holds if and only if B_F ≥ c′n.
2. The fixed-endpoint question is exactly whether two solutions lie in different components
   of the graph on {x : V(x) < εn} with single-flip edges.
3. M is an ultrametric, because concatenating paths gives M(a,c) ≤ max(M(a,b), M(b,c)).
   D is a pseudometric.

**Proposition C (intrinsic cut).** B_F(a,b) equals the maximum, over vertex sets S that
separate a from b in the cube, of min over S of V. This is bottleneck duality. Likewise
W_F ≥ Σₖ min over Sₖ of V for disjoint separating sets Sₖ. Projected shells {d_T(a,x) = k}
are one admissible choice. Any potential Φ with |Φ(x) − Φ(x′)| ≤ 1 across edges also
works, counted at integer levels. That includes weighted projections
Φ = Σ wᵢ 1{xᵢ ≠ aᵢ} with 0 ≤ wᵢ ≤ 1. The shell form is sufficient. The separating-set form
is necessary and sufficient, up to the factor 16.

## 3. Null directions

Checked:

- U/n → e^{−3α}, about 3.37·10⁻⁶ at α = 4.2. The covariances are ≤ 0, so Var U ≤ n/4.
- The pure-literal induction: deletion is confluent, and the slice argument holds.
- The zero-cost pair at distance U.

There are many more null directions than unused variables.

- At solver solutions, 7.5–8.3% of variables have no support and flip at zero cost.
- About 20% of singly supported variables escape at peak 1.
- By Lemma W (Section 4), when the whitening core is empty the whole support system is null.

The invariant quotient is the barrier tree, or disconnectivity graph, of the ultrametric M.
At height 0 it identifies all solutions joined by zero-cost walks. The obstruction exists
exactly when the tree splits at height ≥ c. A projection T captures it when some T-level,
or some Φ-level, separates two branches at that height. Variables outside T stay free,
as they must. The natural T is the frozen set of a's εn-component. Typical solutions at
α = 4.2 have none, even at ε = 0. That is the root of the difficulty.

## 4. The support certificate (`three.tex`, Section 4)

L(X) ≥ dᵀz − zᵀBz is correct: it drops the nonnegative three-body term. The compressed
Rayleigh decomposition is correct; I checked the identity numerically.

Exact structure. In flip coordinates z around a, a support is the clause ¬zᵢ ∨ zⱼ ∨ zₗ,
with exactly one negated literal. L is a directed-hypergraph cut, which is submodular, and
the solution sets of the support system are closed under union. Clauses with two or three
true literals at a are the Horn clauses ¬zᵢ ∨ ¬zᵢ′ ∨ zₗ and ¬zᵢ ∨ ¬zᵢ′ ∨ ¬zᵢ″. Their solution
sets are closed under intersection.

**Lemma W.** Suppose the whitening (coarsening) core of a is empty. Then for every τ that
satisfies a's support clauses, in particular every solution, there is a single-flip walk
a → ā → τ that never violates a support clause of a.

Proof. Flip all variables in whitening order. Each variable is flipped only after one
head of each of its supports has been flipped, so every support stays covered. Then
unflip the coordinates where a and τ agree, in reverse order of the whitening restricted
to them. That whitening also empties, because restriction only removes protection. Each
remaining variable keeps an earlier head, so it stays covered. ∎

Consequence: along this walk every level of every d_T is visited with L_T = 0. So the
minimum of L_T over every band is zero. No certificate built from a's supports alone can
be positive: not chains, contractions, weights, three-body terms, or irregular graphs.
The "lowest admissible direction" of the support functional is zero in every direction.

Checked at α = 4.2 for n = 1000, 2000 and 4000 (`whiten.log`). The whitening cores were
empty, and the explicit walk reached τ with zero support violations at every step. The
walk's cost sits entirely in the other classes:

| n | peak t=2 violations | peak t=3 violations (all violated at ā) |
|---|---|---|
| 1000 | 279 | 514 |
| 2000 | 533 | 1048 |
| 4000 | 1062 | 2073 |

Achlioptas–Ricci-Tersenghi prove that planted 3-SAT solutions have a trivial coarsening
fixed point w.h.p. at all satisfiable densities. So Lemma W applies w.h.p. to planted
solutions.

What a stronger certificate must do. It has to include the Horn clauses, and adding them
breaks submodularity, because a Horn body is an AND of two flips. The natural relaxation
is a second-level lift over pair indicators y_{ii′} ≈ zᵢzᵢ′, with a Φ-level constraint in
place of a cardinality one. Section 5 shows why it cannot be a full-coordinate shell.

## 5. The two-support obstruction (`three.tex`, Theorem `obstruction`)

The proof was checked line by line:

- Poisson splitting: signed-clause types are disjoint, so the counts are independent.
- The anchor mean λ = (3α/8)(u−1)(u−2)/((n−1)(n−2)) ≤ Cs².
- The exemption bound e^{uH(ε)}.
- g ≤ x²/2 and H(s) ≤ s(1 − log s).
- The two small-set sums.
- The O(1/n) error in the binomial ratio.
- Monotonicity on each interval: H decreases on [1/2, 1], and s·log g(Cs²) ≤ a·log g(Cb²) because log g < 0 and increases.
- Conditioning back to fixed m, using P(N = m) = Θ(n^{−1/2}).

Independent rebuild with outward-rounded interval arithmetic, 40 digits
(`rebuild_obstruction.py`):

| Quantity | Rebuilt value |
|---|---|
| small-s exponent at s = 1/2 | −0.0566291913 |
| worst interval bound on the 1/128 mesh | −0.1546038440 at j = 99 |
| near-pair exponent | 0.1608135128 |

All three match `certificate.json` to every printed digit. The true maximum of f on
[1/2, 1] is −0.18199 at s ≈ 0.780. Finer meshes give −0.1682 (1/256) and −0.1785 (1/1024).

Controls, from exploratory scans (`obstruction_controls.log`; not certified):

- **Where the mechanism fails:** the same first moment for one-support protection has
  supremum +0.5276, and +0.4855 with no exemptions. Nothing excludes whitening-type cores.
- **Density:** at 99% the obstruction holds at every scanned α in [2.5, 4.27]. It is a
  sparsity effect, not a near-threshold one.
- **Strength:** at α = 4.2 the scan supports exempting up to about 6.7% of variables, so
  no T has ≥ 93.2% two-supported variables. Certifying a round value would need the
  small-set split moved below s = 1/2.

Contracting one-support chains is not valid for arbitrary paths. Chains are peak-1 moves,
so contracting them freezes genuine escape directions. Lemma W makes the question moot
whenever the core is empty.

The joint system, which is the estimate that remains (`joint_core_first_moment.log`).
Take the most favourable case: every variable has a support. Count flip sets X with
|X| = θn for which a⊕X violates nothing, counting supports, two-true and three-true
clauses. The conditional first-moment exponent is +0.0708, +0.1573, +0.1665 and +0.0716
at θ = 0.1, 0.3, 0.5 and 0.7 (α = 4.2). It is negative only for θ ≥ 0.773, near the
complement, where the three-true clauses dominate. So a first moment cannot certify any
intermediate band, even for frozen-core endpoints with every clause class included.

## 6. Literature

- **Achlioptas–Vorobyev**, arXiv:2612.21251v2, 16 December 2026. They determine
  α_SAT(k) for every k ≥ 3, with α_SAT(3) = 4.266784294…. Their introduction says
  the argument "does not need a correspondence between message assignments and clusters".
  So satisfying endpoints exist w.h.p. at 4.2, and nothing about geometry follows. The
  surrounding work (Carenini, Panchenko) also concerns the
  threshold.
- **Achlioptas–Coja-Oghlan**, FOCS 2008, arXiv:0803.2122, Definition 2. Condition 4 says
  that every path between distinct regions has height ≥ θn, where height is the maximum
  number of violated constraints. This is exactly B_F ≥ θn. Through Corollary B it gives
  M ≥ c between all pairs in distinct regions, but only for large k.
- **Achlioptas–Ricci-Tersenghi**, STOC 2006, cs/0611052. Cores are nontrivial for k ≥ 9.
  For k = 3, 4 and 5 the planted solution's coarsening fixed point is trivial w.h.p.
  throughout the satisfiable regime (t₃¹ = 5.72).
- **Overlap-gap property:** Bresler–Huang (large k); Kızıldağ, APPROX/RANDOM 2025
  (k = Ω(ln n)). Nothing at fixed k = 3.
- **Physics:** Montanari, Ricci-Tersenghi and Semerjian, arXiv:0802.3627, Table I. For
  k = 3, α_d = α_c = 3.86 with "no d1RSB regime" (a continuous onset), α_s = 4.267, and
  α_f is not given. Frozen variables occur only in low-entropy clusters (m < m_f).
- **The three statements the prompt distinguishes:**
  - *A gap for exact solutions.* The pair first moment at d = 0.01, α = 4.27 is
    0.1608 > 0. The planted first moment at α = 4.2 is positive at every
    d ∈ [0.001, 0.499], with minimum 0.0061 (`planted_first_moment.log`). No union bound
    excludes any shell.
  - *A gap for εn-near solutions (overlap gap).* Nothing at k = 3. Measured below: no margin is
    visible in shells around solver solutions.
  - *A particular pair with a linear barrier.* Proved at large k by Achlioptas–Coja-Oghlan.
    At k = 3 it is open as far as I can find.

---

## The question: do chains plus two-true clauses force a margin, or give an escape?

The two possibilities were tested independently. Tool: `scripts/barrier.c` in the research folder. Endpoints
are independent probSAT solutions of the same formula, unless stated otherwise.

**Escape side**

- **Chains are genuine escape moves.** The peak-1 escape rate was 16.5%, 20.1% and 19.7%
  at n = 2000, 8000 and 32000, with about 2 extra flips per escape. Between 79% and 83% of chains
  are blocked: every branch reaches a multiply supported variable (`anatomy.log`).
- **Bounded chains cannot see two-true clauses.** The fraction of chain breaks that hit a
  clause with ≥ 2 true literals at a was 0.0035, 0.00053 and 0.00019. The absolute counts
  were 25, 16 and 26, so the total is O(1), as the locally tree-like structure predicts:
  such a break needs both true literals flipped, hence a short cycle.
- **The whole support system is an escape** (Lemma W).
- **Full formula:** explicit walks between pairs at distance 0.21–0.33n have peaks of
  0.005–0.019n for n = 1000–4000. At α = 3.5, below clustering, they are 0.004–0.009n. These numbers do not decrease with n,
  but they cannot be read as a barrier:
  - on 3-XORSAT at γ = 0.7 the same heuristics report about 0.055n (greedy) and 0.128n
    (hopping), while an explicit peeling-basis walk has peak 26, 33, 33 and 48 at
    n = 1000–8000, i.e. 0.026n falling to 0.006n (`xorbasis.log`);
  - on the support system alone they report 0.004–0.011n, where the truth is 0 by Lemma W.

  They do pass the easy controls (`control_*.log`): prism 4 at every n, expander about
  0.10n, and α = 1.5 exactly 0.

**Margin side**

- **Supports alone give zero** (Lemma W).
- **Clause classes on their own:** two-true alone, three-true alone, and the two together
  are each crossed with zero violations at every n tested (`runs/sf_*`).
- **Jointly**, the expander control shows the mechanism. Supports alone give 2, two-true
  clauses alone give 2, and together they give 121 at n = 1200 (0.10n). The prism has the
  same local structure and an O(1) barrier: that is the control where the mechanism fails
  for lack of expansion.
- **Hamming shells around solver solutions carry no margin** (`runs/sp_*`, `fixdist.log`).
  - n = 2000, first instance: exact solutions were found at essentially every distance up to 0.30n.
  - n = 2000, the instance whose exact-solution spectrum has a gap (0.064 to 0.241): a
    fixed-distance search finds assignments with 1–2 violations at every distance from
    0.10 to 0.30. Any shell band of width ≥ 0.02n around these two σ has h ≤ 2.
  - n = 4000, a third instance with a gappy spectrum: exact solutions out to 0.082n, one at
    0.1715n, and many from 0.223n to 0.323n. The fixed-distance probe's best values are
    1–3 at distances 0.10–0.18 and 4–7 at 0.20–0.30. Its 4–7 at the grid distances 0.24–0.30
    lie within 0.01n of distances where the spectrum found exact solutions. So these values
    track the probe's weakness, not a margin. I cannot rule out slow growth of h with n from this. If a margin exists,
    it is directional, or it is not visible to these probes.

## Strongest objection

By Corollary B, the requested statement is equivalent, up to a factor of 16, to the
following. With high probability, two solutions of random 3-SAT at α = 4.2 lie in
different components of {x : V(x) < εn}. That is the energy-barrier clause of shattering
at k = 3.

Every route that proves it at large k is unavailable here:

- pair and planted first moments are positive at every distance;
- the transition is continuous, with no d1RSB phase;
- planted and solver solutions have trivial cores, so Lemma W rules out every support certificate;
- the joint first moment is positive on every intermediate band even with a full core;
- near-solutions fill every Hamming shell around solver solutions.

A linear barrier, if one exists, must be directional and carried jointly by supports and
Horn clauses. The existential form could also select atypical endpoints from small frozen
clusters. Whether such solutions exist at 4.2 is itself unproven, and none were observed.

## The exact lemma that remains

**Lemma (robust separation at α = 4.2).** There are ε, δ > 0 such that, w.h.p., there
exist solutions a and b and a potential Φ with the following properties:

- |Φ(x) − Φ(x′)| ≤ 1 across every edge;
- Φ(a) < l ≤ r < Φ(b), with r − l ≥ δn;
- V(x) ≥ εn whenever l ≤ Φ(x) ≤ r.

This gives M(a,b) ≥ 3ε/16 − o(1) and D(a,b) ≥ (96/3125)·δε·n·(1 − o(1)). For M ≥ c it
is also necessary, in its separating-set form.

Status at the measured endpoints:

- with Φ = Hamming distance to a solver solution, it is false at n = 2000 (h ≤ 2), and
  unresolved by the probe at n = 4000 (its values stay at 4–7 within 0.01n of exact solutions);
- with Φ = support loss, it is identically false when the core is empty.

Two candidates remain:

- (i) a directional Φ, weighted by cluster marginals;
- (ii) endpoints a with a whitening core of size κn.

For (ii) two estimates are needed. The first is that P(some solution has a core of size
≥ κn) → 1. The one-support first moment is +0.53, which does not exclude it, and nothing
proves it. The second is an expansion bound for the joint support-and-Horn system inside
the core that goes beyond the first moment: the plain first moment fails, as shown in
Section 5.

## Strongest next step

1. Decide whether frozen endpoints exist at α = 4.2: search for solutions with
   nontrivial whitening cores, biased toward low-entropy clusters (for example by
   reweighting toward solutions with fewer free variables).
   - If they exist, measure the joint barrier from them, and the core's support-and-Horn expansion.
   - If none appear up to n of about 10⁴, the existential claim has no candidate endpoints
     that current tools can reach. Re-scope to an ensemble with frozen structure, for
     example k = 4 near α_f = 9.88, or random 3-XORSAT above its core threshold, where the
     linear barrier is expected (measured upper bound about 0.09n).
2. In parallel, run the directional test: replace Hamming shells by Φ weighted with
   within-cluster marginals, and measure the fixed-Φ minimum energy.

Measure: B_F/n, equivalently M up to the factor 16. Explicit walks bound it from above;
separating-set certificates bound it from below.

It ignores running time, constants inside the factor 16, and R = O(1).

Controls:

- positive: the cubic expander equality family (barrier proved Θ(n)) and 3-XORSAT at γ = 0.9;
- negative: the prism (O(1)), α ≤ 1.63 (zero, proved), and 3-XORSAT at γ = 0.7 (sublinear by explicit walk).

Falsification:

- for a given pair, the barrier interpretation fails if a walk with peak o(n) is exhibited;
- the existential claim fails only with a universal low-peak construction;
- the escape interpretation fails with a certified band, which no current tool supplies at k = 3.

## Algorithmic inference: kept separate

Nothing here bears on algorithms. The cubic-graph equality family has extensive barriers
and linear-time solvers, and the shells around solver solutions are full. A geometric
barrier between two endpoints, if one were proved, would not by itself bound any solver.
There is no P versus NP claim here.
