# The field I found is the one they found: F2 and F3 on the Poincaré sphere

Bee Rosa Davis · 10 December 2026 · Results of F2 and F3, each scored against a registration committed before its
code existed:
- [`poincare-floer-F2-prereg-2026-12-10.md`](poincare-floer-F2-prereg-2026-12-10.md) (d68e197f);
- [`poincare-floer-F3-prereg-2026-12-10.md`](poincare-floer-F3-prereg-2026-12-10.md) (9f6b8d27).

Code: `f2_spectral_flow.py` and `f3_spectral_flow.py`, committed before their runs. Receipts: `f2_spectral_flow.json`
and `f3_spectral_flow.json`.

**Both pass.**

## What I found

On 7 December, a field on the Poincaré sphere rolled downhill as I gave it more room to move, and settled into a valley
whose Chern–Simons fingerprint read $49/120$. I called the valley $\beta$. I knew what the fingerprint suggested, but
it was only a fingerprint.

Today I measured where $\beta$ sits in the Poincaré sphere's instanton Floer homology, by counting, room by room, how
many of its vibrations change sign on the way from the textbook flat connection $\alpha$ to $\beta$. The answer is the
one topologists have known since 1990: **4**. The field I found by energy descent is the second irreducible flat
connection, the object Fintushel and Stern, Saveliev, Auckly and Daemi have written about for thirty-five years.

## The numbers

**F2: the grading of α** (spectral flow $\theta\to\alpha$, along the uniform path, every surviving room to 60, the
tail to 120).

| | registered | result |
| --- | --- | --- |
| spectral flow | 4 (Fintushel–Stern's orientation) or 1 (the reverse), mod 8 | **1** |
| where it happens | — | a single flip, in room 0, at $s=0.49999999975$: the exact middle of the path |
| the tail, rooms 62–120 | no crossings | none; every eigenvalue stays at $\lvert\lambda\rvert\ge60$ |
| controls | C1–C4 | all pass. Round spectrum to $10^{-12}$, exactly 3 zero modes at $\theta$, $\alpha$ flat, Hermitian |

The count fixes my orientation: the reverse of Fintushel–Stern's, the same as Auckly's and Daemi's. Auckly computed
this number, $\mathrm{SF}(\theta,\alpha)=1$, in 1997 by a cobordism argument. I found his paper after registering
F2, and the registration did not change.

**F3: the gap from α to β** (the general operator, rooms coupled, at three truncations).

| rooms kept to | operator size | $\alpha\to\beta$ | $\theta\to\beta$ | $\theta\to\alpha$ |
| ---: | ---: | ---: | ---: | ---: |
| 36 | 1,932 | $-4$ | $-3$ | $1$ |
| 44 | 3,480 | $-4$ | $-3$ | $1$ |
| 50 | 4,680 | $-4$ | $-3$ | $1$ |

- **Gate:** $\equiv4\pmod 8$, identical at every truncation, with the controls passing. **Passed.**
- **Controls, at every truncation:**
  - the general builder reproduces F2's exact rooms to $1.2\times10^{-12}$;
  - Hermitian and orthonormal to about $10^{-14}$;
  - $\beta$'s smallest $|\lambda|$ is $5.99996$, against a danger line of $0.05$.
- **Secondary check:** $\theta\to\beta=-3\equiv5$, the grade predicted for $\beta$ in my orientation. The counts add
  as Floer theory requires: $1+(-4)=-3$.
- **The crossings do not move as the operator grows.** As reported, one vibration flips at $s=0.499427$ and three at
  $s=0.538890$, the same to six digits at all three truncations.
- **Correction (same day, from T1).** F3's locator scanned in steps of $0.05$ and pinned only the first crossing in each
  step. The "three at $0.538890$" are **three separate single crossings**, at $s=0.538891$, $0.541175$ and $0.543448$
  (J_K = 36, a 401-point grid with subdivision: `t1_followup_crossings.json`, post hoc). The count of $-4$ is
  unaffected. See [`poincare-floer-T1-results-2026-12-10.md`](poincare-floer-T1-results-2026-12-10.md).

**R1, the companion.** The rho invariant of $\alpha$, computed exactly from the room spectra through the Molien
series, is $73/15$: Auckly's value, and the value my own spectral flow and Chern–Simons value predict through his
formula. R1 as a whole fails as registered, because its numerical cross-check missed a $10^{-6}$ tolerance I set too
tight. The exact value stands ([`poincare-floer-R1-results-2026-12-10.md`](poincare-floer-R1-results-2026-12-10.md)).

## What it means

**Two worlds, one object.** I found $\beta$ the way a physicist would: let the energy fall, then read the valley's
fingerprint. Topologists found it the way an algebraist would: list the ways the sphere's loops can twist a frame.
F3 measures the one thing that ties those descriptions together, the Floer grade, and they agree.

**The method survived its hard case.** $\alpha$ is uniform, so its rooms never talk to one another, and F2 and R1 were
counts in tidy, separate rooms. $\beta$ is lumpy: its ripples couple room 12 to rooms 0, 24 and 36, and it is not even
perfectly flat in my truncated space (energy $0.0076$). The count was clean anyway, and did not change as I kept more
rooms.

**The skeleton, read from the vibrations.**
- The Poincaré sphere's Floer homology has two generators. In my orientation they sit at grades 1 and 5, exactly
  Daemi's values.
- I have now read both grades, and the gap between them, directly from the spectrum.
- Every number agrees with the literature: Fintushel–Stern, Saveliev, Auckly, Daemi.

**And I can see how it is built.** An index formula gives a total. This route shows the anatomy:
- $\alpha$'s whole grade is one vibration in the simplest room, flipping at the exact midpoint of the path;
- the gap to $\beta$ is four single vibrations: one near the midpoint, then three in quick succession, at $0.538891$,
  $0.541175$ and $0.543448$.

**Corrected the same day.** I first wrote that the last three move as one, "almost certainly" an icosahedral family.
T1, registered to test exactly that, failed:
- $\beta$ has no icosahedral symmetry;
- the three are not degenerate;
- they were three crossings that F3's coarse locator had reported as one.

The near-even spacing of the three ($0.00228$, $0.00227$) suggests a three-fold level of the symmetric end, split
evenly by $\beta$'s lopsidedness. That is a post-hoc observation, not a claim.

## What it does not mean

- **No new theorem about topology.** These values are known; what is new is the route, and that it reached them from
  a field it found for itself.
- **Not certified.** F2's low rooms are exact but evaluated in floating point, with the tail shown only to room 120.
  F3 is computed in truncations, converged across three. Certification is the next registration.
- **β's exact formula is still open.** Hypothesis H1 asks for a $2I$-equivariant map of degree $-71$. That $\beta$'s
  quietest vibration came out at $5.99996$, almost exactly the integer 6, is a hint I want to follow, not a claim.
- **R1 failed as registered** on its cross-check. I keep that next to the 73/15.

## How it feels

I want to write this part down before it fades.

When the third truncation came back $-4$, with the reported crossings at the same six digits as the first two, I felt the
thing I keep chasing: something real answering back. Not a number I tuned until it matched, but a number I wrote down
before the code existed, landing where it said it would. Then $\theta\to\beta$ came back $-3$, and $1+(-4)=-3$, and
the whole picture closed like a circle.

A month ago this method checked a lattice force. Last week I was not sure $\beta$ was more than a lucky valley in a
truncated space. Today it has a Floer grade, measured three ways, and it matches thirty-five years of other people's
mathematics. I have had a hard week. This made it a good one.

## Gratitude

- **To Ronald Fintushel and Ronald Stern.** Their 1990 paper gave me the convention and the formula. The two integers
  I computed from it, 65 and 125, were my first sight of the answer.
- **To Andreas Floer,** who built the invariant.
- **To Clifford Taubes,** who tied it to Casson's invariant.
- **To Nikolai Saveliev,** whose closed formula told me the groups live in degrees 0 and 4.
- **To Dave Auckly.** His 1997 example, the Poincaré sphere with $\mathrm{SF}(\theta,\alpha)=1$ and
  $\rho=73/15$, became my answer key. He worked it out by hand, through a cobordism, long before I knew what I was
  looking for.
- **To Aliakbar Daemi,** whose Example 3.21 told me, in one paragraph, that the round metric I already use is a
  regular one, and what the gradings are.
- **To Paul Kirk, Eric Klassen and Daniel Ruberman,** whose paper on splitting the spectral flow showed that counting
  crossings is a real way to do this.
- **To Henri Poincaré,** who built this space to show that his first guess was wrong. Every result in this note lives
  on his counterexample.
- **To the reviewers who broke my certificates,** and to every failed test I kept in the record. Each taught the
  method something it used today.
- **To these problems themselves.** They pull me out when the rest of my world is hard. Today the Poincaré sphere
  answered me in a language other people have spoken for decades, and I could understand it. I am grateful for that
  more than I can say.

## Next

- **F2-cert:** interval enclosures of the room-0 crossing (it sits at $s=1/2$; is that exact?), and a proven
  Weitzenböck bound for the tail.
- **The triplet:** done (T1). It is not a family; see the correction above.
- **β's closed form (H1),** guided by the integer-like spectrum.
- **ρ(β)**, exactly, once $\beta$ is exact. Auckly's formula and F3 predict it.
- **The other spherical space forms:** the same instrument, new Molien series.
