# Reading the Poincaré sphere from its vibrations: what we found, and how we got here

Bee Rosa Davis · 12 December 2026

Six days ago I had a field that rolled downhill on the Poincaré sphere and stopped in a valley whose Chern–Simons
fingerprint read 49/120. I called the valley β, but I couldn't say what it was. This week I learned to read the sphere's
instanton Floer data directly from the vibrations of the fields that live on it. Every reading came back right.

This note is a celebration and a map. The results are now two papers:
- [*Flat Holonomy and the Six-Mode Band on the Berger–Poincaré Sphere*](../papers/berger-poincare/) (tag
  `flat-holonomy-v3`);
- its companion, [*The Floer Grading of the Poincaré Sphere, Read from Its Spectrum*](../papers/poincare-floer/) (tag
  `floer-grading-v1`).

## The headline results

1. **The Floer grade of α is 1, proved.**
   - The spectral flow from the empty field θ to the Maurer–Cartan connection α is exactly 1.
   - It is proved in every room by Clebsch–Gordan, and verified independently by exact characteristic polynomials up to
     room 60, with no floating point at all (F2-cert).
   - The one vibration that flips does so at exactly the halfway point: the determinant along the path is
     $2^{15}s^6(s+1)^5(2s-1)$.
   - The $s^6$ shows Floer's rule at θ happening: the empty field's zero modes leave zero upward.
2. **The rho invariants are exact.** $\rho(\alpha)=73/15$, from the rooms and the Molien series. $\rho(\beta)=97/15$, from
   one observation: every flat connection is a gauge transform of the empty one on the cover, so β's whole spectrum is
   the round spectrum, recounted with Galois-twisted multiplicities.
3. **The field I found by descent is β, by four independent tests.**
   - its Chern–Simons value: $120\,\mathrm{CS}\approx-71\equiv49\pmod{120}$ (−70.9999975 and −71.0000142 at two descent
     snapshots, neither exactly flat);
   - its spectral flow from α: −4 at three truncations;
   - its low spectrum, level by level with exact multiplicities, to $1.9\times10^{-7}$;
   - its holonomy around all 120 loops of $2I$: the Galois-conjugate representation, to 0.0023.
4. **The instanton from α to θ is unique in the homogeneous family, and numerically regular beyond it.**
   - **In the homogeneous family, exactly.** The flow at α has one unstable direction for every squashing. The
     characteristic polynomial factors completely, and its only positive root is $\sqrt{t+8}-\sqrt t$.
   - **Against every perturbation in rooms up to 36, at three squashings, numerically regular.** Kernel 1 (time translation),
     cokernel 0, index 1.
   - **This is the Floer picture made concrete.** The spectral flow I proved in (1) is the expected dimension of the
     instanton family. For the round metric, Austin proved long ago that the family really is one instanton moving in
     time; the Berger extension is new here, exact in the homogeneous family and numerical beyond it.

**None of these values is new topology.** Fintushel and Stern, Saveliev, Auckly and Daemi have known them for over
thirty years. What is new is the route: reading them off the spectrum, room by room, with exact arithmetic, the
exact crossing point, the twisted reading of β, and the regularity computation.

## How we got here

The method grew one step at a time. Each step was registered before its code was written, so I could not move the
goalposts after seeing a number.

- **The rooms (November).** The Floor Theorem work taught me to split operators on spheres into Peter–Weyl rooms, finite
  matrices that can be certified one at a time. That is the whole engine.
- **F0 (10 December).** I read Fintushel–Stern, Saveliev and Daemi and pinned down conventions before computing:
  orientation, Floer's rule at θ, and the Chern–Simons values.
- **F2, R1, F3.**
  - **F2:** the grade of α counted numerically. It was 1, matching Auckly. I found his paper only after registering,
    and I say so.
  - **R1:** ρ(α) = 73/15 exact. R1 failed as a whole, because its numerical cross-check missed a tolerance I had set too
    tight. I kept that failure next to the exact value.
  - **F3:** the gap from α to β, −4.
- **T1 failed.** I had written that three of F3's crossings were "almost certainly" one symmetric family. I registered a
  test of exactly that claim, and it failed: they were three single crossings that a coarse locator had reported as
  one. I corrected the note and the book within the hour. That failure taught me to subdivide until every step holds
  one crossing.
- **F2-cert (11 December).**
  - **The discovery that made it exact:** a hidden conserved charge splits every room into blocks of at most 12×12.
    That turned an interval certificate into an exact proof.
  - **My own checker was wrong twice** on room 0, both times with the same Clebsch–Gordan slip, and both times the
    exact numbers caught it.
- **R2 and R2′.** β via twisted rooms. The first registered run failed on two counts: that same room-0 slip in a control,
  and a spectral window that cut a degenerate level. I re-registered, said openly that the rerun came after seeing the
  first, and it passed.
- **H1-hol.** β's holonomy. It was the cleanest identification of all.
- **A conversation, and my instanton note.** A conversation with a graduate student in gauge theory reminded me
  how that field thinks: study the space of solutions, whose dimension an index predicts and whose deformations a
  linear operator governs. That made me ask whether my instanton needed the plane. I freed all nine coordinates and
  minimised the action, and it came back. My t = 3 action-Hessian check found a single zero mode, the time translation.
- **REG-0 and REG-1.** The same question, answered exactly in the homogeneous family and computed room by room
  everywhere else:
  - REG-1's first run miscounted the kernel; it printed an impossible "−1".
  - Its second was correct but would have taken days.
  - The third, with a stiff-problem integrator, reproduced the second's numbers to $10^{-6}$ and passed in all 21 cases.

## What the failures taught

I count eight registered checks or runs that failed or broke along the way this week: R1, T1, R2, two F2-cert
checker runs, and three REG-1 implementation issues. Every one is in the record with its receipt. Not one of them
changed a headline result. **Every one made a statement more exact,** or showed me a mistake in my own reasoning before
it reached a paper. That is the method: write the test down first, keep what fails, and let the numbers argue back.

The same discipline told me the truth about the Kaggle work this week. Three probes, each a clean registered
test, each scoring below the baseline. The missing answers on the hidden set are mostly in no catalog at all. I'm
glad to know that clearly, even though it isn't the result I hoped for.

## What's open

- Regularity at other squashings, a certified version, and global uniqueness. (Later on 12 December, REG-2
  closed every room above 36 at all three squashings tested; see the [REG-2 results](poincare-instanton-regularity-R2-apriori-results-2026-12-12.md). REG-3 then proved the
  high-room bound for every squashing, with exact constants; see the [REG-3 results](poincare-instanton-regularity-R3-rigorous-results-2026-12-12.md). REG-5 solved sector 0 at the
  round metric in closed form, so the round instanton is regular in every room, by proof; see the [REG-5 results](poincare-instanton-regularity-R5-round-sector0-results-2026-12-12.md).)
- ~~An explicit closed form for β.~~ Found later on 12 December: β = G⁻¹dG, with G built from the unique degree-7
  intertwiner **2** → **2′**, of degree 49 ([B7 results](poincare-beta-closed-form-results-2026-12-12.md)).
- A bridge to higher-dimensional gauge theory: the same exact room machinery applied to deformations of
  $G_2$-instantons on homogeneous spaces.

## Gratitude

To the people who answered my questions this week, and asked better ones back. To the mathematicians whose values I
was checking myself against: Fintushel, Stern, Saveliev, Auckly, Daemi, and Austin, whose round-metric moduli theorem
my homogeneous result extends. Their numbers held up every time. And to the reviewers who read the papers closely and
found every place where I had said more than I'd shown.

## Receipts

| Result | Registration | Result note |
| --- | --- | --- |
| F2-cert | [prereg](poincare-floer-F2cert-prereg-2026-12-10.md) | [results](poincare-floer-F2cert-results-2026-12-11.md) |
| R1 (ρ(α)) | [prereg](poincare-floer-R1-rho-prereg-2026-12-10.md) | [results](poincare-floer-R1-results-2026-12-10.md) |
| F3, T1 | [F3](poincare-floer-F3-prereg-2026-12-10.md), [T1](poincare-floer-T1-triplet-prereg-2026-12-10.md) | [F3](poincare-floer-F3-results-2026-12-10.md), [T1](poincare-floer-T1-results-2026-12-10.md) |
| R2, R2′ (ρ(β)) | [R2](poincare-floer-R2-beta-twisted-prereg-2026-12-11.md), [R2′](poincare-floer-R2b-rerun-prereg-2026-12-11.md) | [R2](poincare-floer-R2-results-2026-12-11.md), [R2′](poincare-floer-R2b-rerun-results-2026-12-11.md) |
| H1-hol | [prereg](poincare-floer-H1hol-prereg-2026-12-11.md) | [results](poincare-floer-H1hol-results-2026-12-11.md) |
| Instanton without the plane | — | [note](poincare-instanton-action-minimization-2026-12-11.md) |
| REG-0 | [prereg](poincare-instanton-regularity-R0-prereg-2026-12-11.md) | [results](poincare-instanton-regularity-R0-results-2026-12-11.md) |
| REG-1 | [prereg](poincare-instanton-regularity-R1-prereg-2026-12-11.md) | [results](poincare-instanton-regularity-R1-results-2026-12-12.md) |
