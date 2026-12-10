# The needle in the haystack: buoyancy, magnets and the mass-defect circle

**10 December update:** A separately [registered geometry-only Circle D0 diagnostic](REGISTRATION-CIRCLE-D0.md)
has now run. [Its results](CIRCLE-D0-RESULTS.md) show improvement over line distance and scrambled controls,
but a large deficit to fragment coverage. A separately [registered buoyancy diagnostic](REGISTRATION-BUOYANCY-D0.md)
also ran: [NP-likeness and fingerprint interactions did not reliably improve B0](BUOYANCY-D0-RESULTS.md).
The original C1 fusion, occurrence-prior and analog-generation proposals remain unrun.
The text below preserves the original proposal; the buoyancy registration corrects the Bayes coefficient
scaling in §1.3 and avoids treating a raw NP descriptor as a calibrated log prior.

Bee Rosa Davis · 10 December 2026 · **A parked research note, not a registration.** Nothing here has been run.
Everything below that is labelled a proposition is proved in the note. Everything labelled a conjecture or a
hypothesis is open, and stays labelled until a registered test decides it. I am writing it down now, four days before
the CASMI deadline, so that it is waiting for me when the competition closes.

## Where it comes from

If I had to find a needle in a haystack, I would not search. I would fill the barn with a liquid that makes hay float
and metal sink, or I would walk through with a magnet. I would not look harder at the things I can see. I would use a
property the needle has and the hay does not, even if nobody can see that property.

That is what CASMI's ranking problem looks like to me. For every unknown spectrum we have a haystack: a list of 60 to
200 molecules of the right mass. Exactly one is the needle. Today a neural network (B0) looks hard at each candidate
and scores it. Tier 0 showed that when the needle is in the haystack, B0 finds it well (MRR 0.555 on unseen natural
products). But B0 scores every straw on its own, and it never asks what the haystack as a whole is made of.

This note works out two ways to change that:
- **Buoyancy:** a medium in which candidates settle at their own level, pushed by properties they carry, not only by
  how well they match the spectrum.
- **The mass-defect circle:** a space that spectra already live in, where the room method I used on the Poincaré
  sphere applies directly.

The second came from asking whether I could push molecules onto the Berger or Poincaré sphere and watch where they
land. The honest answer is no, not those spheres, for a reason I give in §3.1. But the instinct behind it, a space with
a built-in wrap-around and a ladder of notes, leads somewhere real.

---

## 1. Buoyancy: ranking as the equilibrium of a medium

### 1.1 The setup

- **The haystack.** For one query spectrum $q$, the candidate list is $C=\{c_1,\dots,c_n\}$. B0 gives each a score
  $s_i$.
- **Placement.** I place a probability $p_i\ge0$ on each candidate, $\sum_ip_i=1$, meaning how much of the "volume" each
  candidate occupies at the bottom of the barn. Rank is the order of $p_i$.
- **The free energy of a placement:**
$$
F(p)=\underbrace{-\sum_i p_i s_i}_{\text{fit to the spectrum}}
\;\underbrace{-\;\beta\sum_i p_i\varphi_i}_{\text{buoyancy}}
\;+\;\underbrace{T\sum_ip_i\log p_i}_{\text{temperature}}
\;+\;\underbrace{\frac\lambda2\sum_{i,j}K_{ij}\,p_ip_j}_{\text{displacement}}.
$$
- **Buoyancy.** $\varphi_i$ is an *intrinsic* property of candidate $i$, the density of the hay or of the needle. It
  does not depend on the spectrum. Examples:
  - how often the molecule has been documented;
  - its natural-product likeness;
  - how many independent databases hold it;
  - how many organisms it has been reported from.
- **Displacement.** $K_{ij}\in[0,1]$ is the Tanimoto similarity of the two candidates' fingerprints. Two near-identical
  bodies cannot occupy the same place.
  - $\lambda>0$ is repulsion: a crowd of look-alikes pushes itself down.
  - $\lambda<0$ is attraction: a family that agrees lifts itself up.

With $\beta=\lambda=0$, the minimiser is $p_i\propto e^{s_i/T}$, and sorting by it is **exactly today's ranking**.
Buoyancy and displacement are the two new forces.

### 1.2 The medium settles to one place

**Proposition 1 (unique settling).**
- **(a)** If $\lambda\ge0$, $F$ has exactly one minimiser on the open simplex.
- **(b)** If $\lambda<0$, the same holds whenever $|\lambda|\,\rho(K)<T$, where $\rho(K)$ is the largest eigenvalue of
  $K$.

*Proof.* The pair sum runs over all $i,j$, including $i=j$ (where $K_{ii}=1$; this adds only $\tfrac\lambda2\sum p_i^2$).
The Hessian of $F$ is
$$H=T\,\mathrm{diag}(1/p)+\lambda K .$$
- **(a)** The Tanimoto kernel on binary vectors is positive semidefinite (Gower 1971; Bouchard, Jousselme and Doré
  2013). With $\lambda\ge0$, $\lambda K\succeq0$, while $T\,\mathrm{diag}(1/p)\succ0$. So $H\succ0$ everywhere on the
  open simplex.
- **(b)** With $\lambda<0$ and $1/p_i\ge1$: $v^{\mathsf T}Hv\ge T\|v\|^2-|\lambda|\rho(K)\|v\|^2>0$ for $v\neq0$.
- **Uniqueness.** In both cases $F$ is strictly convex on the convex simplex, so it has at most one minimiser. The
  entropy term's gradient diverges at the boundary, so the minimiser exists and lies in the interior. $\square$

**The settling rule.** Setting the gradient to zero on the simplex gives a self-consistent field:
$$
p_i=\frac{\exp\!\big((s_i+\beta\varphi_i-\lambda\,(Kp)_i)/T\big)}{\sum_j\exp\!\big((s_j+\beta\varphi_j-\lambda\,(Kp)_j)/T\big)}.
$$
Each candidate feels the spectrum, its own buoyancy, and the pressure $(Kp)_i$ of the look-alikes around it.

**Proposition 2 (the settling converges).** The iteration $p\leftarrow\mathrm{softmax}\big((s+\beta\varphi-\lambda Kp)/T\big)$
is a contraction in the Euclidean norm whenever $|\lambda|\,\|K\|_2<2T$. It then converges geometrically to the unique
equilibrium of Proposition 1, from any start.

*Proof.* The Jacobian of softmax at any point is $\mathrm{diag}(p)-pp^{\mathsf T}$, whose spectral norm is at most
$\tfrac12$. By the chain rule, the map has Lipschitz constant at most $|\lambda|\,\|K\|_2/(2T)<1$. Apply Banach's fixed
point theorem. $\square$

*A better bound (from the Buoyancy D0 registration).* $\|K\|_2$ grows with the list length, so the condition above
weakens for long lists. A list-size-free bound: for $K_{ij}\in[0,1]$ and $\sum v_i=0$, $\|Kv\|_\infty\le\|v\|_1/2$.
Softmax is 1-Lipschitz from $\|\cdot\|_\infty$ to $\|\cdot\|_1$. So the iteration contracts in $\|\cdot\|_1$ by at
most $|\lambda|/(2T)$, whatever the list length. The same estimates give strict convexity for $|\lambda|<2T$.

### 1.3 Why the right liquid is the prior, and why sorting by it is optimal

Displacement is a modelling choice. Buoyancy can be grounded exactly.

**Proposition 3 (sorting by the posterior maximises expected MRR).** Suppose exactly one candidate is the truth, and
$\pi_i=P(\text{truth}=c_i\mid q)$. Among all orderings of $C$, the expected reciprocal rank
$\mathbb E[1/\mathrm{rank}(\text{truth})]=\sum_i\pi_i/r_i$ is maximised by sorting in decreasing $\pi$.

*Proof.* The weights $1/r$ for ranks $r=1,\dots,n$ are decreasing. By the rearrangement inequality, $\sum_i\pi_i w_{r_i}$
is maximised by pairing the largest $\pi$ with the largest weight. $\square$

**Corollary (the Bayes liquid).** Suppose $s_i/T$ is a calibrated log-likelihood, $\log P(q\mid c_i)$ up to a constant,
and $\varphi_i=\log P(c_i)$ is the log prior that a molecule like $c_i$ is the one in the vial. Then with $\lambda=0$
and $\beta=T$, the equilibrium is the posterior, and sorting by it is MRR-optimal (Proposition 3).

*Correction (10 December, found by the Buoyancy D0 registration).* I first wrote $\beta=1$. The equilibrium is
$p\propto\exp\big((s+\beta\varphi)/T\big)$, so the posterior $\exp(s/T+\varphi)$ needs $\beta=T$. The two agree only
when $T=1$.

This is the needle principle made exact:
- **the spectrum gives the likelihood, which is the look;**
- **the liquid gives the prior, which is the density;**
- **the barn settles to the posterior.**

The temperature $T$ is the calibration of B0. We already fit it (T_N = 1.0217 in the G+N work).

**The density test: before filling the barn, check that hay floats.** A liquid only helps if needles and straws differ in
density. For a candidate property $\varphi$, the diagnostic is computable without fitting a ranker: within each list,
compare $\varphi$ of the truth with $\varphi$ of the others. Report the within-list AUC
$$\mathrm{AUC}_\varphi=P(\varphi_{\text{truth}}>\varphi_{\text{decoy}}).$$
- $\mathrm{AUC}_\varphi=\tfrac12$ means the liquid is useless.
- Far from $\tfrac12$ means it separates.

The sign tells you whether the needle floats or sinks.

**The trap: the wrong liquid for this haystack.** The leading public notebooks use a "documentation prior": molecules
that are often written about are more likely. That is a good liquid for a haystack of well-known compounds. It may be
the **wrong** liquid for CASMI's hidden set, which the leaders themselves describe as rich in novel natural products,
molecules nobody has written about yet. There, the needle is *under*-documented, and a documentation prior pushes it
down.

**Conjecture B1.** On natural-product haystacks, the useful liquid is natural-product likeness or organism occurrence
(from LOTUS), not documentation count. The density test decides it: AUC on the Tier 0 Enveda set (unseen natural
products) against AUC on development.

### 1.4 The magnet

A magnet is a field that pulls on one property only. Let $m(c)\in\mathbb R^{10}$ be a candidate's element counts, and
$B(q)$ the composition predicted from the spectrum. The magnetic energy is $-\,B(q)\cdot m(c_i)$. Its log-scaled
version is **already one of B0's eight features** (element agreement). So the magnet exists, and what is new is the
liquid.

The magnet idea generalises, though: any property the network can predict from the spectrum (ring count, a functional
group, a biosynthetic class) is a field, and each field is one more term in $F$.

### 1.5 Displacement: what crowds do

$\lambda$ is not Bayes-grounded, and its sign is an empirical question:
- **Repulsion ($\lambda>0$)** lowers candidates that sit in crowds of look-alikes. Within a crowd, the most central
  member is pushed hardest. It favours distinctive candidates.
- **Attraction ($\lambda<0$)** lets a family that B0 likes as a whole lift itself up. Beyond $|\lambda|\rho(K)=T$,
  Proposition 1 can fail: the medium can **condense** onto one family, with several equilibria. This is the
  Curie–Weiss transition in a new place.

**Hypothesis B2 (either sign; the test decides).** At small $|\lambda|$, one sign of displacement improves MRR over
$\lambda=0$ on unseen natural products. My guess is attraction: B0 spreads its belief over isomer families, and the
truth's family is usually right even when the member is wrong. But I hold that guess loosely.

### 1.6 What would kill it

- **B1 dies** if no available property has a within-list AUC meaningfully away from ½ on the Enveda proxy.
- **B2 dies** if neither sign of $\lambda$ beats $\lambda=0$ in a registered paired comparison.
- **Either way:** buoyancy can only reorder a list. It cannot add a missing needle. Coverage (Tier A) and analog
  generation (§2.5) address that.

---

## 2. The mass-defect circle

### 2.1 Why not the Poincaré sphere itself

My first picture was to push molecules onto the Berger or Poincaré sphere and read where they land. Two facts stop it.
- **The Poincaré sphere is $S^3$ folded by the 120 rotations of the binary icosahedral group.** Embedding molecules there
  declares any two molecules related by one of those rotations *the same*. Molecules have no such symmetry. The space
  would erase exactly what we need to see.
- **It is three-dimensional,** and a molecule's fingerprint has thousands of independent coordinates. A projection that
  small mostly reflects the projection.

What I actually wanted was the **wrap-around** and the **ladder of notes**. Mass spectra already have a wrap-around.

### 2.2 The circle mass spectra live on

A measured mass has a whole part and a fractional part. Chemists noticed long ago (Kendrick 1963) that the fractional
part, rescaled to a chosen building block, is the informative one. For a building block $R$ with exact mass $M_R$ and
nominal mass $N_R$ (for CH₂, $M_R=14.01565$ and $N_R=14$), define the **Kendrick angle**
$$
\phi_R(m)=2\pi\cdot\operatorname{frac}\!\Big(m\,\frac{N_R}{M_R}\Big)\in S^1 .
$$

**Proposition 4 (the circle forgets the building block).** $\phi_R(m+kM_R)=\phi_R(m)$ for every integer $k$.

*Proof.* $(m+kM_R)N_R/M_R=mN_R/M_R+kN_R$, and $kN_R$ is an integer. $\square$

**Correction (10 December, found by the Circle D0 registration).** Proposition 4 is true but understates what the
circle forgets. The same computation shows $\phi_R(m+kP)=\phi_R(m)$ for the much finer period $P=M_R/N_R$ (for CH₂,
$P\approx1.00112$ Da), since $(m+kP)N_R/M_R=mN_R/M_R+k$. So the circle quotients the mass line by $P\mathbb Z$, which
contains $M_R\mathbb Z$ as the subgroup of index $N_R$. **It forgets nominal mass entirely, not only the homologous
series.** Any two masses differing by about a whole number of Daltons, with a matching defect, land on the same point.
"A molecule and its homologues are the same point" is true, but so are many unrelated pairs. Circle D0's alias test
demonstrates the loss.

So on this circle, a molecule and its homologues (one more CH₂, two more, …) are the **same point**. This is my compass
example, 350° beside 10°, inside the data: a representation chosen so that what chemistry treats as "the same series"
is the same, and the arithmetic stops being misleading.

**Proposition 5 (one building block at a time).** Let $R_1,R_2$ have masses with irrational ratio. Then every
continuous function of $m$ that is invariant under both $m\mapsto m+M_{R_1}$ and $m\mapsto m+M_{R_2}$ is constant.

*Proof.* The group $M_{R_1}\mathbb Z+M_{R_2}\mathbb Z$ is dense in $\mathbb R$ (Kronecker). A continuous function
constant on the orbits of a dense subgroup is constant. $\square$

This matters. **Mass alone can quotient out one kind of transformation, never two.** To be blind to methylation *and*
hydroxylation *and* glycosylation at once, I must leave the mass line and work with formulas (§2.5).

### 2.3 Rooms on the circle

A spectrum with peaks at masses $m_k$ and intensities $w_k$ becomes a measure on the circle,
$$\mu_q=\sum_kw_k\,\delta_{\phi_R(m_k)},$$
and a candidate becomes the measure $\nu_c$ of its fragment masses. The pool already stores those fragments. The rooms
of the circle are its Fourier modes:
$$\hat\mu(n)=\sum_kw_k\,e^{in\phi_R(m_k)},\qquad n\in\mathbb Z .$$
This is the same move I made on the Poincaré sphere: split the space into rooms where the symmetry acts simply, and
read the low ones.

**Proposition 6 (the low rooms are calibration-stable).** If every mass is measured with relative error at most
$\varepsilon$ (in ppm, $\varepsilon\cdot10^{-6}$), and masses are at most $m_{\max}$, then for every $n$
$$
\big|\hat\mu_{\text{measured}}(n)-\hat\mu_{\text{true}}(n)\big|\;\le\;2\pi\,|n|\,m_{\max}\,\varepsilon\,\frac{N_R}{M_R}\,\|w\|_1 .
$$

*Proof.*
- Each angle moves by at most $2\pi m_k\varepsilon N_R/M_R$.
- $|e^{ia}-e^{ib}|\le|a-b|$, so each term moves by at most $|n|$ times that, weighted by $w_k$.
- Sum over $k$. $\square$

*Numbers.* At $m_{\max}=1000$, $\varepsilon=5$ ppm and CH₂ ($N_R/M_R\approx0.9989$), the relative error is at most
about $0.031\,|n|$. Rooms up to $n\approx3$ move by under 10% of the total intensity; room 30 can move by nearly all
of it.

**Proposition 7 (an uncertainty principle).** On the circle, a room $n$ resolves defect differences of about $1/n$ of
a Dalton-cycle. Proposition 6 makes room $n$ reliable only while $2\pi n\,m\,\varepsilon\ll1$. So the smallest defect
difference reliably resolved at mass $m$ is of order $2\pi m\varepsilon$:
- at $m=1000$ and 5 ppm, about 0.03 Da;
- at $m=100$, about 0.003 Da.

*Reading.* This is not a new limit on the instrument: it is the ppm error expressed on the circle. But it says where
the circle helps: **light fragments, and coarse family structure in heavy ones.** That is a prediction, not a hope.

**Proposition 8 (the magnitudes do not care where the circle starts).** A constant mass shift $\Delta$ (an unknown
adduct, a hydrogen transfer, a systematic calibration offset) rotates every angle by the same $\psi=2\pi\,\Delta N_R/M_R$.
Then $\hat\mu(n)\mapsto e^{in\psi}\hat\mu(n)$, so the **power spectrum** $|\hat\mu(n)|^2$ is invariant.

*Proof.* Substitution. $\square$

This gives a match that does not need to know the shift:
$$
S(q,c)=\max_{\psi\in S^1}\;\sum_{|n|\le N}a_n\,\hat\mu_q(n)\,\overline{\hat\nu_c(n)}\,e^{in\psi},
$$
the peak of a smoothed circular cross-correlation. With $a_n=e^{-\sigma^2n^2/2}$, it is the overlap of the two measures
blurred by a wrapped Gaussian, a positive-definite kernel. The best $\psi$ is itself informative: it estimates the
shift.

### 2.4 The bridge to M5

M5 compared spectra by optimal transport along the mass line. On a circle, optimal transport has a closed form (Rabin,
Delon and Gousseau 2011):
$$
W_1(\mu,\nu)=\min_{c\in\mathbb R}\int_0^{1}\big|F_\mu(x)-F_\nu(x)-c\big|\,dx ,
$$
where $F$ is the cumulative distribution around the circle from a fixed origin. The minimum over $c$ is attained at a
median of $F_\mu-F_\nu$, so it costs one sort.

This is the geometry channel rebuilt in a representation that has already forgotten the homologous series, and that
is blind to constant offsets when the optimisation over rotations is added.

**Hypothesis C1.** Circular power-spectrum or $W_1$ features carry information B0's fragment-coverage feature does
not. Concretely, adding the shift-free circular match as a ninth feature improves MRR on the Tier 0 proxy, in a paired
registered test.

### 2.5 Two building blocks and more: the transformation lattice

Proposition 5 says the mass line can forget only one building block. The leaders' "class 3" molecules (novel natural
products, related to known ones by a hydroxylation, a methylation or a sugar) need several. The way out is to leave
the line.

- **The formula lattice.** A formula is a vector $f\in\mathbb Z^d$ of element counts (C, H, N, O, P, S, …). A
  biotransformation is a fixed vector $t$:
  - $+$O is $(0,0,0,1,\dots)$;
  - $+$CH₂ is $(1,2,0,0,\dots)$;
  - $+$C₆H₁₀O₅ (a hexose) is $(6,10,0,5,\dots)$;
  - and so on.
- **The quotient.** Let $L=\mathrm{span}_{\mathbb Z}\{t_1,\dots,t_r\}$. Two molecules related by any sequence of these
  transformations have formulas in the same coset of $L$. By the Smith normal form,
  $$\mathbb Z^d/L\;\cong\;\mathbb Z^{\,d-\operatorname{rank}L}\oplus\bigoplus_j\mathbb Z/e_j\mathbb Z,$$
  so the class of a formula is a short integer vector plus a finite remainder. It can be computed exactly.
- **Mass on the quotient.** Mass $\mu(f)=\sum_ef_eM_e$ is a homomorphism $\mathbb Z^d\to\mathbb R$. On the quotient it
  is defined only modulo $\mu(L)$, which by Proposition 5 is dense. So **mass cannot decide the class, and the formula
  must.** B0's encoder predicts element counts, and the precursor mass narrows the formula. Together they place the
  query in a coset.

**Conjecture C2 (analogs live in the same coset).** For the Tier 0 Enveda molecules, a useful fraction have a training
library molecule in the same coset of $L$, within a few transformation steps. The fraction is computable today without
any ranking, and it measures how much an analog channel could recover. If it is small, analog generation is not worth
building for this set. If it is large, the coset is where to look, and the candidates are generated by applying the
transformations to the coset's library members. This is what the leading notebooks do by mass shifts and modified
cosine (GNPS molecular networking, Watrous et al. 2012). The lattice says why it works and where it must fail: two
transformations with equal mass change are indistinguishable without the formula.

---

## 3. What is known, and what would be mine

- **Already known:**
  - Kendrick mass defect (Kendrick 1963) and its plotting use (Hughey et al. 2001; fractional-base variants by
    Fouquet and Sato);
  - optimal transport on the circle (Rabin, Delon and Gousseau 2011);
  - the positive semidefiniteness of the Tanimoto kernel (Gower 1971; Bouchard et al. 2013);
  - mean-field equilibria and the Curie–Weiss transition;
  - listwise ranking (for example ListNet, Cao et al. 2007);
  - documentation priors and biotransformation analogs, both in the current public notebooks.

  The citations above are from memory and must be checked before any version of this is posted.
- **What would be mine,** if the tests support it:
  - the needle principle as an exact statement: the liquid is the prior, and Proposition 3 says sorting by the
    posterior it produces is optimal;
  - the density test as a gate, before any liquid is used;
  - the warning that the fashionable liquid is wrong for novel natural products (Conjecture B1);
  - the room method on the mass-defect circle, with its stability bound, its uncertainty principle and its shift-free
    match;
  - the one-building-block theorem (Proposition 5) as the reason analogs need formulas, and the transformation lattice
    as the place they live.

## 4. Tests, to be registered after 14 December

None of these is registered. Each will be, with its gates, before any code.

| Test | Question | Data | Cost |
| --- | --- | --- | --- |
| **D0, the density test** | which properties $\varphi$ separate truth from decoys within lists (AUC and sign) | development and the Tier 0 proxy | minutes; no ranker fitted |
| **B1** | does the Bayes liquid ($\beta=1$, $\varphi$ = the best D0 property as a calibrated log prior) beat B0? | Tier 0 proxy, paired bootstrap | an hour |
| **B2** | does either sign of displacement beat $\lambda=0$ at small $|\lambda|$? | as B1 | an hour |
| **C1** | does the shift-free circular match add to B0? | as B1 | a day |
| **C2** | what fraction of Enveda truths have a library molecule in their coset of $L$, within $k$ steps? | training library and Enveda formulas | an hour; no ranking |

## 5. Why I like it

Both ideas come from the same place as everything else I do: the representation decides what the arithmetic can see.
On a compass, 350° and 10° are neighbours. On the Kendrick circle, a molecule and its homologue are the same point. In
the barn, the needle and the hay are told apart by a property no one was looking at. I find the needle by choosing the
medium, not by straining my eyes.

---

## 6. "She saw my chain, started relaxing .. now that what the fuck i call a chain reaction"

### Chain reactions: de-evolution and evolution

*The lyric is where this section started: a chain that makes something change state, and the change tells you what it
is. Added the same evening, after a literature search. Parked and unregistered, like the rest. The question: instead of
looking at a candidate, make it transform, and see whether the transformations it can undergo are the ones the data
shows.*

There are two directions, and they solve different problems:
- **de-evolution** (break the candidate apart) **ranks** the candidates we have;
- **evolution** (transform known molecules into new ones) **creates** candidates no catalog holds.

### 6.1 What is already known

- **Forward fragmentation simulation is the established way to score candidates against a spectrum:**
  - **Combinatorial bond cleavage:** MetFrag (Wolf et al. 2010; Ruttkies et al. 2016) and MAGMa (Ridder et al. 2012).
  - **CFM-ID** (Allen, Greiner and Wishart; Metabolomics 2014, arXiv 1312.0264) models fragmentation as a stochastic,
    homogeneous Markov process. Its **Combined-Energy** variant (CE-CFM) fits one model to spectra at 10, 20 and
    40 eV jointly. Later benchmarks find it works best when the prediction energy matches the measured one.
  - **Fragmentation trees** (SIRIUS; Böcker and Rasche 2008, then Dührkop and colleagues).
  - **Neural simulators:**
    - ICEBERG (Goldman, Li and Coley, arXiv 2304.13136; a 2025 version takes collision energy and polarity as inputs);
    - FraGNNet (arXiv 2404.02360);
    - MARASON.
    
    The leading CASMI public notebooks score candidates with an ICEBERG-type simulator.
- **Energy-resolved MS/MS:**
  - **Breakdown curves** (fragment intensity against collision energy) separate isomers that single spectra cannot,
    because each channel has its own threshold. Examples: diastereomers such as Thr and allo-Thr; stereoisomeric
    natural products (2009).
  - **An open problem:** that literature names as unsolved the **scaling of the collision-energy axis** across
    instruments, so breakdown curves are hard to compare between machines.
- **The physics underneath:**
  - survival-yield curves and RRKM kinetics (Wysocki et al. 1987; Vékey 1996; Knyazev and Stein 2010);
  - internal-energy distributions that are only roughly thermal.
- **Biotransformation prediction:** BioTransformer (Djoumbou-Feunang et al. 2019; 3.0 in 2022; a 4.0 preprint in
  2025) applies curated reaction rules, including multi-step sequences. GNPS molecular networking links spectra by
  known mass shifts.

**What I can add is not a better simulator.** Two things look new to me, and the reader should check that against the
breakdown-curve literature, where the qualitative idea (secondary fragments need more energy) is certainly familiar:
- **an onset-order statistic** that uses the *order* in which fragments switch on as the energy rises.
  It is invariant to the unknown energy scale, which is the open problem above.
  It still requires a detection threshold, and the positive-depth interpretation below does not hold generally.
- **a lattice-first evolution** that solves the arithmetic before touching the chemistry.

### 6.2 De-evolution: the fragmentation cascade as a Markov process

Model one candidate's fragmentation, as CFM-ID does, by a continuous-time Markov chain:
- the states are its fragments (the precursor $0$, and every fragment reachable by bond cleavages);
- a cleavage $e$ takes fragment $u$ to fragment $v$ at rate $k_e(E)$, depending on the collision energy $E$.

The fragments form a directed acyclic graph, since bonds only break. Order the states topologically. Then the
generator is $Q(E)=-D(E)+N(E)$:
- $D$ is diagonal (each fragment's total loss rate);
- $N$ is strictly lower-triangular (gains from parents).

After an effective reaction time $\tau$, the fragment populations are $x(E)=e^{\tau Q(E)}e_0$.

**Proposition 9 (the short-time expansion: depth sets the leading power of time).** Let $d(f)$ be the length of the
shortest cleavage path from the precursor to fragment $f$. As $\tau\|Q\|\to0$,
$$
x_f(E)=\frac{\tau^{\,d(f)}}{d(f)!}\sum_{\text{paths }0\to f\text{ of length }d(f)}\;\prod_{e\in\text{path}}k_e(E)\;+\;O\big(\tau^{\,d(f)+1}\big).
$$

*Proof.*
- **The expansion.** $e^{\tau Q}=\sum_{j\ge0}\tau^jQ^j/j!$.
- **The leading term.** Every term of $(Q^j)_{f0}$ is a product of $j$ matrix entries along a walk from $0$ to $f$.
  Steps through $N$ advance along the graph; steps through $-D$ stay in place. A walk with $j$ steps must contain at
  least $d(f)$ steps of $N$, so $(Q^j)_{f0}=0$ for $j<d(f)$. At $j=d(f)$, the only surviving walks use $N$ at every
  step, and these are exactly the shortest paths.
- **The remainder.** It collects $j>d(f)$. $\square$

**Corollary 1 (barriers add along a path).** Suppose each rate is Arrhenius-like in an effective temperature,
$k_e=A_e\exp(-B_e/\theta(E))$ with $B_e>0$, and $\theta$ depends on $E$ but not on the candidate. In the low-energy
regime, for the leading term $x_f^{\mathrm{lead}}$ of a fragment with a single shortest path,
$$
\frac{d\log x_f^{\mathrm{lead}}}{d(1/\theta)}=-\sum_{e\in\text{path}}B_e .
$$
Thus the leading term's apparent barrier is the sum along its path. It is at least the corresponding prefix-path
barrier, not necessarily the barrier on another branch. This assumes $\tau$ and the prefactors are independent of $\theta$.

*Proof.* Take logarithms of the leading term in Proposition 9 and differentiate. $\tau^{d}/d!$ and $\prod A_e$ do not
depend on $\theta$. $\square$

**Why θ is shared.** In a collision cell, the energy available per collision is the centre-of-mass energy
$E_{\mathrm{cm}}=E_{\mathrm{lab}}\,m_{\mathrm{gas}}/(m_{\mathrm{gas}}+M_{\mathrm{ion}})$. Within one query every
candidate has the same precursor mass $M_{\mathrm{ion}}$, by construction of the list. So whatever $\theta(E)$ is
(instrument, gas, pressure, a non-Boltzmann shape), **it is the same function for every candidate in the list.** That
is what makes a within-list comparison possible without knowing it.

**Proposition 10 (the onset order does not depend on the energy scale).** For an observed fragment mass $m$, measured
at energies $E_1<\dots<E_r$, define its **onset** $\varepsilon_m$ as the smallest $E_j$ at which its relative
intensity exceeds a fixed threshold $\eta$. If the instrument's true energy scale is $\tilde E=g(E)$ for any strictly
increasing $g$, the onset order of the peaks is unchanged. So is any rank statistic computed from it.

*Proof.* A strictly increasing $g$ preserves the order of the $E_j$, and the threshold acts on intensities, not on
energies. $\square$

**The consistency statistic.** For a candidate $c$, let $d_c(m)\in\{1,2,\infty\}$ be the minimal number of cleavages
after which $c$ has a fragment explaining $m$; `frag.py` already enumerates depths 1 and 2. Over the peaks that $c$
explains, define
$$
\Gamma(c)=\text{Kendall's }\tau_b\big(\{\varepsilon_m\},\{d_c(m)\}\big),
$$
together with the fraction of intensity left unexplained.

**Correction, 10 December: positive $\Gamma$ is not implied by Proposition 9 or Corollary 1.** Depth sets the leading
power of reaction time at fixed rates; barriers differ across branches. An exact CTMC counterexample has negative
$\Gamma$ for its correct graph, even with $\tau\|Q\|_1<0.02$. (Reproduced independently on the Mac with SciPy's matrix exponential: onsets 0.25, 0.5, 1 and 2,
Kendall $\tau_b=-0.2357$.) The single-path barrier-sum relation applies to the
leading term, not an exact finite-time slope. Proposition 10 preserves observed onset order under monotone energy
relabeling, but supplies no expected sign. The threshold $\eta$ also remains a choice. I therefore do not use positive
$\Gamma$ as a correctness requirement or penalize candidates on that assumed ordering. See the
[counterexample, controls and revised next step](FOLLOWUP-HYPOTHESIS-CHECKS.md#3-depth-does-not-impose-a-global-energy-onset-order).

**Caveats I know about.**
- **Depth is a proxy.** In `frag.py`, "depth" counts broken bonds, not reaction steps. A ring fragment needs two
  bonds broken in one step.
- **The expansion holds only at low energy.** At high energy, deep fragments can be depleted by their own losses. That
  is why the statistic uses onsets, the low-energy side, and never peak heights.
- **Real chemistry is messier than bond cleavage:** rearrangements, hydrogen transfers and competing channels all
  happen.
- **Stepped-energy rows** (one spectrum summed over several energies; several of the Enveda rows are like this) carry
  no ordering and are excluded.
- **Coverage, corrected for the exported Tier 0 package:** 124 of 250 queries have three or more distinct
  single-energy settings across conditions; 123 do within one adduct and ionization mode. Multi-energy rows are
  excluded. Instrument metadata is absent from this export, so even this does not certify comparable trajectories.
  See the [measured-input census](../../../research/hypothesis_checks_20261210/cached-input-audit.json).

**Hypothesis E1 (unvalidated conjecture, pending redesign after the counterexample).** On the Tier 0 Enveda molecules with at least three energies, the truth's $\Gamma$ exceeds the median
decoy's in a majority of queries. As a tenth feature, or as a buoyancy-style field (§1), it improves MRR over B0 in a
paired registered test.

It fails if $\Gamma$ of truths is indistinguishable from decoys (within-list AUC near ½), which is the density test of
§1.3 applied to $\Gamma$.

### 6.3 Evolution: solve the arithmetic before the chemistry

For a molecule that is in no catalog, the only way to rank it is to create it. Take a known library molecule $\ell$
with formula $f_\ell$, and a set of transformations with formula vectors $t_1,\dots,t_r$ (from the biotransformation
literature). The product of a sequence of transformations has formula
$$f_\ell+\sum_in_it_i,\qquad n_i\ge0 .$$

**Proposition 11 (the lattice prunes before the chemistry).** Given the query's formula class (or its precursor mass
$M_q$ with tolerance $\varepsilon$), the multisets $(n_1,\dots,n_r)$ with $\sum n_i\le k$ that can possibly lead from
$\ell$ to the query are exactly the non-negative integer solutions of:
- **(a)** $\sum_in_it_i=f_q-f_\ell$, if the query formula is known;
- **(b)** $\big|\sum_in_i\,\mu(t_i)-(M_q-\mu(f_\ell))\big|\le\varepsilon M_q$, if only its mass is.

There are at most $\binom{k+r}{r}$ of them. That is polynomial in $k$ for fixed $r$, against the exponential number
of structural sequences that applying the rules site by site would generate.

*Proof.*
- Formula and mass are additive over transformations, and the order of steps does not change the total.
- The number of multisets of size at most $k$ from $r$ types is $\binom{k+r}{r}$. $\square$

So I enumerate the cheap thing (which transformations, how many) first, and run the expensive structural rule
application only on the few multisets that survive.

**Proposition 12 (when two transformations cannot be told apart by mass).** Two multisets whose mass changes differ by
$\delta$ give products whose masses differ by $\delta$. At precursor mass $M$ and relative error $\varepsilon$ per
measurement, they are distinguishable by mass only if $\delta>2\varepsilon M$.

*Example.* $+$O against $+$CH₄ differ by $0.0364$ Da: separable at 5 ppm up to $M\approx3600$. $+$C₂H₂O against
$+$C₃H₆ differ by $0.0364$ Da as well. Their *formulas* still differ, which is why case (a) of Proposition 11, the
lattice, is stronger than (b), the mass.

*Proof.* Each measured mass lies within $\varepsilon M$ of its true value. The two intervals are disjoint exactly when
$\delta>2\varepsilon M$. $\square$

**Hypothesis E2** (it extends Conjecture C2). For the 250 Enveda molecules:
- **(i) The count:** a useful fraction of truths (I will name the threshold in the registration) are reachable from a
  training-library molecule by at most $k=2$ transformations from a fixed rule set. This needs no ranking.
- **(ii) The ranking:** among the products generated for each query, the truth ranks well under B0 plus $\Gamma$.

If (i) is small, analog generation is not worth building for this set, and I stop there.

### 6.4 How the pieces fit

- **The pipeline:**
  - **Evolution** proposes candidates the catalogs lack (§6.3);
  - **the barn** sets their prior density (§1);
  - **de-evolution** checks that each candidate breaks apart in the order the energy movie shows (§6.2);
  - **the circle** compares fragment patterns without knowing the offset (§2).
- **The common thread.** Every step exploits a property of the object that a single snapshot of the spectrum does not
  show: how often it occurs, what it can become, and in what order it falls apart.

**Tests added to §4 (unregistered):**

| Test | Question | Cost |
| --- | --- | --- |
| **E1** | onset-order consistency $\Gamma$: AUC of truth against decoys, then a paired MRR test as a feature | hours, using `frag.py` depths |
| **E2-i** | the fraction of Enveda truths reachable in at most 2 transformations from the library | an hour, lattice only |
| **E2-ii** | ranking of generated analogs | days |

*References to check before posting:* the CFM-ID journal date (2014 versus 2015); the exact ICEBERG versions; the
2009 stereoisomer breakdown-curve paper's authors. These are from search results, not yet read in full.
