# Route B, compactness C1: the lifted gauge map (proof and check)

*Corrected 17 December after Bee's review. (1) The corollary's bound O(h + η) does not imply that the gauge component
tends to zero while the pinned rule's floor η is fixed; that conclusion is now conditional on ideal quadrature or a
separately resolved quadrature defect. (2) The route I proposed for C2, an approximate twisted Poincaré lemma, is
rejected: at s = 1/2 the Maurer–Cartan form θ is a counterexample (below). C2 now follows the ordinary Hodge/Poisson
route, registered separately. The lemmas and the check are unchanged.*

Bee Rosa Davis · 17 December 2026 · Registration `618d183f`. Check: `research/lattice-bridge-20261214/routeB_C1_gauge_check.{py,json,log}`
(parts in `routeB_C1_parts/`). The scheme and the midpoint lift are unchanged. The quadrature defect stays separate:
nothing in the lemmas involves the pinned rule.

## In plain words

Lift a discrete gauge direction with the midpoint lift, and the result sits within C h ‖ζ_h‖_{H¹} of the true covariant
gradient D_Aζ_h of the discrete scalar field, for every discrete scalar field and not only smooth ones. This holds in
L² (Lemma G) and, for the midpoint lift, for the curl too (Lemma G′).

The proof follows Bee's three steps, plus one exact identity. Per edge, the lifted coefficient is the edge integral of
D_Aζ_h plus a remainder of second order:
- the Whitney interpolant reproduces dζ_h;
- the connection term costs O(h) by local interpolation;
- the midpoint frame costs O(h²).

**What follows for the slice.** Fields in the discrete slice have a discrete-gauge component of size O(h + η), uniformly.
This is the uniform gauge estimate the consistency note left open.

**What remains.** Compactness for the part orthogonal to the discrete gauge directions. That is step C2 below, and it is
not done here.

**The registered check.** It passed: G-A, G-B and G-C were all met. The pinned lift satisfies the L² lemma but not the
curl lemma, as predicted.

## Setting

S_h is the space of continuous piecewise-linear su(2)-valued fields on the flat cells, carried radially. Each is fixed
by its vertex values ζ. The other objects:
- (G_hζ)_e = ζ_x − Ad(U_e)ζ_y;
- the midpoint lift W̃_h(X) = Σ_e (Ad(V_e)ᵀX_e) W_e, and the pinned lift W_h(X) = Σ_e X_e W_e;
- the Whitney interpolants Π_W (1-forms, from arc integrals) and Π²_W (2-forms);
- ω_e = ϑ_e u_e, the rotation vector of Ad(U_e), and J_e its unit cross-product matrix.

The assumptions (H1)–(H3) and the facts on a shape-regular cell are those of the consistency note (`0b9271a0`, §3). In
addition:
- the Whitney interpolants commute with d (d∘Π_W = Π²_W∘d);
- each reproduces constants in the flat chart, so Bramble–Hilbert and scaling give
  ‖(I − Π)v‖_{L²(K)} ≤ C h_K^{5/2} |v|_{W^{1,∞}(K)};
- for ζ_h ∈ S_h, |ζ_h|_{L^∞(K)} ≤ C vol_K^{-1/2}‖ζ_h‖_{L²(K)}, and the constant |∇ζ_h| equals
  vol_K^{-1/2}‖∇ζ_h‖_{L²(K)}·(1 + O(h²)).

## Lemma 0 (an exact edge identity)

For ζ_h ∈ S_h and every edge e from x to y:
- **(a)** ∫_e dζ_h = ζ_y − ζ_x.
- **(b)** ∫_e [A, ζ_h] = ½[ω_e, ζ_x + ζ_y].
- **(c)** The midpoint coefficient of −G_hζ is Ad(V_e)ζ_y − Ad(V_e)ᵀζ_x, so
  (W̃_h(−G_hζ))_e = ∫_e D_Aζ_h + r_e with

    r_e = (sin(ϑ_e/2) − ϑ_e/2) J_e(ζ_x + ζ_y) + (1 − cos(ϑ_e/2)) J_e²(ζ_y − ζ_x).

- **(d)** For the pinned lift,
  (−G_hζ)_e − ∫_e D_Aζ_h = (ϑ_e/2)J_e(ζ_y − ζ_x) + (sin ϑ_e − ϑ_e)J_eζ_y + (1 − cos ϑ_e)J_e²ζ_y.

**Consequence.** W̃_h(−G_hζ) = Π_W(D_Aζ_h) + R(ζ), where R(ζ) = Σ_e r_e W_e. Likewise
W_h(−G_hζ) = Π_W(D_Aζ_h) + R^pin(ζ).

*Proof.*
- **(b)** Along the constant-speed arc γ(t) = x·exp(tφu), θ(γ′) = γ⁻¹γ′ is constant, so A(γ′(t)) = ω_e for all t. The
  field ζ_h is linear in the chord parameter τ(t), with ∫₀¹ τ dt = ½ by the arc's symmetry τ(1 − t) = 1 − τ(t). So
  ∫_e [A, ζ_h] = [ω_e, ½(ζ_x + ζ_y)].
- **(c)** Ad(V_e)ᵀAd(U_e) = Ad(V_e), since Ad(U_e) = Ad(V_e)². Rodrigues gives
  Ad(V_e) = I + sin(ϑ/2)J + (1 − cos(ϑ/2))J², and Ad(V_e)ᵀ the same with −sin. Also ½[ω_e, ·] = (ϑ_e/2)J_e(·).
- **(d)** is the same computation with Ad(U_e) in place of the midpoint pair. ∎

The size of the remainders:
- |r_e| ≤ (ϑ_e³/48)|ζ_x + ζ_y| + (ϑ_e²/8)|ζ_y − ζ_x|. This is third order times the values, and second order times
  their difference.
- The pinned remainder has the first-order term (ϑ_e/2)J_e(ζ_y − ζ_x).

## Lemma G (L²)

For every ζ_h ∈ S_h and every cell K, ‖W̃_h(−G_hζ) − D_Aζ_h‖_{L²(K)} ≤ C h_K ‖ζ_h‖_{H¹(K)}, with C = C(σ, h_0).
Summing, ‖W̃_h(−G_hζ) − D_Aζ_h‖ ≤ C h ‖ζ_h‖_{H¹}. The same holds for the pinned lift, with a larger constant.

*Proof.* By Lemma 0 and Π_W(dζ_h) = dζ_h (step 1),

  W̃_h(−G_hζ) − D_Aζ_h = −(I − Π_W)[A, ζ_h] + R(ζ).

1. **The connection part (step 2).** v = [A, ζ_h] has |v|_{W^{1,∞}(K)} ≤ |∇A|_∞|ζ_h|_{L^∞(K)} + |A|_∞|∇ζ_h| in the
   flat chart. The interpolation estimate and the inverse estimates give
   ‖(I − Π_W)v‖_{L²(K)} ≤ C h_K^{5/2} vol_K^{-1/2}(‖ζ_h‖_{L²(K)} + ‖∇ζ_h‖_{L²(K)}) ≤ C h_K ‖ζ_h‖_{H¹(K)},
   using vol_K ≥ c(σ)h_K³.
2. **The midpoint frame (step 3).** |W_e| ≤ 1/(2ρ_K), ϑ_e ≤ c_ϑ h_K with c_ϑ = 1 + O(h²) (≤ 1.017 on the tested meshes),
   and |ζ_y − ζ_x| ≤ h_K|∇ζ_h|. So
   |R(ζ)| ≤ 3σ h_K²((c_ϑ³/24)|ζ_h|_∞ + (c_ϑ²/8)|∇ζ_h|), and ‖R(ζ)‖_{L²(K)} ≤ C h_K² ‖ζ_h‖_{H¹(K)}.
3. **The pinned lift.** R^pin is O(h_K)‖ζ_h‖_{H¹(K)} in L², from its first-order term (ϑ/2)|ζ_y − ζ_x||W_e|. ∎

## Lemma G′ (the curl; midpoint lift only)

For every ζ_h ∈ S_h and every cell K, ‖d_A(W̃_h(−G_hζ) − D_Aζ_h)‖_{L²(K)} ≤ C h_K ‖ζ_h‖_{H¹(K)}.
**This is false for the pinned lift**, whose curl defect is O(1)·‖∇ζ_h‖.

*Proof.* With v = [A, ζ_h], the difference is d_A((Π_W − I)v) + d_A R(ζ). I bound the two pieces in turn.
1. **The interpolated part.** d_A((Π_W − I)v) = (Π²_W − I)(dv) + [A ∧ (Π_W − I)v], by the commuting diagram.
   - dv = [dA, ζ_h] − [A ∧ dζ_h], and ∇(dv) involves ζ_h and ∇ζ_h only, because ζ_h is affine in the flat chart. So
     ‖(Π²_W − I)dv‖_{L²(K)} ≤ C h_K ‖ζ_h‖_{H¹(K)}.
   - The second term is at most 2|A|_∞‖(Π_W − I)v‖ ≤ C h_K ‖ζ_h‖_{H¹(K)}.
2. **The remainder.** d R(ζ) = Σ_e r_e dW_e, with |dW_e| ≤ 1/(2ρ_K²). The bound on r_e gives
   |dR| ≤ 3σ² h_K ((c_ϑ³/24)|ζ_h|_∞ + (c_ϑ²/8)|∇ζ_h|), so ‖dR‖_{L²(K)} ≤ C h_K ‖ζ_h‖_{H¹(K)}. And
   [A ∧ R] = O(h_K²).

**Why the pinned lift fails.** Its remainder Σ_e (ϑ_e/2)J_e(ζ_y − ζ_x) dW_e is of size σ²|∇ζ_h| pointwise, with no
factor h. The face sums of (ϑ_e/2)J_e(ζ_y − ζ_x) do not cancel in general: they are quadratic in the edge vectors, not a
coboundary. ∎

## Corollary (the discrete-gauge component of the slice)

Take X in the discrete slice, so m_h(X, G_hζ) = 0 for every ζ, and let w_h = W̃_hX. For every ζ_h ∈ S_h,

  |⟨w_h, D_Aζ_h⟩| ≤ |m(w_h, W̃_h(−G_hζ)) − m_h(X, −G_hζ)| + ‖w_h‖‖D_Aζ_h − W̃_h(−G_hζ)‖ ≤ (C h + cη) ‖w_h‖ ‖ζ_h‖_{H¹}.

This uses the consistency note's polarised mass bound, with constant C h + c C_q h⁶ + cη, together with
‖W̃_h(−G_hζ)‖ ≤ C‖ζ_h‖_{H¹} from Lemma G.

Now add (H4): ‖D_Aζ‖² ≥ λ₁‖ζ‖² with λ₁ = 1 at s = 1/2, which gives ‖ζ‖_{H¹} ≤ C_P‖D_Aζ‖. Then the L²-projection P_h w_h
of w_h onto D_A S_h satisfies

  ‖P_h w_h‖ = sup_ζ ⟨w_h, D_Aζ_h⟩ / ‖D_Aζ_h‖ ≤ (C h + cη) C_P ‖w_h‖.

So the discrete-gauge component of every lifted slice field is bounded by O(h + η), uniformly. This needs no
regularity of the field, and no injectivity of the mixed operator.

**What this does not give by itself.** It does not give P_h w_h → 0 as h → 0 while η is fixed. That limit holds
with ideal quadrature (η = 0, where the bound is C h + c C_q h⁶), or once the pinned rule's defect is resolved
separately. With the pinned binary64 rule as it stands, the bound stops at the floor cη.

## The check (registered; floating point)

The setup:
- 24 rough fields (standard normal vertex values) and 6 smooth fields (polynomials of degree ≤ 2 on R⁴);
- both lifts, all of S³;
- a collapsed Gauss–Legendre rule with 8 points per direction on every cell, in 19 parallel parts;
- a self-check of d_A D_Aζ = [F, ζ] with the reference's F, which agreed to 4.6·10⁻¹⁰.

Maxima over the sampled fields (`routeB_C1_gauge_check.log`):

| mesh | h | ρ_L² midpoint, rough / smooth | ρ_L² pinned, rough / smooth | ρ_curl midpoint, rough / smooth | ρ_curl pinned, rough / smooth |
|---|---|---|---|---|---|
| level 0 | 0.618 | 0.1743 / 0.1701 | 0.2877 / 0.3496 | 0.3793 / 0.4029 | 1.520 / 1.826 |
| level 1 | 0.386 | 0.0789 / 0.1076 | 0.1294 / 0.1964 | 0.1509 / 0.2392 | 1.626 / 3.083 |
| V2w | 0.184 | 0.0368 / 0.0396 | 0.0601 / 0.0902 | 0.0743 / 0.1001 | 1.569 / 2.453 |
| moved level 1 | 0.481 | 0.0798 / 0.1123 | 0.1307 / 0.2064 | 0.1516 / 0.2533 | 1.639 / 3.268 |
| moved V2w | 0.234 | 0.0371 / 0.0417 | 0.0606 / 0.0918 | 0.0742 / 0.1056 | 1.584 / 2.492 |

**Scoring, level 1 → V2w:**

| item | prediction | outcome |
|---|---|---|
| G-A | midpoint ρ_L² falls by ≥ 1.6× | **met**: 2.15× rough, 2.72× smooth |
| G-B | midpoint ρ_curl falls by ≥ 1.6× | **met**: 2.03× rough, 2.39× smooth |
| G-C | pinned ρ_curl falls by < 1.2× (rough) | **met**: 1.04× |

**Reported, not scored.**
- **The pinned lift in L².** ρ_L² falls 2.15× (rough) and 2.18× (smooth), as Lemma G says it may.
- **Local constants, midpoint lift.** The largest per-cell ratio ‖·‖_{L²(K)}/(h_K‖ζ_h‖_{H¹(K)}) is 0.355, 0.600, 0.620,
  2.06 and 1.48 on the five meshes. For the curl it is 0.799, 1.01, 1.02, 3.16 and 2.49. These are bounded on the
  symmetric family, and larger on the moved meshes, where σ ≈ 33–35.
- **Local constants, pinned lift (curl).** 4.54, 16.4, 38.2, 55.2 and 102: they grow like 1/h, as the failure of
  Lemma G′ predicts.

These are floating diagnostics consistent with the lemmas. The lemmas are proved above, not measured.

## C2: what remains for compactness (corrected)

**The target.** For X_h in the discrete slice with N(W̃_hX_h) bounded, {W̃_hX_h} is precompact in L², and its limit
points lie in the continuous slice.

**Rejected: an approximate twisted Poincaré lemma.** The route I first proposed needed this: a lattice field with small
twisted curl is close to a lifted gauge direction. It is false, and the smooth model already shows it (Bee's
counterexample). At s = 1/2:
- the Maurer–Cartan form θ has zero covariant curl, d_A θ = (d/ds) F(sθ) = (2s − 1) θ × θ = 0;
- it is gauge-orthogonal, D_A*θ = 0: d*θ = 0 for a left-invariant form on a unimodular group, and
  Σ_i [sθ(e_i), θ(e_i)] = 0;
- it is not zero.

So θ is a direction with exactly zero covariant curl that is not a gauge direction. Small twisted curl cannot, by itself,
imply proximity to the gauge range.

Zero curl does not mean zero Hessian energy either: a(θ, θ) = ⟨F, [θ ∧ θ]⟩ = (s² − s)·2∫|θ × θ|² < 0. This is the
sphaleron's breathing direction.

No numerical run is needed to establish this obstruction.

**Adopted: the ordinary Hodge/Poisson route** (Bee). Split w_h = z_h + dp_h in the ordinary Whitney Hodge decomposition.
- The ordinarily divergence-free part z_h is precompact by classical discrete compactness.
- p_h solves the ordinary scalar Poisson problem on mean-zero functions. By C1, its right-hand side is
  −(w_h, [A, ζ_h]) + r_h(ζ_h).
- The first term is zeroth order in w_h, hence precompact in H⁻¹. The residual tends to zero with ideal quadrature.
- Coercivity and conforming Galerkin approximation then give precompactness of dp_h.

This needs neither twisted exactness nor injectivity of d*D_A. It is registered in
`lattice-routeB-C2-hodge-poisson-registration-2026-12-17.md`. No spectrum runs until it is written.
