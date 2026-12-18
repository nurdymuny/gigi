# Route B, compactness C1: the lifted gauge map (registration)

Bee Rosa Davis · 17 December 2026 · **Registered before computing.** Follows the midpoint consistency proof
(`0b9271a0`). The scheme (variant (c)) and the midpoint lift are unchanged. The pinned rule's quadrature defect stays
separate: nothing here involves it. Further spectrum runs are postponed until the compactness argument is written.

## In plain words

For the compactness step I need the lifted discrete gauge directions to sit close to the true covariant gradients of the
discrete scalar fields, with a constant that does not depend on the field's smoothness. The consistency note had this
only against smooth tests. Here I state the uniform version, outline its proof, and register a check.

## The objects

**Discrete scalar fields.** S_h is the space of continuous, piecewise-linear su(2)-valued fields on the flat cells,
carried radially to the sphere. Each is determined by its vertex values ζ.

**The scheme's gauge map.** (G_hζ)_e = ζ_x − Ad(U_e)ζ_y, for an edge e from x to y stored at x.

**The two lifts.**
- The midpoint lift W̃_h(X) = Σ_e (Ad(V_e)ᵀX_e) W_e.
- The pinned lift W_h(X) = Σ_e X_e W_e.

**Norms and assumptions.** ‖·‖ is the L² norm on S³ with the sphere's metric. The assumptions are (H1)–(H3) of the
consistency note. For the use in compactness I add:
- **(H4)** the continuous gauge Laplacian is invertible, ‖D_Aζ‖² ≥ λ₁‖ζ‖² with λ₁ > 0. At s = 1/2 its exact lowest
  eigenvalue is 1 (the L2 gauge-slice note). This is a fact about the continuous operator, not the mixed one.

## The statements to prove

**Lemma G (L²).** There is C = C(σ, h_0) such that, for every ζ_h ∈ S_h and every cell K,

  ‖W̃_h(−G_hζ) − D_Aζ_h‖_{L²(K)} ≤ C h_K ‖ζ_h‖_{H¹(K)}.

Summed over cells: ‖W̃_h(−G_hζ) − D_Aζ_h‖ ≤ C h ‖ζ_h‖_{H¹}.

**Lemma G′ (the curl, midpoint lift only).** With the same kind of constant,

  ‖d_A(W̃_h(−G_hζ) − D_Aζ_h)‖_{L²(K)} ≤ C h_K ‖ζ_h‖_{H¹(K)}.

I expect this to fail for the pinned lift.

**The proof route** (Bee's three steps, plus one exact identity).

0. **An exact edge identity.** Along each arc, A(γ′) is the constant rotation vector ω_e = ϑ_e u_e, and ζ_h is linear in
   the chord parameter τ, with ∫τ dt = ½. So ∫_e D_Aζ_h = (ζ_y − ζ_x) + ½[ω_e, ζ_x + ζ_y]. The midpoint coefficient is
   Ad(V_e)ζ_y − Ad(V_e)ᵀζ_x. Hence

     W̃_h(−G_hζ) = Π_W(D_Aζ_h) + Σ_e r_e W_e,
     r_e = (sin(ϑ_e/2) − ϑ_e/2) J_e(ζ_x + ζ_y) + (1 − cos(ϑ_e/2)) J_e²(ζ_y − ζ_x),

   where Π_W is the ordinary Whitney interpolant.
1. **The gradient part.** Π_W(dζ_h) = dζ_h exactly.
2. **The connection part.** ‖(I − Π_W)[A, ζ_h]‖_{L²(K)} ≤ C h_K ‖ζ_h‖_{H¹(K)}. This follows from a local Bramble–Hilbert
   estimate on the pulled-back cell (the interpolant reproduces constant 1-forms), the scaling of 1-forms, and inverse
   estimates for linear fields.
3. **The midpoint frame.** |r_e| ≤ (ϑ_e³/48)|ζ_x + ζ_y| + (ϑ_e²/8)|ζ_y − ζ_x|, and |W_e| ≤ 1/(2ρ_K). So
   ‖Σ_e r_e W_e‖_{L²(K)} ≤ C h_K² ‖ζ_h‖_{H¹(K)}.
4. **The curl (Lemma G′).** d∘Π_W = Π_W²∘d on each cell, which gives
   ‖d(I − Π_W)[A, ζ_h]‖ ≤ C h_K ‖∇d[A, ζ_h]‖ ≤ C h_K ‖ζ_h‖_{H¹(K)}. Also ‖d(Σ_e r_e W_e)‖ ≤ C h_K ‖ζ_h‖_{H¹(K)},
   because r_e/h_K² ≤ C(|∇ζ_h| + h_K|ζ_h|). Under the pinned lift, the coefficient defect is (ϑ_e/2)J_e(ζ_y − ζ_x)
   + O(ϑ²|ζ|). Its curl is O(|A||∇ζ_h|), with no factor h.

**What this is for.** Take X in the discrete slice and w_h = W̃_hX. For every ζ_h ∈ S_h,

  ⟨w_h, D_Aζ_h⟩ = [m(w_h, W̃_h(−G_hζ)) − m_h(X, −G_hζ)] + ⟨w_h, D_Aζ_h − W̃_h(−G_hζ)⟩ = O(h + η)‖w_h‖‖ζ_h‖_{H¹}.

The bracket uses the polarised mass bound; the second term uses Lemma G. With (H4) and the Poincaré inequality
‖ζ_h‖_{H¹} ≤ C‖D_Aζ_h‖, the L²-projection of w_h onto D_A S_h is therefore O(h + η)‖w_h‖. The remaining compactness
step, for the part orthogonal to D_A S_h, is not registered here.

## The check (diagnostic; the lemmas are proved, not measured)

**What is computed.** On all five meshes, in floating point, with a collapsed Gauss–Legendre rule of 8 points per
direction on every cell, for 24 rough fields (independent standard normal vertex values) and 6 smooth fields (vertex
values of fixed random polynomials of degree ≤ 2 in the coordinates of R⁴):
- ρ_L² = ‖lift(−G_hζ) − D_Aζ_h‖ / ‖ζ_h‖_{H¹};
- ρ_curl = ‖d_A(lift(−G_hζ) − D_Aζ_h)‖ / ‖ζ_h‖_{H¹};
- for both lifts, over all of S³.

**Predictions.** Each is the maximum over the sampled fields of the kind named.

| item | prediction |
|---|---|
| G-A | midpoint ρ_L² falls by at least 1.6× from level 1 to V2w, for rough fields and separately for smooth ones |
| G-B | midpoint ρ_curl falls by at least 1.6× from level 1 to V2w, rough and smooth separately |
| G-C | pinned ρ_curl falls by less than 1.2× from level 1 to V2w for rough fields (the lifts differ in H(d_A)) |

**Reported, not scored.**
- pinned ρ_L², which I expect to fall too, since Lemma G's L² statement holds for both lifts;
- the moved meshes;
- the largest per-cell ratios.

**What a pass or failure means.**
- A pass is consistent with the lemmas; it does not prove them.
- A failure of G-A or G-B would point to an error in the proof or the code, which I would find before using the lemma.
- A failure of G-C would mean the pinned lift is better in H(d_A) than the route predicts. That would not affect the
  lemmas.

## Not in scope

The compactness step for the part of w_h orthogonal to D_A S_h, the rate, spectrum runs and the quantum track.
