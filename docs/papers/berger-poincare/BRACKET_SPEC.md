# Alpha versus theta: endpoint certificate

This check follows the floating-point replay. The endpoints are chosen around
the two previously located crossings, so this is a verification check, not a
blind detection experiment. No engine calls or lattice computations.

- Observable: the relative transverse one-loop energy, in unit-radius
  Yang--Mills units. Compare alpha to theta only.
- Exact rational endpoints and proposed signs: 0.48220 (-), 0.48222 (+),
  2.11166 (+), 2.11168 (-).
- Compute character weights over the integers in the quadratic character
  field. Evaluate the integrated heat trace above T = 1/20000 using Arb balls
  and the explicit transverse spectrum through j = 1800. Bound the omitted
  sectors and the entire integral below T analytically, as in the manuscript.
  Do not replace either remainder by a cutoff-difference estimate.
- A sign passes only if the final enclosure excludes zero in the expected
  direction. All four must pass. Exact round offsets (7/90, 187/90) form a
  separate algebraic control, not a substitute for the four signs.
- A pass proves at least one zero in each open bracket by continuity. It does
  not count all crossings, certify a simple zero, or assert a dressed or
  nonperturbative ordering.
