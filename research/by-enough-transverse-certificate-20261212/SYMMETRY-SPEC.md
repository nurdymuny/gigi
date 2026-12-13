# Equal moduli by symmetry (registration)

Frozen 12 December 2026, before any code for this check. A follow-on to the certified coupling in this directory.

## Claim to test

The two certified moduli, from the rival into the charge −4 and +4 twist lines, overlap:
[0.118255288776, 0.118255288799] and [0.118255288780, 0.118255288796]. I predict they are exactly equal because of a
symmetry of the split background.

**The candidate S.** Rotation by π about axis 1, acting on frame, colour and the spin-2 representation together:
- in Cartesian frame and colour, R = diag(−1, 1, −1);
- on spin, D = exp(π ρ₁/2), with ρ₁ the archived generator (or its inverse, if the convention requires it).

It fixes x τ₀, (3/2+e) τ₁ and (3/2−e) τ₂, so e is unchanged. It preserves the Berger scales (√3, 1, 1), and it reverses
the charge about axis 0.

## Gates

- **S1 (commutation):** in the archived charge basis, S′ = u^H (R⊗R⊗D) u on the 45 field coordinates and
  v^H (R⊗D) v on the 15 gauge coordinates. S′ is unitary, and S′ B_k S′^H = B_k for k = 0, 1, 2, exactly (sympy),
  as polynomial matrices in x.
- **S2 (charge reversal):** S′ maps each charge-q coordinate to the span of the charge −q coordinates.
- **S3 (consequence):** S′ maps the charge −4 twist line to a unimodular multiple of the +4 line, and maps the
  charge-0 rival nullvector at the root to a unimodular multiple of itself. The rival is unique in its charge block
  at the root, as the certificate verified.

## Prediction and pass rule

I predict S1–S3 pass, for one of the two spin conventions, stated in the receipt. Then
|c₋₄| = |c₊₄| exactly, the pair norm is exactly √2·|c₊₄|, and the certified enclosure of either modulus applies to
both.

If neither convention commutes, the equality is not established by this symmetry, and I report that.
