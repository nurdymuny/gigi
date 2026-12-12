# REG-3: a rigorous high-sector bound for every squashing (registration)

Bee Rosa Davis · 12 December 2026 · registered before any code for this step was written

## Question

REG-2 closed every sector above 36 at t = 0.4 and t = 3. It used the bound "D_j is invertible wherever
(g_j − X)² > Y", with the constants X = sup‖V(M)‖ and Y = sup‖V(Ṁ)‖ computed in floating point along a numerically
integrated instanton. Can X, Y and the free-gap constant β be bounded rigorously, for every t > 0, with no integration?

## Method

1. **The instanton stays in the unit box.** On the plane M = diag(a, b, b) the flow is ȧ = 2√t(b² − a),
   ḃ = (2b/√t)(a − 1). On the box 0 ≤ a, b ≤ 1, ḃ ≤ 0; at a = 1, ȧ ≤ 0; at a = 0, ȧ ≥ 0; b = 0 is invariant. So the box
   is forward invariant. The instanton leaves α = (1, 1) along its unstable eigenvector into a, b < 1 (Paper A), so it
   lies in the box for all time.
2. **X.** V is linear in M and acts as W(M) ⊗ 1 on the spin factor, with W a fixed 12 × 12 Hermitian matrix. The
   operator norm is convex, so sup over the path ≤ max over the four corners of the box, at which W is computed
   exactly (sympy, entries in ℚ(√t)).
3. **Y.** ‖V(Ṁ)‖ ≤ |ȧ|·‖W(E₁₁)‖ + |ḃ|·‖W(E₂₂ + E₃₃)‖, with |ȧ| ≤ 2√t and |ḃ| ≤ 2/√t on the box.
4. **β.** β(t) = Σ_l ‖B_l(t)‖ for the explicit 4 × 4 matrices of REG-2, bounded by exact singular values (or by
   Frobenius norms where those are not closed-form).
5. **j₀(t).** The smallest j₀ such that every j ≥ j₀ has m j(j+2) − βj > 0 and (√(m j(j+2) − βj) − X)² > Y, with
   m = min(1, 1/t). The left side is increasing in j once positive, which I check from the closed form.

## Gates

- **C-box:** the numerically integrated instantons at t = 0.4, 1, 3 stay in the box (to 1e-12).
- **C-REG2:** the rigorous X at each t is ≥ REG-2's computed X, and the rigorous Y ≥ REG-2's computed Y (it must be an
  upper bound).
- **C-exact:** the exact corner norms and β agree with floating point to 1e-12.
- **Outputs:** closed forms for X(t), the Y bound and β(t); the table of j₀(t) on t ∈ {0.1, 0.2, 0.4, 0.5, 1, 2, 3, 5,
  10}; and the interval of t on which j₀(t) ≤ 36.

## Prediction and pass rule

I predict every gate passes, that j₀(t) ≤ 36 at t = 0.4, 1 and 3, and that j₀ grows as t moves away from 1 in either
direction. **REG-3 passes** if all gates pass and j₀ ≤ 36 at the three squashings of REG-1. Then regularity in every
sector at those squashings rests on a rigorous bound above 36 and the REG-1 computation below.

## Scope

The high-sector statement is a proof, for every t. The sectors below j₀(t) still rest on REG-1's floating-point
computation, which covers only t = 0.4, 1, 3.
