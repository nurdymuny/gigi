# What the nine papers have in common, and what to do next

29 November 2026. A reflection, not a result. Everything below that is not cited to a proved statement is labelled as a
conjecture or an opinion.

## Why I wrote this

In thirteen days, from 17 to 29 November, I wrote or revised nine papers. Several of them are posted, and the last,
*The Six Shapes of the Small Room*, went out today (doi:10.5281/zenodo.24658553). Discoveries kept coming, and I wanted
to know why before choosing the next push. There were two options: keep squeezing Yang–Mills, or stop and look for the
pattern. To decide, I had each paper read on its own terms, then compared the readings through three lenses:
mathematical structure, method, and the open frontier. Then a skeptic checked every proposed pattern against the
papers themselves. This note keeps what survived.

## The nine papers in one map

| Group | Paper | What it does |
|---|---|---|
| Reading curvature | *Reading the Curve, Not Counting the Points* (two-ring PG) | The 26% Whitney force floor comes from how curvature is read, not from the data. A two-ring constrained least-squares reading gives a consistent, stable force, also for SU(2) on Berger metrics. |
| | *Three Ways Across a Turn* | Chord, arc and tangent measure one turn and miss in fixed 1:2 proportions; a 2:1 blend cancels the leading error. |
| The classical floor | *The Floor Theorem* (v3.3) | The twist (Helike) is an exact eigenvector of the Yang–Mills Hessian at the Berger field in every sector, and certified to be the floor for t ∈ [2.75, 10]. |
| | *By Enough, But Not Too Much* | Follows the twist across a two-parameter family. It is the floor on a window that is bounded on both sides. |
| The quantum small room | *Helike as a Probe* (report) | Takes the twist into a quantum SU(2) model: interval-certified bounds and a conditional ordering. |
| | *The Six Shapes of the Small Room* | The reduced potential is ½\|∇W\|² with W the Chern–Simons functional. From it: the six modes, the path and its instanton, the origin splitting, the unique switch, the neutral handoff, the fences. |
| The programme | *The Lowest Note* | My framework for the mass gap, stated as conjecture: topology organizes routes, geometry prices them, quantum dynamics sets the lowest note. It replaces my withdrawn proof. |
| Outside Yang–Mills | *The Davis Manifold*, 2nd ed. | Geometry-first detection with compositional error budgets. It cites the Berger floor as a structural instance. |
| | *The Lift Unification*, 2nd ed. | Six probability tools mislead for one geometric reason, the Lift ratio. The C = 1 edge is where the more probable hypothesis changes hands. |

An honest count comes first. The five Yang–Mills papers share one register, and several apparent repetitions are one
result stated twice. The two-ring gap theorem is the Floor Theorem's. *By Enough* Theorem 7.1 is Floor v3 Theorem 7.3.
*The Lowest Note* restates T1 and T4 of *Six Shapes*. The only independent repetition is between the classical
Hessian papers (Floor, *By Enough*) and the quantum small room (probe, *Six Shapes*). So "it keeps happening" is
partly one thing seen from several sides.

## The moves that recur, and what survived

**1. Energy as half the squared gradient of Chern–Simons (supported; the core is classical).** Every symmetry-reduced
piece I used has this form: each Peter–Weyl sector's second variation, the circle family, and the j = 0 room. The
second variation is curl² plus a flux term, which is the familiar Bourguignon–Lawson form (*By Enough* Lemma 4.1 says so).
In the room, V = ½|∇W|² (*Six Shapes* T1). At a flat point Hess V = (Hess W)², so one functional gives, in closed form:
- the frequencies, as the |Hess W| eigenvalues;
- the Morse index, the competitor being the one downhill direction;
- the zero-point offset between wells, ω_C;
- the tunnelling action, the Chern–Simons step, attained by a self-dual line (8π²/g² for every t).

This is why the same few numbers keep appearing. The limit matters just as much. The **dressed** slow potential is
*not* a squared gradient. The probe's Corollary p4cor:minus2 proves the two flat wells differ by ω_C after fast
dressing, and no ½|∇W_eff|² + const with both wells critical can do that. What survives dressing is only the gauge
balance of the totals.

**2. Floor = sum of squares + a constant (supported as a move; two different identities).** One is the classical
Bochner–Weitzenböck form in U(su(2)): Floor Lemma 5.1 and *By Enough* Lemma 2.2. The other is the quantum Witten
factorization, which works because ΔW is constant: *Six Shapes* thm:floor and *The Lowest Note* Statement 17. They
rhyme, but they are not one theorem.

**3. Isolation makes things exact; different charges cross exactly (theorem in every instance).** A field that sits
alone in its symmetry block is an exact eigenvector, and levels in different charge sectors do not couple, so they
cross exactly. This is true in every case I cite: Floor Lemma 6.5, *By Enough* Propositions 3.1 and 5.1–5.2, the probe's
Proposition V.1, and the unique switch of *Six Shapes*. Being annihilated by a lowering operator does **not** make a
state the floor. On the squashed meron the twist is the floor of no sector (Floor, "Symmetry does not make the floor").

**4. Reading the geometric object, not sampled values (partly supported).** Holonomy and curvature read from loops
recur in the two-ring register and in the probe's re-gauge test. The chord/arc identity (Three Ways; the Davis Manifold
distortion) is real but elementary, and it is not holonomy.

**What did not survive.** These are worth writing down so I don't fall for them again:
- **"The floor is a helicity eigenstate."** *By Enough* contradicts it. At t = 10–20 the twist is not the smallest
  curl² value in sector 0, yet it is the floor; and it loses the floor while still minimizing the flux.
- **The j(j+2) ladder as a unifier.** It is one fact about SU(2) representations, and the floor law's j(j+2) appears
  only at t = 3.
- **"Equal charges always hand off by tunnelling."** There is one instance: two different wells in the reduced model.
  Inside one well, same-charge levels couple polynomially, not exponentially.
- **"The lowest note changes carrier in exactly two ways in every room."** That overreaches.
- **Lift and Davis Manifold links to the floor.** Both papers say themselves that these are resemblances of form.

## What the method contributed

The method lens found practices that I think are the real reason discoveries kept coming:
- **Statuses never stronger than their source.** Every result has one status, never stronger than what it rests on.
- **Register before computing**, with known answers, controls and planted mutants checked first.
- **Failures are kept and re-read** to find the quantity that decides.
- **Make the object sit alone** before trying to compute it.
- **Split the infinite from the finite.** Certify the finite part with interval arithmetic and bound the infinite tail
  in closed form.
- **Adversarial review**, line by line, with Lean where it applies.
- **Receipts**: every number can be replayed.

One descriptive observation held up when checked: the errors this corpus caught were mostly *labels that crossed a seam
between claim strengths*, not wrong calculations. A quasimode was read as an eigenvalue, and a path maximum was called
a sphaleron. Two seams are still visible:
- **Lift v2.** Line 534 says the Double Cover Principle identifies the factor of 2 as the covering degree, while line 462
  calls that question open. A separate check also suggests the 2 belongs to the six-sided die: a(n−a+1) = 2n forces n = 6.
- **Two READMEs** (Six Shapes, the probe) lag their papers.

My opinion, which the evidence window is too short to prove: the yield came from finding structure that makes one
object sit alone. Numerics certified it; they rarely discovered it.

## The frontier, sorted by what could reach it

- **One reusable piece unlocks several finite items.** These items all need the same missing piece, a *certified lower
  bound on the next eigenvalue in a symmetry sector* (Lehmann–Goerisch with a homotopy, plus an exterior confinement
  bound):
  - H1 (S_C, stage R2);
  - the charges 1–6 at the registered couplings;
  - the remaining sector floors.
  The tightest case may close analytically first: at |m| = 6 the barrier is 5.023 against the ceiling 5.122, a gap of
  only about 0.10.
- **Needs a new idea:** H2b, the fast-mode kinetic dressing, which decides the physical ordering. The superpotential
  toolkit does not reach it as it stands (see move 1).
- **The full theory (H3, H4′, H6, H7):** unchanged. Nothing this week moved them.
- **Other domains** (my parked idea: power grids, plasma, guidance, circuits). Nothing yet is precise enough to test.
  The power-grid ring is circulant, which is classical. The idea stays parked unless the next check passes.

## The principle that survives, and the check that decides it

**Conjecture (the Chern–Simons square law across truncations).** At the undressed level, every symmetry-reduced
truncation of the Berger-room theory inherits E = ½|∇CS|². One functional then gives the frequencies, the index, the
offsets and the tunnelling action. Each listed instance is a proved identity. That is both its strength and its
weakness, because the checks one would naturally propose for it are forced and cannot fail.

**The one check that can fail.** Ask whether the O(g²) dressing at the unsourced winding-one well can be absorbed into
a renormalized W:
1. With the existing heat-trace code, compute the gradient and Hessian of ½E₀^fast(2gq) at q_MC in the directions the
   circle symmetry allows. That gives seven numbers: two gradient components, and five Hessian entries (three in the
   charge-0 block, one in charge ±1, one in charge ±2).
2. Ask whether the most general symmetric correction δW = ½δω₁‖q₁‖² + ½δω_⊥(‖q₂‖² + ‖q₃‖²) − δg·det q, with three
   parameters, reproduces all seven.

There are seven numbers and three parameters, so the check can fail. Either outcome tells me something:
- **Pass:** the Morse, offset and Bogomolny toolkit carries over to the *potential* half of H2b. That is a concrete
  route into the physics, and the signal to keep squeezing Yang–Mills in this style.
- **Fail:** the Chern–Simons organization stops at the undressed model. Then the right next push is the reusable
  certification piece above, and the cross-domain idea stays parked.

The check cannot settle the physical ordering, because the kinetic O(g²) term stays uncomputed either way.

## What I take from this

The avalanche was real, but it was mostly one mountain. A single structure, the Chern–Simons square law with
isolation by symmetry, was read in many rooms by a method that would not let a claim run ahead of its proof. The
pattern is genuine and classical at its core. Whether it is the tip of something larger is exactly what the dressing
check can decide, cheaply, with code I already have. So my plan:
1. Run the dressing check (the decision point).
2. Then, whichever way it goes, build the certified sector lower bound, which pays off in several places.
3. Fix the two visible seams (Lift v2, the READMEs) at the next versions.

The full readings, the three lens reports and the skeptic's verdicts that this note rests on are in
`synthesis-2026-11-29/readings-and-verdicts.json`.

## Addendum (same day): the dressing check

I ran the check, registered beforehand (`dressing-check-registration-2026-11-29.md`). Both runs are INCONCLUSIVE by
the registered rule, and the reason matters more than the verdict. The derivatives of the one-loop *potential* at a
classical solution depend on the gauge fixing. The scheme gate exposed this directly: off the classical solution, the
log coefficient does not follow the energy density. So "can the dressing be absorbed into a renormalized W" has no
gauge-invariant answer for the potential alone. The invariant question is about the O(g²) frequency shifts, which need
the kinetic dressing, H2b.

That changes the plan above. The fork is not "cheap check first". Either take on H2b, the kinetic O(g²) term, which is
now known to be required for any dressed statement, or build the certified sector lower bound, which pays off in
several places without it. The cross-domain idea stays parked.
