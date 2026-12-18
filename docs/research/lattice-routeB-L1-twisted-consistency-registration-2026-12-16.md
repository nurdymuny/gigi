# Route B, L1: twisted consistency (statement, proof plan, registered checks)

Bee Rosa Davis · 16 December 2026 · The first of the three lemmas the route-B theorem needs
([B1](lattice-routeB-B1-literature-2026-12-16.md)). The scheme is variant (c), the one I adopted. This note states the
lemma in pieces, sketches why each piece should hold, and registers numerical checks of the claimed orders before any
of them is computed.

## In plain words

**What "consistency" asks.** The discrete energy has to be a good approximation to the smooth one. In our scheme the
discrete curl is the linearised holonomy of each triangle. The smooth curl is the covariant derivative, d_A a.

**The good news: on the lattice's own interpolant, the discrete curl is exact.**
- If each link carries exactly what the smooth field does to that link's parallel transport, then the linearised
  triangle holonomy is the exact linearised holonomy of the smooth connection around that triangle.
- Products of exact transports are exact transports, so no error has entered yet.

**The error enters when holonomy is compared with the curl.**
- The holonomy around a triangle is not exactly the integral of d_A a over it, because a curved connection adds a
  correction (non-abelian Stokes).
- Per triangle the correction is one order of h smaller than the integral, which is first order: too big for a
  second-order rate.
- My hand computation says it has a special form. Averaged over the triangle's three base points, it becomes a
  commutator of the curvature with a closed-loop circulation, and that is one order smaller again.
- Variant (c)'s average over vertex orderings performs exactly that averaging.
- The cancellation is local, inside each triangle, so it should not need a symmetric mesh. That is the claim to test.

**The real risk is the curvature term.**
- It uses the Whitney 2-form interpolant of the face curvatures, and that interpolant does not preserve element means.
- So that term may be only first-order consistent on a generic mesh, even if the curl part is second order.
- The checks below measure both terms, on our symmetric meshes and on the moved ones from R1.

## The objects

1. **The background A** is the round sphaleron midpoint in the lattice's own gauge. Along a geodesic edge from x to y its
   transport is the lattice link U_xy = exp(½ log(x⁻¹y)). That is checked numerically below against the transport ODE.
2. **The twisted de Rham map I_h.** For a smooth su(2)-valued 1-form a, the link field on the oriented link x → y is
   X_xy = ∫₀¹ Ad(T(t)) a(γ′(t)) dt.
   - γ is the geodesic edge and T(t) the background transport from x to γ(t).
   - It is the derivative in ε of the exact transport of A + εa, read at x as U → exp(εX)U.
3. **The lattice coboundary at base point x** of the triangle (x, b, c) is L⁽ˣ⁾X = X_xb + Ad(U_xb) X_bc − Ad(W₀) X_xc.
4. **The smooth target.** Φ⁽ˣ⁾(a) = ∫_f Ad(P_x←y) (d_A a)(y), integrated over the geodesic triangle, with the field
   at y carried to x along the geodesic.
   - The value of d_A a at y is taken from the exact linearised holonomy of tiny loops at y, with Richardson
     extrapolation.
   - So no curvature sign convention is chosen by hand.
5. **The per-face error** is E⁽ˣ⁾ = L⁽ˣ⁾(I_h a) − Φ⁽ˣ⁾(a). Its base-point average Ē is the mean over the three base
   points, each with the loop in its cyclic rotation, all carried to the face's first vertex.

## The pieces of the lemma (statements to prove; the checks test the orders)

| piece | statement | status |
|---|---|---|
| L1a, exactness | L⁽ˣ⁾(I_h a) is the exact linearised holonomy of A + εa around the geodesic triangle | proof: composition of exact transports; checked numerically |
| L1b, the Stokes correction | ‖E⁽ˣ⁾‖ ≤ C h_f³ (‖a‖_C² + ‖F‖‖a‖_C¹) per face, with a leading term α[F_t, X_xb] + β[F_t, X_xc] | sketch: radial gauge from x, where A = O(F r) |
| L1c, local cancellation | ‖Ē‖ ≤ C h_f⁴: averaging over base points turns each leading term into [F_t, ∮a] = O(h_f⁴) | sketch above; conjecture |
| L1d, twisted mass | M1W(X, Y) − ⟨R_h X, R_h Y⟩ is O(F h²) relative, R_h being the ordering-averaged reconstruction | sketch: frame mismatch O(F h²) |
| L1e, curvature term | C_W versus ∫⟨F, [a ∧ a]⟩: O(h) or O(h²)? | open: the risk |

**What the second-order eigenvalue argument then needs.** It needs these at the level of discrete fields (a Strang-type
consistency), not only on interpolants. Interpolant-level checks are evidence for the local mechanisms, and that is all
they are registered as.

## Registered checks

**Meshes.**
- Level 0, level 1 and V2w.
- Moved level 1 and moved V2w: R1's displacement, ε = 0.2, seed 2026.

**Test fields.** Random polynomial su(2)-valued 1-forms of degree up to 2 in the coordinates of ℝ⁴, with seed 7, three
of them.

**Face sample.** 2,000 faces per mesh, uniformly at random (seed 11), or all faces when there are fewer.

**What is checked.**
- **N0, conventions.** The transport ODE along each sampled edge reproduces the lattice link to 10⁻¹².
  I_h by 20-point Gauss–Legendre against a finite difference of the perturbed transport ODE: agreement to 10⁻⁸.
- **N1, the face-level orders.** For each mesh, the largest and the RMS of |E⁽ˣ⁾|/h_f³ and of |Ē|/h_f⁴ over the sample
  and all three fields (h_f is the face's longest geodesic edge).
- **N2, the curvature term,** for the full variant-(c) form: C_W(I_h a, I_h a) against ∫⟨F, [a ∧ a]⟩, with the
  integral computed by the symmetric rule on the pulled-back V2w tetrahedra.
- **N3 and N4, diagnostics** (reported, no prediction): the mass M1W(I_h a, I_h a) against ∫|a|², and the curl
  energy K_W(I_h a, I_h a) against ∫|d_A a|², with and without the twist (s = 0 as the untwisted control).

**Predictions.**

| item | prediction |
|---|---|
| N0 | both convention checks pass at the stated tolerances |
| N1-a | the largest and RMS of \|E⁽ˣ⁾\|/h_f³ stay within a factor of 3 across level 0, level 1 and V2w, and are not small: \|E⁽ˣ⁾\|/h_f⁴ grows by at least 2.5× from level 0 to V2w, so the O(h³) term is really there |
| N1-b | the largest and RMS of \|Ē\|/h_f⁴ stay within a factor of 3 across the three meshes |
| N1-c | both on the moved meshes too: at each moved mesh, the RMS of \|Ē\|/h_f⁴ is within a factor of 3 of its unmoved value |
| N2 | the relative error of the curvature term falls by at least 3× from level 1 to V2w on the unmoved meshes, and by at most 2.5× on the moved ones (first order: the non-mean-preserving 2-form interpolant) |

N2's moved-mesh half is a prediction of failure, registered so that the outcome is informative either way.

## What the outcomes mean

- **N1 passes on the moved meshes.** The twisted curl term is locally second-order consistent. The averaging the scheme
  already does is a proof mechanism, not a symmetry accident. L1c becomes a lemma to write out.
- **N1-b fails on the moved meshes.** The cancellation needs symmetry, and the second-order claim for the curl part
  needs symmetric mesh families in its hypotheses.
- **N2 as predicted** (first order on moved meshes). The curvature term needs a different discretisation for a
  second-order theorem, for example the exact F with quadrature. That would be a variant (c′), and a decision for later.
- **N2 second order on moved meshes too.** Some cancellation I have not identified, and something to explain.
