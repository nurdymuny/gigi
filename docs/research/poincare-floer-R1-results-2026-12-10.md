# 73/15: the rho invariant of the Poincaré sphere, read off its vibrations

Bee Rosa Davis · 10 December 2026 · Results of R1, scored against
[`poincare-floer-R1-rho-prereg-2026-12-10.md`](poincare-floer-R1-rho-prereg-2026-12-10.md) (361e5be3), which was
committed before any R1 code. Code: `research/poincare-floer-20261210/r1_rho.py` (da6304cf, plus the fix noted
below). Receipt: `r1_rho.json`.

**Status of the gates** (updated the same day, after F2 scored: its count is exactly 1, in the orientation opposite
to Fintushel–Stern's).
- R1-a, R1-b and R1-c: **passed**.
- R1-d: **failed as registered**.
- **R1 therefore fails as a whole, as registered, on the numerical cross-check alone.** The exact value, and its
  agreement with Auckly and with my own spectral flow, stand.

## The result

$$\eta(K_\theta)=-\tfrac{361}{60},\qquad \eta(K_\alpha)=-\tfrac{23}{20},\qquad
\boxed{\rho(\alpha)=\eta(K_\alpha)-\eta(K_\theta)=\tfrac{73}{15}}$$

This is exact: a rational number, computed symbolically, with nothing approximated. It equals the value Auckly
published in 1997 (arXiv:math/9712222):
> "ρ_Σ(2,3,5)(α) = 28/15 + 3 = 73/15."

He obtained it by a different route: a flat cobordism, the G-signature theorem, and fixed-point contributions on the
base orbifold. He never lists an eigenvalue.

## What the number is

Every way a field on the Poincaré sphere can vibrate has a pitch, positive or negative. The eta invariant measures
how lopsided the infinitely many pitches are. It is a sum of $\pm1$ over the whole spectrum, made finite by analytic
continuation. The rho invariant compares that lopsidedness at the flat connection $\alpha$ with the empty field
$\theta$. It is a topological invariant: it does not change when the metric changes.

## How it was computed

1. **The rooms.** Symmetry splits the vibrations into finite rooms labelled $j$ (Peter–Weyl). On the Poincaré sphere
   only the rooms with icosahedral invariants survive: $0,12,20,24,30,\dots$, with multiplicities $m_j$ given by the
   Molien series $(1+t^{30})/((1-t^{12})(1-t^{20}))$.
2. **Exact notes in each room.** Writing $S(k)$ for one untwisted copy of room $k$:
   - $S(0)=\{0,-2,-2,-2\}$;
   - $S(k)=\{\pm\sqrt{k(k+2)}\ (k+1\ \text{each}),\ -(k+2)\ (k+3),\ +k\ (k-1)\}$ for $k\ge1$.

   At $\theta$, room $j$ is three copies of $S(j)$. At $\alpha$ the covariant derivative is the tensor representation
   spin-$j/2\otimes$spin-1, so **room $j$ at α is exactly the untwisted rooms $j+2$, $j$ and $j-2$**. Every one of
   these closed forms was checked against the numerical operator of F2 in every room $j\le120$ (gate R1-a: largest
   deviation $4\times10^{-12}$).
3. **The sum.**
   - The $\pm\sqrt{k(k+2)}$ pairs cancel.
   - What is left in each room is a few integers with polynomial multiplicities.
   - $m_j$ repeats with period 60 and grows linearly, so the sum over rooms splits into 60 residue classes. Each is a
     finite combination of Hurwitz zeta functions, continued to $s=0$ by $\zeta(-k,a)=-B_{k+1}(a)/(k+1)$.
   - Everything is in exact rational arithmetic.

**Where the invariant lives.** Since room $j$ at $\alpha$ is rooms $j\pm2$ and $j$ at $\theta$, the rho invariant is
the untwisted eta pieces weighted by a **second difference of the Molien multiplicities**, $m_{k-2}+m_{k+2}-2m_k$,
plus the contribution of room 0. The topology enters only through how the icosahedral invariants are spread across
the rooms. That mechanism is visible here and invisible in an index formula.

## The gates

| gate | requirement | outcome |
| --- | --- | --- |
| R1-a | closed-form room spectra equal F2's operator, every $j\le120$, to $10^{-10}$ | **passed**: $4.4\times10^{-12}$ at $\theta$, $3.9\times10^{-12}$ at $\alpha$ |
| R1-b | $\rho$ equals Auckly's Lemma 1 applied to my own numbers: $2(\mathrm{SF}_{F2}-8\cdot\tfrac1{120})+3$ | **passed**: F2 counted 1, so the prediction is $73/15$ |
| R1-c | $\rho=\pm73/15$, the sign set by F2's orientation | **passed**: $+73/15$, Auckly's orientation |
| R1-d | two smooth-cutoff estimates agree with the exact value to $10^{-6}$ | **failed**: exponential $4.8666546$ (off by $1.2\times10^{-5}$), Gaussian $4.8666657$ (off by $1.0\times10^{-6}$) |

**About R1-d.** Both cutoff sums move steadily toward $73/15$ as the cutoff shrinks:
- exponential: $4.8618\to4.8655\to4.8664\to4.8666$;
- Gaussian: $4.8764\to4.8691\to4.8673\to4.8668$.

The registered extrapolation, a cubic through four cutoffs from $0.02$ to $0.0025$ with the sum taken to room 6,000,
did not reach $10^{-6}$. The tolerance was mine and too tight for that design, or the design too coarse for the
tolerance. It stays failed. It is a check on the method of extrapolation, not on the exact value, which needs no
extrapolation. A finer cross-check would need smaller cutoffs and rooms well beyond 6,000, registered separately if
done.

**One fix, disclosed.** The first run computed the exact value and R1-a, then crashed in the cutoff step: its
multiplicity table stopped at room 840 while the cutoff sum runs to 6,000. The fix extended the table, and nothing
else changed. It was committed before the rerun. The rerun reproduced the same exact value.

## What it means

- **Two roads, one fraction.** A 1997 topological argument and a room-by-room spectral sum agree on an exact rational
  number. Unlike a grading mod 8, an exact fraction is not something one lands on by chance.
- **What is validated:**
  - the operator and its conventions, as the topologists use them;
  - the identification of $\alpha$ with the fundamental flat connection;
  - the room machinery as a way to read exact topological invariants, not only stability bounds.
- **What is not claimed.**
  - The value is not new.
  - Nothing here concerns $\beta$ yet.
  - The numerical cross-check failed its registered tolerance, so R1 fails as a whole as registered.

## What it opens

- **The other spherical space forms.** Binary tetrahedral and octahedral quotients, lens spaces and prism manifolds
  each have a Molien series. The same computation gives their rho invariants as exact fractions.
- **β.** Auckly's Lemma 1 ties $\rho(\beta)$ to the $\alpha\to\beta$ spectral flow (F3) and the CS values. With a
  closed form for $\beta$ (hypothesis H1), the same exact computation becomes an independent check on F3.
- **A sharper cross-check, if wanted:** smaller cutoffs, larger rooms, and an extrapolation that models the known
  asymptotic terms. It would be registered before running.

## Prior work

- **Auckly (1997)** computed the value by the APS formula and the G-signature theorem.
- **Degeratu (2008)** related eta invariants on $S^{2n-1}/\Gamma$ to Molien series, for the Dirac operator.
- **Gilkey (1984)**, as cited by others, computed eta invariants of twisted signature operators on spherical space
  forms.

R1 belongs to that family of ideas. What is particular here is the operator (the twisted odd signature operator of
Floer theory), the room identity at the Maurer–Cartan connection, and an exact evaluation registered before it ran.
