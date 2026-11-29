# Step 4: the paired transverse floor at charge two

Freeze before running the new comparison. Base `28eb17e8`. Keep the
undressed colour-singlet reduced SU(2) form, t = 3, s = 1, the original
T8 digest, and the five exact pairs of couplings and neutral ceilings.
Register both signs of charge two only.

## Geometric construction

Keep the axial form of the charge-four argument, with its ordinary
zero-point cost 3 sqrt(t)/2. At fixed axial row x of length r, split
the other two rows into components along x and perpendicular to x.
The longitudinal components form one real two-plane. Identify each
perpendicular colour plane with the complex numbers, and combine the
two row variables into circular coordinates with opposite spatial
rotation signs. This must be a real orthogonal change of variables
on the six transverse coordinates.

With u = 1/sqrt(t), verify that the three plane frequencies are
u, |u + gr| and |u - gr|. The last one can vanish. Under the colour
stabilizer of x, the circular coordinates rotate with the same sign;
under the spatial charge circle they rotate with opposite signs.
For angular indices l0, l+, l-, a singlet has l+ + l- = 0, while the
charge is l0 + l+ - l- up to the overall convention. A two-plane
oscillator of frequency w costs at least w(1 + |l|) at angular index
l. At w = 0 use only nonnegative kinetic energy.

The paired cost uses |u+gr| + |u-gr| >= 2u; the angular triangle
inequality then gives a uniform transverse floor u(3 + |m|).
Add the unchanged axial cost. For m = +/-2 the predicted floor
is 19/(2 sqrt(3)), with square 361/12. This separates the form,
not the wavefunction, and takes no axial derivatives in the moving
colour frame. It must hold on the original form core, including
both sides of the soft frequency and its zero.

## Locked gates

1. Run the old axial/transverse projection bound at charge two with
   the new CLI route, before enabling the paired estimate. The real
   T8 comparison must refuse the first ceiling.
2. Verify the exact block identity and the two circle actions with
   a symbolic model and both angular signs. Check a longitudinal
   carrier and a paired circular carrier at zero coupling. At the
   soft point plant an unpaired charge-two carrier that beats the
   proposed transverse floor when colour singletness is removed.
   This mutant must fail the singlet rule. Check both sides of the
   soft point without dividing by its frequency.
3. Require both signed inputs, the exact radicand and enclosing
   decimals, five strict inequalities, the unchanged T8 provenance,
   and replays of charge three through six byte-for-byte. Refuse a
   tie, disagreeing sign, or substitution of the previous bound.
4. Replay exact geometry, harmonic, vacuum and origin-splitting
   controls. No model change, finite-coupling Ritz cutoff, grid, or
   eigensolve. Report a form lower bound, not an eigenvalue.

Commit and push only after all gates pass. Do not reclassify charge
one or mark H8 closed.
