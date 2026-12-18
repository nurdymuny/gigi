# Route B: assembling the convergence theorem (registration)

Bee Rosa Davis · 17 December 2026 · **Registered before the proofs are written.** It assembles:
- the midpoint consistency (`0b9271a0`);
- C1 (`0d0a35b1`, corrected in `d900e353`);
- C2 (`2373119a`, corrected with this registration).

Restricted to ideal quadrature, or to vanishing energy and mass quadrature defects. No convergence rate is claimed, and
no numerical run is made.

## In plain words

The goal is the theorem route B was registered for. Variant (c)'s eigenvalues on the discrete gauge slice converge to the
Yang–Mills Hessian's eigenvalues on the Coulomb slice, at s = 1/2, counted with multiplicity. Bounded spectral windows
contain no spurious eigenvalues. Three things have to be proved, and I keep them separate:
1. a uniform lower bound for the energy after a fixed mass shift, which absorbs the negative curvature term;
2. that every continuous slice field can be approximated from inside the discrete slice, in the full covariant graph
   norm;
3. spectral convergence, from 1, 2, consistency and compactness through the min–max principle.

Continuum ties need not survive exactly on finite meshes: a k-fold eigenvalue may appear as a cluster of k.

## 1. The two eigenvalue problems

**Continuous.**
- The slice: V = {u ∈ L²Λ¹(S³; su(2)) : d_A u ∈ L², D_A*u = 0 weakly}, with the graph norm ‖u‖²_V = N(u) = ‖d_A u‖² + ‖u‖².
- The Hessian form: a(u, v) = (d_A u, d_A v) + (F, [u ∧ v]). It is symmetric, because [u ∧ v] = [v ∧ u] for Lie-valued
  1-forms.
- The problem: find λ and u ∈ V \ {0} with a(u, v) = λ(u, v) for every v ∈ V.

**Discrete** (variant (c), unchanged).
- The discrete slice: V_h = {X : m_h(X, G_hζ) = 0 for all ζ}.
- The problem: find λ_h and X ∈ V_h \ {0} with a_h(X, Y) = λ_h m_h(X, Y) for every Y ∈ V_h.
- Fields are compared through the midpoint lift W̃_h.

## 2. Assumptions

- **(H1)–(H3)**, as in the consistency note, at s = 1/2.
- **(H6)**, uniform adjacency and size comparison, as in C2.
- **(Q′)** The quadrature parts of the energy and mass consistency bounds tend to zero. Ideal quadrature satisfies
  this: exact integration, or the pinned rule in exact arithmetic, whose defect is O(h⁵) in energy and O(h⁶) in mass.
  For the binary64 rule, the current error bound keeps a fixed floor η, so it does not establish (Q′). That is not a
  proof that the binary64 scheme fails to converge; the case is simply not covered.
- **The input estimates.** Under (Q′), write ε_h → 0 for their combined constant:
  - **energy and mass consistency, polarised:**
    |a_h(X, Y) − a(W̃X, W̃Y)| ≤ ε_h √N(W̃X) √N(W̃Y) and |m_h(X, Y) − m(W̃X, W̃Y)| ≤ ε_h √m(W̃X) √m(W̃Y);
  - **C1:** Lemma G in L² and Lemma G′ for the curl, for the midpoint lift;
  - **C2:** discrete compactness of lifted slice fields with bounded N.

## 3. Gauge stability (an input; no eigenvalue value needed)

**Lemma S (covariant Poincaré).** There is c_A > 0 with ‖D_Aζ‖ ≥ c_A ‖ζ‖_{H¹} for every ζ ∈ H¹(S³; su(2)).

*Route (Bee).*
1. **No covariantly constant scalar.** If D_Aζ = 0, then [F, ζ] = d_A D_A ζ = 0. At s = 1/2 the values
   F(e_i, e_j) = (s² − s) θ(e_i) × θ(e_j) span su(2). So ζ commutes with all three directions, and ζ = 0, because
   su(2) has trivial centre.
2. **Contradiction plus Rellich.** Suppose ‖ζ_n‖_{H¹} = 1 and ‖D_Aζ_n‖ → 0. A subsequence converges in L², by Rellich.
   Then dζ_n = D_Aζ_n − [A, ζ_n] converges in L², so ζ_n converges in H¹, to a ζ with norm 1 and D_Aζ = 0. Step 1 makes
   ζ = 0, a contradiction.

The exact lowest eigenvalue (1, from the gauge-slice note) is not used.

## 4. The three obligations

### A1. Uniform shifted coercivity

**Claim.** There are c₀ > 0, α > 0 and h₁ > 0 with the following properties:
- **continuous:** a(u, u) + c₀‖u‖² ≥ α N(u) for every u ∈ H(d_A);
- **discrete:** a_h(X, X) + c₀ m_h(X, X) ≥ (α/2) N(W̃X) for h ≤ h₁ and every X.

**Route.**
- **The curvature coupling is bounded.** κ_F = sup over x, and over unit 1-forms u at x, of |⟨F, [u ∧ u]⟩|. It is
  finite: at s = 1/2, |F(e_i, e_j)| ≤ 1 and |[u ∧ u](e_i, e_j)| ≤ 2|u(e_i)||u(e_j)|.
- **Continuous.** Take c₀ = κ_F + 1. Then a(u, u) + c₀‖u‖² ≥ ‖d_A u‖² + ‖u‖² = N(u), so α = 1.
- **Discrete.** By polarised consistency,
  a_h(X, X) + c₀ m_h(X, X) ≥ a(W̃X, W̃X) + c₀ m(W̃X, W̃X) − (1 + c₀)ε_h N(W̃X) ≥ (1 − (1 + c₀)ε_h) N(W̃X). Choose h₁ so
  that (1 + c₀)ε_h ≤ 1/2.

The negative curvature contribution (the sphaleron's breathing direction, for instance) is absorbed by the shift, and the
shift is fixed independently of h.

### A2. Approximation from inside the slice

**Claim.** For every u ∈ V there are X_h ∈ V_h with ‖W̃X_h − u‖_{H(d_A)} → 0, in the full covariant graph norm of the
ambient space H(d_A). (Corrected notation: lifted fields lie in H(d_A), not in general in V.)

**Route.**
1. **A Whitney approximant.** Let Y_h be the lattice field whose midpoint lift is Licht's projection π_h¹u. That is,
   (Y_h)_e = Ad(V_e)·(the coefficient of π_h¹u on edge e). Since d π_h¹ = π_h² d, and by C2 Lemma 3.2,
   ‖π_h¹u − u‖ → 0 and ‖d(π_h¹u − u)‖ = ‖(π_h² − I)du‖ → 0. The term [A ∧ ·] is L²-bounded, so ‖W̃Y_h − u‖_V → 0.
2. **Removing the discrete gauge component.** Set X_h = Y_h − G_hζ, where ζ solves the m_h-orthogonal projection
   problem m_h(G_hζ, G_hξ) = m_h(Y_h, G_hξ) for every ξ. Then X_h ∈ V_h.
3. **Stability of step 2.** m_h(G_hξ, G_hξ) ≥ c‖ξ_h‖²_{H¹}, uniformly for h small. Mass consistency gives
   m_h(G_hξ, G_hξ) ≥ (1 − ε_h)‖W̃(G_hξ)‖². C1's Lemma G gives ‖W̃(G_hξ)‖ ≥ ‖D_Aξ_h‖ − C h‖ξ_h‖_{H¹}. And Lemma S
   gives ‖D_Aξ_h‖ ≥ c_A‖ξ_h‖_{H¹}.
4. **The right-hand side is small.** By mass consistency and Lemma G,
   m_h(Y_h, G_hξ) = −(W̃Y_h, D_Aξ_h) + O(ε_h + h)‖u‖‖ξ_h‖_{H¹}. Since u ∈ V, (u, D_Aξ_h) = 0. So
   |m_h(Y_h, G_hξ)| ≤ (‖W̃Y_h − u‖ + C(ε_h + h)‖u‖)‖ξ_h‖_{H¹}, and with step 3, ‖ζ_h‖_{H¹} → 0.
5. **The correction vanishes in the graph norm.** By Lemmas G and G′,
   ‖W̃(G_hζ)‖_V ≤ ‖D_Aζ_h‖_V + ‖W̃(−G_hζ) − D_Aζ_h‖_V ≤ C‖ζ_h‖_{H¹} + C h‖ζ_h‖_{H¹} → 0.
   Here ‖D_Aζ_h‖_V² = ‖D_Aζ_h‖² + ‖[F, ζ_h]‖² ≤ C‖ζ_h‖²_{H¹}.

**Why the curl lemma matters.** Lemma G′ bounds d_A of the gauge correction uniformly, so the correction tends to zero
in the full graph norm and not only in L².

### A3. Spectral convergence

**The spectra.** The shifted form a + c₀(·,·) is coercive on V by A1. V embeds compactly in L²: Gaffney's inequality for
the elliptic pair d_A ⊕ D_A* makes V a subspace of H¹, and Rellich does the rest. So the continuous spectrum is discrete,
λ₁ ≤ λ₂ ≤ …, counted with multiplicity, bounded below and tending to +∞. The discrete eigenvalues are
λ_{h,1} ≤ … ≤ λ_{h,dim V_h}; for h small, m_h is positive definite on V_h by mass consistency.

**Claim.**
- **(a) Each eigenvalue converges.** For every fixed k, λ_{h,k} → λ_k.
- **(b) Bounded windows are counted exactly.** For every window [α, β] whose ends are not eigenvalues, the number of
  discrete eigenvalues in it, with multiplicity, equals the continuous number once h is small enough. There are no
  spurious eigenvalues, and none missing.
- **(c) Subspaces converge.** The lifted discrete spectral subspaces for [α, β] converge to the continuous ones, in the
  L² gap.
- **(d) Ties are not claimed.** A k-fold continuum eigenvalue is approximated by k discrete eigenvalues, not necessarily
  equal on any finite mesh.

**Route** (min–max for the shifted forms of A1).
- **Upper bounds.** Take an L²-orthonormal basis of the first k continuous eigenfunctions. Approximate it from inside
  V_h by A2. By polarised consistency, the Rayleigh quotients of the span converge, and the span stays k-dimensional for
  h small. So limsup λ_{h,k} ≤ λ_k.
- **Lower bounds.** Take m_h-orthonormal discrete eigenvectors X_{h,1}, …, X_{h,k}. By A1 they have bounded N(W̃X_{h,j}).
  - By C2, their lifts converge along subsequences in L², to limits in V.
  - Mass consistency keeps the limits orthonormal.
  - Energy consistency and weak lower semicontinuity of the shifted form, which is coercive by A1, give
    a(u_j, u_j) ≤ liminf λ_{h,j}.
  - The min–max principle on V then gives λ_k ≤ liminf λ_{h,k}.
- **Windows and subspaces.** These follow from (a), the discreteness of both spectra, and the dimension count. The gap
  convergence (c) comes from the same compactness.

## 5. What a proof would and would not establish

**What a proof would establish.** Convergence of variant (c)'s spectrum on the discrete slice to the Hessian's spectrum
on the Coulomb slice, for every shape-regular inscribed family satisfying the assumptions, under ideal quadrature.

**What it would not establish.**
- A rate.
- The case of the pinned binary64 rule as it stands. The current bound does not establish (Q′), and nothing here
  decides whether that scheme converges.
- Exact preservation of continuum ties on finite meshes.
- Anything about the quantum track or the physical H8.

**Not in scope.** No numerical run, no spectrum run, and no rate claim.
