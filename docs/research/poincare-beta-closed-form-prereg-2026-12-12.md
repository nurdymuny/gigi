# B7: a closed form for β from the degree-7 intertwiner (registration)

Bee Rosa Davis · 12 December 2026 · registered before any code for this step was written

## The conjecture (Paper B, end of Section 3)

Let **2** be the defining representation of 2I on ℂ², with γ acting by the matrix Q(γ) used throughout the code, and
**2′** its Galois conjugate, Q′(γ) = Q(σγ) with σ: √5 ↦ −√5 on the quaternion entries. Let P: ℂ² → ℂ² be a
homogeneous polynomial map, holomorphic in v = (v₁, v₂), with P(Q(γ)v) = Q′(γ)P(v) for all γ. Identify X ∈ SU(2) with
its first column v = Xe₁, and let G(X) be the SU(2) matrix whose first column is P(v)/|P(v)|. Then
A_P = G⁻¹dG is invariant under left translation by 2I, so it descends to Σ = 2I\S³ as a flat connection with holonomy
**2′**, which by the classification is β. The conjecture: the lowest degree with such a P is 7, P is unique up to
scale, it vanishes only at the origin, and deg G = 49, matching 120·CS(β) ≡ 49 (mod 120).

## Sign, fixed in advance

The code's convention is CS(α) = +1/120 (`e03f_cs.py`, calibrated), and α = X⁻¹dX is the identity map, of degree 1.
For pure gauge, CS on S³ is proportional to degree, so CS(A_P) = deg(G)/120 mod 1 in this convention. A holomorphic P
gives deg G = +49 and CS = 49/120, which is β's value. An antiholomorphic P would give −49, so CS = 71/120, which is not
β's value. The test can fail.

## Gates

- **C-group:** two exact generators close to 120 elements that coincide with `group_2i` (to 1e-12).
- **C-σ:** Q′ is a homomorphism; its traces equal the Galois traces H1-hol used; they differ from those of **2**.
- **E1 (lowest degree, uniqueness):** for d = 1, …, 7, the space of degree-d equivariant holomorphic maps 2 → 2′ has
  dimension 0 for d < 7 and exactly 1 for d = 7. The space for d = 7 is computed exactly over ℚ(√5, i); the lower
  degrees by rank, in floating point.
- **E2 (only zero at the origin):** the resultant of P's two components, as binary forms of degree 7, is nonzero,
  computed exactly. This proves P(v) = 0 only at v = 0.
- **E3 (degree 49):** (a) by E2 and Bezout, a holomorphic homogeneous map of bidegree (7, 7) has local degree 49; (b)
  numerically, three random regular values each have exactly 49 preimages on S³, all with positive Jacobian; (c) the
  Haar average of G's Jacobian gives 49 to 1e-6, and the identity map gives 1.
- **E4 (equivariance of G):** G(Q(γ)X) = Q′(γ)G(X) for all 120 γ at 20 random X, to 1e-12.

## Prediction and pass rule

I predict every gate passes. **B7 passes** if C-group, C-σ and E1–E4 all pass. Then the conjecture is proved as stated,
apart from E3(b, c), which are numerical cross-checks of the exact E3(a), and A_P is an explicit closed form for β.

## Scope

This gives a closed form for the gauge class of β. It does not say which representative the energy descent reached;
that field was approximately flat and in its own gauge. I have not found this construction in the literature, and it
may be classical (Klein's icosahedral forms); I say so wherever I use it.
