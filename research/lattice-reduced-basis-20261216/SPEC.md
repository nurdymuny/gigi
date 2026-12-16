# Registered check: reduced-basis contribution to the lattice-bridge error budget

Draft follow-up to the lattice bridge, before implementation or scored runs.
Use level 1 and V2w only, at the prescribed restricted midpoint (round sphere,
`s = 1/2`), and all 41 admissible `2I x 2I` blocks. Compare link and site
multiplicities to the original receipts at `342ee25f`. Do not edit those
receipts, rerun any spectral counts, change the meshes or publish anything.

## Question and scope

Does an explicit replacement real chart have a proved spanning lift and a
small reduced-basis error? The old routine used a max-entry intertwining
defect as if left multiplication by an orthogonal fibre matrix preserved
that norm, and did not by itself prove that its proposed columns span.
This check is conditional on the group's exact action on the prescribed
mesh incidence and on the stated list of irreps. It checks the recorded
orbit partitions and transport convention; it is not an exact reconstruction
of the convex hull or a proof of H, M or G equivariance on the hull.

## Exact comparison chart

On an orbit of size n, let D be the unitary block, B the orthogonal fibre
transport, and K the stabilizer. In Frobenius inner product
`P(T) = sum(B_h^* T D_h for h in K)/|K|` is an orthogonal projection.
Bound `||P(T)-T||_F` by the maximum *Frobenius* defect `||T D_h-B_h T||_F`,
including coefficient and evaluation errors. Its rank is the integer
`sum(tr(B_h^*) tr(D_h) for h in K)/|K|`; enclose it and isolate one integer.
Treat proposed entries of T as exact binary64 dyadics. SVD or an equivalent
floating eigensolver proposes columns, but supplies no rank bound.

Use `J = E conjugation`, the signed monomial map from the SU(2) fundamental
structure, symmetric powers, Galois conjugation and tensor products.
Each admissible product has `J^2 = 1`. Impose `T E = conj(T)` exactly on
the dyadics. Take `w` to be the normalized `e0 + E e0` (or a fixed real
unit vector in the trivial block). The exact normalized lift is
`sqrt(d/n) B_g P(T) D_g^* w`; it is real and independent of coset
representative. Averaging over the group and using Schur orthogonality
identifies its Gram matrix with the projected intertwiner Gram matrix.
If the candidate intertwiner Gram defect is at most b and the column
projection errors have Euclidean norm a, the lifted Gram defect is at most
`b + (2 sqrt(1+b) + a) a`. A defect less than one proves independence;
the isolated rank proves spanning. Empty orbits have certified rank zero.

The comparison lift uses the stored dyadic T, approximate D and B,
and rounded w and normalization as constants, with products interpreted
exactly and their real part taken. Bound each column by telescoping the
transport, normalization, seed and projection errors and summing in
Frobenius norm. The basis operator-norm bound for disjoint supports is
the maximum orbit bound. Floating evaluation of this lift (if used to
assemble a pencil later) and matrix/inertia arithmetic are separate.

## Stop gates (both meshes)

1. Compare coefficient inputs against interval evaluations of exact group
   coordinates, polynomial irreps and midpoint link data. Use outward
   bounds, allowing binary64 kernel errors only with explicit bounds;
   no fitted real structure or use of residuals as rank evidence.
2. Every link/site index occurs once, all orbit-stabilizer products are
   14,400, all character ranks isolate a unique integer, and all ranks
   reproduce the archived per-orbit and per-block multiplicities. The
   dimension-weighted totals must cover both original field spaces.
3. Every Gram defect bound is strictly below `1/100`, and both full-chart
   basis distance bounds (link and gauge) are at most `1e-6` on each mesh.
4. Report the induced basis-only bounds in units of `||H||`, `||M1||`
   and `||G^* M1||` in the reduced matrices `V^* H V`, `V^* M1 V`,
   and `W^* G^* M1 V`, respectively. Do not use old sign margins as a gate.

Test before the scored run: a left orthogonal multiplier that enlarges the
max-entry defect, ambiguous character rank, duplicate candidates, invalid
real structure/candidate, empty rank, disjoint-orbit maximum, and a small
exact nontrivial orbit with a planted wrong proposal. A missed gate is a
refusal, recorded separately. No threshold adjustments after a run.

Passing closes the basis contribution only for the replacement chart under
the scope above. In particular it does not retroactively certify any old
bordered inertia sign, close its arithmetic/constraint budget, prove exact
mesh geometry, or support a convergence-rate claim. Keep this work a draft.
