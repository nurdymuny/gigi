# Step 4: an odd axial parity cost at charge three

Freeze before running the new comparison. Base `9ebc647c`. Same
undressed colour-singlet reduced SU(2) form, t = 3, s = 1. Both signs of
charge three; the same five T8 couplings, exact ceilings and pinned
receipt. Do not reclassify other charges.

## Geometry

Keep the axial/transverse split from the charge-four proof. With rows
2 and 3 fixed and independent, let n be their cross product and let Q
be the colour half-turn about n. This is a proper rotation: it reverses
both transverse rows, preserves n, and reverses the component of row 1
in their plane. Combining Q with the spatial half-turn in rows 2 and 3
leaves those rows fixed. On a singlet of charge m, acting on row 1 by Q
therefore multiplies the state by (-1)^m.

In row 1 the existing potential is a three-dimensional oscillator of
frequency sqrt(t), with its centre shifted along n only. At odd m
the two in-plane oscillator coordinates have joint odd parity, so their
total Hermite degree is at least one. The axial form pays an additional
sqrt(t). This must be proved on each fixed-transverse fibre, then
integrated in the original form. The dependent transverse pairs have
Lebesgue measure zero; do not divide by n there or impose a condition on
them. No derivatives of a transverse-dependent frame are used.

The transverse estimate is unchanged. The predicted bound is

    (5/2) sqrt(t) + sqrt((9 + m^2)/t) at m = +/-3,

which at t = 3 is the sum sqrt(75/4) + sqrt(6). Enclose the two
radicals with guard digits using exact rational/integer arithmetic,
then round the sum outward on the same ten-place lattice used before.
Compare its lower endpoint strictly to every unchanged T8 ceiling.

## Gates

1. Run the exact old row-split formula with the ordinary axial
   zero-point energy first. It must refuse at the first registered
   ceiling. Enable odd parity only after that executable red gate.
2. Verify the proper half-turn, its action on both transverse rows and
   the shifted centre, and the sign on a charge-three singlet. Include
   even-charge and non-singlet negative controls so neither odd charge
   alone nor a full axial inversion can stand in for the mechanism.
3. Independently check the zero-coupling charge-three oscillator
   polynomial (q1 dot z)(z dot z) and its conjugate, z = q2 + i q3.
   Exact Gaussian moments must check the raised axial cost and the
   unchanged transverse derivative pairings. Replay the charge-four
   geometry, origin-vacuum and origin-splitting controls.
4. The release test must evaluate both charge signs and reject an
   unequal sign result, a tie, or removal of the odd axial upgrade.
   Removing the transverse drift still gives a weaker positive
   margin, so catch it with the independent exact-radicand contract,
   not an artificial ceiling failure. Preserve the exact T8 provenance
   and replay charge four, five and six receipts byte-for-byte.

No model change, altered threshold, eigensolve, cutoff, or grid.
Do not claim the Ritz-specific finite-coupling controls or a new
eigenvalue. Commit and push only after the proof and all gates pass.
