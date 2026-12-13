# The avoided gap, proved at finite e: results

13 December 2026 · [registration](GAP-SPEC.md) (Amendment 1 after run 1) · script `gap_bound.py` · receipt
`gap-receipt.json` · log `gap-run2.log`

**Verdict:**
- **Run 1:** not counted. It reported a pass, but |κ| enclosed on the whole window was too wide for the registered
  claim (`gap-run1-kappa-too-wide.json`).
- **The first amended run:** stopped after 6.5 hours with no candidate scored, because the search order was wasteful.
  Adding a pre-screen with the certified values before the expensive near-region cover was an efficiency change only;
  no gate changed.
- **Run 2: PASS, all gates (G1–G4).**

## Theorem (computer-assisted)

Let x_c be the midpoint of the pinned bracket. For every e with 0 < |e| ≤ 3×10⁻⁴ and every x with |x − x_c| ≤ 10⁻⁵,
the half-turn-even part of the gauge-orthogonal compressed Hessian at (t, j) = (3, 4), with split (3/2+e, 3/2−e),
satisfies the following.

- **(i)** It has exactly two eigenvalues μ₁ < μ₂ within 0.002 of λ_H(x).
- **(ii)** μ₂ − μ₁ ≥ (0.334476365696 − 24627.3·e²)·e² for every such x.
- **(iii)** The minimum over the window of μ₂ − μ₁ is at most (0.334476567206 + 24627.3·e²)·e².

So the avoided gap is 2|κ|e² + O(e⁴), with explicit constants. At e = 3×10⁻⁴ the e⁴ term is 0.66% of the leading
term, and it shrinks as e².

## Constants (160-bit outward balls)

| Quantity | Value |
| --- | --- |
| Near-region \|κ\| (164 pieces of width 10⁻⁹ covering \|p\| ≤ 6e₀²) | [0.167238182848, 0.167238283603], within 10⁻⁶ of the certified value |
| Near-region d_t, d_r | [0.223268476619, 0.223268930960], [1.734082652168, 1.734082838753] |
| Remainder ‖Rem‖ ≤ c₁e⁴ + c₂e²\|μ\| + c₃μ² | from certified block inverse norms (Frobenius) on the window |
| Monotonicity constant ℓ | 0.0073 (each eigenvalue of F(μ) decreases with slope ≤ −(1 − ℓ)) |
| η | 24627.2 |

The same e₀ = 3×10⁻⁴ works for windows of half-width 10⁻⁵, 10⁻⁶ and 10⁻⁷; the theorem is stated for the largest.

## How

1. **Restrict exactly.** The half-turn is a signed permutation in the charge basis, so the even sector has an exact
   15-dimensional basis. B₁ couples only class A (|q| ∈ {0, 4}) with class B (|q| = 2).
2. **Choose a frame that moves with x.** {t₊, r(x)}, with r(x) the chart vector. The block A₂₁ vanishes identically
   at e = μ = 0, so x enters only through the detuning p(x) and enclosed coefficients.
3. **Reduce exactly to 2×2.** The Schur complement gives F(μ) = G₀ − μI − Rem, with
   G₀ = [[d_t e², κe²], [κ̄e², p + d_r e²]]. The class structure removes the e and e³ terms exactly.
4. **Locate the eigenvalues.** Monotonicity plus Weyl: exactly two roots, each within ρ/(1 − ℓ) of an eigenvalue of
   G₀.
5. **Bound the gap.**
   - Near the crossing (|p| ≤ 6e²), the gap is ≥ 2|κ|e² − η e⁴.
   - Away from it, detuning dominates.
   - The intermediate value theorem puts the closest approach inside the window, which gives (iii).

## Scope

- **Proof status:** proved, modulo the correctness of the interval arithmetic and standard linear algebra (Schur
  complement, Weyl, monotonicity).
- **η is conservative.** The floating-point scan shows the true e⁴ coefficient is about 0.23, some 10⁵ times smaller,
  so e₀ = 3×10⁻⁴ reflects the crudeness of the norm bounds, not the physics.
- **Coverage:** only the half-turn-even pair and this window. It says nothing about a quantum gap.
