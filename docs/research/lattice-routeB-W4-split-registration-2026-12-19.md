# W4, split: truncation and rounding in the level-0 mass (registration)

Bee Rosa Davis · 19 December 2026 · Route B, variant (c), s = 0

**Status.** Registered before computing. Nothing below has been run. The run waits for my review of this registration.
Existing receipts, W4's registered verdict and the published papers are not changed by it.

## Why

W4 was the untwisted control of the step 2 registration
([`lattice-routeB-L1-crime-registration-2026-12-17.md`](lattice-routeB-L1-crime-registration-2026-12-17.md)): at s = 0
the scheme is untwisted Whitney with zero curvature, so it differs from the exact forms only by quadrature, and the gate
was a certified max_t μ_t ≤ 10⁻⁶ on levels 0 and 1. It was not met
([results](lattice-routeB-L1-crime-results-2026-12-17.md)):
- **Level 0:** the mass error was certified in [4.475·10⁻⁶, 4.493·10⁻⁶].
- **Level 1:** the certified upper bound, 2.138·10⁻⁶, was limited by the enclosures' resolution, with lower bound 0.
  The floating value was 1.3·10⁻⁷.

After the referee report I attributed the level-0 error to the degree-7 rule's truncation, which the exact-arithmetic
rule shares, and not to binary64. *When the Lattice Earns the Spectrum* says, correctly, that I had not separately
enclosed the truncation and binary64 contributions. The [quadrature note](lattice-routeB-V2w-quadrature-2026-12-19.md)
now gives me what that needs: certified enclosures of the ideal rule, and an exact reference for the one-form mass with
a certified tail.

## The question

**Q1.** At level 0, how much of W4's mass error is the ideal rule's truncation, and how much is the pinned rule's
departure from the ideal rule? Each part is to be enclosed.

**Q2.** At level 1, is the ideal rule's mass truncation below W4's 10⁻⁶ threshold, with an enclosure fine enough to
decide it?

## Definitions, matching W4

At s = 0 every transport is the identity, so the scheme's local mass block is the scalar 6×6 block of
`routeB_m2c.metric_masses` tensored with the 3×3 identity. W4's μ_t is therefore set by the scalar pencil. For each cell
t I use three scalar blocks:
- **L_t:** the exact local mass;
- **M_t^ideal:** the ideal 1536-point rule, in exact arithmetic;
- **M_t^pin:** the pinned binary64 nodes and weights, applied exactly to the exact geometry. This is the object whose
  error W4 certified.

From these:
- **The truncation:** μ_t^T = max |λ − 1| over the generalized eigenvalues λ of (M_t^ideal, L_t).
- **The departure:** μ_t^R = ‖L_t^{−1/2}(M_t^pin − M_t^ideal)L_t^{−1/2}‖₂.

By Weyl's inequality W4's μ_t lies within μ_t^R of μ_t^T, and the same holds for the maxima over cells.

## Method

1. **Geometry.**
   - Level-0 cells are the 600 cells of the 600-cell, built exactly as 4-cliques of its edge graph.
   - Vertices come from the exact construction in ℚ(√5) (as in `incidence_exact.py`), enclosed in Arb balls at
     128 bits.
   - Level-1 cells come from the construction, with their tetrahedron list fingerprinted (SHA-256) at run time. The
     statements concern the fingerprinted lists. Identity with the unrecorded lists behind W4's receipts is not claimed.
2. **The exact reference L_t.**
   - Write each one-form mass integrand as P/(1 − q), as in Section 4 of the quadrature note.
   - Integrate Σ_{j≤N} P q^j exactly against the Dirichlet moments.
   - Add the certified tail (Σ_α|P_α|/6)·ρ^{N+1}/(1 − ρ), with ρ = 3h²/8.
   - Choose N so that the tail is at most 10⁻¹⁴ times the block's smallest eigenvalue.
3. **M_t^ideal:** the prototype's 128-bit ideal-rule enclosures, applied to P/(1 − q) in Arb.
4. **M_t^pin:** `routeB_m2c.symmetric_rule(4)` in the route-B environment (NumPy 1.26.4, SciPy 1.15.3).
   - Its nodes and weights are converted exactly to dyadic rationals, then applied in Arb.
   - The rule bytes are fingerprinted at run time.
5. **Pencil bounds.**
   - **μ_t^T, upper:** verified inertia of μL ∓ (M − L), as in step 2.
   - **μ_t^T, lower:** a certified Rayleigh quotient at a computed eigenvector.
   - **μ_t^R:** an upper bound through a certified bound on the smallest eigenvalue of L_t.
   - A cell that does not close is reported as unresolved. Nothing is substituted for it.
6. **Level 1 by symmetry.**
   - Use one representative per orbit of the exact 2I × 2I action certified at `cedd755a`. Exact congruence makes the
     pencils congruent, so μ^T is constant on an orbit.
   - The run first re-verifies, exactly and with that check's own routines, that the action permutes the fingerprinted
     list. It does not rely on the earlier check having seen the same list.
   - As a check, 100 further cells drawn with a fixed seed must agree with their representatives within the
     enclosure widths.
7. **Arithmetic:** python-flint 0.9.0 at 128 bits, raised by 32 bits per step if a gate is unresolved, up to 256.
   Run time is capped at six hours.

## Predictions (scored)

| Item | Prediction |
| --- | --- |
| P1, level 0 truncation | max_t μ_t^T is enclosed with width at most 10⁻⁹, inside [4.475·10⁻⁶ − 10⁻¹², 4.493·10⁻⁶ + 10⁻¹²] |
| P2, level 0 departure | max_t μ_t^R ≤ 10⁻¹² |
| P3, level 1 truncation | max_t μ_t^T is enclosed inside [1.0·10⁻⁷, 2.0·10⁻⁷], so below 10⁻⁶ |

**Reported, not scored.** D1, the leading term: the share of level 0's μ^T carried by the rule's exact error on the
first omitted polynomial terms, P₂q³ + P₄q², of the quadrature note's expansion. This is the leading coefficient the
published paper says I had not isolated.

## Controls (must pass before P1–P3 are read)

| Control | Requirement |
| --- | --- |
| C1, exactness | the same pipeline gives ideal-rule errors for M₂ and I that enclose 0 on every level-0 cell (Corollary 1 of the quadrature note) |
| C2, flat metric | with G = Γ the one-form mass integrand is a degree-2 polynomial, so μ^T must enclose 0 |
| C3, truncation is visible | the degree-5 rule of the same construction (three points per direction) gives a level-0 μ^T whose enclosure lies strictly above the degree-7 enclosure |
| C4, the old reference | L_t overlaps step 2's reference enclosure entrywise on every level-0 cell, recomputed with `routeB_L1_crime.py`'s own reference routine |
| C5, fingerprints | SHA-256 of the level-0 and level-1 tetrahedron lists and of the pinned rule bytes are recorded in the receipt |

## What each outcome means

- **P1 and P2 met:** W4's level-0 miss is the ideal rule's truncation, enclosed, and the pinned rule's departure adds at
  most the P2 bound. The sentence in the published paper can then be replaced in its next version. Whether it is, is
  my call.
- **P1 not met:** the step 2 reference or this pipeline is wrong somewhere. I investigate before any claim; W4's interval
  stays as recorded.
- **P2 not met:** the pinned floats matter at a level my clarification denied, and the results note is corrected.
- **P3:** met, or not, it is recorded as stated. Level 1 is resolved for the fingerprinted list only.
- **In every case W4's registered verdict stays "not met".** This registration splits and resolves its numbers. It does
  not re-score it.

## Scope

s = 0 only, levels 0 and 1, the one-form mass. No spectra, no V2w, no twisted transports, no change to any existing
receipt. The code, receipt and log will go to `research/routeB-quadrature-20261219/w4-split/`, with a results note
after the run.
