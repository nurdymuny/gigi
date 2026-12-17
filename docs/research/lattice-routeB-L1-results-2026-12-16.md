# Route B, L1: twisted consistency at the face level (results, with the proofs)

Bee Rosa Davis · 16 December 2026 · Results of the checks registered in
[the L1 registration](lattice-routeB-L1-twisted-consistency-registration-2026-12-16.md), with the proofs they support.
This note covers the face-level part (N0, N1 and one exploratory fit) and, in its last section, the global checks N2–N4.

**Receipts** (in `research/lattice-bridge-20261214/`):
- `routeB_L1.py` → `routeB_L1_N1.{json,log}`;
- the exploratory leading-term fit, `routeB_L1_leading.py` → `routeB_L1_leading.{json,log}`.

## In plain words

**The twisted curl is consistent to second order, locally, without any symmetry.**
- Per triangle, the lattice's curl differs from the smooth covariant curl by a first-order term.
- That term has an exact form: minus a third of the commutator of the triangle's curvature with the sum of the two edges
  leaving the base point. The fit gives κ = −0.333 on all four meshes, against −⅓ predicted.
- Averaged over the triangle's three base points, this term cancels identically, leaving a second-order error.
- The cancellation is an identity inside each triangle, so moving the vertices at random changes nothing. It holds on
  the moved meshes exactly as on the symmetric ones.

**Variant (c) already does that averaging,** through its average over vertex orderings. So the scheme's averaging is not
a cosmetic fix for vertex labels: it is the proof mechanism for second-order consistency of the twisted curl.

**All four registered face-level predictions hold.**

**This is one of the three lemma steps, at face level.** Still to do:
- the global energy statement;
- the curvature term (the registered risk, whose check is still running);
- the twisted mass;
- the rigorous remainder constants.

## The lemmas

**L1a, exactness.** For a smooth su(2)-valued 1-form a and a geodesic triangle f = (x, b, c), the lattice linearised
holonomy L⁽ˣ⁾(I_h a) equals the exact linearised holonomy of A + εa around f, read at x.

*Proof.*
- I_h a on each oriented edge is the first variation of that edge's transport (Duhamel), read as U → exp(εX)U.
- The face holonomy is the product of the three edge transports, so its first variation is the sum of the edge
  variations, each carried to x by the transports before it.
- That sum is exactly L⁽ˣ⁾ = X_xb + Ad(U_xb) X_bc + Ad(U_xb U_bc) X_cx. ∎

**L1b, the leading term.** With F_f = log hol_f(A) read at x,

E⁽ˣ⁾ = L⁽ˣ⁾(I_h a) − Φ⁽ˣ⁾(a) = −⅓ [F_f, X_xb + X_xc] + R_f,  with |R_f| ≤ C h_f⁴.

*Sketch.*
- **The gauge.** Work in the radial gauge from x, in which A′ = O(F r). The transports along the two edges leaving x are
  then trivial, and U′_bc = exp(F_f) + O(h⁴).
- **Expanding the lattice side.** Only one edge is not radial, and expanding its interpolant to third order gives
  ∮a′ + ½[F_f, X_bc] + [F_f, X_cx].
- **Expanding the smooth side.** Φ⁽ˣ⁾ = ∮a′ + ∫_f [A′ ∧ a′], and the second term is −⅙[F_f, X_xb + X_xc].
- **The difference.** Using X_bc = X_xc − X_xb + O(h²|∇a|), the difference is −⅓[F_f, X_xb + X_xc].
- **What remains to write out.** The remainders are of order h⁴, multiplying ‖∇F‖‖a‖, ‖F‖‖∇a‖ and ‖F‖²‖a‖. Writing
  them with explicit constants is the next step.

**L1c, local cancellation.** The base-point average satisfies

Ē = ⅓[E⁽ˣ⁾ + Ad(U_xb) E⁽ᵇ⁾ + Ad(U_xc) E⁽ᶜ⁾],  with |Ē| ≤ C h_f⁴,

with no assumption on the mesh.

*Proof, given L1b.* Use the exact identities:
- Ad(U_xb) F⁽ᵇ⁾ = F⁽ˣ⁾ and Ad(U_xc) F⁽ᶜ⁾ = F⁽ˣ⁾, since holonomy logarithms at the three vertices are conjugate along the
  edges;
- Ad(U_xb) X_bx = −X_xb and Ad(U_xc) X_cx = −X_xc;
- Ad(U_xc) X_cb = −Ad(U_xc U_cb) X_bc.

Summing the three leading terms then leaves only −⅓[F, Ad(U_xb)(1 − Ad(H)) X_bc], where H = U_bx U_xc U_cb is the
holonomy of a triangle loop, 1 + O(F h²). That residue is O(h⁵). So Ē is the average of the remainders, O(h⁴). ∎

**For variant (c).** Each face's field is read at its first vertex in a uniformly random ordering, so the reading vertex
is uniform over the face's three vertices. The first-order cross term in the curl energy therefore involves the face
errors through Ē (carried to the tetrahedron's base), up to O(F h²) frame corrections. That is second order.

## Results

**N0, conventions: PASS** on every mesh.
- The transport ODE reproduces the lattice links to at most 2.2·10⁻¹⁵ (registered: 10⁻¹²).
- The Duhamel interpolant matches a finite difference of the perturbed transport to at most 1.6·10⁻¹⁰ (registered:
  10⁻⁸).

**N1, the face-level orders,** over 2,000 sampled faces and three fields per mesh (1,200 faces, all of them, on level 0):

| mesh | mean h | \|E\|/h³ max, RMS | \|E\|/h⁴ RMS | \|Ē\|/h⁴ max, RMS |
|---|---|---|---|---|
| level 0 | 0.6283 | 1.8474, 0.5583 | 0.8886 | 0.9824, 0.3564 |
| level 1 | 0.3382 | 1.6998, 0.3253 | 1.0186 | 0.9506, 0.1806 |
| V2w | 0.1552 | 1.6019, 0.3295 | 2.2778 | 0.8947, 0.1888 |
| moved level 1 | 0.3447 | 1.5774, 0.3125 | 0.9750 | 0.7783, 0.1691 |
| moved V2w | 0.1587 | 1.6773, 0.3193 | 2.1815 | 0.7435, 0.1812 |

| registered | outcome |
|---|---|
| N0 | **met** |
| N1-a: \|E\|/h³ within a factor of 3 across the three meshes, and \|E\|/h⁴ growing at least 2.5× from level 0 to V2w | **met**: maxima 1.85, 1.70, 1.60; RMS 0.56, 0.33, 0.33; growth 2.56× (narrowly; level 0 is pre-asymptotic) |
| N1-b: \|Ē\|/h⁴ within a factor of 3 across the three meshes | **met**: maxima 0.98, 0.95, 0.89; RMS 0.36, 0.18, 0.19 |
| N1-c: the same on the moved meshes (RMS of \|Ē\|/h⁴ within 3× of unmoved) | **met**: 0.169 against 0.181 on level 1, 0.181 against 0.189 on V2w |

**The leading term (exploratory, not registered).** κ is fitted by least squares in E⁽ˣ⁾ ≈ κ [F_f, X_xb + X_xc], over
500 faces and three fields per mesh (`routeB_L1_leading`).

| mesh | κ (predicted −⅓) | residual \|E − κP\|/h⁴, RMS |
|---|---|---|
| level 1 | −0.33361 | 0.1847 |
| V2w | −0.33305 | 0.1888 |
| moved level 1 | −0.33329 | 0.1715 |
| moved V2w | −0.33253 | 0.1805 |

## What this does and does not settle

- **It settles the face-level mechanism.** The lattice coboundary is exact on interpolants. The non-abelian Stokes error
  has an explicit leading term. Averaging over base points removes it locally, so second-order face consistency of the
  twisted curl does not depend on mesh symmetry.
- **It does not settle the energy-level statement.** The theorem needs consistency in the Strang sense, for discrete
  fields against their reconstruction. The face results are one ingredient.
  - The Whitney 2-form interpolation itself is not mean-preserving.
  - That affects interpolant-based energies even without any twist. A conforming eigenvalue argument handles it through
    the Galerkin structure, not through interpolant consistency.
- **The energy-level checks** are in the last section. The curvature term passes at second order; the twisted curl
  energy does not yet show its order.
- **The remainder in L1b** still needs to be written out with explicit constants.

## The global checks (N2–N4)

**Receipts:** `routeB_L1_global.py` → `routeB_L1_global.{json,log}`; the scoring is `routeB_L1_global_score.py` →
`routeB_L1_global_score.txt`.
- The continuum integrals agree between two quadrature rules to 3·10⁻¹⁰ or better, relatively, far below the errors
  measured.
- The tiny-loop extrapolation inside the continuum densities is not separately bounded.

**In plain words.**
- **The curvature term converges at second order on every mesh, the moved ones included.**
  - I had registered the opposite for the moved meshes: first order, because the 2-form interpolant is not
    mean-preserving. That prediction failed, so N2 as registered is not met, in the good direction.
  - Per the registration, this means a cancellation I have not identified. A candidate is variant (c)'s average over
    the 24 vertex orderings, the averaging that turned out to be the curl's mechanism at face level. That is a
    conjecture, with a cheap test: the same term with one fixed ordering per tetrahedron, on the moved meshes.
- **The mass converges between first and second order,** twisted and untwisted alike. So that comes from the Whitney
  mass on these meshes, not from the twist.
- **The twisted curl energy did not converge over this step.** This is the important open item.
  - The untwisted control's error falls about 3× per step.
  - The twisted one fell 1.3–1.7× on the unmoved meshes and not at all on the moved ones, to 0.37–0.45% at the finer
    level.
  - At level 1 its relative error (0.50–0.77%) is well below the untwisted one (1.5%). That suggests two error sources
    of opposite sign partly cancelling there. With two levels I cannot separate a cancellation from a stall.

**Results.** Each entry is the factor by which the error falls from the coarse mesh to the fine one, for the three
fields. The reference factors are h_coarse/h_fine and its square.

| check | unmoved: level 1 → V2w (h ratio 2.107; second order 4.44×) | moved: 1m → 2wm (2.069; 4.28×) | verdict |
|---|---|---|---|
| N2, curvature term | 4.5, 7.96, 4.17 | 4.62, 10.87, 4.17 | unmoved half met; moved half (registered first order) **not met**: second order there too |
| N3, mass, twisted | 2.71, 2.96, 2.87 | 2.4, 2.76, 2.62 | diagnostic |
| N3, mass, untwisted | 3.18, 3.48, 3.48 | 2.95, 3.34, 3.32 | diagnostic |
| N4, curl, twisted | 1.37, 1.33, 1.72 | 0.72, 0.68, 1.2 | diagnostic: no convergence shown over this step |
| N4, curl, untwisted | 3.13, 3.09, 3.1 | 2.97, 2.9, 2.93 | diagnostic |

The second field's curvature error changes sign between the levels (−0.000791 to +0.000099 unmoved, −0.001873 to
+0.000172 moved), so its factor is not a rate.

**What this means for the lemmas.**
- The face-level lemmas L1a–c stand.
- The energy-level statement is now the real question. The interpolant's curl energy is the quantity a consistency
  lemma bounds, and it does not yet show its order.
- Two checks, to register before running, would settle the next step:
  - split the twisted curl-energy error into its 2-form interpolation part and its face-error part, on the existing
    meshes;
  - the ordering-average test for the curvature cancellation.
- A third mesh level would also separate a cancellation from a stall, but no such mesh exists yet.
