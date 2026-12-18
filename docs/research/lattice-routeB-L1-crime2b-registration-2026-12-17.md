# Route B, L1 step 2b: the same comparison with the midpoint-read lift (registration)

Bee Rosa Davis · 17 December 2026 · **Registered before computing.** Follows step 2 (registration `a50a9ac0`,
Amendment 1 `c417e805`, results `12f33a3e`, corrected `feb26763`).

## In plain words

Step 2 compared variant (c) with the exact Hessian on the field rebuilt from each lattice field by the pinned untwisted
Whitney lift. The mass passed the registered reduction test. The energy fell only slightly from level 1 to V2w and
missed the registered 1.6× drop.

Step 2b changes only the lift. Each stored edge value is carried to its edge's midpoint before it becomes a Whitney
coefficient. Everything else is unchanged:
- variant (c), the operator being tested;
- the five meshes and the norm;
- the independent reference procedure, the certificate and the scoring rule.

It asks two separate questions. The midpoint lift could pass the first and fail the second.
- **A.** On each mesh, does changing only the lift remove most of the energy discrepancy?
- **B.** Under refinement (level 1 → V2w), does the remaining discrepancy shrink by the registered factor?

**What a pass would show.** That the discrepancy is sensitive to how the edge values are read. It would not prove the
commutator mechanism I offered in step 2, and it would not close the convergence theorem.

## Disclosed up front: the exploratory sample

After the step 2 pilot I ran a floating, uncertified sample with this lift: 200 random cells per mesh, receipt
`research/lattice-bridge-20261214/routeB_L1_crime_diag_sample.json` in `12f33a3e`. It motivated the lift and informs
these predictions. **It does not score them.** Its maxima over the sample (on the moved meshes the samples missed the
worst cells):

| mesh | energy, pinned | energy, midpoint | mass, pinned | mass, midpoint |
|---|---|---|---|---|
| level 0 | 5.790 | 0.303 | 0.404 | 0.251 |
| level 1 | 22.11 | 0.461 | 0.575 | 0.282 |
| V2w | 21.31 | 0.213 | 0.236 | 0.128 |
| moved level 1 | 185.5 | 1.657 | 2.118 | 0.815 |
| moved V2w | 60.21 | 0.365 | 0.417 | 0.198 |

## The lift, pinned

**Storage.** Unchanged: the scheme's field X_e lives at the edge's lower vertex x_e.

**The midpoint.** m_e is the midpoint of the great-circle arc from x_e to y_e. It is also the radial image of the chord
midpoint (x_e + y_e)/2, which is where the flat Whitney edge has its midpoint.

**The coefficient.** Y_e = P(m_e ← x_e) X_e. Here P is the parallel transport of the background A = sθ along the arc,
in the scheme's convention (dT/dt = T·A(γ′), the convention of the link transports U_e).

**In code.** Y_e = Ad(V_e)ᵀ X_e, with V_e the background at s/2 (`stageB_measure.Complex.background(s/2)`).
- Ad(V_e) maps a value at m_e to x_e, as Ad(U_e) maps a value at y_e to x_e.
- V_e is the square root of the full-edge transport U_e, and it equals the transport to the geometric midpoint. Along
  the arc γ(t) = x_e·exp(tφu) (with x_e⁻¹y_e = exp(φu)), θ(γ′) = φu is constant. So the transport is the one-parameter
  subgroup exp(t·sφu): it is U_e at t = 1 and V_e at t = ½, the principal root, of angle sφ/2 < π/2.
- Gate L1 checks this against an independent integration of the transport ODE.

**The lifted field.** w̃(X) = Σ_e Y_e W_e: the Whitney forms of the flat cells, carried radially, as in step 2.

**The exact blocks.**
- Ã_t = T_tᵀ A_t T_t, Ñ_t = T_tᵀ N_t T_t and L̃_t = T_tᵀ L_t T_t.
- A_t, N_t and L_t are step 2's enclosures.
- T_t is block-diagonal over the cell's six edges, with blocks Ad(V_e)ᵀ.
- V_e is enclosed by interval arithmetic on the exact (radially projected) vertices: the half-angle formula applied
  twice. Ad(V_e) is enclosed with the same bound the scheme's certified builder uses for Ad(U_e).
- The norm is the same formula, ∫(|d_A w̃|² + |w̃|²), evaluated on the new lifted field.

**At s = 0.** V_e = I and T_t = I exactly, so the two lifts coincide.

## Lift gates (before scoring; if L1–L3 fail, nothing is scored)

| gate | check | tolerance |
|---|---|---|
| L1, the geometric midpoint | an RK4 integration of the transport ODE of A = sθ along the arc from x_e to m_e equals V_e (step 2's gate code), on 200 sampled edges per mesh | relative 10⁻¹⁰ |
| L2, reversal | every edge of all five meshes: the reversed reading X_{y→x} = −Ad(U_e)ᵀ X_e, carried to the midpoint with a half transport computed independently for the reversed arc, gives −Y_e | relative 10⁻¹³ |
| L3, conformity | for random X, the tangential traces of w̃(X) on sampled shared faces agree between the two cells, each using its own T_t built by the runner's code | relative 10⁻¹² |
| L4, reproduction | the pinned lift, recomputed in the same run, reproduces step 2's certified per-mesh intervals (energy and mass, lower and upper) | 12 significant digits |

**Kept from step 2.**
- **Recomputed:** W0a (the partition), W2 (radii of Ã, Ñ and L̃ at most 10⁻⁴) and W3 (the sums).
- **Carried over:** W1 and W5. They test the reference's per-point procedure, which is unchanged.

**W4 is a diagnostic in 2b, not a stop gate.** At s = 0 the lifts coincide, so step 2's s = 0 numbers are 2b's.
Changing the lift cannot fix the pinned rule's quadrature error. Step 2's W4 miss stays on record: the level-0 mass,
certified in [4.475·10⁻⁶, 4.493·10⁻⁶], and level 1's resolution-limited bounds.

## Diagnostic (not scored)

**D1, the interpolant defect.** On 2,000 sampled edges per mesh, with random cell values X, I integrate the twisted
interpolant of the lifted field along each edge. I use step 2's Duhamel quadrature, which does not use the lift's
formula. I report max |I_h(w(X))_e − X_e| / |X_e| for both lifts.

The expectation, not scored: about first order in h for the pinned lift and about second order for the midpoint lift.

## Scoring

Both lifts are certified in the same run. Everything else is as in step 2:
- the five meshes at s = 1/2;
- the rule sizes of step 2's Amendment 1;
- the reference procedure, the certificate and its ladder;
- the lower-bound procedure.

| test | prediction |
|---|---|
| A, the lift (each mesh) | on each of the five meshes, the midpoint lift's certified upper bound for the worst local energy error is at most half the pinned lift's certified lower bound from the same run. Step 2's pinned lower bounds, rounded down, were 5.789, 22.09, 21.29, 494.6 and 287.5. |
| B, refinement | for the midpoint lift, 1.6 × the certified upper bound on V2w ≤ the certified lower bound on level 1, for the energy; the same, separately, for the mass |
| C, resolution | every cell resolved, for both lifts, on all five meshes |

**Reported, not scored.**
- the mass under both lifts on every mesh;
- the moved family (moved level 1 → moved V2w) under both lifts;
- max ε_t/h_t and the quantiles.

## What each outcome would show

- **A passes.** On these meshes the energy discrepancy is sensitive to how the edge values are read. Not that the
  commutator mechanism is proved, and not that the convergence theorem is closed.
- **A passes and B fails.** The lift removes most of the discrepancy, but what remains does not shrink by the registered
  factor on this mesh pair. That is not a verdict on asymptotic convergence.
- **B passes.** The registered reduction holds on this mesh pair. That is not a mesh-uniform consistency theorem.
- **A fails.** Changing only the lift does not remove most of the discrepancy on some mesh. The exploratory sample was
  not a certified worst case.

## Not in scope

Variant (c) is unchanged. Compactness, the rate, M0 and the quantum track are untouched.
