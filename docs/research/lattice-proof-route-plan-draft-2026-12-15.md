# The lattice bridge: a proof-route plan (draft for review)

Bee Rosa Davis · 15 December 2026 · DRAFT plan, not yet registered. It follows the stage D results through level 2b. Nothing
here is proved. It names the theorem the bridge needs, the route I would take, what the literature already supplies, and
the decision points at which the route is abandoned or changed.

## In plain words

**The theorem.** On a family of ever-finer symmetric meshes of the round 3-sphere, the low eigenvalues of the weighted
Wilson Hessian should converge to those of the smooth Yang–Mills Hessian at the same background, and no spurious
eigenvalues should appear below any fixed cutoff. Certified numbers on any finite set of meshes cannot prove this; they
can only make it credible and shape the proof.

**What already exists.**
- The abelian case: lattice gauge theory converges for Maxwell's equations (Christiansen and Halvorsen, 2009).
- A simplicial framework that ties Wilson-type actions to Whitney forms (Christiansen and Halvorsen, arXiv 2010).
- The general eigenvalue theory: eigenvalues converge without spurious modes exactly when a property called discrete
  compactness holds (Boffi's 2010 survey; Christiansen and Winther).
- New since 2025: convergence of discrete exterior calculus (DEC, our kind of diagonal Hodge star) for the
  Hodge–Laplacian on **well-centred** meshes (Guzmán and Potu).

**The main risk, found while writing this.**
- Level 1 is well-centred: every tetrahedron contains its circumcentre, the tightest with barycentric coordinate 0.020.
- Level 2 (V2) is not: 7,200 of its 90,000 tetrahedra have their circumcentre outside, as far as −0.40 in barycentric
  coordinates.
- All of its Hodge stars are still positive, and the certified errors still fell at least 5.6×.
- So the newest DEC theory does not cover the mesh that works best, and the proof must either extend it or change the
  refinement family.

**The route.** Treat the weighted Wilson Hessian as a twisted DEC operator, a perturbation of Whitney finite elements
twisted by the background connection. Prove its consistency to second order. Get spectral correctness from discrete
compactness of the twisted Whitney complex. Then handle three variational crimes:
- the diagonal Hodge stars;
- the flat tetrahedra standing in for the curved sphere;
- the gap between the Wilson Hessian and its linearisation.

## 1. The target

| | statement | needed for |
|---|---|---|
| T1 | **Spectral correctness.** For every Λ not in the smooth spectrum, the number of slice eigenvalues below Λ is eventually exact, and each converges to its smooth value. | The paper's bridge: the lattice-defined theory and the smooth computation describe the same low fluctuations. |
| T2 | **Rate.** \|λ_k(h) − λ_k\| ≤ C_k h² for a smooth background. | Matching the certified data (observed factors 5.6 and 4.2 for a 1.99× finer mesh, about h^2.5 and h^2.1). |
| T3 | **Explicit constants on a given mesh.** | Only if the lattice is used to certify smooth numbers where no exact answer exists (stage C, Berger spheres). Not needed for the bridge itself. |

T1 is the goal. T2 is likely to come with it. T3 is a separate project, and I would not start it unless stage C needs it.

## 2. The operator, in the literature's language

- **Link fields** are su(2)-valued 1-cochains. At a background U, the weighted Wilson Hessian with w = 4⋆₂ and M₁ = ⋆₁
  is a twisted curl-curl in DEC form, with circumcentric diagonal Hodge stars. It also carries the background's
  curvature term, which the Wilson action supplies automatically.
- **The slice** ker(GᵀM₁) is the discrete Coulomb gauge: the divergence constraint of the mixed formulation.
- **The mesh** is an inscribed polytope: flat tetrahedra with vertices on S³. That is a geometric variational crime of
  order h² (Holst and Stern, 2012).
- **The restricted background** is the exact parallel transport of the smooth connection along each link. So the
  background introduces no error of its own, apart from the off-shell gradient. Squares 1b and 2b show the gradient is
  immaterial at levels 1 and 2.

## 3. What the literature supplies, and what it does not

| result | source | covers our case? |
|---|---|---|
| U(1) lattice gauge theory converges (energy norm, time-dependent Maxwell), via comparison with Yee | Christiansen and Halvorsen, BIT 49 (2009) 645–667 | abelian only, cubical |
| Simplicial gauge theory: Wilson-type actions consistent with Whitney forms | Christiansen and Halvorsen, arXiv:1006.2059 | nonabelian, simplicial; eigenvalues not treated |
| Eigenvalue convergence ⇔ discrete compactness (under conditions); edge elements are spectrally correct | Boffi, Acta Numerica 19 (2010) 1–120; Christiansen and Winther, arXiv:1005.2059 | Galerkin schemes; ours is DEC |
| DEC for 0-forms, O(h), any dimension (a gap in the norm-equivalence proof is noted in 2025) | Schulz and Tsogtgerel, DCG (2020) | 0-forms only |
| DEC Hodge–Laplacian via generalized Whitney forms, **well-centred** triangulations | Guzmán and Potu, arXiv:2505.08934 (2025) | 1-forms yes; V2 is not well-centred |
| DEC Hodge–Laplace, two dimensions | Zhu, Christiansen, Hu and Hirani, arXiv:2505.08966 (2025) | 2D only |
| Geometric variational crimes (FEEC on approximating polyhedra) | Holst and Stern, FoCM (2012) | yes, in principle |

I have checked these references against their arXiv and journal records. I have not yet read every theorem statement in
full, which is the first task of D1 below.

## 4. The route

1. **A1. Consistency.**
   - Expand the Wilson action to second order about the restricted background.
   - Identify the Hessian with the twisted DEC operator plus explicit remainder terms.
   - Bound the remainders by h² times norms of the smooth field.
   - The round S³ at s = ½ gives an exact test: Volkov's closed form.
2. **A2. The twisted complex.**
   - Build Whitney 1-forms with values in the adjoint bundle, twisted by the links' parallel transports, as in
     Christiansen–Halvorsen.
   - Build bounded commuting projections for the twisted complex. The twist is a zeroth-order perturbation of the
     trivial complex, so the plan is to transfer discrete compactness by a compact-perturbation argument.
3. **A3. The diagonal stars.**
   - Use the generalized-Whitney reading of DEC (Guzmán–Potu) on well-centred meshes.
   - For V2 this needs an extension to meshes that are not well-centred but have positive stars. This is the research
     risk.
4. **A4. The curved sphere.** Holst–Stern for the inscribed polytope.
5. **A5. Eigenvalues.**
   - Discrete compactness and consistency give T1, by the Babuška–Osborn / Boffi theory.
   - The rate (T2) follows from consistency and the regularity of the smooth eigenfields.
6. **A6 (optional).** Explain the observed better-than-h² factors. The meshes are Γ-invariant, and symmetric error terms
   may cancel.

**Fallback, route B.**
- State and prove the theorem for the Whitney Galerkin scheme with consistent mass, where A3 is not needed.
- Certify, per mesh, the distance between its low spectrum and the weighted Wilson spectrum with the stage D tools.
- The theorem then covers a scheme that is certified to agree with ours on the meshes we use, not our scheme as such.

## 5. Decision points

| | question | how it is answered | if no |
|---|---|---|---|
| D1 | Do the cited results say what §3 says? | Read the theorem statements and record the hypotheses verbatim. | Re-plan before any proof work. |
| D2 | Is the consistency error O(h²) on our meshes, including V2? | Apply the lattice Hessian to interpolated smooth eigenfields at levels 0, 1 and 2, with certified bounds. The stage D tools do this. | A1 as planned fails on that family; look for the cancellation, or change the family. |
| D3 | Is there a Γ-invariant refinement family that stays well-centred? | Search the refinement rules: level 1 is well-centred, V2 is not. | A3 needs the extension, or route B. |
| D4 | Does discrete compactness transfer to the twisted complex? | Literature first, then a written perturbation lemma. | Route B for T1. |

## 6. What it would mean for the paper

Today the bridge can enter The Lowest Note's register only as COMPUTED, supporting evidence (the stage D certificates).
With T1 proved it would become a PROVED statement:
- the lattice-defined fluctuation spectrum converges to the smooth one, without spurious modes, at the backgrounds
  covered;
- the certified finite-mesh numbers stay as the quantitative check.

It would not touch H1–H8 directly. It supports the framing of §6 ("the fast modes dress; they do not erase"). The sweep
registration, the companion draft, would supply the finite-mesh version of "no spurious modes" for whole meshes.

## 7. Honest estimate (not a measurement)

- D1–D3: days.
- A1, A2, A4, A5 on well-centred meshes: weeks. This is real research, but on established ground.
- A3 for meshes that are not well-centred: unknown. It may be open in the literature, and it is the main risk.
- If D3 finds a well-centred family, A3 disappears and the whole route is weeks.

## Update after D2 and D3 (15 December, later)

- **D2.** The scheme is second-order consistent in the energy norm: the Rayleigh quotients of interpolated smooth modes,
  orders 1.9 to 2.5. It is not consistent pointwise: the strong residual does not converge. Step A1 is restated as
  energy-norm consistency, which is what the Babuška–Osborn and Boffi theory needs.
- **D3.** A well-centred Γ-invariant refinement exists at level 2 (V2w). At level 3, the plain midpoint refinement is
  degenerate and badly centred, and sliding split points does not repair it. A well-centred family beyond level 2 is
  open, so risk A3 is open again for the asymptotic theorem. Its options:
  - another level-3 construction;
  - DEC theory for non-well-centred meshes with positive stars;
  - route B (Whitney Galerkin).
- **D3 at level 3, with added points.** Six canonical Γ-invariant constructions, and none is well-centred. The best,
  the circumcentric subdivision, is exactly on the borderline: orthoschemes with link ratio 460. **Recommendation:** base
  the asymptotic theorem on route B (Whitney Galerkin, consistent mass), which needs no well-centredness. Certify the
  agreement between the weighted Wilson scheme and Whitney Galerkin on the meshes we compute (level 1 and V2w).

