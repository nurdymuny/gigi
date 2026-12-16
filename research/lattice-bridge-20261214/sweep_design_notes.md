# Sweep implementation notes (working notes, not a registration)

**Irreps of 2I as unitary matrices.**
- D^j(q) for j = 0, ½, 1, 3/2, 2, 5/2 give 1, 2, 3, 4s, 5, 6.
- The Galois conjugates q ↦ σ(q) (√5 ↦ −√5 in the coordinates) give 2′ and 3′.
- 4 = 2 ⊗ 2′.
- Check the characters against `smooth_round.json`'s two_i table.

**The real structure.** J_α = ε_α ∘ conj, with ε_{m,m′} = (−1)^{j−m} δ_{m,−m′}, so J² = (−1)^{2j}. For an admissible
pair J_π = J_α ⊗ J_β has J_π² = +1. Take w = normalize(u + J_π u), which is J_π-real.

**The weight basis by Frobenius reciprocity, per link orbit:**
1. The representative e₀ and its stabilizer H, as pairs (a, b) with blocks B_h (gamma_blocks_to, with indices).
2. Solve T (3 × d_π, complex) with T π(h) = B_h T for all h in H: a null space by SVD. Its dimension must equal
   (1/|H|) Σ conj(χ_π(h)) tr(B_h).
3. The field X_T(g e₀) = B_g T π(g)⁻¹ w, with one g per link. B_g is BL @ BR as in orbit_chart.
4. Real-ify: take the real and imaginary parts of every X_T, then an orthonormal basis.

The rank is the real multiplicity, the per-entry error is about 10⁻¹⁵, and there is no group average.

**Sites:** the same, with the site action (left: identity on the fibre; right: Ad(b)) and the site stabilizers.

**Then, per block:** the level-2 certify machinery with prebuilt bases V (links) and W (sites) and their errors, giving
the counts N(19.5), N(−3) and N at the gap midpoints, the naming, and the enclosures.

**Validation:**
- level 1, 3⊠3 must reproduce square 1 (48 copies, counts, enclosures);
- every block's floating lines must match stage B where stage B has them.
