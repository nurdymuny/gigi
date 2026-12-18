# Route B, L1: local versus global errors, and the ordering average (registration)

Bee Rosa Davis · 16 December 2026 · Registered before computing. This follows the
[L1 results](lattice-routeB-L1-results-2026-12-16.md), from the global checks and the curl-energy split.

## In plain words

Two of L1's global results are second order on the moved meshes:
- the curvature term (N2), where I had registered first order;
- the face-error part of the curl energy (the split).

But the moved meshes were made by independent random displacements of each vertex. A local error of first order whose
sign varies at random from tetrahedron to tetrahedron largely cancels in a global sum, and can look like second order.
The face-level check N1 is local, so it is immune to this. The global energy results are not.

This check measures the same errors locally, per tetrahedron and per vertex star. It also tests whether variant (c)'s
average over the 24 vertex orderings is what makes the curvature term second order.

## What is measured

Variant (c) at s = 1/2, the three fields of the global checks, interpolant X = I_h a. For each tetrahedron t:
- **the curvature term:** e_t = (the scheme's curvature energy on t) − ∫_t ⟨F, [a ∧ a]⟩. This is computed twice:
  with the scheme's average over the 24 orderings, and with the single ordering by vertex index;
- **the face-error part:** e_t = Q_t(L) − Q_t(Φ), the split's face-error part on t;
- **the interpolation part:** e_t = Q_t(Φ) − ∫_t |d_A a|².

The scheme's per-tetrahedron values are the blocks that `routeB_m2.k_average` and `cw_average` add up. The
per-tetrahedron continuum integrals use a conical Gauss rule on each tetrahedron pulled back to the sphere, with closed
forms for the densities:
- (d_A a), as in the split;
- F(e_i, e_j) = (s² − s) θ(e_i) × θ(e_j), which is constant in the left-invariant frame.

The local measures, per mesh and field:
- **the tetrahedron level:** the RMS over tetrahedra of e_t / vol_t, an error density;
- **the star level:** the RMS over vertices of Σ_{t ∋ v} e_t / Σ_{t ∋ v} vol_t;
- **the global level:** the relative error Σ_t e_t / C, as before.

A first-order local error makes a density that falls about h_coarse/h_fine-fold per step (about 2×). A second-order
one falls about the square of that (about 4×).

## Gates

| gate | check | tolerance |
|---|---|---|
| GA, the curvature form | the closed-form F against the tiny-loop curvature of the global checks, at 100 random points | relative 10⁻⁷ |
| GB, the continuum | the per-tetrahedron integrals summed, against the recorded global values (curl and curvature) | relative 10⁻⁸ |
| GC, the scheme | the per-tetrahedron scheme values summed, against X·K_W·X and X·C_W·X | relative 10⁻¹⁰ |
| GD, the split | the summed face-error part, against the split's receipt | 10⁻¹⁰ of C |

## Predictions (scored on level 1 → V2w and moved level 1 → moved V2w)

| item | prediction |
|---|---|
| P1 | the face-error part is locally second order: its tetrahedron-level density falls by at least 3× on both steps |
| P2 | the curvature term (24-ordering average) is locally first order: its tetrahedron-level density falls by at most 2.5× on both steps |
| P3 | for the curvature term, the stars cancel the first order on the symmetric family but not on the moved one: the star-level density falls by at least 3× on the unmoved step and by at most 2.5× on the moved step |
| P4 | the ordering average removes a reading-vertex error: on V2w and moved V2w, the single ordering's tetrahedron-level density for the curvature term is at least 1.2× the average's |

My reasoning, briefly:
- **For P1:** L1c's cancellation is algebraic per face. Within a tetrahedron, the ordering average reads each face at
  each of its vertices equally often, so its carried readings average to Ē, which is O(h⁴).
- **For P2:** the curvature term carries the Whitney interpolation errors of a and F, which are first order pointwise.
  Nothing in the scheme cancels them inside a single tetrahedron.

## What the outcomes mean

- **P1 holds.** The energy-level second order of the twist part is local and structural, and the energy lemma can be
  proved tetrahedron by tetrahedron.
- **P1 fails.** The split's second order on the moved meshes was partly statistical, and the twist part needs a
  different argument.
- **P2 and P3 hold.** The curvature term is locally first order. Its second order is a cancellation within symmetric
  stars on the symmetric family, and statistical on the moved one. For general shape-regular families the curvature
  term would be first order, as I first registered for N2. A second-order theorem would then need symmetric mesh
  families in its hypotheses, or the exact F with quadrature (variant (c′)).
- **P2 holds and P3 fails on the moved step.** The stars cancel the first order without symmetry: a structural
  mechanism I have not identified.
- **P2 fails.** The curvature term is already second order inside each tetrahedron, and P4 says whether the ordering
  average is the reason.
