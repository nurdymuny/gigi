# Certify the second-order coupling at the physical sector-4 root

Frozen 2026-12-12 before implementation, planted controls, or assembly
of the real certificate. No sweep, bracket refinement, or publishing.

## Target

Use the same reduced classical SU(2) sector `j=4`, stretch `t=3`, and
transverse coefficients `y+e,y-e` at `y=3/2` in the orthonormal
coframe. The parameter x ranges over the one closed rational bracket
`[-1001332/2848089, -748955/2130253]` from the pinned physical slice
receipt (commit `bbfd5b927a54cf25d2f4173ec23c38b50bb9535c`, SHA-256
`1da1db485cbcef70c989fbd531a6de3368aed6352fa6a0fd9b2bd0fe2c3ac75f`).
Use the Yang--Mills Hessian compressed to `ker G^*`, not the unit
penalty operator. The previous [floating-point receipt](../by-enough-transverse-split-20261212/receipt.json)
(SHA-256 `c0c65b70db23f657d511330b8c64c938fb383dcc475db8cefe628b3321864489`)
gives a comparison only, not certificate input for any matrix or vector.

Certify that the Euclidean norm of the two couplings from the normalized
charge-0 rival to the orthonormal twist pair (charges -4, +4) is nonzero
at the pinned exact root. Keep all three modes. Report both moduli and the
norm. Do not claim a certified finite-e gap, a global floor, or uniqueness
of a minimizer elsewhere.

## Method

Rebuild exact polynomial H and G from the published field-strength
second variation, using the archived spin, charge, metric, and gauge
conventions of [By Enough v2](https://doi.org/10.5281/zenodo.25068826).
Build the constrained pencil

    B(x,e) = [[H(x,e) - lambda_twist(x) I, G(x,e)],
              [G(x,e)^*, 0]] = B0 + e B1 + e^2 B2.

Coefficients are powers of e, not derivatives. The generalized eigenvalue
mass is diag(I,0), so normalize augmented eigenvectors by the norm of
their field component only. The three baseline charges are -4, 0, +4;
verify exact support of B0, B1, B2 (differences 0; +/-2; 0 or +/-4).
At this root the projected first-order matrix is therefore exactly zero.
A second-order entry is the direct B2 entry minus the response through
B1, the inverse of B0 on the intermediate charge, and B1 again.
Retain G1 in both B1 off-diagonal blocks: elimination with the bordered
pencil differentiates the constraint too. For the two rival couplings
the unique intermediate charges are -2 and +2 respectively; no inversion
of the singular three-mode cluster is needed.

Use exact arithmetic to form the charge-zero determinant and use 160-bit
outward FLINT balls to enclose its endpoint values and its derivative on
the bracket. Confirm the sign change and a derivative excluding zero.
Use the first physical coordinate (in the fixed frame/color/spin order)
whose deleted principal minor is verified invertible on the entire
bracket. Set that coordinate to 1, solve the other rows and normalize by
the field part. This is a continuous extension through the slab, a
nullvector only at the root. At the root the unused row vanishes by the
Schur determinant identity. The twist columns have no gauge multiplier.

Enclose each small linear solve with FLINT's rigorous solve and verify
invertibility separately by a point inverse C and outward row-sum bound
`||I-C A||_infinity<1/2`. Record these bounds. Use the same single
interval for all blocks, no subdivisions. Serialize exact dyadic endpoints
and outward decimal bounds. No approximate-only solve or rounded matrix
may enter the certificate.

## Gates, in order

1. Red on missing implementation. Plant an exact bounded solve, a minor
   chart with nonzero gauge multiplier (normalization must ignore it), a
   three-mode coupling with known second-order norm and nonzero moving
   gauge contribution, an exactly cancelled coupling, and refusals for
   unresolved invertibility and incorrect charge support. Kill the
   designated tests by in-memory removal of the virtual term and of G1;
   both must go red and restoration must return green.
2. Verify hashes, exact Hermiticity and support, and exact twist identities.
   The q=0 bordered determinant must have degree 13, opposite nonzero
   endpoint signs and a derivative excluding zero on the registered
   slab. Full gauge rank must be verified by the Gram matrix; all other
   charge blocks must be invertible except the two twist lines. The
   certified principal minor and root identity leave one q=0 null line.
3. At fixed precision enclose both charge couplings on the whole slab.
   Require each modulus to exceed 1/20 and the pair norm to exceed 1/10,
   with pair-norm enclosure width at most 1e-6. The looser external
   comparison is agreement with the previous printed norm to 1e-7:
   the enclosure must be inside that radius of the float receipt.
   If a gate fails, keep the refusal and do not retune precision, the
   bracket, the direction, or the thresholds.

The output is a certificate for the coefficient of e^2 in this
specified model at the pinned root; the nonzero result does not provide
a finite-e remainder bound. Do not edit the engine, prior receipts,
papers, or deposits. No commit, push, public release, or outreach.
