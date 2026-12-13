# A rigorous finite-e bound on the avoided gap (registration)

Frozen 12 December 2026, before any code for this step. It builds on CROSSING-RESULTS.md.

## Claim

There are explicit e₀ > 0, a window W of x containing the pinned root x_S, and η > 0 such that, for every 0 < |e| ≤ e₀,
the following hold.
- **(i) Exactly two eigenvalues near the twist value.** For every x ∈ W, the half-turn-even part of the compressed
  Hessian has exactly two eigenvalues μ₁ < μ₂ with |μ − λ_H(x)| ≤ m₀.
- **(ii) A lower bound everywhere in the window.** μ₂ − μ₁ ≥ (2|κ| − η e²) e² for every x ∈ W.
- **(iii) An upper bound somewhere in the window.** min over x ∈ W of (μ₂ − μ₁) ≤ (2|κ| + η e²) e².

Here 2|κ| is the certified pair norm, doubled. So the avoided gap is 2|κ|e² + O(e⁴), with an explicit O(e⁴).

## Method

1. **Exact half-turn-even sector.** S is a signed permutation in the charge basis (checked: entries ±1). Its even
   subspace V₊ has the exact basis e_i (where S e_i = e_i), or (e_i + s e_j)/√2 on two-element orbits. Restrict
   B₀, B₁, B₂ and D to V₊ exactly, keeping only even charges. Odd charges decouple exactly.
2. **x-dependent cluster frame.** P(x) = {t₊, r(x)}. Here t₊ is the exact twist coordinate of V₊. r(x) is the chart
   vector of the charge-0 part of V₊: the pivot coordinate is 1, the other rows of B₀(x) r(x) = 0 are solved, and r(x)
   is normalised by its field part. R is the set of the remaining coordinates. In T(x) = [P(x) | E_R], the block
   A₂₁(x, 0, 0) = 0 identically and A₁₁(x, 0, 0) = diag(0, p(x)), so x enters only through p(x) and through coefficients
   enclosed on W.
3. **Exact Schur complement.** F(μ) = A₁₁ − A₁₂ A₂₂⁻¹ A₂₁, with A = T*(B(x,e) − μD)T. Split R into class A (|q| ∈ {0, 4})
   and class B (|q| = 2). B₁ maps only A ↔ B, while B₀, B₂ and D preserve each class, and P ⊂ A. This makes the e¹ and e³
   terms vanish exactly. Then F(μ) = G₀ − μ I + Rem, where G₀ = [[d_t e², κe²], [κ̄e², p + d_r e²]] (x-dependent
   coefficients, enclosed on W), and ‖Rem‖ ≤ ρ(e, μ) is an explicit bound from certified norm constants (inverse norms
   of the A and B diagonal blocks, and norms of B₁, B₂, D blocks on W), of order e⁴ + e²|μ| + μ².
4. **Count and location.** If ∂F/∂μ ≤ −(1 − ℓ)I with ℓ < 1, each eigenvalue of F(μ) is strictly decreasing in μ. So
   each has exactly one root in [−m₀, m₀], given the sign checks at ±m₀. A₂₂ is invertible there, so these are exactly
   the pencil's eigenvalues in that interval (Schur equivalence). By Weyl, |μᵢ − νᵢ| ≤ ρ(e, νᵢ)/(1 − ℓ), where νᵢ are
   the eigenvalues of G₀.
5. **The gap.** ν₂ − ν₁ = [(p + (d_r − d_t)e²)² + 4|κ|²e⁴]^{1/2}. Two regions:
   - for |p| ≤ K e², ρ = O(e⁴) gives (ii);
   - for |p| > K e², detuning dominates and the gap exceeds 2|κ|e².

   (iii) follows at the x where p(x) + (d_r − d_t)e² = 0, which W contains by the intermediate value theorem.

All constants come from 160-bit outward balls on W, which is one interval. The final inequalities are scalar checks on
monotone bound functions of (|p|, |e|, |μ|).

## Gates

- **G1 (structure, exact):**
  - V₊ is S-invariant and B, D restrict exactly;
  - B₁ couples only classes A and B, and B₀, B₂ and D preserve them;
  - t₊ is a coordinate of V₊ with B₀(x) t₊ = 0 identically.
- **G2 (consistency):** the e² matrix on W encloses the certified d_t, d_r and |κ| of CROSSING-RESULTS.md.
- **G3 (certified constants):** all inverse-norm and contraction bounds are finite on W, with k‖A₂₂ − B₀(x)_RR‖ < 1 on
  the region.
- **G4 (the theorem):** there are e₀ ≥ 1e-4 and η with η e₀² ≤ 0.01·2|κ| such that (i)–(iii) hold on W, verified as
  scalar inequalities with outward rounding.

## Prediction and pass rule

I predict every gate passes, with e₀ somewhere between 1e-3 and 1e-2. **The step passes** if G1–G4 pass. Then the
avoided gap is proved to be 2|κ|e² + O(e⁴) for 0 < |e| ≤ e₀, with explicit constants. This is a proof modulo
interval-arithmetic correctness and the stated linear algebra (Schur complement, Weyl, monotonicity). If G4 fails
only for e₀ ≥ 1e-4, I report the largest e₀ the bounds support.

## Amendment 1 (after run 1)

**What happened in run 1.** It reported every coded gate as passing, with e₀ = 1e-4 (receipt kept:
`gap-run1-kappa-too-wide.json`). But it enclosed the e² matrix on the whole window W, and the interval dependency of
the chart vector made |κ| ∈ [0.152, 0.182]. That supports a gap ≥ (2·0.152 − ηe²)e², not the claim as registered,
which uses the pinned |κ|. The coded G2 checked only overlap with the certified values, which is too weak to catch
this. I do not count run 1 as a pass.

**Changes:**
- (a) **κ near the root.** The near-region bound uses the e² matrix only where |p(x)| ≤ S₀e₀². That set is enclosed by
  subdividing W into pieces of width 10⁻⁹ around the pinned bracket, keeping each piece whose p-enclosure meets
  [−S₀e₀², S₀e₀²]. The near-region d_t, d_r and κ are the union of the enclosures over the kept pieces. The far region
  and the count still use the constants enclosed on the whole of W, and the far region needs only an upper bound on
  |κ|.
- (b) **G2 tightened.** The near-region |κ| enclosure must lie within 10⁻⁶ of the certified [0.167238233215,
  0.167238233238]; likewise for d_t and d_r.
- (c) **Smaller windows.** W may also be taken with half-width 10⁻⁵, 10⁻⁶ or 10⁻⁷, and the e₀ search uses a finer list.
  The claim's form is unchanged: (ii) holds on the chosen W, and (iii) holds because W contains the closest approach for
  every e ≤ e₀.

Gates G1, G3 and G4, and the thresholds e₀ ≥ 1e-4 and η e₀² ≤ 0.01·2|κ|, are unchanged.
