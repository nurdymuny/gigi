# TRACK_MODE v1: pattern identity is not spectral rank

This contract is frozen before implementing the verb. All ranks, conclusions and
residuals refer to the two supplied finite operators, not to a full physical
spectrum, a gauge quotient, a proof of continuity between samples, or a
certified eigensolver.

## Native query

```sql
TRACK_MODE before TO after ON h METRIC mass
  CHART berger_t3_sector0 OPERATOR h_plus_ggt
  FROM_RANK 0 COUNT 2 GAP 0.000001 MAX_SIN 0.001;
```

Both bundles store one full upper triangle of a real symmetric bilinear form
`A` in the shared basis 0 through n-1 (`vertex_a`, `vertex_b`, numeric base
keys). The `h` field holds A; `mass` holds the positive definite Gram matrix
M in the same triangle. Both bundle schemas must name the same fields; the
two observed Gram matrices must agree entry for entry. Require each upper
triangular record, including explicit zeroes and the whole diagonal. Refuse
duplicate, out-of-range, noninteger or lower-triangle indices, nonfinite
values, missing measurements, defaults, or encrypted/transformed selected
fields. Numeric integers must convert exactly. A metric field is mandatory
even in an orthonormal basis (store the identity). Matrix size 2..64, entries
bounded by 1e12 in magnitude and metric maximum at least 1e-12. Never use
the existing permissive SPECTRAL edge-matrix decoder to fill absent entries
with zeroes. The dense solver is the same nalgebra symmetric eigensolver
family used by SPECTRAL MODE MATRIX.

CHART and OPERATOR are required caller assertions. This verb does not derive
a gauge identification, discover common coordinates or carry a changing
metric, align meshes, or match complex coefficients in unrelated frames.
`A` is a form, not a general coordinate matrix for a linear map: the
eigenproblem is A v = lambda M v. Comparison requires the same form
convention/basis on both sides. Do not use this formulation for a nonsymmetric
operator or an oblique spectral projector. Read both bundle snapshots under
one engine read guard; then run the bounded dense computation off-lock.
No writes, no public GQL allowlisting, no partial results on invalid inputs.

## Mathematics

1. Write M = L L^T using Cholesky; compute C = L^-1 A L^-T by triangular
   solves. If C u = lambda u, then v = L^-T u and v^T M v = u^T u. Thus
   ordinary comparisons in whitened space are comparisons in the declared
   metric. A common invertible coordinate change A -> S^T A S,
   M -> S^T M S is an isometry between these two implementations of the
   problem: the same vector has old coordinates S v when its new coordinates
   are v. This is not a physical change when both forms are carried along.
2. Sort each spectrum in ascending order. In each, define the absolute gap
   cut as GAP times max absolute eigenvalue (zero for an all-zero operator).
   Consecutive entries are separated only when their difference is strictly
   greater than the cut. A cluster is a maximal interval of nonsplit entries.
   FROM_RANK is zero-based; COUNT must name exactly one whole reference
   cluster, not a subset of a repeated eigenspace. Do not infer identity by
   comparing eigenvalue numbers or index positions. Compare the reference
   against every equal-dimensional target cluster.
3. For orthonormal column bases U and V, the principal cosines are the singular
   values of V^T U. Use the singular values of R=(I-V V^T)U to obtain the
   principal sines (stable near zero without subtracting two nearly equal
   scalars). Indeed R^T R = I - (V^T U)^T(V^T U). This is basis invariant:
   U -> U O1 and V -> V O2 for orthogonal O1,O2 leaves the subspaces and
   the singular values unchanged. In equal dimensions, the largest sine also
   equals the orthogonal projector difference norm; checking the residual in
   both directions gives its same exact value. Use their maximum numerically.
   See [Bjorck and Golub (1973), sections 3 and 6](https://doi.org/10.1090/S0025-5718-1973-0348991-3).
4. In binary64, refuse ill-conditioned M (min normalized metric eigenvalue
   below 1e-8 of its largest, nonpositive or nonfinite), numerical overflow
   or eigensolver failure. Use normalized problems and check whitened
   symmetry and eigenvector orthogonality and normalized eigenpair residual
   (Frobenius, thresholds 1e-10). These are numerical diagnostics, not
   rigorous error bounds. Require GAP in [1e-6,0.25] and MAX_SIN in
   [1e-5,0.9999]. Use a margin of 1e-8 on either side of MAX_SIN. Clear
   match if largest sine < MAX_SIN - margin; borderline in the closed band.
   For spectral membership use a relative gap margin 1e-8 times spectral
   scale: if any gap that could split a reference cluster or target
   partition is in this band around the cut, report unresolved rather than
   use an unstable partition. Do not apply the band to a zero spectrum.
5. Two or more clear candidates -> ambiguous. Exactly one with no borderline
   candidate -> matched. Otherwise -> unresolved, including when candidates
   have merged, split, fallen outside the distance threshold, or the
   partition is on the numerical boundary. No silent nearest-candidate
   fallback. Rank and a rank change are reported only for the uniquely
   matched target, independently from shape distance; the number of supplied
   eigenvalues preceding that cluster is the new start rank, not a theorem
   about unprovided sectors.

Return a summary with status, reason, source labels, dimension, configured
thresholds, both full sorted spectra and residual/orthogonality diagnostics.
Return one row per target cluster: half-open rank interval, eigenvalue
endpoints, and every principal sine plus the symmetric maximum for
equal-dimensional clusters. A dimension-mismatched cluster has no score.
`target_start_rank` and `rank_change` keys are absent unless matched. Report
the reference and matched target bases as separate rows in original input
coordinates; they are witnesses, not unique mode vectors. Work bounded by
O(n^3) (dense eigensolves and equal-size subspace SVDs); space O(n^2).

## Locked gates

| Gate | Required, before push |
| --- | --- |
| TM01 | Compile a stub; mathematical behavior tests fail. Then test principal-sine oracle (including tiny angle), rotate/sign/permutate a basis, and apply a nonsingular coordinate change with its metric. |
| TM02 | Planted rank exchange keeps the same doublet; a rotated/distinct pattern with unchanged eigenvalues does not match; ties/merged cluster return unresolved; two admissible clusters return ambiguous; never split the reference cluster. |
| TM03 | Refuse bad matrix coverage, metric mismatch/nonpositive or ill-conditioned metric, nonfinite fields, invalid ranges, and malformed queries. Test native executor and live GQL, including mmap parity, fail-closed public allowlist and no success-only envelope. |
| TM04 | Remove basis-invariant projection and rank-independent search separately; each must fail its planted check. |
| TM05 | Replay the registered published data below against a fresh local server; verify complete spectra, witness span, residuals, ranks, merged-case refusal to choose a mode, and the known closed-form rival against independent NumPy and the analytic paper formulas. |
| TM06 | Full default Rust suite and focused production-feature compatibility. Retain receipts for actual committed source and binary; no production changes. |

## Registered worked case (public, not generated test data)

The inputs are deterministic replay of the published model underlying Davis,
[By Enough, But Not Too Much v1.1](https://www.davisgeometric.com/research/evidence/helike/2026-11-25/by-enough-v1.1.pdf)
(PDF SHA-256 c05ce8d1f8c3226e9326bda95333cefdc0128f7b4d08d8fbc10124bdf7f9d129;
see the [published companion](https://www.davisgeometric.com/research/papers/by-enough.html)).
They are published computational research, not measured oscillations and not
hand-planted matrices. Download the two unmodified model sources from the
public pinned publication commit `08471a673e063f9e55548bc7878daa9411c8f670`:
`scripts/ricci_su3_test2_family.py` SHA-256
`2303f38ca3822cdc3c17a27164f614e36174de9e83f24f591c42e8eae1451305` and
`scripts/ricci_su2_spin_sector.py` SHA-256
`9c4ba749f4ff96e045022315e744086d257399b1287383a91f756472f999bf50`.
Use only the existing builder with j=0, t=3, y=1.5 and its real orthonormal
coframe/gauge tensor order. GIGI sees the complete real 9 by 9 gauge-fixed
form A = H + G G^T and M = I. It does not receive the Helike vectors, mode
names, competitor labels or prior eigensolver output. The proof concerns
the gauge-fixed operator here, not PHP.

- Reference x=-3: the analytic Helike plane occupies ranks [0,2); expect
  eigenvalue approximately -9.237174742.
- Loss x=-5: expect the plane at ranks [2,4); its largest principal sine
  against the reference is <1e-10. Its analytic eigenvalue is about
  -4.784180126; the explicit charge -1 and +1 rivals are about
  -6.42341617 (strictly lower). The two-snapshot comparison does not
  prove the global floor or continuation between snapshots.
- Tie: replay the archived lower crossing in the pinned publication's
  `research/edge-paper-figures-20261122/region_j12.json` (SHA-256
  `923efc26a9ed936cdd2e80f89420b75f881d0a696bec27d64ddd8d0adb898202`).
  Independently solve the paper's cubic in [-5,-4] and check agreement
  within 2e-12 (root near -4.6115842483). At GAP 1e-6 expect a merged [0,4)
  cluster and no assigned target rank, even though the exact theoretical
  Helike span is contained in that larger space. This is a test of
  identifiable output, not a new certificate for the paper's root.

Separately compute the exact plane from Re and Im of
(theta^1 + i theta^2) tensor (tau_1 + i tau_2) in the supplied order.
Using the analytic plane as an oracle does not give it to the query. Do not
infer the Six Shapes reduced quantum avoided crossing from these inputs:
its operators and representation differ, and tracking mixed well states
would require model-specific vectors and an identification across snapshots.
