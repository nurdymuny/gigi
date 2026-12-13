# REG-4: sector 0 of the instanton's deformation operator, by proof, for every squashing (registration)

Bee Rosa Davis · 12 December 2026 · registered before any code for this step was written

## Question

REG-1 computed sector 0 (kernel 1, cokernel 0) at t = 0.4, 1, 3 in floating point. REG-3 proved every sector
j ≥ j₀(t). Can sector 0 be proved for every t > 0?

## What REG-1 already shows

With y' = K₀(M(r)) y (σ = +1), K₀(α) has 4 positive eigenvalues and K₀(θ) has 9 negative and 3 zero ones, so the
index is 4 + 9 − 12 = 1. The 4 at α are the exit direction (rate √(t+8) − √t) and 3 gauge directions. So "kernel ≤ dim
U" only gives 4, and an argument that removes gauge is needed.

## The argument to be checked

Write y = (f, b), f the gauge (time) component, b the nine homogeneous directions. Let D_i be the connection blocks.

1. **The gauge component is subharmonic.** Along the flow Ṁ = B(M), y″ = (K′ + K²) y with K′ = V(Ṁ). The claim is
   (K′ + K²)_{fb} = 0 and (K′ + K²)_{ff} = Σ_i D_iᵀD_i ⪰ 0, identically in M (anti-self-duality is what kills the
   cross term). Then for a kernel element, f″ = P f with P ⪰ 0, so |f|² is convex. It decays at both ends, so
   f ≡ 0.
2. **Then b is a Jacobi field.** With f = 0, b′ = K_bb(M) b, and with b = 2δM_i/s_i this is the linearized flow
   δṀ = DB(M)[δM]. This is an identity in M.
3. **At most one direction decays at α.** DB(α) has exactly one eigenvalue with positive real part, a zero
   eigenspace of dimension 3 that is semisimple (gauge), and the rest negative, for every t (REG-0). The coefficients
   converge exponentially, so by Levinson's theorem the solutions tending to 0 at −∞ form a 1-dimensional space.
   Hence the kernel is at most 1.
4. **Translation is in the kernel.** y = (0, 2B(M)_i/s_i) satisfies y′ = K₀ y identically along the flow, and decays
   at both ends. So the kernel is exactly 1.
5. **The index.** The exact spectra of K₀(α, t) and K₀(θ, t) give 4 positive eigenvalues and no zero at α, and 9
   negative and 3 zero at θ, for every t > 0. On the weighted space the index is 4 + 9 − 12 = 1, so the cokernel is
   1 − 1 = 0.

## Gates

- **G1:** the identity in step 1, symbolic, for general M ∈ ℝ^{3×3} and symbolic t.
- **G2:** the identity in step 2, symbolic, for general M and δM.
- **G3:** DB(α): exactly one eigenvalue with positive real part, and a 3-dimensional zero eigenspace with algebraic
  multiplicity 3, for all t > 0, from closed forms.
- **G4:** the translation mode solves the system identically, symbolically, along the flow.
- **G5:** closed-form spectra of K₀(α, t) and K₀(θ, t), with sign counts 4 / (9 negative, 3 zero) for every t > 0.
- **C:** the closed forms agree with floating point at t = 0.4, 1, 3 to 1e-12.

## Prediction and pass rule

I predict every gate passes. **REG-4 passes** if G1–G5 and C pass. Then sector 0 has kernel 1 (translation) and
cokernel 0 for every t > 0, by proof modulo the standard facts used: Levinson's theorem for asymptotically constant
systems, and the Fredholm index formula for operators with hyperbolic limits on weighted spaces. Combined with REG-3,
every sector is then proved wherever j₀(t) ≤ 12, the first surviving sector above 0.

## If a gate fails

If G1 fails (the cross term does not vanish), the argument fails as written, and I report that rather than patch it.
