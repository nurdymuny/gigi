# Route B, compactness C2: the ordinary Hodge/Poisson route (registration)

Bee Rosa Davis · 17 December 2026 · **Registered before the proof is written.** Follows C1 (`0d0a35b1`, corrected in the
same commit as this registration). The scheme (variant (c)), the midpoint lift and the pinned rule are unchanged. No
numerical runs, and no spectrum runs until this argument is written.

## In plain words

To finish discrete compactness I need the lifted fields of the discrete slice, with bounded energy, to have
L²-convergent subsequences. The route is the ordinary one, with the twist entering only as a lower-order term:
1. Split each lifted field, in the ordinary Whitney Hodge decomposition, into an ordinarily divergence-free part and an
   ordinary gradient.
2. The divergence-free part is compact by the classical discrete compactness of Whitney forms.
3. The gradient part solves an ordinary Poisson problem. C1 shows its right-hand side is a zeroth-order term in the field
   plus a residual that vanishes with ideal quadrature, so it is compact too.

Nothing here needs the twisted complex to be exact, which it is not (§4). Nor does it need d*D_A to be injective.

## 1. Statement

Let h → 0 along a family of meshes satisfying (H1)–(H3) of the consistency note. Let X_h be in the discrete slice,
m_h(X_h, G_hζ) = 0 for every ζ, with sup_h N(W̃_h X_h) < ∞. Write w_h = W̃_h X_h. Assume:
- **(H5)**, below;
- **(Q)** ideal quadrature, or more generally that the quadrature part of the residual r_h tends to zero in the dual
  norm of S_h ⊂ H¹.

**Theorem C2.** Under these assumptions:
- {w_h} is precompact in L²(S³);
- every limit point w lies in H(d_A);
- w satisfies D_A*w = 0 weakly.

**What happens without (Q).** With the pinned binary64 rule and no further step, the argument gives the same
decomposition, with the gradient part determined up to a perturbation of size at most cη in L². It does not give
precompactness in the limit. That case is stated as such and not claimed.

## 2. The proof route

1. **The ordinary Hodge decomposition.** w_h lies in the Whitney space W¹_h of the radially pulled-back mesh, with
   coefficients Ad(V_e)ᵀX_e. Split W¹_h = Z_h ⊕ dS_h, L²-orthogonally in the sphere's metric, and write
   w_h = z_h + dp_h, with p_h ∈ S_h of mean zero.
   - dz_h = dw_h.
   - ‖dw_h‖ ≤ ‖d_A w_h‖ + 2|A|_∞‖w_h‖ is bounded.
   - ‖z_h‖ ≤ ‖w_h‖.
2. **The divergence-free part** is precompact by (H5).
3. **The Poisson problem.** For every ζ_h ∈ S_h, (dp_h, dζ_h) = (w_h, dζ_h), since z_h ⊥ dS_h. Now
   (w_h, dζ_h) = (w_h, D_Aζ_h) − (w_h, [A, ζ_h]). By the slice condition and C1,
   (w_h, D_Aζ_h) = r_h(ζ_h), where
   - r_h(ζ_h) = [m(w_h, W̃_h(−G_hζ)) − m_h(X_h, −G_hζ)] + (w_h, D_Aζ_h − W̃_h(−G_hζ));
   - |r_h(ζ_h)| ≤ ε_h ‖w_h‖ ‖ζ_h‖_{H¹};
   - ε_h = C h + (the quadrature part), which tends to zero under (Q).

   So (dp_h, dζ_h) = (f_h, ζ_h) + r_h(ζ_h), with f_h = −Σ_i w_h(e_i) × A(e_i) (pointwise; e_i orthonormal).
   ‖f_h‖_{L²} ≤ C|A|_∞‖w_h‖, so {f_h} is bounded in L², hence precompact in H⁻¹ (Rellich on S³).
   - Constants are test functions too. For them both sides vanish identically, so the mean-zero problem is consistent.
4. **Galerkin.** The Dirichlet form is coercive on mean-zero functions (Poincaré on S³). Write p_h = R_h p(f̄_h) + q_h:
   - R_h is the Ritz projection onto S_h, p(f) the continuous mean-zero solution, and f̄_h is f_h made mean-zero;
   - q_h carries the residual, ‖dq_h‖ ≤ ε_h‖w_h‖ + (the mean correction), which tends to zero under (Q);
   - along a subsequence f̄_h → f in H⁻¹, so p(f̄_h) → p(f) in H¹;
   - ‖R_h p(f̄_h) − p(f)‖_{H¹} ≤ ‖p(f̄_h) − p(f)‖_{H¹} + C inf_{ζ_h}‖p(f) − ζ_h‖_{H¹} → 0, by Céa and the density of the
     conforming family in H¹.

   Hence dp_h is precompact in L².
5. **The limit.** w_h = z_h + dp_h is precompact. For smooth ζ, approximated by ζ_h ∈ S_h, (w_h, D_Aζ_h) = r_h(ζ_h) → 0
   gives (w, D_Aζ) = 0. Weak limits of d_A w_h give w ∈ H(d_A).

## 3. What is proved here and what is imported

**Proved in the write-up:** steps 1 and 3–5, including the constant test functions, the mean corrections and the
residual's quadrature part.

**Imported, (H5): discrete compactness of the ordinary Whitney complex** on the radially pulled-back meshes. For
z_h ∈ Z_h with sup(‖z_h‖ + ‖dz_h‖) < ∞, a subsequence converges in L², and its limit is in H(d) ∩ ker d*. The sources:
- Kikuchi (1989), for the classical property;
- Arnold, Falk and Winther (*Bull. AMS* 2010), discrete compactness from bounded cochain projections;
- Christiansen and Winther (2008), and Licht, for smoothed projections of the ordinary de Rham complex;
- Holst and Stern (*Found. Comput. Math.* 2012), for the geometric variational crime of a polytope approximating the
  sphere.

The write-up will check that their hypotheses cover this family: shape-regular, inscribed, carried by a piecewise-smooth
bi-Lipschitz map from the polytope to S³. If they do not, (H5) stays an explicit assumption and is stated as such.

## 4. Recorded: why the twisted Poincaré route is rejected

At s = 1/2 the Maurer–Cartan form θ satisfies:
- **zero covariant curl:** d_A θ = (d/ds) F(sθ) = (2s − 1) θ × θ = 0;
- **gauge-orthogonality:** D_A*θ = 0. Its ordinary divergence vanishes, and the connection contribution vanishes because
  each component commutes with itself;
- **θ ≠ 0.**

So zero covariant curl does not imply proximity to the gauge range, and no approximate discrete Poincaré lemma of the
form "small twisted curl ⇒ near a lifted gauge direction" can hold.

Zero curl does not imply zero Hessian energy either. The curvature coupling remains:
a(θ, θ) = ⟨F, [θ ∧ θ]⟩ < 0, the sphaleron's breathing direction.

This obstruction is established by the smooth model alone. No run is needed (Bee, 17 December).

## Not in scope

Spectrum runs, the rate, the convergence theorem's assembly, M0 and the quantum track.
