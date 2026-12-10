# Sector 4: replay the handoff on the gauge-orthogonal slice

Frozen 2026-12-10 before any new tests, matrix assembly or slice scoring.
Local research only; no publication or edit to the original deposit.

## Frozen scope and inputs

- `t=3`, `y=3/2`, `-3 <= x <= 1`, only reduced sector `j=4`, charge `q=0`.
- Published *By Enough* v2, DOI `10.5281/zenodo.25068826`: gauge map in
  Conventions, compensated charge and Appendix A rows. The exact assembly
  and source hashes remain those of `../by-enough-incidence-20261210/`.
- Gauge-fixed control: `../by-enough-incidence-20261210/stage2.json`, SHA-256
  `21cb4fa53e242b6823e7be8102a1356a289d30e23b69c34eb732e97b1bf4f043`.
  It records one floor loss at about -0.371581725150 and two excited ties at
  about -0.008268340672 and +0.125968298610. The published multi-block slice
  boundary near -0.351580 is context, not a gate for this single block.
- Reuse archived charge-block assembly, not an all-sector scan. The new
  work is exact gauge reduction and root classification on one slice only.

## Gated method

1. **Red / controls.** Start with failing tests. Plant a fixed gauge range
   whose gauge-fixed zero is not a physical zero, a moving gauge range, a
   rank-deficient gauge map that must refuse, and a repeated-root refusal.
   Kill a mutant that counts the unconstrained operator as the slice and
   another that applies the spectral shift without the nullspace Gram
   matrix. Restore both. No real-data assembly until these pass.
2. **Gauge-fixed parity and gauge rank.** Rebuild the published 9x9 `B` for
   `H+GG*`, reproduce the pinned determinant and all three control brackets
   and verdicts exactly. Construct the infinitesimal gauge map from
   `(rho_i/s_i + ad(M_i))` in the same spin/charge basis. Check exact charge
   preservation of its three charge-zero columns and the real phase used
   in the bordered matrix. Verify `D*D` on these columns has eigenvalues
   `64/3, 24, 64/3`, for `m=1,0,-1`. On the whole window the paper's
   `||ad(M)|| <= sqrt(x^2+2y^2)` bound is at most `sqrt(27/2) < sqrt(64/3)`,
   proving gauge rank 3 and slice dimension 6. Refuse on a rank or convention
   mismatch. At x=-3,-1/2,0,1 compare the B and gauge-map entries and the
   physical inertia with the archived direct Hessian-and-gauge builder using
   the same charge basis, SVD and a numerical eigensolve as a control only
   (entry tolerances 1e-10; inertia refusal for a mode within 1e-8 of zero).
3. **Exact physical incidence.** Set `M=B-lambda_4 I`. The comparison is on
   `ker G*`: on that slice the `GG*` term vanishes. For the real gauge matrix
   `R` obtained by a common unit-modulus phase, form the symmetric bordered
   matrix `[[M,R],[R^T,0]]`. Full column rank makes its nullity the slice
   nullity and adds exactly 3 positive and 3 negative signs to the slice
   inertia. Use its determinant only to locate candidates, then use signed
   inertia on each candidate-free interval. Independently build a nullspace
   basis `N` at each inertia witness and compare to the exact congruence
   count of `N^T (B-lambda_4 I) N` (nonorthonormal N needs its Gram matrix).
   Check both endpoints and the two rational sides of each gauge-fixed
   bracket as additional witnesses. At each witness the physical dimension
   and the interlacing limits on the number below threshold must hold.
4. **Root census and correspondence.** Isolate all distinct real roots of
   the bordered determinant on the same closed window, with brackets of
   width <= 1e-10, over the real embedding of Q(sqrt(3)). Isolate the rational
   norm's squarefree part, but use the sign of the actual squarefree algebraic
   factor to reject conjugate-only candidates. Verify actual multiplicity
   from the exact squarefree decomposition; refuse scoring a nonsimple
   actual root or zero at a window endpoint. Check a polynomial gcd in the
   actual field to identify any roots that persist at exactly the same x.
   Every simple root gets before/at/after inertia and a floor-vs-excited
   verdict. If the same lowest comparison hands off later, report its x
   shift, not a claim about continuation of a particular eigenvector.
   Compare excited ties by ordered rival rank and say which are absent from
   the physical census on this interval. Do not infer branch ancestry from
   proximity or promise that an absent tie never occurs outside the window.

## Budget and reporting

One published 9x9 control, one bordered 12x12 polynomial, exact 6D
compressions at isolated rational witnesses, and four numerical 45D
builder probes restricted to the named charge block. No parameter grid,
larger sectors, gauge-penalty sweep, GPU, or change to the frozen window.
Save the spec hash, pinned-source/control hashes, red/green and mutation
outcomes, rational root brackets, inertia and rerun instructions. Scope
conclusions to this block, not the all-sector floor or a quantum gap.
