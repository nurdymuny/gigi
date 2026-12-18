# Route B, L1: consistency of variant (c) under the midpoint lift (proof)

Bee Rosa Davis · 17 December 2026 · Follows step 2b (`8af2acb8`). Checks of the proof's statements:
`research/lattice-bridge-20261214/routeB_L1_midpoint_checks.{py,json,log}`.

## In plain words

Step 2b showed on five meshes that reading each stored edge value at its edge's midpoint removes nearly all of the
energy discrepancy between variant (c) and the exact Hessian. It also showed that what remains passed one refinement
test. Here I prove, for every discrete field and every fine enough shape-regular inscribed mesh, why that should
continue as the mesh gets finer.

1. **On every edge, the midpoint lift cancels the first-order frame defect exactly**, for every edge value. The scheme's
   twisted interpolant returns the stored value times I + c_e J_e², with 0 ≤ c_e ≤ ϑ_e²/8, where ϑ_e is the transport's
   rotation angle along the edge. There is no first-order term. The pinned lift keeps one, and that is what step 2
   measured.
2. **The scheme's discrete curl then matches the exact one.** On each face it matches the exact curl moment of the
   lifted field to within C h² |X|.
3. **The local energy error is O(h).** The discrete curl costs a factor 1/h, which leaves an energy error of at most
   C h_K times ∫_K(|d_A w|² + |w|²), cell by cell. Summed, the global error is at most C h times the global norm, with C
   depending only on the shape bound and with no cell-count factor.
4. **The pinned 1536-point rule is accounted for on its own.** It is exact through degree 7: shown exactly, with a
   binary64 floor of 1.03·10⁻¹⁵. Its defect therefore decays like h⁵ in the energy and h⁶ in the mass, plus a fixed
   floor of order 10⁻¹⁵ that does not decay. It is not absorbed into the lift estimate.

**What this does not do.**
- It does not give C explicitly, except in the edge and face lemmas.
- It does not prove compactness, and it does not close the theorem.
- The last section starts the compactness step by checking what becomes of the gauge-map identity under this lift.

## Setting

**The mesh.** Flat tetrahedra K̂ with vertices on S³ ⊂ R⁴. Each cell K is the radial projection of K̂.
- h_K is the longest edge of K̂ and ρ_K its inradius.
- d_K is the distance from the origin to K̂'s 3-plane.

**The background.** A = sθ, with s = 1/2.
- θ is the Maurer–Cartan form, in TAU coordinates, with [ξ, η] = ξ × η.
- The curvature is F = (s² − s) θ × θ. Here |A(v)| = |v| and |F(u, v)| ≤ |u ∧ v|, so |F|_∞ = 1.

**The link transports.** U_e = exp(s log(x⁻¹y)) for an edge e from x to y, its storage vertex x. Ad(U_e) is a rotation
by the angle ϑ_e = 2sφ_e (φ_e the arc length) about an axis u_e. J_e is the cross-product matrix of u_e.

**Variant (c), per cell.** The scheme's local forms are averages over the 24 vertex orders σ:
- the curl energy k_{h,K}(X) = avg_σ c^σ(X)ᵀ (M2^h_K ⊗ I) c^σ(X);
- the curvature coupling cw_{h,K};
- the mass m_{h,K}.

Here c^σ_f(X) is face f's linearised lattice holonomy at its first vertex under σ, carried to σ's base. M1^h_K, M2^h_K
and I^h_K are the sphere-metric Whitney masses and coupling integrated by the pinned rule. Then a_{h,K} = k_{h,K} + cw_{h,K}.

**The midpoint lift.** w̃(X) = Σ_e Y_e W_e, with Y_e = Ad(V_e)ᵀ X_e.
- V_e is the background transport to the arc midpoint of e (step 2b's lift gate L1).
- W_e are the Whitney 1-forms of K̂, pulled back to K.
- Since Ad is orthogonal, |Y| = |X| cell by cell.

**The exact forms.**
- a_K(w) = ∫_K |d_A w|² + ⟨F, [w ∧ w]⟩;
- m_K(w) = ∫_K |w|²;
- the norm N_K(w) = ∫_K (|d_A w|² + |w|²).

**Assumptions.**
- **(H1) Shape.** h_K/ρ_K ≤ σ for every cell.
- **(H2) Size.** h = max_K h_K ≤ h_0, with h_0 small enough that:
  - every d_K ≥ d_0 > 0;
  - the radial map is a homeomorphism (one oriented cone sign);
  - every face holonomy has angle below π/2 (the branch of the scheme's logarithm).
- **(H3) The background** is as above. The constants below depend on s through |A|, |F| and the derivatives of θ and F.

On the tested meshes:

| mesh | σ |
|---|---|
| level 0 | 4.90 (the regular tetrahedron's 2√6) |
| level 1 | 9.36 |
| V2w | 9.04 |
| moved level 1 | 33.1 |
| moved V2w | 35.3 |

On all five, d_K ≥ 0.925 and ϑ_e ≤ 1.017 h_K (`routeB_L1_midpoint_checks.log`).

## The statement

**Theorem 1 (local consistency).** Assume (H1)–(H3). There is a constant C = C(σ, h_0) such that, for every cell K and
every field X on K's six edges,

- |a_{h,K}(X) − a_K(w̃X)| ≤ C h_K N_K(w̃X) + |Q^a_K(X)|,
- |m_{h,K}(X) − m_K(w̃X)| ≤ C h_K m_K(w̃X) + |Q^m_K(X)|.

Here Q^a_K and Q^m_K are the pinned rule's quadrature defects, bounded separately in Proposition 6:
- |Q^a_K| ≤ c(σ)(C_q h_K⁵ + η) N_K;
- |Q^m_K| ≤ c(σ)(C_q h_K⁶ + η) m_K;
- with η ≤ 1.03·10⁻¹⁵.

**Corollary (global).** The lifted field is conforming: the coefficient Y_e depends only on the edge, so Whitney's trace
property applies; step 2b's gate L3 checks the implementation. So a(w̃X) = Σ_K a_K(w̃X), and the same holds for m and N.
Summing the local bounds,

- |a_h(X) − a(w̃X)| ≤ (C h + c C_q h⁵ + cη) N(w̃X),
- |m_h(X) − m(w̃X)| ≤ (C h + c C_q h⁶ + cη) m(w̃X),

with no factor for the number of cells. By polarisation the same bounds hold for the bilinear forms, with √N(w̃X)·√N(w̃Z)
in place of N(w̃X).

## 1. The edge identity

**Lemma 1.** For every edge e and every value X_e,

  I_h(w̃X)_e = Π_e X_e,  Π_e = I + c_e J_e²,  c_e = ∫₀¹ ρ_e(t)(1 − cos((t − ½)ϑ_e)) dt,

where:
- I_h is the scheme's twisted interpolant;
- ρ_e ≥ 0 is the arc density of the Whitney form, with ∫ρ_e = 1 and ρ_e(1 − t) = ρ_e(t).

So ‖Π_e − I‖ = c_e, and 0 ≤ c_e ≤ ϑ_e²/8. As ϑ_e → 0, c_e = ϑ_e²/24 + O(ϑ_e⁴).

For the pinned lift, Π_e^pin = R(ϑ_e/2) Π_e, with R(α) = exp(αJ_e). Hence
‖Π_e^pin − I‖ ≥ 2 sin(ϑ_e/4) − c_e, which is first order.

*Proof.*
1. **Only W_e is seen.** On the flat edge, every other Whitney form has zero tangential component: its barycentric
   factors vanish there, or have zero derivative along it. W_e itself restricts to dτ, where τ is the chord parameter.
2. **The arc density.** Pulled back to the arc, w̃X(γ′(t)) dt = Y_e ρ_e(t) dt with ρ_e = dτ/dt. Here
   τ(t) = sin(tφ)/(sin(tφ) + sin((1 − t)φ)), which satisfies τ(1 − t) = 1 − τ(t), so ρ_e is symmetric about ½.
3. **The transport along the arc.** It is the one-parameter group exp(t·sφ u_e), so P(x ← γ(t)) = R(tϑ_e). Then
   I_h(w̃X)_e = ∫ρ_e(t) R(tϑ_e) dt · Y_e.
4. **The midpoint coefficient.** Y_e = R(ϑ_e/2)ᵀ X_e, so Π_e = ∫ρ_e(t) R((t − ½)ϑ_e) dt.
5. **Rodrigues.** R(α) = I + sin α J + (1 − cos α) J². The sin-term integrates to zero, because ρ_e is even about ½
   and sin((t − ½)ϑ) is odd. That leaves Π_e = I + c_e J_e².
6. **The bounds.** J² = u uᵀ − I has eigenvalues 0, −1, −1, so ‖Π_e − I‖ = c_e. And 1 − cos x ≤ x²/2 with |t − ½| ≤ ½
   gives c_e ≤ ϑ²/8. As φ → 0, ρ_e → 1 and ∫ρ(t − ½)² → 1/12, which gives the limit ϑ²/24.
7. **The pinned lift.** Its coefficient is X_e itself, so Π_e^pin = ∫ρ R(tϑ) = R(ϑ/2)Π_e. ∎

**What this means.** The identity is exact and holds on the full local edge space, not only on the modes I inspected.
The defect δ = I_h(w̃X) − X satisfies |δ_e| = c_e |X_e^⊥| ≤ (ϑ_e²/8)|X_e|, so it is uniformly O(h²) relative to the edge
values.

**Check (not a proof).** On 500 edges per mesh, the independent Duhamel quadrature of step 2 reproduces
Π_e = I + c_e J_e² to within 9.6·10⁻¹⁵, and Π_e^pin = R(ϑ_e/2)Π_e to within 4.5·10⁻¹⁶. The ratio c_e/ϑ_e² lies in
[0.04167, 0.04258]. Step 2b's D1 constant, 0.042 h², is this c_e. It is a clue to the lemma, not its constant.

## 2. Face moments

For a face f with first vertex a under σ, let b^σ_f(w) = s_f Ad(carry) ∫_f Ad(P_f(a ← p)) (d_A w)(p). This is the exact
curl of w over f, transported to a along the radial paths of f and then carried as the scheme carries c^σ_f.

**Lemma 2.** For every field X on K,

  |c^σ_f(X) − b^σ_f(w̃X)| ≤ ( √3·max_{e∈∂f} c_e + (√6/2) σ |F|_∞ h_K² ) κ_K |X_K| ≤ C_F h_K² |X_K|,

with C_F = ((√3/8)(max ϑ_e/h_K)² + (√6/2)σ|F|_∞)·κ_K. Here κ_K = 1 + O(h_K²) collects the radial map's distortion.

*Proof.* The argument has three steps.

1. **The lattice identity.** The scheme's face curl is the linearised holonomy of the lattice field around a → b → c → a.
   Its three terms are X_{a→b}, Ad(U_ab)X_{b→c} and −Ad(W)X_{a→c}, where a reversed reading is
   X_{y→x} = −Ad(U_yx)X_e.
   - The twisted interpolant obeys the same reversal rule, I_h(w)_{y→x} = −Ad(U_yx) I_h(w)_{x→y}, because transports
     along one arc compose.
   - So c^σ_f(X) − lin_hol_f(w̃X) = −lin_hol_f(δ), where lin_hol_f(w) is the continuum linearised holonomy, the same sum
     with I_h(w) in place of X.
   - Transports are rotations, so by Lemma 1 |lin_hol_f(δ)| ≤ Σ_{e∈∂f} c_e |X_e| ≤ √3 max c_e |X_K|.
2. **Linearised non-abelian Stokes, in the radial gauge on f.** Take the gauge g(p) = P_f(a ← p), in which the
   transformed connection Ã vanishes along the rays from a. Then sup_f |Ã| ≤ ½|F|_∞ h_f κ_K, by the standard
   Fock–Schwinger bound.
   - The linearised holonomy is gauge covariant and g(a) = I, so it can be computed in this gauge.
   - Along the rays a → b and c → a, the transport to a is the identity. Along b → c it differs from the identity by at
     most ∫|Ã| ≤ ½|F| h_f² κ.
   - So lin_hol_f(w) = ∫_{∂f} w̌ + E₁, with |E₁| ≤ ½|F| h_f³ κ sup|w|, where w̌ = Ad(g)w.
   - By Stokes, ∫_{∂f} w̌ = ∫_f dw̌ = ∫_f d_Ã w̌ − ∫_f [Ã ∧ w̌], and the last term is at most |F| h_f κ sup|w| |f|.
   - Finally ∫_f d_Ã w̌ = ∫_f Ad(g) d_A w = b_f(w), before the carry.
   - In all, |lin_hol_f(w) − b_f(w)| ≤ |F| h_f³ κ sup_f |w|, using |f| ≤ h_f²/2.
3. **The size of the Whitney field.** Each |∇λ_v| = 1/height_v < 1/(2ρ_K), because every height exceeds twice the
   inradius. So |W_e| ≤ (λ_i + λ_j)/(2ρ_K) ≤ 1/(2ρ_K), and sup_K |w̃X| ≤ √6 |X_K|/(2ρ_K) · κ. With h_f ≤ h_K and
   h_K/ρ_K ≤ σ, the Stokes remainder is at most (√6/2)σ|F| h_K² κ |X_K|.
∎

**Why the lift matters here.** With the pinned lift, the first term is 2 sin(ϑ/4)|X| ≈ (h/2)|X| instead of O(h²|X|).
Everything that follows then loses one power of h.

## 3. Facts on a shape-regular cell

These are standard for Whitney forms on a simplex (Arnold, Falk and Winther, *Acta Numerica* 2006; Ciarlet). They carry
over to the radially pulled-back cell with factors 1 + O(h_K²), because the pulled-back metric is conformally flat up to
O(h²). The constants depend only on σ and h_0.

- **(a) Whitney masses.** c₁h_K ≤ λ(M1_K) ≤ C₁h_K and c₂/h_K ≤ λ(M2_K) ≤ C₂/h_K.
- **(b) The inverse inequality** for 2-forms with affine coefficients in the flat chart:
  sup_K |ω| ≤ C_inv (vol_K⁻¹ ∫_K |ω|²)^{1/2}. The same holds for Whitney 1-fields, together with
  ‖∇w‖ ≤ C h_K⁻¹ ‖w‖.
- **(c) The Whitney 2-form interpolant** Π_W ω = Σ_f (∫_f ω) W_f.
  - It reproduces Whitney 2-forms.
  - ‖(I − Π_W)ν‖_{L²(K)} ≤ C_RT h_K ‖∇ν‖_{L²(K)}.
  - ‖Π_W ν‖ ≤ C(‖ν‖ + h_K ‖∇ν‖).

## 4. The curl energy

**Lemma 4.** |k_{h,K}(X) − ∫_K |d_A w̃|²| ≤ C h_K N_K(w̃) + |Q^{M2}_K|, with Q^{M2}_K = βᵀ((M2^h_K − M2_K) ⊗ I)β and
β_f = ∫_f d_A w̃ (untwisted).

*Proof.* Write Θ = ‖d_A w̃‖ + h_K ‖w̃‖, with norms over K, so that Θ² ≤ 2N_K.

1. **The size of a face moment.** Split d_A w̃ = ω_poly + ω_rem, with ω_poly = dw̃ + s[θ_c ∧ w̃] and θ_c the value of θ
   at K's centroid.
   - ω_poly is affine in the flat chart.
   - |ω_rem| ≤ 2s L_θ h_K |w̃|, where L_θ is a Lipschitz bound for θ.
   - Then 3(b) gives sup_K |d_A w̃| ≤ C vol_K^{-1/2} Θ.
   - Hence |b^σ_f| ≤ |f| sup_K |d_A w̃| ≤ C h_K^{1/2} Θ, and likewise for β_f.
2. **The 1/h step.** Let Δ = c^σ − b^σ. Lemma 2 gives |Δ| ≤ 2C_F h_K² |X|. With M = M2^h_K ⊗ I and ‖M‖ ≤ C/h_K:
   - |c^σᵀMc^σ − b^σᵀMb^σ| ≤ ‖M‖(|Δ|² + 2|Δ||b^σ|) ≤ C h_K³ |X|² + C h_K^{3/2} |X| Θ.
   - By 3(a), |X|² ≤ ‖w̃‖²/(c₁h_K).
   - So the bound is at most C h_K² ‖w̃‖² + C h_K ‖w̃‖ Θ ≤ C h_K N_K.

   This is where the h² of Lemma 1 pays for the 1/h of the discrete curl. With a first-order defect, the same chain
   gives C·N_K and no factor h.
3. **The frames.** b^σ_f and s_f β_f differ by transports between points of K, which are rotations by at most C h_K.
   So |b^σ − sβ| ≤ C h_K |f| sup |d_A w̃| ≤ C h_K^{3/2} Θ, and the energies differ by at most
   ‖M‖·C h_K^{3/2} Θ·C h_K^{1/2} Θ ≤ C h_K N_K. After this step each order σ is consistent on its own; the
   24-order average is not needed.
4. **Quadrature.** βᵀ(M2^h ⊗ I)β = βᵀ(M2 ⊗ I)β + Q^{M2}_K. The second term is left to Proposition 6.
5. **The Whitney projection.** βᵀ(M2 ⊗ I)β = ‖Π_W d_A w̃‖². Here Π_W(dw̃) = dw̃, because pullback commutes with the de Rham
   map. So (I − Π_W) d_A w̃ = s(I − Π_W)[θ ∧ w̃], and I bound it in two parts.
   - **The constant part.** Per Lie component, w̃ = a + b × x in the flat chart, and [θ_c ∧ w̃] is affine. Its
     non-Raviart–Thomas part has gradient at most C|θ_c||b|, and |b| ≤ C|dw̃|. So 3(c) gives
     ‖(I − Π_W)[θ_c ∧ w̃]‖ ≤ C h_K ‖dw̃‖ ≤ C h_K(‖d_A w̃‖ + ‖w̃‖).
   - **The remainder.** ν = [(θ − θ_c) ∧ w̃] has ‖ν‖ ≤ C h_K ‖w̃‖ and h_K‖∇ν‖ ≤ C h_K ‖w̃‖, by 3(b).
   - So ‖(I − Π_W) d_A w̃‖ ≤ C h_K √N_K, and |∫|d_A w̃|² − ‖Π_W d_A w̃‖²| ≤ C h_K N_K.
∎

## 5. The curvature coupling and the mass

**Lemma 5.** |cw_{h,K}(X) − ∫_K ⟨F, [w̃ ∧ w̃]⟩| ≤ C h_K m_K(w̃) + |Q^I_K|, and
|m_{h,K}(X) − m_K(w̃)| ≤ C h_K m_K(w̃) + |Q^{M1}_K|.

*Proof.* The exact coupling is Σ_{f,p,q} I[f,p,q] φ_f·(Y_p × Y_q) + ∫⟨(I − Π_W)F, [w̃ ∧ w̃]⟩, with φ_f = ∫_f F. The last
term is at most C h_K |∇F|_∞ m_K. The scheme differs from the first sum in three ways.
- Its face curvature log(Hol_f) differs from φ_f by C h_K³: by the radial gauge and Baker–Campbell–Hausdorff.
- It reads R^σ_p X_p, which differs from Y_p by a rotation of at most C h_K.
- Its coupling is integrated by the rule.

|I[f,p,q]| ≤ C/h_K and |φ_f| ≤ C h_K², so the first two cost at most C h_K²|X|² ≤ C h_K m_K. The mass is handled the
same way, with ‖M1_K‖/λ_min(M1_K) ≤ C(σ).

Both terms are zeroth order in derivatives, so they are O(h) under either lift. That is why step 2's mass passed. ∎

## 6. Quadrature, on its own

**Proposition 6.** The pinned rule has 1536 points. It is the Stroud conical product Gauss–Jacobi(2,0) ×
Gauss–Jacobi(1,0) × Gauss–Legendre, with 4 points each, symmetrised over the 24 vertex orders.

**Its properties, computed exactly in integer arithmetic on the binary64 nodes and weights**
(`routeB_L1_midpoint_checks.json`):
- Its weights are positive and sum to 1 − 8.2·10⁻¹⁷.
- Its point set is exactly symmetric.
- On every monomial λ^α of degree at most 7, its relative error is at most η = 1.03·10⁻¹⁵.
- On degree 8 the error is 7.43·10⁻³, and on degree 9 it is 1.42·10⁻². So 7 is its degree of exactness.

**The defect.** Each block entry integrates P_k(λ)·G(X₀ + Eξ) over the reference cell.
- P_k has degree k: k = 2 for M1 and M2, and k = 3 for I.
- G is a fixed rational function, smooth on the shell d₀ ≤ |x| ≤ 1.
- Taylor-expand G to order 7 − k about the centroid. Its terms have size O(h^j) at degree j, because E = O(h).
- The ideal rule integrates every term of total degree ≤ 7 exactly. The binary64 rule's error on each monomial of
  degree ≤ 7 is at most η relative to that monomial's integral; summed over the Taylor polynomial's monomials, that
  costs at most c(σ)η relative to the block's scale.
- The positive weights bound the rule's error on the remainder by twice its supremum, which is O(h^{8−k}).

So, relative to each block's scale:
- |M1^h − M1| and |M2^h − M2| ≤ (C_q h⁶ + c(σ)η) max|·|;
- |I^h − I| ≤ (C_q h⁵ + c(σ)η) max|·|.

With 3(a) this gives the bounds on Q^a_K and Q^m_K stated in Theorem 1.

**Answers to the two questions.**
- **Does the pinned rule integrate the leading reference-cell terms exactly?** Yes: the leading terms have degree 2 and
  3, and the rule is exact through degree 7 up to the floor η.
- **Does its defect persist under refinement?** Its h-dependent part decays like h⁶ (mass) and h⁵ (coupling). The
  floor η does not decay. So the proved bound for the pinned scheme reaches only down to a relative level of order
  10⁻¹⁵. Whether the defect itself persists is not decided by this bound. The ideal rule removes the floor.

**W4.** W4's level-0 miss was the s = 0 mass error, certified in [4.475·10⁻⁶, 4.493·10⁻⁶]. That is this h⁶ term at
h = 0.63. On level 1 the floating s = 0 mass error was 1.3·10⁻⁷. Between these two meshes, whose cells differ in shape,
the two values give an apparent exponent of about 7.4, consistent with the proved h⁶. They are data; the proposition,
not W4, is the statement.

## 7. Proof of Theorem 1

a_{h,K} − a_K = (k_{h,K} − ∫|d_A w̃|²) + (cw_{h,K} − ∫⟨F, [w̃ ∧ w̃]⟩). Lemma 4 bounds the first part and Lemma 5 the
second, with m_K ≤ N_K. Lemma 5 bounds the mass. The quadrature terms are collected in Q^a_K and Q^m_K. ∎

## 8. Where the constants stand

- **Explicit:** Lemma 1 (c_e ≤ ϑ²/8, with limit ϑ²/24) and Lemma 2 (C_F = ((√3/8)(ϑ/h)² + (√6/2)σ|F|_∞)κ).
- **Not explicit:** the constant C(σ, h_0) in Theorem 1. It comes from the standard constants in 3(a)–(c), and I did not
  evaluate it.
- **The measurements are consistent with an O(h) bound.**
  - Step 2b's certified ε_t/h_t is at most 1.199 on level 1 and 1.382 on V2w; the V2w figure includes enclosure width.
  - On the moved meshes it is at most 10.63 and 6.796, larger where σ is 33–36.
  - These measurements do not determine C.

## 9. What this does not establish

- **A computed C.** The proof gives the order, uniformity in the field, and dependence only on σ and h_0.
- **Compactness of the discrete slice.**
- **The convergence theorem.**
- **Consistency below the binary64 floor η** for the pinned rule.

## 10. Next: compactness for the slice, and the gauge map under the lift

I checked the gauge-map identity rather than carrying it over.

**What holds exactly.** The lift of a discrete gauge direction is
w̃(−Gξ) = Σ_e [P(m_e ← y)ξ_y − P(m_e ← x)ξ_x] W_e. This is pure algebra, using Ad(U_e) = Ad(V_e)². Each coefficient is
the difference of the endpoint values carried to the edge's midpoint.

**What no longer holds exactly.**
- For the twisted interpolant, I_h(D_A ξ̂) = −Gξ for any smooth ξ̂ with vertex values ξ. For the lift, Lemma 1 gives
  I_h(w̃(−Gξ)) = Π(−Gξ) = −Gξ + O(h²)|Gξ|.
- So w̃(−Gξ) is not a covariant gradient. It shares the twisted edge moments of D_A ξ̂ only up to the O(h²) defect.
- In L², w̃(−Gξ) − D_A ξ̂ is a Whitney-projection error. It is O(h)‖ξ̂‖_{H²} for smooth ξ̂, and there is no such bound for
  rough ξ̂.

**What follows for the slice.** Take X in the discrete slice, so m_h(X, Gζ) = 0 for every ζ. For smooth ζ̂,

  ⟨w̃X, D_A ζ̂⟩ = [m(w̃X, w̃(−Gζ)) − m_h(X, −Gζ)] + ⟨w̃X, D_A ζ̂ − w̃(−Gζ)⟩ = O(h + η) ‖w̃X‖ ‖ζ̂‖_{H²}.

This uses the polarised mass bound of the corollary, so it inherits the floor η. So the lifted discrete slice is weakly D_A-divergence-free up to
O(h) against smooth tests.

**What remains.** The compactness argument proper: precompactness in L² of lifted slice fields with bounded energy.
- This cannot borrow the untwisted commuting projections directly, because d_A² = [F, ·] ≠ 0.
- *(Updated 17 December.)* The route is now the ordinary Hodge/Poisson argument, registered as C2. An approximate
  twisted Poincaré route is ruled out: at s = 1/2 the Maurer–Cartan form θ has zero covariant curl and is
  gauge-orthogonal, but it is not a gauge direction (C1 note, corrected).
- A low-mode count would be a diagnostic. It would not settle this obligation, or the consistency one.
