# How close is the two-window reading to the best possible?

28 December 2026 | Prospective computational registration | GIGI

**Status at deposit: NOT RUN.** This tests Section 7 of
[What the Radiation Norm Does Not Control](../papers/celestial-memory/memory-note.pdf), and the
Δ = −1 prediction in [the sharpening note](celestial-memory-sharpening-2026-12-28.md).

I am pushing this registration with the sharpening note before writing the solver. The known controls
below are closed forms or one-dimensional optimizations from that note's
[receipt](../../research/celestial-memory-checks-20261228/checks.txt). They are replay controls, not
blind predictions. No measured strain, detector model or source solution is used.

## The question

Take M = ε = 1; other values follow by scaling.
- **The class:** real shear channels c with ∫_{|u|>U} |c| du ≤ U^{−p} for every U > 0.
- **The error:** an error δf in the data with ‖δf‖_H ≤ 1, in the radiative norm (1) of the note.
- **The targets:**
  - n = 0: L₀(c) = ∫c du, the spin memory, which is the residue of 𝓜f at Δ = 0;
  - n = 1: L₁(c) = ∫u c du, the first shear moment, which up to a factor i is the residue at Δ = −1.

For any rule, the best worst-case error is C_{n,p} M^{(n+1)/(p+1)} ε^{(p−n)/(p+1)}. The exponent is
exact by scaling, so this study computes only the constants:
- C_{0,p} for p = 0.5, 1, 2, 3;
- C_{1,p} for p = 1.5, 2, 3.

## Two bounds and a certificate

- **Lower bound.** Any c in the class with ‖c‖_H ≤ 1 gives C ≥ |L_n(c)|. The packets c and −c
  produce the same zero record (the note's two-point argument).
- **Upper bound.** Any linear window W gives C ≤ E(W), where
  E(W) = ∫_0^∞ R(U) p U^{−p−1} dU + ‖g_W‖_H.
  - R(U) is the supremum over V ≤ U of |V^n − W(V)|. W is even for n = 0 and odd for n = 1.
  - g_W(ω) = ŵ(ω)/(πω).
  - The bias term is exact for this class: the admissible tail measures are exactly those obtained from
    the saturating one, of density pU^{−p−1}, by moving mass inward.
- **The certificate** is the relative gap between the best lower bound and the best upper bound found.

## Known controls

| target | p | lower control | upper control |
|---|---:|---:|---:|
| n = 0 | 0.5 | 0.890899 (semicircle) | 2.00466 (two-box, r\* = 14.97) |
| n = 0 | 1 | 0.840896 | 2.08185 (r\* = 7.736) |
| n = 0 | 2 | 0.793701 | 1.87532 (r\* = 4.551) |
| n = 0 | 3 | 0.771105 | 1.67871 (r\* = 3.571) |
| n = 1 | 1.5 | none | 3.15929 (plain odd window) |
| n = 1 | 2 | none | 2.04835 |
| n = 1 | 3 | none | 1.38198 |

## Method

1. **Nodes.** u₀ = 0 and u_j = 10^{−3 + (j−1)/m}, with m = 12 (coarse) and m = 24 (fine) nodes per
   decade. The packets end at U_max:
   - max(10³, 10^{4/p}) for n = 0;
   - max(10³, (10⁴p/(p−1))^{1/(p−1)}) for n = 1.

   With these, truncation moves each target by at most 10^{−4}. Windows are supported in [0, 10³] and
   vanish beyond.
2. **Lower bound.**
   - c is piecewise linear on the nodes: even for n = 0, odd for n = 1, nonnegative on u > 0 and zero at
     U_max.
   - The tail constraints are conservative: τ(u_i) ≤ u_{i+1}^{−p}, and τ(0) ≤ u₁^{−p}, where
     τ(U) = ∫_{|u|>U} |c| du.
   - ‖c‖²_H = −∫∫ c′(x) c′(y) log|x − y| dx dy. Near pairs of cells use exact rectangle formulas. Pairs
     whose centres are at least four combined half-widths apart use 8 × 8 Gauss–Legendre.
   - I maximize L_n with SciPy SLSQP, with trust-constr as a fallback. Then I rescale to ‖c‖_H = 1 and
     check every tail on 50 points per cell.
3. **Upper bound.**
   - W is piecewise linear. It equals the target on [0, u₁], is zero at 10³ and has zero mean for n = 0.
   - On each cell the running maximum is bounded by the endpoint values of that cell and of earlier
     cells. For piecewise-linear W this bounds R from above.
   - ‖g_W‖²_H = (1/2π²) ∫∫ W′(x) W′(y) (x − y)² log|x − y| dx dy, evaluated as in the lower bound.
   - I minimize the resulting upper bound on E(W).
4. **Positivity control for n = 1.** A signed packet on the coarse grid must not exceed the
   nonnegative optimum by more than 0.5%.

## Gates

All three must pass before any endpoint is scored.
- **G1.** Both quadratic forms agree, to 10^{−8} relative, with direct frequency quadrature of the
  closed-form transforms. The test functions are fixed even and odd piecewise-linear functions with at
  most 12 nodes.
- **G2.** For the r = 2 two-box with ramps of width 10^{−4}, at p = 1, E(W) equals 2 + K within
  2·10^{−3}. The bias and noise terms each match within 10^{−3}.
- **G3.** On the fine grid, the discretized semicircle packet is admissible and reaches its control
  value within 1%.

If a gate fails, I will fix the implementation, report the failure and rerun before interpreting
anything.

## Endpoints

- **E1, certificate.** In every cell, the fine-grid relative gap (upper − lower)/upper is at most 0.02.
  Each bound also moves by at most 1% between the two grids. A cell that fails reports its bracket,
  not a constant.
- **E2, prediction.** For n = 0 at every p, the certified lower bound exceeds the midpoint of the known
  controls: 1.44778, 1.46137, 1.33451 and 1.22491. That would mean the explicit two-window reading is
  closer to optimal than the compact two-point packet is.
- **E3, prediction.** For n = 1 at every p, the best window found is at least 5% below the plain odd
  window. The shape of the reading matters even when no subtraction is needed.
- **E4, prediction.** For n = 0 at every p, the extremal packet keeps its conservative tail constraint
  active, within 1%, on at least 24 consecutive fine nodes (two decades). The worst case carries its
  memory in a slow tail, not in a compact pulse.

## Reporting

- I will score each endpoint separately and keep every cell, failures included.
- The constants are numerical brackets for a declared class of free packets. They are not detection
  limits for any source; the sharpening note explains why compact binaries lie outside this class.
- There will be no tuning against the results. Implementation failures and corrections are reported
  before any rerun is interpreted.
- Everything runs locally with Python, NumPy and SciPy; nothing runs in the cloud.
- Source, environment, tables, extremal packets and optimal windows go in
  research/celestial-minimax-20261228, with a separate dated results note.
