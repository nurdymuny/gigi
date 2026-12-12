# REG-2: closing the high sectors at t = 0.4 and t = 3 (registration)

Bee Rosa Davis · 12 December 2026 · registered before any code for this step was written

## Question

REG-1 found the instanton's deformation operator invertible (apart from time translation in sector 0) in every
surviving sector up to 36, at t = 0.4, 1 and 3. Paper B's a priori bound closes every sector j ≥ 6 at t = 1, using the
exact free gap j there. Does the same argument close every sector above 36 at t = 0.4 and t = 3?

## Method

Write K_j(r) = K_j^free(t) + V(M(r)). V is linear in M and does not act on the spin factor, so its norm is the same in
every sector. The integration-by-parts bound gives invertibility of D_j = ∂_r − K_j in any sector where

    (g_j(t) − sup_r ‖V(M(r))‖)² > sup_r ‖V(Ṁ(r))‖,

with g_j(t) the smallest |eigenvalue| of K_j^free(t), and the same for the adjoint.

**Analytic free gap.** Write K^free = Σ_i E_i ⊗ ρ_i/s_i + C ⊗ 1, with s = (√t, 1, 1), ρ_i = −2iJ_i, E_i the fixed 4×4
block pattern of the operator and C the constant diagonal block. If the E_i satisfy E_i² = −1 and anticommute, then

    (K^free)² = Λ_t ⊗ 1 + Σ_l B_l(t) ⊗ ρ_l + C²,   Λ_t = 4(J_1²/t + J_2² + J_3²) ≥ m(t)·j(j+2),  m = min(1, 1/t),

with fixed 4×4 matrices B_l(t). Since ‖ρ_l‖ = j and C² ≥ 0, g_j² ≥ m j(j+2) − β j with β = Σ_l ‖B_l‖. That fixes an
explicit j₀(t) beyond which the analytic bound closes every sector.

**Between 36 and j₀.** For every j with 36 < j < j₀, compute g_j(t) directly by diagonalisation (floating point).

## Gates

- **C-struct:** E_i² = −1 and E_iE_k + E_kE_i = 0 (i ≠ k) to 1e-12; the decomposition reproduces (K^free)² in sectors
  0, 1, 5, 12 at both t to 1e-9 relative.
- **C-Λ:** Λ_t's smallest eigenvalue ≥ m(t) j(j+2) in sectors 1..40.
- **C-j:** ‖V(M)‖ is the same in sectors 0, 1, 3, 12, 20 to 1e-12 at three points of each path.
- **C-t1:** at t = 1 the computed free gap is exactly j (to 1e-10) for j ≤ 40, reproducing the paper.
- **Constants:** sup ‖V(M(r))‖ and sup ‖V(Ṁ(r))‖ along the instanton at each t, on 4001 points of r ∈ [−20, 20].

## Prediction and pass rule

I predict that at both t = 0.4 and t = 3 every sector j > 36 is closed: by the analytic bound for j ≥ j₀(t), and by the
computed gap for 36 < j < j₀. **REG-2 passes** if all controls pass and no sector j > 36 fails the inequality at either
t. A failing sector is reported, not patched. Combined with REG-1, a pass makes the instanton numerically regular in
every sector at all three squashings tested.

## Scope

Floating point; the analytic free-gap bound is exact algebra, but the constants sup ‖V‖ and sup ‖K′‖ are computed along
a numerically integrated instanton and the in-between gaps by diagonalisation. Not a certificate. Other squashings are
not covered.

## Amendment 1 (12 December 2026, after run 1)

Run 1 failed control C-t1. I had registered that the round free gap is exactly j for every j ≤ 40; it is j for
2 ≤ j ≤ 40 (to 3e-13) but √3 at j = 1. My statement was wrong, not the code. C-t1 is now checked for 2 ≤ j ≤ 40, and
sector 1's gap is recorded separately. This amendment was made after seeing run 1, which had already shown every
sector above 36 closed; I keep run 1's receipt as `reg2-run1-control-misspecified.json`.
