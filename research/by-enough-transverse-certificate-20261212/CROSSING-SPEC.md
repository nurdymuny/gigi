# What survives the split: one protected crossing, one avoided crossing (registration)

Frozen 12 December 2026, before any code for this step. It builds on the certified coupling and the half-turn check in
this directory.

## Claims

The split (3/2+e, 3/2−e) at t = 3, j = 4, on the gauge-orthogonal slice, keeps the half-turn S about axis 1 as an exact
symmetry for every e (SYMMETRY-RESULTS.md). S swaps the twist lines t₋₄ and t₊₄ and fixes the rival r up to a sign σ.

1. **One combination crosses the rival exactly.** The twist combination of half-turn parity −σ is in a different
   symmetry class from the rival for every e. So the rival branch and that branch cannot repel, at any order. Since
   they cross transversally at e = 0, they still cross at small e ≠ 0: the handoff survives as a genuine crossing.
2. **The other combination avoids the rival.** The parity-σ combination and the rival form, at second order, the block
   [[δ(x) + d_t e², κe²], [κ̄e², d_r e²]], with |κ| = √2|c₊| (certified). Its minimum gap over x is 2|κ|e² at leading
   order.
3. **There is no e³ correction.** The quarter-turn T about axis 0 (frame, colour, spin) sends B(x, e) to B(x, −e) and
   acts trivially on the cluster. So the effective problem is even in e, and the correction to the gap is O(e⁴).
4. **The crossing point shifts.** It moves by Δx ≈ −(d_t − d_r)e²/(λ_H′ − λ_R′) at x_S, from certified diagonal shifts.

## Gates

- **Q1 (quarter-turn, exact sympy):** T is unitary, with T B₀ T* = B₀, T B₁ T* = −B₁ and T B₂ T* = B₂, and its matrix
  entries on the cluster coordinates (charges −4, 0, +4) are exactly 1 (so i^q = 1).
- **Q2 (rival parity):** σ = ⟨r, S r⟩, enclosed in ball arithmetic on the pinned bracket; it must exclude 0 and equal
  ±1.
- **Q3 (certified diagonal shifts):** d_t = C₂[t, t] and d_r = C₂[r, r], 160-bit outward balls on the single pinned
  bracket, using only intermediate charges ±2 (charge ±6 does not occur). By S, d_t is the same for both lines (I check
  both).
- **Q4 (floating point):** for e ∈ {0.02, 0.01, 0.005}, scan x near x_S and track the three eigenvalues of the
  compressed Hessian nearest the tie, labelled by S-parity.
  - (a) The −σ twist branch and the rival branch cross: their difference changes sign.
  - (b) The minimum over x of the σ-pair gap, divided by e², agrees with 2|κ| (the certified pair norm, doubled), with a
    relative deviation that shrinks like e² as e halves.
  - (c) The σ-pair's closest approach sits at the predicted shift Δx to relative error 10%.

## Prediction and pass rule

I predict every gate passes. **The step passes** if Q1–Q3 pass and Q4(a)–(c) hold. Q1–Q3 are proved or certified;
Q4 is floating point, and the leading-order statements 2 and 4 remain asymptotic. A rigorous bound at finite e still
needs remainder control. Claim 1 (the protected crossing) is a symmetry argument plus transversality at e = 0, and is
stated for small e only.
