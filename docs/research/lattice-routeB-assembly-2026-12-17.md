# Route B: the convergence theorem, assembled (proof)

*Corrected 17 December after Bee's review: notation. The lifted discrete fields lie in the ambient space H(d_A), with
graph norm ‖·‖_{H(d_A)} = N^{1/2}, and not necessarily in the continuous slice V. Norms, boundedness and weak
convergence of lifted fields are now taken in H(d_A). C2 is what places the limits in V. The argument is otherwise
unchanged.*

Bee Rosa Davis · 17 December 2026 · Registration `a4f494b7`, reviewed by Bee: A1, A2 and the gauge-stability argument
are sound as registered, and A3 needs two details, both included here. Written on paper: no rate claim, no numerical
run.

**Inputs from our notes:**
- the midpoint consistency, `0b9271a0`;
- C1, `0d0a35b1`, corrected in `d900e353`;
- C2, `2373119a`, corrected in `a4f494b7`.

**External:** Licht's manifold smoothed projections, arXiv:2310.14276v2, Theorem 6.11, as used in C2.

## In plain words

At s = 1/2, on a family of shape-regular inscribed meshes with uniform adjacency and size comparison, and with ideal
quadrature, variant (c)'s eigenvalues on the discrete gauge slice converge to the Yang–Mills Hessian's eigenvalues on the
Coulomb slice.
- **The count is exact.** Eigenvalues converge counted with multiplicity. Any bounded window whose ends are not
  eigenvalues eventually holds exactly as many discrete eigenvalues as continuous ones, so none is spurious and none is
  missed.
- **The eigenvectors converge too.** The lifted discrete eigenvectors for a window converge to the continuous
  eigenspace, in the L² gap.
- **Ties are not claimed.** A k-fold continuum eigenvalue may appear on a finite mesh as a cluster of k distinct
  eigenvalues.

**What this does not give:** a rate. It does not cover the pinned binary64 rule's fixed floor η, because the current
bound for that rule does not establish (Q′). That is not a proof that the binary64 scheme fails to converge.

## 0. Setting and inputs

The setting and assumptions are those of the registration.
- **The ambient space and the slice.** H(d_A) = {u ∈ L² : d_A u ∈ L²}, with graph norm
  ‖u‖²_{H(d_A)} = N(u) = ‖d_A u‖² + ‖u‖². The slice V = {u ∈ H(d_A) : D_A*u = 0 weakly} is a closed subspace, with the
  same norm. "Weakly" means (u, D_Aζ) = 0 for every ζ ∈ H¹, by density of smooth ζ. Lifted discrete fields lie in
  H(d_A), but not in general in V.
- **The forms.** a(u, v) = (d_A u, d_A v) + (F, [u ∧ v]). The discrete side is V_h, a_h and m_h, with the midpoint
  lift W̃ = W̃_h.
- **The assumptions.** (H1)–(H3), (H6) and (Q′), at s = 1/2.

Under (Q′) there is ε_h → 0 such that, for all lattice fields X and Y:
- **(E) energy:** |a_h(X, Y) − a(W̃X, W̃Y)| ≤ ε_h √N(W̃X) √N(W̃Y);
- **(M) mass:** |m_h(X, Y) − (W̃X, W̃Y)| ≤ ε_h ‖W̃X‖ ‖W̃Y‖.

(E) and (M) are the polarised corollary of the consistency note; under (Q′) its quadrature terms are absorbed into
ε_h. The other inputs:
- **(G), (G′)** C1: ‖W̃(−G_hζ) − D_Aζ_h‖ ≤ C h‖ζ_h‖_{H¹} and ‖d_A(W̃(−G_hζ) − D_Aζ_h)‖ ≤ C h‖ζ_h‖_{H¹}.
- **(C2)** If X_h ∈ V_h and sup_h N(W̃X_h) < ∞, then {W̃X_h} is precompact in L², with limit points in V.
- **(Π)** Licht's projections π_h^k are uniformly L²-bounded and commute with d. Also π_h^k → I pointwise on L²
  (C2, Lemmas 3.1–3.2).

**The lift is injective.** W̃X = 0 forces every Whitney coefficient Ad(V_e)ᵀX_e to vanish, so X = 0.

**V embeds compactly in L².** On S³, Gaffney's inequality for the elliptic pair d_A ⊕ D_A* gives
‖u‖_{H¹} ≤ C(‖d_A u‖ + ‖D_A*u‖ + ‖u‖). On V, D_A*u = 0, so V is bounded in H¹, hence compact in L² by Rellich.

## 1. Lemma S (covariant Poincaré)

**Claim.** There is c_A > 0 with ‖D_Aζ‖ ≥ c_A‖ζ‖_{H¹} for every ζ ∈ H¹(S³; su(2)).

*Proof.* Suppose not. Then there are ζ_n with ‖ζ_n‖_{H¹} = 1 and ‖D_Aζ_n‖ → 0.
1. By Rellich, a subsequence converges in L² to some ζ.
2. dζ_n = D_Aζ_n − [A, ζ_n] converges in L², because [A, ·] is L²-bounded. So ζ_n → ζ in H¹, with ‖ζ‖_{H¹} = 1 and
   D_Aζ = 0.
3. The identity d_A D_A ζ = [F, ζ] holds for smooth ζ. Both sides are continuous from H¹ to H⁻¹, so it holds for
   ζ ∈ H¹. Hence [F, ζ] = 0 almost everywhere.
4. At s = 1/2 and in an orthonormal frame, F(e_i, e_j) = (s² − s) θ(e_i) × θ(e_j). Here θ(e_i) are three mutually
   orthogonal vectors of length 2, so the three values F(e_i, e_j) span su(2).
5. So ζ(x) commutes with all of su(2). Its centre is trivial, so ζ = 0 almost everywhere. That contradicts
   ‖ζ‖_{H¹} = 1. ∎

The exact lowest eigenvalue of the gauge Laplacian is not used. The argument needs s ∉ {0, 1}.

## 2. A1: uniform shifted coercivity

**Claim.** With c₀ = 3:
- a(u, u) + 3‖u‖² ≥ N(u) for every u ∈ H(d_A);
- for h ≤ h₁, defined by 4ε_h ≤ 1/2, and every X: a_h(X, X) + 3 m_h(X, X) ≥ ½ N(W̃X);
- for h ≤ h₁, m_h(X, X) ≥ ½‖W̃X‖² > 0 when X ≠ 0.

*Proof.*
1. **The curvature coupling.** Pointwise, with u_i = u(e_i) in an orthonormal frame,
   ⟨F, [u ∧ u]⟩ = Σ_{i<j} F(e_i, e_j)·2(u_i × u_j). Here |F(e_i, e_j)| = ¼·|θ(e_i)||θ(e_j)| = 1. So
   |⟨F, [u ∧ u]⟩| ≤ 2Σ_{i<j}|u_i||u_j| ≤ 2|u|², by |u_i||u_j| ≤ (|u_i|² + |u_j|²)/2 summed over the three pairs. Hence
   |(F, [u ∧ u])| ≤ 2‖u‖², and a(u, u) + 3‖u‖² ≥ ‖d_A u‖² + ‖u‖².
2. **The discrete form.** By (E) and (M),
   a_h(X, X) + 3m_h(X, X) ≥ a(W̃X, W̃X) + 3‖W̃X‖² − ε_h N(W̃X) − 3ε_h‖W̃X‖² ≥ (1 − 4ε_h) N(W̃X).
3. **The mass.** m_h(X, X) ≥ (1 − ε_h)‖W̃X‖², which is positive for X ≠ 0 because the lift is injective. ∎

The shift is fixed, independent of h. It absorbs every negative direction, the sphaleron's breathing direction among
them.

## 3. A2: approximation from inside the slice

**Claim.** There are linear maps P_h: V → V_h with ‖W̃P_h u − u‖_{H(d_A)} → 0 for every u ∈ V. Being linear, the convergence
is uniform on the unit sphere of any finite-dimensional subspace.

*Proof.* Fix u ∈ V.

1. **A Whitney approximant.** Put w_h = π_h¹u, componentwise in su(2). Let Y_h be the lattice field with
   (Y_h)_e = Ad(V_e)·(the coefficient of w_h on e), so that W̃Y_h = w_h.
   - By (Π), ‖w_h − u‖ → 0.
   - du = d_A u − [A ∧ u] ∈ L², so d w_h = π_h²du, and ‖d(w_h − u)‖ = ‖(π_h² − I)du‖ → 0.
   - Then ‖d_A(w_h − u)‖ ≤ ‖d(w_h − u)‖ + 2|A|_∞‖w_h − u‖ → 0.
   - So ‖W̃Y_h − u‖_{H(d_A)} → 0.
2. **The gauge removal.** Let ζ^h be the vertex field solving m_h(G_hζ^h, G_hξ) = m_h(Y_h, G_hξ) for all vertex fields
   ξ, and set P_h u = X_h = Y_h − G_hζ^h. Then m_h(X_h, G_hξ) = 0 for all ξ, so X_h ∈ V_h. The map is linear in u.
3. **Stability.** For any vertex field ξ, with P1 field ξ_h:
   - (M) gives m_h(G_hξ, G_hξ) ≥ (1 − ε_h)‖W̃(G_hξ)‖².
   - (G) and Lemma S give ‖W̃(G_hξ)‖ ≥ ‖D_Aξ_h‖ − C h‖ξ_h‖_{H¹} ≥ (c_A − C h)‖ξ_h‖_{H¹}.
   - So for h ≤ h₂, m_h(G_hξ, G_hξ) ≥ (c_A²/8)‖ξ_h‖²_{H¹}. In particular step 2's problem is uniquely solvable.
4. **The right-hand side.**
   - (M) gives m_h(Y_h, G_hξ) = −(W̃Y_h, W̃(−G_hξ)) + E₁, with |E₁| ≤ ε_h‖W̃Y_h‖‖W̃(G_hξ)‖.
   - By (G), (W̃Y_h, W̃(−G_hξ)) = (W̃Y_h, D_Aξ_h) + E₂, with |E₂| ≤ C h‖W̃Y_h‖‖ξ_h‖_{H¹}.
   - Since u ∈ V, (u, D_Aξ_h) = 0, so (W̃Y_h, D_Aξ_h) = (W̃Y_h − u, D_Aξ_h).
   - Hence |m_h(Y_h, G_hξ)| ≤ δ_h‖ξ_h‖_{H¹}, with δ_h = C(‖W̃Y_h − u‖ + (h + ε_h)‖u‖) → 0. This uses
     ‖D_Aξ_h‖ + ‖W̃(G_hξ)‖ ≤ C‖ξ_h‖_{H¹} and ‖W̃Y_h‖ ≤ C‖u‖.
   - Taking ξ = ζ^h, step 3 gives ‖ζ^h_h‖_{H¹} ≤ 8δ_h/c_A² → 0.
5. **The correction in the graph norm.** D_Aζ_h ∈ H(d_A), with d_A D_Aζ_h = [F, ζ_h]. So
   ‖D_Aζ_h‖_{H(d_A)} ≤ C‖ζ_h‖_{H¹}. By (G) and (G′), ‖W̃(−G_hζ^h) − D_Aζ^h_h‖_{H(d_A)} ≤ C h‖ζ^h_h‖_{H¹}. Hence
   ‖W̃(G_hζ^h)‖_{H(d_A)} ≤ C‖ζ^h_h‖_{H¹} → 0, and
   ‖W̃X_h − u‖_{H(d_A)} ≤ ‖W̃Y_h − u‖_{H(d_A)} + ‖W̃(G_hζ^h)‖_{H(d_A)} → 0. ∎

**Where the curl lemma enters.** Step 5 uses G′ to control d_A of the gauge correction, so the correction vanishes in
the full graph norm and not only in L².

## 4. A3: spectral convergence

**The shifted problems.** Let â = a + 3(·,·), as a form on the ambient H(d_A), and â_h = a_h + 3m_h on V_h. By A1,
â(u, u) ≥ N(u) on H(d_A), and â is bounded there. Write μ = λ + 3.
- **Continuous.** â has compact resolvent, because V embeds compactly in L² (§0). Its eigenvalues are
  0 < μ₁ ≤ μ₂ ≤ … → ∞, counted with multiplicity, and
  μ_k = min over k-dimensional S ⊂ V of max over u ∈ S \ 0 of â(u, u)/‖u‖².
- **Discrete.** μ_{h,k} = λ_{h,k} + 3 = min over k-dimensional S_h ⊂ V_h of max over X ∈ S_h \ 0 of
  â_h(X, X)/m_h(X, X), since m_h is positive definite on V_h by A1.

### (a) Each eigenvalue converges: μ_{h,k} → μ_k for every fixed k

**Upper bound.** Let u₁, …, u_k be L²-orthonormal eigenfunctions for μ₁, …, μ_k, with span U, and let S_h = P_hU.
1. **S_h stays k-dimensional.** By A2, W̃P_h u → u in H(d_A), uniformly on the unit sphere of U. So for h small, W̃P_h is
   injective on U, and dim S_h = k.
2. **The Rayleigh quotients converge.** For X = P_h u with u in the unit sphere of U, (E) and (M) give
   â_h(X, X) = â(W̃X, W̃X) + o(1) and m_h(X, X) = ‖W̃X‖² + o(1), uniformly. Also â(W̃X, W̃X) → â(u, u) ≤ μ_k and
   ‖W̃X‖ → 1.
3. **So** μ_{h,k} ≤ max over S_h of the Rayleigh quotient ≤ μ_k + o(1).

**Lower bound, on the whole k-dimensional limit subspace.** Let X_{h,1}, …, X_{h,k} be m_h-orthonormal eigenvectors of
the discrete problem for μ_{h,1}, …, μ_{h,k}.
1. **Uniform bounds.** For any unit c ∈ R^k, put X_{c,h} = Σ_j c_j X_{h,j}. Then m_h(X_{c,h}, X_{c,h}) = 1 and
   â_h(X_{c,h}, X_{c,h}) = Σ_j c_j² μ_{h,j} ≤ μ_{h,k} ≤ μ_k + 1, for h small, by the upper bound. By A1,
   N(W̃X_{c,h}) ≤ 2(μ_k + 1), uniformly in c and h.
2. **One subsequence for all combinations.** Take h_n → 0 with μ_{h_n,k} → μ̲ := liminf μ_{h,k}. By (C2), applied to
   each W̃X_{h_n,j}, pass once more to a subsequence with W̃X_{h_n,j} → v_j in L² and v_j ∈ V, for j = 1, …, k.
3. **The limits are orthonormal.** By (M), (W̃X_{h,i}, W̃X_{h,j}) = δ_ij + O(ε_h), so (v_i, v_j) = δ_ij. Their span T
   is k-dimensional.
4. **Every unit combination is bounded by μ̲.** Take any unit c and put v_c = Σ_j c_j v_j, so ‖v_c‖ = 1.
   - By linearity, W̃X_{c,h_n} → v_c in L², along the same subsequence.
   - It is bounded in H(d_A), so W̃X_{c,h_n} ⇀ v_c weakly in H(d_A): the weak limit must equal the L² limit. C2 places
     v_c in V.
   - â is a bounded positive quadratic form on H(d_A), hence weakly lower semicontinuous there.
   - With (E): â(v_c, v_c) ≤ liminf â(W̃X_{c,h_n}, W̃X_{c,h_n}) ≤ liminf (â_h(X_{c,h_n}, X_{c,h_n}) + 4ε_{h_n} N(W̃X_{c,h_n})) ≤ μ̲.
5. **Min–max.** The bound holds for every unit vector of the k-dimensional subspace T ⊂ V. So
   μ_k ≤ max over unit v ∈ T of â(v, v) ≤ μ̲.

Combining the two bounds, μ_{h,k} → μ_k, and so λ_{h,k} → λ_k.

### (b) Bounded windows are counted exactly

Take [α, β] with α, β not eigenvalues, and let K = #{k : λ_k ≤ β}, which is finite.
- By (a) for k ≤ K + 1, for h small λ_{h,k} ∈ [α, β] exactly when λ_k ∈ [α, β], because α and β are not eigenvalues.
- For k > K + 1, λ_{h,k} ≥ λ_{h,K+1} → λ_{K+1} > β.

So the counts agree, with multiplicity: no spurious eigenvalue in the window, and none missing.

### (c) Spectral subspaces converge, in the L² gap

Let the window [α, β] contain exactly λ_{m+1}, …, λ_{m+r}, with continuous eigenspace E (dim r). For h small, let E_h
be the span of X_{h,m+1}, …, X_{h,m+r}, also of dimension r by (b). The claim is that the gap δ(W̃E_h, E) tends to zero,
and so does δ(E, W̃E_h).

1. **Pass to the limit along any sequence h_n → 0.** Take a subsequence with:
   - W̃X_{h_n,j} → v_j in L², with v_j ∈ V by C2, as in (a). Weakly in H(d_A) as well.
   - μ_{h_n,j} → μ_j = λ_j + 3, by (a).
   - The v_j orthonormal.
2. **Identify the limits.** Fix a test field φ ∈ V, and let Y_n = P_{h_n}φ ∈ V_{h_n} be A2's approximants, with
   W̃Y_n → φ strongly in H(d_A). The discrete equation gives â_h(X_{h_n,j}, Y_n) = μ_{h_n,j} m_h(X_{h_n,j}, Y_n). Both sides
   converge.
   - **Left side.** â_h(X, Y_n) = â(W̃X, φ) + â(W̃X, W̃Y_n − φ) + O(ε_h)√N(W̃X)√N(W̃Y_n). The first term tends to
     â(v_j, φ) by weak convergence in H(d_A), since â(·, φ) is continuous on H(d_A). The second is at most
     C√N(W̃X)‖W̃Y_n − φ‖_{H(d_A)} → 0. This needs the strong convergence of the test fields.
   - **Right side.** Likewise m_h(X_{h_n,j}, Y_n) → (v_j, φ).
   - **Conclusion.** â(v_j, φ) = μ_j(v_j, φ) for every φ ∈ V. So v_j is a continuous eigenvector for λ_j ∈ [α, β], and
     v_j ∈ E.
3. **The limits fill E.** The v_j are orthonormal, there are r of them, and dim E = r. So they span E.
4. **The gap.** Suppose δ(W̃E_{h_n}, E) ≥ ε > 0 along some sequence. Pick unit X_n = Σ_j c_{n,j}X_{h_n,j} that realise
   it.
   - By steps 1–3, along a subsequence c_n → c and W̃X_n → Σ_j c_j v_j ∈ E. The convergence of the basis vectors is
     uniform over the unit sphere of R^r.
   - So dist(W̃X_n, E) → 0. That is a contradiction, and δ(W̃E_h, E) → 0.
   - The two subspaces have the same dimension r, so δ(E, W̃E_h) → 0 as well, by Kato's equal-dimension gap lemma.

### (d) Ties

A k-fold λ_j is approximated by the k values λ_{h,j}, …, λ_{h,j+k−1}, which converge to it by (a). They need not be
equal on any finite mesh.

### (e) Remark: the lift is a proof device (added after the referee report, 17 December)

The discrete problem, a_h, m_h, G_h and V_h, contains no lift. So the eigenvalue convergence and the window counts are
statements about variant (c) alone.
- **Where the lift enters.** Only in the consistency estimates (E) and (M), C1's gauge-lift lemma, and the subspace
  statement.
- **Either lift works in L².** The two lifts' coefficients differ by rotations of angle ϑ_e/2, so
  ‖(W̃_h − W_h^end)X‖_K ≤ C h_K ‖W̃_hX‖_K. The L² gap statement therefore holds for the endpoint lift too. Only the
  graph-norm statements need the midpoint.
- **What Step 2's registered miss was.** It was a miss of the comparison map, not of the scheme, as Bee framed it at the
  time.

## 5. The theorem

**Theorem B.** Assume (H1)–(H3), (H6) and (Q′), at s = 1/2. Then variant (c) on the discrete gauge slice, compared
through the midpoint lift, satisfies the following:
- each eigenvalue converges, counted with multiplicity: λ_{h,k} → λ_k for every k;
- any bounded window whose ends are not eigenvalues eventually holds exactly the continuous number of eigenvalues;
- the lifted spectral subspaces converge in the L² gap.

**Where each step comes from:**
- **Proved here:** Lemma S, A1, A2 and A3.
- **Proved in earlier notes:** consistency (`0b9271a0`), C1 (`0d0a35b1`) and C2 (`2373119a`).
- **Imported:** Licht's Theorem 6.11. Its hypotheses were checked in C2 §2.
- **Standard facts used:** Gaffney's inequality, Rellich, min–max, weak lower semicontinuity of bounded positive
  quadratic forms, and Kato's gap lemma.

**Not established:**
- **A rate.**
- **The binary64 case.** The current bound for the pinned binary64 rule does not establish (Q′). That is not a proof
  that this scheme fails to converge.
- **Ties on finite meshes.**
- **Explicit constants** beyond c₀ = 3, κ_F ≤ 2 and the explicit edge and face constants of the consistency note.
- **The quantum track and the physical H8.**

**No runs.** No numerical run, and no spectrum run, was made for this note.

## 6. Decisions after review (Bee, 17 December)

- **Quadrature.** The theorem keeps ideal quadrature.
  - The existing binary64 receipts stay as numerical evidence.
  - Future certificates will use exact-arithmetic quadrature with certified enclosures.
  - The existing moment-error bound is not to be read as an equally small relative eigenvalue error, especially near
    zero. The forms' defect is relative to the shifted norms, and how it moves an eigenvalue near zero needs its own
    analysis.
- **The rate.** No rate is attempted here. It needs additional analysis and is a separate project.
- **(H6).** It is to be closed with a concrete refinement family: edgewise subdivision of V2w, with vertices
  normalised radially. That is registered and proved in its own notes, before a full review of the theorem.
