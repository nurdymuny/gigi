# Route B, compactness C2: discrete compactness of the lifted slice (proof)

*Corrected 17 December after Bee's review: the binary64 rule's quadrature bound keeps both terms, c(σ)(C_q h⁶ + η), as
in the consistency note. The first version kept only the η term.*

Bee Rosa Davis · 17 December 2026 · Registration `d900e353` (reviewed by Bee; no amendment). Builds on the consistency
proof (`0b9271a0`) and C1 (`0d0a35b1`, corrected in `d900e353`). Written on paper: no numerical run. The ideal-quadrature
condition (Q) is kept explicit throughout.

**External source.** M. W. Licht, *Smoothed projections over manifolds in finite element exterior calculus*,
arXiv:2310.14276v2 (30 September 2026):
- §3.2, the shape constants (3.1)–(3.4), C_κ and C_ρ, and Remark 3.3;
- Theorem 3.4;
- Theorem 6.7 and Remark 6.9, on second-order regularity;
- Theorem 6.11, the smoothed projection.

## In plain words

Take the lifted fields of the discrete slice with bounded energy. I prove that they have L²-convergent subsequences, and
that their limits lie in the continuous slice. The route is Bee's.

1. **Split** each lifted field, in the ordinary Whitney Hodge decomposition, into an ordinarily divergence-free part and
   an ordinary gradient.
2. **The divergence-free part** is compact by classical discrete compactness. I close that import here: Licht's
   manifold smoothed projections apply to our cells, because their radial reference maps have the required first-,
   inverse- and second-derivative bounds.
3. **The gradient part** solves an ordinary Poisson problem. By C1 its forcing is a zeroth-order term in the field,
   which is compact in H⁻¹, plus a residual. The residual tends to zero under (Q).

Nothing uses twisted exactness, injectivity of d*D_A, or the gauge Laplacian.

**Not claimed:** the pinned binary64 rule's case. There the residual is bounded only down to its floor η, so no limit
statement follows.

## 1. Statement

**Assumptions.**
- **(H1)–(H3)** as in the consistency note.
- **(H6) Uniform adjacency and size comparison:** sup_h C_κ(T_h) < ∞ and sup_h C_ρ(T_h) < ∞, in Licht's §3.2. Here
  C_κ(T) is the largest number of simplices meeting a simplex, and C_ρ compares each simplex's size with its
  subsimplices'. This is a separate hypothesis because on manifolds these constants are not controlled by shape
  measures alone (Licht, Remark 3.3). C_κ is combinatorial, so it is the same for the polytope and its radial image.
  Each fixed mesh has finite values; the hypothesis is uniformity along the family.
- **(Q) Ideal quadrature, or more generally:** the quadrature part q_h of the residual tends to zero. That part is
  defined in §4, step 3.

**Theorem C2.** Assume (H1)–(H3), (H6) and (Q). Let X_h be in the discrete slice, m_h(X_h, G_hζ) = 0 for every ζ, with
sup_h N(W̃_hX_h) < ∞, and write w_h = W̃_hX_h. Then:
- {w_h} is precompact in L²(S³);
- every limit point w lies in H(d_A);
- every limit point satisfies D_A*w = 0 weakly, so (w, D_Aζ) = 0 for every smooth ζ.

## 2. The geometry of the cells (Licht's regularity constants)

**The map.** Each cell is the image of the reference simplex Δ₃ under

  Φ_K(ξ) = x(ξ)/|x(ξ)|,  x(ξ) = p_K + E_Kξ.

Here p_K is a vertex on S³, E_K the 4×3 edge matrix, and d_K ≤ |x| ≤ 1 on the flat cell. Φ_K is real-analytic on a
neighbourhood of Δ₃, and the cells satisfy Licht's triangulation axioms by (H2)(b). So {Φ_K} is a smooth triangulation of
S³ in his sense (§3.1).

**The finite element spaces.** The Whitney forms and the Lagrange P1 fields are exactly Licht's P₁⁻Λᵏ(T): pullbacks of
the reference spaces through Φ_K⁻¹. The radial map composed with the affine map gives the same spaces as the affine map
alone, because affine pullbacks preserve Whitney forms.

Write ŷ = x/|x|, and let h_T = diam_g(K), the geodesic diameter. Then h_K ≤ h_T ≤ (π/2)h_K/d_K.

- **(a) First derivatives (3.2).** DΦ_K = (I − ŷŷᵀ)E_K/|x|, so ‖DΦ_K‖ ≤ ‖E_K‖/d_K ≤ √3 h_K/d_K ≤ (√3/d_K) h_T.
- **(b) Inverse derivatives (3.2).**
  - On span(E_K), |(I − ŷŷᵀ)v| ≥ (d_K/|x|)|v|. Indeed (ŷ·v)² ≤ |P_E ŷ|²|v|², where P_E projects onto span(E_K) and
    |P_E ŷ|² = 1 − (n·ŷ)², with n the unit normal of K̂'s 3-plane and n·ŷ = d_K/|x|.
  - σ_min(E_K) ≥ ρ_K/√2 (Ciarlet: ‖E_K⁻¹‖ ≤ ĥ/ρ_K, with ĥ = √2 the reference diameter).
  - So ‖D(Φ_K⁻¹)‖ ≤ |x|²/(d_K σ_min(E_K)) ≤ √2/(d_K ρ_K) ≤ √2σ/(d_K h_K) ≤ (πσ/(√2 d_K²)) h_T⁻¹.
- **(c) Determinants (3.3).** The Jacobian is √det(DΦᵀDΦ) = √(det Γ_K)·d_K/|x|⁴, with Γ_K = E_KᵀE_K. So
  (ρ_K/√2)³ d_K ≤ |det DΦ_K| ≤ (√3 h_K)³/d_K³, which is of order h_T³ both ways.
- **(d) Second derivatives (3.4), m = 2.** Since ∂_a x = E_a,
  ∂_a∂_b(x/|x|) = −[E_a(x·E_b) + E_b(x·E_a) + x(E_a·E_b)]/|x|³ + 3x(x·E_a)(x·E_b)/|x|⁵. The Levi-Civita ∇DΦ_K is
  the tangential part of this. So ‖∇DΦ_K‖ ≤ ‖D²Φ_K‖ ≤ 6‖E_K‖²/d_K² ≤ (18/d_K²) h_T².
- **(e) The Lipschitz shape measure (3.1).** It is bounded by C_μ and C_ρ through Licht's Theorem 3.4.
- **(f) C_κ and C_ρ** are (H6).
- **The atlas.** S³ is fixed, so a uniformly bi-Lipschitz, uniformly C² atlas with a bump system exists independently
  of h (Licht, §6.1–6.2). Theorem 6.7 needs it.

**Conclusion.** With d_K ≥ d₀ from (H2), every regularity constant in Licht's Theorems 6.7 and 6.11 is bounded by a
function of σ, d₀ and the (H6) constants, uniformly in h. (Theorem 6.7 needs the second-order constant, Remark 6.9.)
These are the bounds Bee listed: first derivatives of order h_K, inverse derivatives of order h_K⁻¹, and second
derivatives of order h_K².

## 3. Bounded commuting projections and discrete compactness (closing H5)

**Lemma 3.1** (Licht, Theorem 6.11, with p = 2, applied via §2). There are linear maps
π_h^k: L²Λᵏ(S³) → P₁⁻Λᵏ(T_h) with these properties:
- ‖π_h^k u‖ ≤ C_π‖u‖, with C_π independent of h;
- dπ_h^k = π_h^{k+1} d on the domain of d;
- π_h^k = I on P₁⁻Λᵏ(T_h).

**Lemma 3.2** (pointwise convergence). For every u ∈ L²Λᵏ(S³), ‖u − π_h^k u‖ → 0.

*Proof.* For smooth u, ‖u − π_h u‖ = ‖(I − π_h)(u − I_h u)‖ ≤ (1 + C_π)‖u − I_h u‖. The canonical interpolant I_h
converges on smooth forms under the bounds of §2, by a cell-wise Bramble–Hilbert estimate. Smooth forms are dense in L²,
and the family is uniformly bounded, so the convergence extends to all of L². ∎

**Lemma 3.3** (discrete compactness of the ordinary Whitney complex). Let z_h ∈ W¹_h be L²-orthogonal to dS_h, with
sup_h(‖z_h‖ + ‖dz_h‖) < ∞. Then {z_h} is precompact in L², and its limit points lie in H(d) ∩ ker d*.

*Proof.* Take the continuous Hodge decomposition z_h = u_h + dφ_h. Here u_h ⊥ dH¹ and φ_h ∈ H¹; there is no harmonic
part, because H¹_dR(S³) = 0. Then du_h = dz_h and d*u_h = 0.
1. **The coclosed part.** By Gaffney's inequality on S³, {u_h} is bounded in H¹, hence precompact in L².
2. **The gradient part.** ‖dφ_h‖² = (z_h, dφ_h), since u_h ⊥ dφ_h.
   - By Lemma 3.1, π_h¹dφ_h = dπ_h⁰φ_h ∈ dS_h, so (z_h, π_h¹dφ_h) = 0.
   - Also π_h¹z_h = z_h, and dφ_h = z_h − u_h.
   - So (z_h, dφ_h) = (z_h, (I − π_h¹)(z_h − u_h)) = −(z_h, (I − π_h¹)u_h).
3. **The limit.** Lemma 3.2 holds uniformly on precompact sets, because the π_h are uniformly bounded. So
   sup over the family of ‖(I − π_h¹)u_h‖ tends to zero. Hence ‖dφ_h‖ → 0, and z_h has the same limit points as u_h. ∎

## 4. Proof of Theorem C2

**Step 1: the ordinary Hodge decomposition.** w_h is a Whitney 1-form, with su(2)-valued coefficients Ad(V_e)ᵀX_e. Split
it componentwise, L²-orthogonally in the sphere's metric:

  w_h = z_h + dp_h,  z_h ⊥ dS_h,  p_h ∈ S_h with mean zero.

Then:
- dz_h = dw_h;
- ‖dw_h‖ ≤ ‖d_A w_h‖ + 2|A|_∞‖w_h‖ ≤ C, from the bounded N(w_h);
- ‖z_h‖ ≤ ‖w_h‖.

**Step 2: the divergence-free part.** By Lemma 3.3, {z_h} is precompact in L².

**Step 3: the forcing.** For every ζ_h ∈ S_h, (dp_h, dζ_h) = (w_h, dζ_h), because z_h ⊥ dS_h. Write
(w_h, dζ_h) = (w_h, D_Aζ_h) − (w_h, [A, ζ_h]).

- **The connection term.** −(w_h, [A, ζ_h]) = (f_h, ζ_h), with f_h = −Σ_i w_h(e_i) × A(e_i) pointwise in an orthonormal
  frame, by the cyclic triple product. So ‖f_h‖ ≤ C|A|_∞‖w_h‖.
- **The residual.** By the slice condition, (w_h, D_Aζ_h) = r_h(ζ_h), where
  r_h(ζ_h) = [m(w_h, W̃_h(−G_hζ)) − m_h(X_h, −G_hζ)] + (w_h, D_Aζ_h − W̃_h(−G_hζ)).
  - **The first bracket** is bounded by the polarised mass consistency: (C h + q_h)·√m(w_h)·‖W̃_h(−G_hζ)‖. Here q_h is
    the quadrature part, at most c(σ)C_q h⁶ for the exact-arithmetic pinned rule, zero for exact integration, and at
    most c(σ)(C_q h⁶ + η) for the binary64 rule, as in the consistency note.
  - **The second term** is bounded by C1's Lemma G: ‖w_h‖·C h‖ζ_h‖_{H¹}.
  - **Together,** with ‖W̃_h(−G_hζ)‖ ≤ ‖D_Aζ_h‖ + C h‖ζ_h‖_{H¹} ≤ C‖ζ_h‖_{H¹}:
    |r_h(ζ_h)| ≤ ε_h ‖w_h‖ ‖ζ_h‖_{H¹}, with ε_h = C h + C q_h.
  - Under (Q), ε_h → 0.

**Step 4: Galerkin.** Let S_h⁰ ⊂ S_h be the mean-zero fields, and f̄_h = f_h − (the mean of f_h).
- **The mean correction.** For ζ_h ∈ S_h⁰, (f̄_h, ζ_h) = (f_h, ζ_h) exactly. So p_h ∈ S_h⁰ solves
  (dp_h, dζ_h) = (f̄_h, ζ_h) + r_h(ζ_h) for all ζ_h ∈ S_h⁰. The correction needs no estimate of its own.
- **The split.** Let p(g) ∈ H¹ be the mean-zero solution of (dp, dζ) = (g, ζ) for all ζ ∈ H¹, where g has mean zero.
  The Dirichlet form is coercive on mean-zero H¹, by Poincaré on S³. Let R_h be the Ritz projection onto S_h⁰. Then
  p_h = R_h p(f̄_h) + q̃_h, where q̃_h ∈ S_h⁰ solves (dq̃_h, dζ_h) = r_h(ζ_h) for all ζ_h ∈ S_h⁰.
- **The residual part.** ‖dq̃_h‖² = r_h(q̃_h) ≤ ε_h‖w_h‖‖q̃_h‖_{H¹} ≤ ε_h‖w_h‖ C_P ‖dq̃_h‖. So ‖dq̃_h‖ ≤ C_P ε_h‖w_h‖ → 0
  under (Q).
- **The forcing part.** {f̄_h} is bounded in L², hence precompact in H⁻¹ (Rellich on S³). Along a subsequence
  f̄_h → f in H⁻¹, so p(f̄_h) → p(f) in H¹, since the solution map H⁻¹ → H¹ is bounded. By Céa,
  ‖d(R_h p(f̄_h) − p(f))‖ ≤ ‖d(p(f̄_h) − p(f))‖ + inf_{ζ_h ∈ S_h⁰} ‖d(p(f) − ζ_h)‖.
  The infimum tends to zero: take ζ_h = π_h⁰p(f) minus its mean. Then d(p − π_h⁰p) = (I − π_h¹)dp → 0 by
  Lemmas 3.1–3.2.

Hence, along a subsequence, dp_h → dp(f) in L².

**Step 5: the limit.** w_h = z_h + dp_h is precompact by Steps 2 and 4. Take a limit point w along a subsequence.
- **w ∈ H(d_A).** d_A w_h is bounded in L², so it has a weak limit g. For smooth 2-forms ψ,
  (d_A w_h, ψ) = (w_h, d_A*ψ) → (w, d_A*ψ). So g = d_A w weakly, and w ∈ H(d_A).
- **D_A*w = 0.** For smooth ζ, put ζ_h = π_h⁰ζ. Then (w_h, D_Aζ) = r_h(ζ_h) + (w_h, D_A(ζ − ζ_h)).
  - The first term is at most ε_h‖w_h‖‖ζ_h‖_{H¹}, which tends to zero under (Q).
  - The second is at most ‖w_h‖(‖(I − π_h¹)dζ‖ + |A|_∞‖ζ − π_h⁰ζ‖), which tends to zero.
  - So (w, D_Aζ) = 0. ∎

## 5. What is proved, imported and not claimed

**Proved here:**
- Theorem C2, under (H1)–(H3), (H6) and (Q);
- the explicit cell-map bounds of §2;
- Lemmas 3.2 and 3.3 from Lemma 3.1.

**Imported:**
- Licht's Theorem 6.11 (with Theorem 6.7 behind it), whose hypotheses §2 verifies for this family;
- standard facts on S³: Gaffney's inequality, Rellich, the Hodge decomposition with H¹_dR = 0, Poincaré;
- Céa's lemma;
- the cell-wise interpolation estimate in Lemma 3.2;
- from our own notes, the mass consistency (`0b9271a0`) and C1's Lemma G (`0d0a35b1`).

**Assumed:** (H6). Uniform adjacency and size comparison are a property of the refinement family, not a consequence of
shape regularity on a manifold (Licht, Remark 3.3).

**Not claimed:**
- the pinned binary64 rule's limit. With it, Step 3's residual is bounded only by C h + c(C_q h⁶ + η), whose fixed
  part cη does not tend to zero. The argument then does not establish precompactness. That is not a proof that
  precompactness fails for that scheme.
- the convergence theorem itself. It is the next step: assemble midpoint-lift consistency, C2, and the gauge-slice
  stability into eigenvalue convergence in the Boffi / Arnold–Falk–Winther framework.

**Not used:** twisted exactness, injectivity of d*D_A, and (H4). The counterexample θ (C1 note) is why the twisted route
was dropped.

**No runs.** No numerical run was made for this note, and no spectrum run.

## Addendum (17 December, after the referee report): the import, checked against Licht v2

I read the relevant pages of arXiv:2310.14276v2 directly (pp. 10–16 and 39–41). v2 is a revised version, submitted
30 September 2026 and not yet published, so the numbering below is v2's.

**What Theorem 6.11 says (p. 41).** For every p ∈ [1, ∞] the smoothed projection π^k: L^pΛ^k → PΛ^k(T) is bounded,
with a constant depending only on M, the polynomial degree and the regularity of T. It commutes with d on L^{1,1}_loc
and is the identity on PΛ^k(T).

**What "the regularity of T" means.**
- **The proof's smallness conditions** (Remark 6.8, p. 40) involve ρ, C_{ϑ,⋆}, ρ_ϑ, C_κ, C_{μ,⋆}, C_μ, C_ρ, C_h, and
  the atlas constants C_Ψ, N_Ψ, ρ_Ψ.
- **Theorem 3.8 (pp. 14–15):**
  - ρ, C_{ϑ,⋆}, C_{ϑ,⋆,m}, ρ_ϑ and C_∘ depend only on n and C_κ;
  - C_{μ,⋆} depends only on n, C_κ, C_μ and C_ρ;
  - (3.13) brings in C_{μ,2}, the second-order constant of display (3.4).
- **Theorem 3.6 (p. 14)** gives C_h = 1.01 C_ρ, and its Lipschitz constant runs through C_λ. Theorem 3.4 (p. 11) bounds
  C_λ by C_μ and C_ρ.
- **The atlas constants** are fixed for S³.

So the import needs exactly:
- a smooth triangulation: axioms (a)–(d) of §3.1, with smooth simplices in the sense of footnote d. Licht's Remark 3.1
  names unit-sphere triangulations by curved simplices as an instance;
- uniform C_μ, C_det and C_{μ,2}, from §2 (a)–(d) above;
- uniform C_κ and C_ρ, which are (H6).

**Two citation points.**
- **"(3.4)" is right.** It is the numbered display for the higher-order constants (p. 11). Theorem 3.4 is a separate
  theorem.
- **The vertex size convention is confirmed (p. 10).** h_V is the minimum of h_T over positive-dimensional simplices
  containing V.

