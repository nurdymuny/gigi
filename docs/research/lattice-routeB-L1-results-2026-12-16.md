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
- The split is now done; see the next section.

## The curl-energy split (registered `414ef811`)

**Receipts:**
- `routeB_L1_split.py` → `routeB_L1_split_{a,2w,2wm}.{json,log}`, from three parallel processes: levels 0 and 1 and
  moved level 1 with the global gates G1 and G2, then V2w, then moved V2w;
- the scoring, `routeB_L1_split_score.py` → `routeB_L1_split_score.txt`.

**In plain words.**
- **The stall is a cancellation.** The twisted curl energy's error is two parts of opposite sign, both measured against
  the same continuum energy.
  - The interpolation part is negative; the face-error part is positive.
  - At level 1 they nearly cancel: −1.75% to −1.80% against +1.01% to +1.25%, leaving −0.50% to −0.77%.
- **The face errors are second order at the energy level,** on the scrambled meshes too. The face-error part falls
  5.1–5.5× per step, an effective order of 2.19–2.35 over the step. This is the energy-level counterpart of the
  face-level cancellation, delivered by variant (c)'s ordering average.
- **The slow part is the 2-form interpolation.** It falls 2.56–2.82× per step, an effective order of 1.29–1.39. At
  s = 0 this part is exactly the untwisted control, so it is the ordinary Whitney interpolation, not the twist.
- **The split itself is checked.**
  - The rebuilt form reproduces the scheme's energy to 1.9·10⁻¹⁴.
  - At s = 0 the face-error part vanishes to 1.9·10⁻¹².

| gate | measured (rounded up) | tolerance | verdict |
|---|---|---|---|
| G1, the closed-form density against the tiny loops | 6.9·10⁻⁸ | 10⁻⁷ | pass |
| G2, the continuum recomputed against the recorded values | 1.6·10⁻¹¹ | 10⁻⁸ | pass |
| G3, the rebuild against X·K_W·X | 1.9·10⁻¹⁴ | 10⁻¹⁰ | pass |
| G4, the 64-point face rule against 144 points | 3.3·10⁻¹² | 10⁻⁹ | pass |
| G5, the face-error part at s = 0 | 1.9·10⁻¹² | 10⁻⁹ | pass |

The parts' sum reproduces the global checks' N4 numbers to 6.1·10⁻¹⁶.

**The signed parts at s = 1/2,** per field:

| mesh | h | r_int | r_face | total |
|---|---|---|---|---|
| level 0 (not scored) | 0.6283 | −0.144391, −0.138149, −0.140795 | 0.033933, 0.034131, 0.025225 | −0.110458, −0.104018, −0.11557 |
| level 1 | 0.3881 | −0.017999, −0.017502, −0.017717 | 0.012486, 0.012482, 0.010057 | −0.005512, −0.00502, −0.007661 |
| V2w | 0.1842 | −0.006476, −0.006196, −0.006317 | 0.002446, 0.002421, 0.001868 | −0.00403, −0.003775, −0.004449 |
| moved level 1 | 0.4856 | −0.016779, −0.016352, −0.0165 | 0.013958, 0.013871, 0.011275 | −0.002821, −0.002481, −0.005225 |
| moved V2w | 0.2347 | −0.006566, −0.006286, −0.006406 | 0.002657, 0.002631, 0.002047 | −0.003909, −0.003655, −0.004358 |

**The rates and the predictions.**

| step (h ratio; second order) | \|r_int\| falls by | \|r_face\| falls by | effective orders, interpolation / face |
|---|---|---|---|
| level 1 → V2w (2.107; 4.44×) | 2.78, 2.82, 2.8 | 5.11, 5.16, 5.38 | 1.37–1.39 / 2.19–2.26 |
| moved level 1 → moved V2w (2.069; 4.28×) | 2.56, 2.6, 2.58 | 5.25, 5.27, 5.51 | 1.29–1.31 / 2.28–2.35 |

| registered | outcome |
|---|---|
| S1: at the coarse mesh, r_int < 0 and r_face > 0 for every field | **met** on both steps |
| S2: \|r_face\| falls by at least 3× | **met** on both steps (5.11× at the least) |
| S3: \|r_int\| falls by at least 2.5× | **met** on both steps, narrowly on the moved one (2.56× at the least) |

**What this means for the lemmas.**
- **The twist-specific obligation behaves at second order.** At the energy level, the face-error part is second order
  on both mesh families. The concrete lemma is to write out L1b's remainder and carry L1c's cancellation through the
  ordering average into the assembled energy.
- **The interpolation part is the untwisted Whitney mechanism,** and the interpolant energy is not the yardstick for
  the spectral theorem.
  - For the untwisted Whitney complex, eigenvalue convergence comes from bounded commuting projections and the
    Galerkin structure, not from interpolant energies ([B1](lattice-routeB-B1-literature-2026-12-16.md)).
  - The same slow interpolation part appears here, unchanged in character.
- **Still open:**
  - the ordering-average test for the curvature term's cancellation (N2);
  - the twisted mass;
  - the gauge-slice lemma;
  - the spectral comparison.

## Local versus global errors, and the ordering average (registered `e29608dd`)

**Receipts:**
- `routeB_L1_local.py` → `routeB_L1_local_{a,2w,2wm}.{json,log}`;
- the scoring, `routeB_L1_local_score.py` → `routeB_L1_local_score.txt`.

**Why this check.** The moved meshes come from independent random moves of each vertex. A first-order local error
whose sign varies at random would largely cancel in a global sum and could pass for second order. So the same errors
were measured per tetrahedron and per vertex star.

**In plain words.**
- **The twist part is second order locally.** The face-error part of the curl energy falls 5.2–5.9× per step in
  every tetrahedron's error density, and 5.1–5.4× per vertex star, on both mesh families.
  - So the split's second order on the moved meshes was not a statistical accident; it holds tetrahedron by
    tetrahedron.
  - So the energy lemma for the twist can start from a local bound. A local bound is an ingredient, not the lemma: the
    error still has to tend to zero in the spectral argument's global norm, for discrete fields as well as
    interpolants, as the number of cells grows.
- **The curvature term is not second order locally, and its global second order is a global cancellation.**
  - Its local error densities fall 2.6–2.85× per tetrahedron and 2.4–3.1× per star, on the symmetric and the moved
    family alike. That is between first and second order, like the interpolation part.
  - Yet its global error falls 4.2–4.6×.
  - So the cancellation happens at scales larger than a vertex star. It occurs on the symmetric family, where nothing
    is random, as much as on the moved one.
- **The ordering average matters globally, not locally.**
  - With a single ordering, the local densities are unchanged (ratio 1.000–1.001).
  - But the global error then falls only 2.84× and 0.75× for two of the three fields (3.03× and 1.48× on the moved
    step), against 4.5× and a sign change with the average.
  - So the average removes a coherent piece that is invisible beside the larger oscillating local errors, and that
    decides the global rate.

| gate | measured (rounded up) | tolerance | verdict |
|---|---|---|---|
| GA, the closed-form curvature against the tiny loops | 1.4·10⁻⁸ | 10⁻⁷ | pass |
| GB, per-tetrahedron continuum summed against the recorded values | 4.1·10⁻¹⁰ | 10⁻⁸ | pass |
| GC, per-tetrahedron scheme values summed against X·K_W·X and X·C_W·X | 2.5·10⁻¹⁵ | 10⁻¹⁰ | pass |
| GD, the summed face-error part against the split | 5.6·10⁻¹⁵ | 10⁻¹⁰ of C | pass |

**How much each error falls per step,** for the three fields:

| quantity | level 1 → V2w: tetrahedra / stars / global | moved level 1 → moved V2w: tetrahedra / stars / global |
|---|---|---|
| curvature term, 24-ordering average | 2.61, 2.8, 2.72 / 2.49, 2.69, 3.07 / 4.5, sign change, 4.17 | 2.67, 2.85, 2.81 / 2.42, 2.63, 3.03 / 4.62, sign change, 4.17 |
| curvature term, single ordering | 2.62, 2.8, 2.74 / 2.47, 2.65, 3.09 / 2.84, 0.75, 4.47 | 2.68, 2.86, 2.82 / 2.4, 2.59, 3.04 / 3.03, 1.48, 4.46 |
| face-error part | 5.17, 5.25, 5.35 / 5.11, 5.18, 5.3 / 5.11, 5.16, 5.38 | 5.6, 5.67, 5.9 / 5.25, 5.3, 5.42 / 5.25, 5.27, 5.51 |
| interpolation part | 2.91, 2.92, 2.95 / 2.71, 2.78, 2.81 / 2.78, 2.82, 2.8 | 3.01, 3.02, 3.04 / 2.52, 2.58, 2.61 / 2.56, 2.6, 2.58 |

The reference factors are 2.11× (first order) and 4.44× (second order) on the unmoved step, and 2.07× and 4.28× on
the moved one.

| registered | outcome |
|---|---|
| P1: the face-error part falls at least 3× per tetrahedron on both steps | **met** (5.17× at the least) |
| P2: the curvature term (average) falls at most 2.5× per tetrahedron on both steps | **not met**: 2.61–2.85×, between first and second order |
| P3: for the curvature term, stars fall at least 3× unmoved and at most 2.5× moved | **not met** on either step: 2.42–3.07× on both, so symmetry makes no difference |
| P4: the single ordering's density is at least 1.2× the average's on V2w and moved V2w | **not met**: 1.000–1.001 |

**What this means.**
- **The face-error part.** The second order of the twist part is a local, structural property: L1c's cancellation,
  carried through the ordering average, holds tetrahedron by tetrahedron. That is an ingredient of the energy lemma,
  not the lemma. The spectral argument needs the consistency error to tend to zero in its global norm, for discrete
  fields, as the number of cells grows.
- **The curvature term.** Its second order is not local, and it does not come from symmetry. None of my registered
  outcome rows fits; this is the case where the cancellation is global, on both families. It has two ingredients:
  - an oscillating local error that cancels in the global sum;
  - a coherent reading-vertex error that the ordering average removes.
- **Proving it.** A local argument cannot give the curvature term a second-order rate. That would need a global
  argument (a duality or integration-by-parts identity), or the exact F with quadrature, variant (c′). With the exact
  F, the curvature coupling has no variational crime. For convergence without a rate, the local first-order bound is
  enough.
- **A conjecture, unexamined.** The discrete Bianchi identity, under which the lattice curvature cochain is
  covariantly closed, may be what makes its interpolation error pair to second order with smooth fields. The
  interpolation part's 2-form d_A a is not covariantly closed (D_A d_A a = [F ∧ a]), and it shows no extra global
  cancellation. A test would perturb the curvature cochain by a non-closed one and see whether the global second order
  disappears.
- **A caveat on every rate here.** Level 1 and V2w are different constructions, not one refinement family, so a single
  step's "order" mixes the h-scaling with the two meshes' constants. Comparisons between quantities on the same pair of
  meshes are more robust than the orders themselves.
