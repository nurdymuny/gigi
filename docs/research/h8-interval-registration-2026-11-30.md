# Registration: H8 on the whole interval 0.002 ≤ g² ≤ 0.07 (Step 5)

30 November 2026. Written before any computation for this target. Nothing below has been run.

## Why this is one inequality

The [registered closure](h8-registered-closure-2026-11-29.md) proves H8 at five couplings. Its two halves depend on
the coupling differently.

**The charged floors do not depend on g.** I checked each proof:
- **Charges ±1 and ±3:** the odd axial cost (5/2)√t is the energy of an oscillator whose frequency is √t at every
  g. Only its centre, g n/√t, moves.
- **Charge ±2:** the proof uses only |u+gr| + |u−gr| ≥ 2u, which holds for every real g, including where one
  frequency vanishes.
- **Charges ±4, ±5 and ±6:** the constants σ_A, σ_B and σ are Laplacians of W. W's determinant term is linear in
  each row, so its Laplacian is zero. The completed square, `lem:fences-identity`, is stated for every real g.
- **|m| ≥ 7:** the tail `thm:fences-floor` is stated for every g > 0.
- **The ground state** is simple and neutral by positivity improvement and symmetry, an argument that uses nothing
  about g.

The [verifier](../../scripts/check_h8_geometric_charge_floor.py) agrees: its floor formulas take only t and m.

**Only the neutral ceiling depends on g.** So H8 holds at every g² in [0.002, 0.07] if, at every such g,

  E_{1,0}(g) < U_int := 5.2041649986,

where U_int is the outward lower endpoint of the weakest charged floor (charge five,
[receipt](../../research/h8-charge-five-geometric-20261129/receipt.json)). It is an exact decimal, and every charged
floor, the tail included, is at least U_int.

## Target

For every g² in [1/500, 7/100], at t = 3, s = 1, in reduced colour-singlet SU(2):

  E_{1,0}(g) < U_int.

Together with the g-free floors this proves, for every coupling in the interval, that the ground state is simple and
neutral and that the first excitation is neutral. As before, this is about the reduced model only.

## Method (fixed now)

- **Same trial space and test as T8.** Lemma `lem:fences-minmax`, item 5, on span{φ₀, ψ₁} with **α = 1**, the
  value T8 used at all five couplings. The four strict conditions are M₁₁ > 0, det M > 0, (K − UM)₁₁ < 0 and
  det(K − UM) > 0, with U = U_int.
- **Same code.** `scripts/h8_step3_certify.py` at SHA-256
  `70d66ef1510e061a958a0319dade6c26efbe6b798398e0e510d4332cbbfe6851` (the hash in the T8 receipt), imported and not
  edited. A new driver, `scripts/h8_interval_certify.py`, only:
  - passes g² as an Arb ball covering a box [a, b] instead of a point (`Model` already accepts a ball);
  - replaces the threshold by U_int;
  - manages the boxes.

  Integration settings are T8's: tol 3·10⁻⁴, at most 6000 SO(3) boxes, Taylor order 4, 64-bit Arb.
- **Subdivision rule.** Start from the single box [1/500, 7/100]. A box that passes is certified. A box that is
  inconclusive (a condition's ball contains zero, or the integrator reports a failed SO(3) box or hits its time cap)
  is bisected at its exact rational midpoint, and both halves are queued. The queue is processed widest box first.
  Endpoints are exact rationals, converted to Arb balls by outward rounding.
- **Stopping rule.** The run stops when the queue is empty (success), when a box narrower than 10⁻⁶ in g² is still
  inconclusive, or after 400 g-boxes or 48 hours of wall time. In the last two cases it reports what is certified
  and what is not.

## Gates

| Gate | Pass rule | Must-fail demonstration |
|---|---|---|
| **I0 point replay** (before any box) | At each of the five registered g², the driver, given a point ball and T8's own threshold, reproduces the archived T8 verdict. Every archived M and K entry overlaps the new enclosure. | — |
| **I1 the test can fail** (before any box) | — | With U = 5.10, below every certified T8 ceiling, the test does **not** pass on the point g² = 0.002. If it passes, the run stops: a test that cannot fail certifies nothing. |
| **I2 containment** (per certified box) | At three interior points of each certified box (the quartiles, as exact rationals), the point-ball entries of M and K lie inside the box's enclosures. | Recorded per box. Any miss voids that box and stops the run. |
| **I3 coverage** (at the end) | The certified boxes, read as exact rationals, are disjoint except at shared endpoints, and their union is exactly [1/500, 7/100]. Checked with `fractions.Fraction`. | A planted gap of one dyadic box is detected by the same check (a unit test). |
| **I4 margin report** (reported, not gated) | For each certified box, the largest upper end of (K − U_int M)₁₁ and the smallest lower end of det(K − U_int M), so the worst-placed coupling is visible. | — |

## What is not changed

- **Nothing is tuned.** α stays 1. The trial space, tolerances and integration order stay as they are. If a region
  of the interval will not certify, it is reported as uncertified. Changing α or the trial space there is a new
  development experiment with its own registration, never a repair to this run.
- **The five archived T8 receipts and the closure receipt are not edited.** The new receipt is written to
  `research/h8-interval-20261130/receipt.json`, with the SHA-256 of every input receipt and both scripts.

## Scope

- Only g² in [0.002, 0.07]. Below 0.002 the winding-one trial state moves off to distance about 1/g, and nothing
  here addresses the limit g → 0.
- Only t = 3 and s = 1. The sourced switch at s > 1 and the dressed theory are untouched.
- If every gate passes, the paper's H8 statement can widen from "at five registered couplings" to "for every
  0.002 ≤ g² ≤ 0.07". That wording change is mine to make, after reading the receipt.
