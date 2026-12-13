# REG-5: sector 0 at the round metric, in closed form (registration)

Bee Rosa Davis · 12 December 2026 · registered before the verification script; the derivation below was done
exploratorily just before, in this session, and I say so

## Context

REG-4 and REG-4b failed (the convexity shortcut is wrong). Exploring the round metric t = 1, I found:

1. **The instanton is explicit.** On the diagonal a = b = λ the flow is λ′ = 2(λ² − λ), so λ(r) = 1/(1 + e^{2r}).
2. **The blocks are small.** With M = λ·1, the diagonal SO(3) (frame and colour together) commutes with K₀. The 12
   dimensions split as spin 0 (1), spin 1 (2, three copies) and spin 2 (1, five copies), with
   - spin 0: y′ = (4λ − 2) y,
   - spin 2: y′ = −(2λ + 2) y,
   - spin 1: p′ = −2√2 λ q, q′ = −2√2 λ p + (2λ − 2) q.
3. **Spin 1 is hypergeometric.** In the variable λ, spin 1 becomes λ(λ−1)²p″ + (λ−1)p′ − 2λp = 0. With
   p = (1 − λ)^{√2} h this is Gauss's equation with a = 1 + √2, b = √2 − 2, c = −1.
4. **The transversality number has a closed form.** The solution decaying at α is
   p_U = (1 − λ)^{√2} ₂F₁(1+√2, √2−2; 1+2√2; 1−λ), and by Gauss's theorem
   p_U(0) = Γ(1+2√2) Γ(2) / (Γ(√2) Γ(3+√2)) ≠ 0.
   The weighted decaying solutions at θ are those with p → 0 (exponents 0 and 2), so U ∩ S = 0 in spin 1.

## Gates (to be verified by the script)

- **V1:** λ(r) solves the planar flow at t = 1 with a = b = λ, and tends to α as r → −∞ and to θ as r → +∞.
- **V2:** each listed subspace is invariant under K₀(λ·1), with the stated scalar or 2 × 2 action, and together they
  span ℝ¹² with multiplicities 1, 3 × 2 and 5 × 1.
- **V3:** the spin-1 system reduces exactly to Gauss's equation with the stated a, b, c.
- **V4:** at λ = 0 the indicial exponents of p are 0 and 2. The q-component of the exponent-2 solution decays like
  e^{−2r}, and the exponent-0 solution has p(0) ≠ 0, so it is excluded by the weight.
- **V5 (numerical cross-check):** integrating the spin-1 system from α with p ~ (1 − λ)^{√2} reproduces the
  Gamma-function value of p_U(0) to 1e-8. The spin-0 solution is proportional to λ(1 − λ), the translation mode.
- **Counts:** spin 0 has 1 decaying direction at α and 1 at θ (kernel 1, cokernel 0); spin 2 has 0 at α and 1 at θ
  (kernel 0, index 0); spin 1 has 1 at α and 1 at θ (index 0), and kernel 0 by V3–V4.

## Prediction and pass rule

I predict every gate passes. **REG-5 passes** if V1–V5 and the counts hold. Then sector 0 at t = 1 has kernel 1 (time
translation) and cokernel 0, by proof. With REG-3 (every sector j ≥ 10 at t = 1; the next surviving sector is 12),
the round-metric instanton is regular in every sector, modulo the standard facts: Fredholm theory on weighted spaces,
and the sector splitting.

## Amendment 1 (after run 1)

Run 1 failed V5. The integrated value differed from the Gamma value by 3.3e-3. The cause was my checker: it started at
r₀ = −12, where the solution is about 2e-15, with an absolute tolerance of 1e-16, which the integrator could not
resolve. A direct check showed the closed form satisfies the ODE to 1e-17. I moved the start to r₀ = −6 and set the
tolerances to rtol 1e-14 and atol 1e-30, leaving the 1e-8 threshold unchanged. Run 1's receipt is kept as
`reg5-run1-checker-tolerance.json`.
