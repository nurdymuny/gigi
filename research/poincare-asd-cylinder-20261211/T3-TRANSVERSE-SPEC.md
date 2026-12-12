# The homogeneous transverse action Hessian at t=3

Frozen locally on 2026-12-11 before implementing the Hessian or reading any
target eigenvalues. One saved nine-coordinate curve, one discretization.
No new instanton solve, mesh or tolerance sweep, paper edit, commit, or push.

## Input and second variation

- Use the nine-coordinate Chebyshev coefficients in `action-t3-full/action-path.json`
  (SHA-256 `a0ca7a4fc879d02c689e3489bc05d03c5939b7167f077cef238af6c29e3e7d8e`)
  and its receipt
  (`7457c02eb84e2da6bfae83cea81a06e6f68ef48ed0234bb0f0ccd27350544ae8`).
  Keep the finite interval [-20,20], 40 elements, degree 14 and 29-point
  element quadrature. Read the original nine coordinates and their physical
  derivatives at quadrature points. Do not project the background to the plane.
- Use kinetic Cartesian coordinates `x = diag(1/sqrt(3),1,1) M`, flattening
  row-major. Write `T(x) eta = x Omega(eta)` for the three infinitesimal color
  rotations. The gauge-reduced kinetic density is
  `min_eta |xdot - T(x) eta|^2`. At each quadrature point put
  `eta0 = (T^T T)^-1 T^T xdot` and `u = xdot - T eta0`.
  For a variation `v`, let `w = vdot - T(v) eta0` and
  `b = T^T w + T(v)^T u`. The reduced kinetic Hessian is
  `2 (|w|^2 - b^T (T^T T)^-1 b)`. This is the Schur complement of the
  time component, including the term from differentiating the gauge generator.
  Add the exact Hessian of the magnetic curvature squares, including their
  curvature-times-second-derivative term (not Gauss-Newton).
- Use the horizontal space `ker T^T` at each time. The two longitudinal
  generators are the horizontal projections of `E00` and
  `(E11+E22)/sqrt(2)`. For the four normals project
  `(E11-E22)/sqrt(2), (E12+E21)/sqrt(2), E01, E02` orthogonally to both
  the gauge generators and the original two plane generators. This makes the
  two spaces orthogonal and recovers the usual plane and its physical normals
  on a planar curve. Differentiate the basis as well as its polynomial
  amplitudes. This is a fixed-frame normal diagnostic, on the unmodified
  background, with six physical directions in the combined space.
- Use zero endpoint variations and no clock pin. Gauge rank is checked at
  the interior quadrature nodes; never invert at the flat theta endpoint.
  Normalize the gauge columns collectively by the Frobenius norm of the
  background before the projector solves. Refuse for nonfinite values, a
  smallest singular value below 0.05 in the normalized gauge or gauge-plus-plane
  frame, a Gram minimum below 0.1 in the combined amplitude basis, or a
  gauge/normal orthogonality defect above 1e-12.

## Controls and readouts

- Before the target, test projector orthogonality and the analytic basis
  derivative against finite differences. Check the reduced Hessian against a
  centered second difference of the independently evaluated reduced density
  at a planted non-diagonal moving field (error <= 2e-6 times max(1, abs(value))).
  A mutation that drops the gauge Schur correction must fail this control.
  Exercise a constant color rotation as an invariance check and use a planted
  generalized pencil to verify that removing a clock direction cannot erase
  another negative direction.
- Verify endpoint and clock values to 1e-12, adjacent polynomial values to
  5e-12, and the saved action to 5e-12. The temporal-gauge free discrete gradient
  (on the old endpoint-and-clock domain) must be <=2e-11 in nodal coordinates.
  Require assembled Hessian/mass symmetry to 1e-12 relative. Repeat no solve
  of the path itself.
- Use the kinetic L2 mass, and eigenvalues of D^2 I (not half the Hessian).
  Report the lowest three algebraic eigenvalues of the four-normal restriction,
  the released six-direction operator, and the six-direction operator on the
  mass-orthogonal complement of the projected time tangent. For the clock
  direction, project the saved horizontal velocity into the same Dirichlet
  space using the mass inner product, record its relative L2 projection error
  (<=1e-5), Rayleigh quotient (absolute <=1e-6), and overlap with the released
  lowest eigenspace (>=0.999 with the lowest eigenvector, whose eigenvalue
  must have absolute value <=1e-6). Report the norm of the clock residual
  in mass-whitened coordinates; require <=1e-4. Apply the clock constraint to
  the combined space, not the normals alone.
- Require normalized eigensolve residual <=1e-8 in the mass-whitened operator
  (for the constrained problem, on the constrained space). Classify a lowest
  value >1e-7 as resolved positive, <-1e-7 as resolved negative, and otherwise
  unresolved. The sign is an outcome, not a gate. If controls fail, report the
  failure rather than retuning. Report the normal weight of the lowest
  clock-deflated mode to distinguish a mixed or longitudinal mode from the
  four-normal restriction.
- These are numerical Ritz values for one quadrature-discretized finite-time
  homogeneous action. This is not interval certification, a full-cylinder
  spectrum, a result for spatially varying fields, or a quantum determinant.
