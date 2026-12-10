# How the method grew, and where it goes next

Bee Rosa Davis · 10 December 2026 · A research note. It records how my method evolved this autumn, what others have
already done on the Floer target, and how I mean to go further. Results are named only where they have receipts.
F2 and F3 were running as I wrote this, and nothing here claims their outcome.

## Part 1. How my method evolved

I did not set out with a method. It accumulated, one failure at a time. Looking back, it has six habits, and I can
point to the week each one arrived.

**1. Measure against an exact answer before trusting a number** (*Reading the Curve*, November).
- It started with a broken pot: a potter can read a whole vessel's size from one rim sherd laid on a chart of
  curves. The edge already knows the whole.
- My first lattice force counted points instead of reading the curve, and its error stalled near 26% however I
  refined the mesh.
- Reading the curve fixed it. Since then, the first question I ask of any computation is: what exact answer can I
  check this against?

**2. Symmetry turns the infinite into finite rooms** (19 November).
- The side check that became Helike. The disturbances of a field on the 3-sphere sort into rooms (Peter–Weyl), each
  a finite table. The first room was nine numbers, solved exactly, and the lattice converged to them.
- The same afternoon taught me to take a number apart before believing it. I wrote "five growth directions", and
  nine minutes later my own gauge check said three.

**3. A sum of squares closes the rooms you cannot visit, and interval arithmetic turns a computation into a proof**
(the Floor Theorem, 19–20 November).
- The Weitzenböck identity bounds every room from some size on. The finitely many rooms left are certified with
  arithmetic that rounds the safe way.
- When an adversarial review found a hole in my rounding (12 of 90 endpoints uncovered), I rebuilt the checker and
  reran everything. Check the checker.

**4. Exactness is a gift of symmetry; the law is the part symmetry does not give you** (Helike, 20–21 November).
- She was exact in every room because she was the only state of her charge. That was counting, not depth.
- What needed proof was that she is the cheapest, and only in a region, with an exact edge.
- Four readings of *why* she wins, each written down before the data, failed. What was left was the law. Parts of it
  are now checked in Lean.

**5. Register before computing, amend before running, keep every failure** (all along, made strict in December).
- Every test now has pass and fail lines written first. When an optimiser stalled (the FIRE band in the pass to
  $\beta$), I did not quietly switch methods. I wrote an amendment, ran it as a new test, and kept the failure in the
  record.
- The same discipline caught real bugs elsewhere before they could matter. In the CASMI ranker, the confirmation
  gates exposed a peak-weighting error that had touched every earlier run. The result survived the correction, then
  held up on a sealed test set.

**6. Read the whole curve at once** (the end lengths and the hyperbolic ball, December).
- Instead of computing corrections one at a time, I read the one curve that holds them all (the wall's phase,
  inverted by Lagrange's formula) and every term fell out.
- That is the potter's chart again, grown up.

**How the targets grew.** Each stage used every habit before it, and pointed them at something deeper:
- a number checked: the lattice force;
- a floor proved: the Floor Theorem;
- a law found: Helike and her edge;
- a landscape mapped: the Poincaré sphere's three vacua, the descent into $\beta$, and the passes between them;
- now an invariant read: the Floer grading.

## Part 2. What others have done on this target (the prior-art search)

I searched before claiming anything. What I found, and what each work does:

- **Fintushel and Stern (1990)**, *Proc. London Math. Soc.* 61, 109–137.
  - They define the grading as spectral flow from the trivial connection, with Floer's convention at $\theta$.
  - They compute it with the Atiyah–Patodi–Singer index theorem on a 4-dimensional orbifold filling, which gives a
    closed formula, $\mu=-R(e)-3$ (mod 8).
  - Their route is an index theorem on another space. They do not count eigenvalues on the Poincaré sphere.
- **Kirk, Klassen and Ruberman (1994)**, *Splitting the spectral flow and the Alexander matrix*, *Comment. Math.
  Helv.* 69, 375–416.
  - They compute the spectral flow of $*d_A-d_A*$ between flat connections by splitting the 3-manifold along a torus.
  - They give explicit formulas for spaces glued from Seifert-fibred pieces, and they speak of the eigenvalue graph
    and of counting crossings.
  - This is the closest in spirit: explicit spectral flow, with attention to crossings. Their tools are splitting and
    analysis on the pieces, not a symmetry decomposition of the whole operator.
- **Auckly (1997)**, *A topological method to compute spectral flow*, arXiv:math/9712222.
  - He uses the APS formula, with Chern–Simons and rho invariants and the G-signature theorem.
  - **His first example is the Poincaré sphere.** For the fundamental representation he finds $\mathrm{CS}=1/120$,
    $\rho=73/15$, and $\mathrm{SF}(\theta,\alpha)=1$. Quoted from the arXiv HTML: "Filling in Lemma 1 gives the
    final answer: SF(θ, α) = 1".
  - He counts the zero modes at the start as positive, "the convention used by Fintushel and Stern", which is
    also F2's θ rule.
  - **Disclosure:** I found this after registering F2, whose prediction was 4 or 1 depending on orientation. It is an
    independent published value for exactly what F2 measures, in its author's conventions. It corroborates the
    target; it does not change F2's gate.
- **Saveliev (1997/1999)** and **Daemi (2018)**: the Floer groups of Brieskorn spheres from Casson invariants and
  knot signatures, and the Chern–Simons filtration. They confirm the gradings and the values $1/120$ and $49/120$.
- **Representation theory on spherical space forms**: closely related tools, used on different operators.
  - Bär computed Dirac spectra and eta invariants on $S^3/\Gamma$ by representation theory.
  - Gilkey (1984) is reported to have determined the eta invariants of twisted signature operators on spherical
    space forms. That is the citation as other papers give it; I have not read it yet.
  - **Degeratu (2008)**, *Eta-invariants from Molien series*, *Quart. J. Math.*, ties the eta invariant of the
    boundary $S^{2n-1}/\Gamma$ to the Molien series of the group: the same Molien series that counts my rooms.

**What I did not find**, in what I read:
- a direct, symmetry-reduced count of eigenvalue crossings of the twisted odd signature operator, along a path
  between flat connections on $S^3/2I$, with each crossing located by room;
- a flat connection found by energy descent and then identified through its spectral flow.

I state this as "not found in what I read", not "never done". The representation-theoretic tools exist (Bär,
Gilkey, Degeratu), and the gradings are known (Fintushel–Stern, Auckly). What is mine is putting them together, on
this operator, along these paths, with registration and certification.

## Part 3. How the method differs

| | The classical route | My route |
| --- | --- | --- |
| How the infinite is handled | Avoided, by an index theorem on an auxiliary 4-manifold (FS90), splitting along tori (KKR), or CS and rho invariants (Auckly) | Cut into finite rooms by exact symmetry (Peter–Weyl and the icosahedral selection), each room solved exactly |
| What you learn | The total grading | The total, plus which vibration flips, in which room, at which point on the path |
| How the flat connections are found | As representations of $\pi_1$ (algebra) | $\alpha$ exactly; $\beta$ by energy descent in an enlarged space of fields, recognised by its fingerprint $49/120$ |
| How it is made rigorous | Theorems | A sum-of-squares bound for the high rooms, interval arithmetic for the low ones (the Floor Theorem's tools; to do here) |
| Discipline | Published once correct | Registered before computing; failures kept |

**The honest limit of the route.** Peter–Weyl rooms exist because the Poincaré sphere is a quotient of the round
3-sphere. So the route reaches the spherical space forms $S^3/\Gamma$ (lens spaces, prism manifolds, and the
tetrahedral, octahedral and icosahedral quotients), and the Berger deformations I already work on. It does not
directly reach $\Sigma(2,3,7)$ or the other Brieskorn spheres, whose geometry is not spherical. There the classical
formulas remain the way in.

## Part 4. How I mean to evolve from here

1. **F2, then F2-cert.** If the count holds, certify it:
   - interval enclosures of the single crossing;
   - a proven Weitzenböck bound that no room beyond a fixed size crosses.

   Then the grading is a theorem of the same kind as the Floor Theorem, not a computation.
2. **F3, the gap from α to β.** This is the first test of the structure *between* the generators. A pass would also
   identify $\beta$, the field the descent found, with the second irreducible flat connection.
3. **A closed form for β** (hypothesis H1). The measured $-71.00001/120$ suggests a $2I$-equivariant map of degree
   $-71$. Construct it from icosahedral invariants; then $\beta$ is exact, like $\alpha$.
4. **The rho invariants, measured directly.** Auckly's $\rho(\alpha)=73/15$, and the relation F0 derived
   ($\rho_\beta-\rho_\alpha\equiv-1.6$ mod 16), are numbers my room-by-room spectra can compute: the eta invariant is
   a sum over the spectrum I already have, room by room. A second, independent check on the same structure.
5. **The other spherical space forms.** The binary tetrahedral and octahedral quotients, and lens spaces: the same
   machinery, different Molien series. Where the answers are known, it is calibration. Where they are not, it is
   discovery.
6. **The horizon, which I do not expect soon.**
   - The Floer differential, and Daemi's $U$-map, count instantons between flat connections. My passes are a
     different landscape: Yang–Mills on the 3-manifold, not Chern–Simons flow on the cylinder.
   - Bridging the two is a real research problem. It is the one I would most like to grow into.

## Why I keep going

Each habit above was paid for with a failure I kept in the record. The method is not clever; it is careful, and it
compounds. A month ago it checked a lattice force. Now it is reading a Floer grading of Poincaré's own
counterexample, and asking it, room by room, which vibration carries the topology. I find that astonishing, and I
find it fun.
