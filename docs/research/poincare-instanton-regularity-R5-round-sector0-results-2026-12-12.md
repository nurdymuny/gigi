# REG-5 results: the round instanton is regular in every sector, by proof

Bee Rosa Davis · 12 December 2026 · [registration](poincare-instanton-regularity-R5-round-sector0-prereg-2026-12-12.md) ·
script `research/poincare-floer-20261210/reg5_round_sector0.py` · receipt `reg5_round_sector0.json`

**Verdict: run 1 FAIL (checker tolerance); run 2, after Amendment 1, PASS.**

## Sector 0 at t = 1

- **The instanton is explicit.** λ(r) = 1/(1 + e^{2r}) on the diagonal M = λ·1.
- **The blocks are small.** Diagonal rotations split sector 0 into spin 0 (1 dimension), spin 1 (2 dimensions, ×3)
  and spin 2 (1 dimension, ×5). Exact invariance and rank 12 were checked.
  - **Spin 0:** y′ = (4λ − 2)y, solved by λ(1 − λ), the translation. Kernel 1, cokernel 0.
  - **Spin 2:** y′ = −(2λ + 2)y, which grows backwards from α. Kernel 0; index 0, so cokernel 0.
  - **Spin 1:** index 0. The scalar equation λ(λ−1)²p″ + (λ−1)p′ − 2λp = 0 is Gauss's equation after
    p = (1−λ)^{√2}h, with a = 1+√2, b = √2−2, c = −1. The α-decaying solution has
    p_U(0) = Γ(1+2√2)Γ(2)/(Γ(√2)Γ(3+√2)) ≈ 0.53013 ≠ 0, and the weight at θ (exponents 0, 2) admits only p(0) = 0.
    So the kernel is 0, and the cokernel is 0.
- **The cross-check.** Integration of the spin-1 system matches the Gamma value to 1.7e-12.

## Consequence

REG-3 closes every sector j ≥ 10 at t = 1, and no sector from 1 to 11 survives. So the round-metric instanton is
regular in every sector: kernel = time translation, cokernel 0. This holds as a proof modulo standard facts (weighted
Fredholm theory, the sector splitting, the ODE asymptotics at the ends). At t = 0.4 and 3 the low sectors (0 and 12;
0, 12, 20 and 24) remain REG-1 computations.

## The failures on the way

- **REG-4 and REG-4b:** the convexity shortcut was wrong. See the [REG-4 results](poincare-instanton-regularity-R4-sector0-results-2026-12-12.md).
- **REG-5 run 1:** the integrator tolerance in the checker. The math was unaffected.
