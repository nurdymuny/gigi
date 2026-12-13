# Equal moduli by symmetry: results

12 December 2026 · [registration](SYMMETRY-SPEC.md) · script `symmetry_check.py` · receipt `symmetry-receipt.json`

**Verdict: PASS, first run.**

**The symmetry.** S is the rotation by π about axis 1, acting on frame, colour and the spin-2 representation together:
R = diag(−1, 1, −1) in Cartesian frame and colour, and D = exp(πρ₁/2) on spin. The convention exp(−πρ₁/2) passes too;
the two agree, since a 2π rotation is +1 on spin 2.

**What it does, in the archived charge basis:**
- it is exactly unitary;
- it commutes exactly with B₀, B₁ and B₂, as polynomial matrices in x;
- it maps every charge-q coordinate into charge −q;
- it sends the charge −4 twist line to exactly the +4 line (matrix entry 1);
- it maps the charge-0 block unitarily into itself.

**Consequence.**
- **Equal moduli.** S preserves the baseline kernel and its charge-0 block. The rival nullvector is unique at the root
  (certified), so S fixes it up to a unimodular phase. Since S commutes with B₂ − B₁B₀⁻¹B₁ (it exchanges the
  intermediate charges −2 and +2) and preserves field norms, |c₋₄| = |c₊₄| exactly.
- **The pair norm is exactly √2·|c₊₄|.**
- **Tighter enclosures.** Each certified enclosure applies to both moduli, so

  |c±₄| ∈ [0.118255288780, 0.118255288796],  pair norm ∈ [0.167238233215, 0.167238233238]

  (outward-rounded from √2 times the common interval, inside the original [0.167238233212, 0.167238233240]).

The same S also forces the second-order diagonal shifts of the two twist lines to be equal. That is not used here.
