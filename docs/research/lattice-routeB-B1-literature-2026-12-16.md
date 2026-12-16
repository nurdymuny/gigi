# Route B, B1: what the literature covers (the D1 check)

Bee Rosa Davis · 16 December 2026 · The first task of B1 in the
[route-B registration](lattice-routeB-registration-2026-12-15.md): read the theorem statements behind T1–T4 and
record their hypotheses before any proof work. This is a reading note. No proof is attempted here.

## In plain words

**The untwisted half is in the literature.** For ordinary Whitney forms (su(2)-valued component by component) on a
polyhedron inscribed in a closed curved manifold, the whole chain exists:
- **Projections:** bounded commuting projections on closed manifolds (Licht).
- **Eigenvalues:** eigenvalue convergence with no spurious modes, at O(h²) for Whitney forms (Arnold–Falk–Winther).
- **Geometry:** the geometric error of an inscribed surface, which is O(h²) (Holst–Stern; Licht §8).

**The twist is not.** No theorem covers the covariant derivative d_A at a curved background, where
d_A d_A = [F, ·] ≠ 0.
- There is no complex, no commuting projection, no discrete compactness and no eigenvalue result for it.
- Lower-order terms are covered only for source problems, and only when the scheme uses the exact continuum terms
  (Arnold–Li).

**The closest gauge-theory work proves consistency, not convergence.**
- Christiansen–Halvorsen prove that their simplicial gauge action is consistent to first order. Nothing covers Hessians
  or spectra.
- In their abelian eigenvalue work, a lattice-type scheme gave eigenvalue errors of order h only. They reached order h²
  by recasting the scheme on connection-dependent spaces.

**So the theorem needs new lemmas, and the O(h²) rate (T5) is now the riskiest claim.** M2's results bear on it directly
(see [the M2 results](lattice-routeB-M2-results-2026-12-16.md)).

## Coverage, step by step

| step | best source | hypotheses (paraphrased) | covers our problem? | gap |
|---|---|---|---|---|
| T1 bounded commuting projections | Licht, arXiv:2310.14276 (v2), Thm 6.11; §8.1 for meshes mapped onto the manifold | compact smooth Riemannian manifold without boundary; smooth triangulation with first- and second-order shape bounds (no quasi-uniformity); conclusion: L^p-bounded projections commuting with d, the identity on the finite element space | the untwisted problem, yes: radial projection of the inscribed polytope onto S³ is bi-Lipschitz and smooth on each simplex, the §8.1 setting | nothing for d_A; with curvature there is no complex to project onto |
| T2 eigenvalue convergence without spurious modes | Arnold–Falk–Winther, Bull. AMS 2010, Thm 3.19 (convergence), Thm 3.21 (rates), §3.6.1 (the curl–curl form); Christiansen–Winther, IMA JNA 2013; the Kikuchi conditions of Boffi–Brezzi–Gastaldi | a closed Hilbert complex with the compactness property; conforming subcomplexes; uniformly L²-bounded cochain projections; rates for simple eigenvalues, given elliptic regularity | the untwisted problem, yes, including the gauge-slice (curl–curl) form | the twisted slice is not conforming and d_A² ≠ 0; our eigenvalues are degenerate (rates are stated for simple ones) |
| T3 lower-order terms | Arnold–Li, Math. Comp. 86 (2017), Thms 3.1–3.4 | a Hilbert complex with the compactness property; bounded lower-order maps (d plus a lower-order term need not square to zero); a bounded isomorphism after a shift (Gårding); the discrete scheme uses the exact lower-order terms | source problems with exact (Galerkin) lower-order terms | no eigenvalue theorem; lattice (non-Galerkin) lower-order terms are an uncovered crime |
| T4 the inscribed polytope | Holst–Stern, FoCM 2012, Thms 3.9–3.13, Thm 4.4, Cor 4.5; Licht §8 | the discrete spaces form complexes, with bounded cochain maps and projections; for a hypersurface, the metric distortion is bounded by the distance to the surface plus the square of the normal error, which is O(h²) for a piecewise-linear interpolated surface (Cor 4.5, which relies on a quasi-uniform mesh through Demlow) | the untwisted problem, yes: S³ is a hypersurface in ℝ⁴ and our polytope is its piecewise-linear interpolant | needs a complex; eigenvalue convergence is given without a rate (Thm 3.13); Holst–Stern assume a diffeomorphism, and Licht §8 handles the piecewise-smooth case |

## Directly on gauge theory

- **Christiansen–Halvorsen, "A simplicial gauge theory"** (J. Math. Phys. 2012).
  - Discrete gauge invariance, and consistency of the first variation at order h, in a norm that includes the L² norm
    of the derivative.
  - No convergence of solutions, Hessians or spectra.
  - Their cochain-level expansion of the linearised face holonomy is the natural starting point for our consistency
    lemma.
- **Christiansen–Halvorsen, arXiv:1505.08040** (second-order gauge-invariant discretisations of the Schrödinger and
  Pauli equations).
  - Their earlier scheme converged at order h, in L² and for eigenvalues.
  - Second order came from recasting the scheme on connection-dependent spaces.
- **Christiansen–Hu** (FoCM 2023): a de Rham theorem for flat discrete bundles. For curved bundles there is a discrete
  Bianchi identity only.
- **Other gauge-theory discretisations** (Halvorsen–Sørensen; Berchenko-Kogan–Stern; Droniou and coauthors) give schemes
  and consistency, but no spectral convergence.

## A check I made

**The Whitney 2-form interpolant does not preserve element means of linear fields.**
- On the reference tetrahedron, v = (x − ¼, 0, 0) has mean zero, but its interpolant has mean (−1/6, 1/12, 1/12).
- The computation by hand: the fluxes through the two faces v crosses are −1/8 and 1/24, and the divergence theorem
  checks (total outward flux 1/6). The face integrals of the two Whitney forms are (3, −1, −1)/12 and (1, 1, 1)/12.

**Consequence.** Face-based (2-form) consistency is generically first order per element; second order needs
cancellation between elements. Our meshes are highly symmetric, which can supply that cancellation.

## The riskiest gaps, ranked

1. **The O(h²) rate under the lattice-holonomy twist.**
   - Generic consistency is O(h), and the abelian precedent shows O(h) eigenvalue errors.
   - Options:
     - zeroth-order terms that are exact (Galerkin);
     - superconvergence on symmetric mesh families;
     - Christiansen–Halvorsen-style connection-dependent spaces;
     - a test on randomly perturbed meshes.
2. **Twisted discrete compactness for the M1-orthogonal slice.** This is a new lemma.
   - The likely route is to perturb from untwisted discrete compactness (from Licht's projections), with uniform
     stability of the discrete twisted 0-form Laplacian.
   - That needs an irreducible background: no covariantly constant 0-forms. Its discrete form is the independence of the
     gauge constraints, which held on both meshes in the sweep.
3. **An eigenvalue lemma that combines the lattice twist (an operator crime) with the polytope (a metric crime).** It
   would be of Babuška–Osborn type, with non-conforming consistency terms.
4. **The background is not a discrete critical point.** The discrete Hessian does not vanish on discrete gauge directions.
   - The slice Rayleigh–Ritz problem still converges.
   - But the min–max argument for T4 weakens.
5. **Multiplicities and mesh hypotheses.**
   - Rates are stated for simple eigenvalues.
   - The mesh hypotheses differ across sources: second-order shape bounds (Licht), quasi-uniformity (Holst–Stern through
     Demlow), finitely many macroelements (Christiansen 2007).
6. **Licht's v2 is a recent preprint.**

## The B1 prediction, scored

The registered prediction: "T1–T4 cover the round-sphere case after the literature check; T1's twisted bounded
projections are the riskiest step."

- **Coverage: fails as stated.**
  - T1, T2 and T4 cover the untwisted problem.
  - None of T1–T3 treats a curved background connection.
- **Riskiest step: half right.**
  - Twisted bounded projections do not exist in the literature, but the plan can avoid them by using untwisted
    projections plus a consistency lemma for the twist.
  - The riskiest claim is now the rate (T5). The registration took it from D2's measurements on our symmetric meshes.

## What I read

- **Read in full:**
  - Licht (v2);
  - Arnold–Falk–Winther 2010;
  - Christiansen 2007;
  - Christiansen–Halvorsen 2012 and arXiv:1505.08040;
  - Christiansen–Winther 2013;
  - Holst–Stern 2012;
  - Arnold–Li 2017;
  - Wasserman (in part).
- **Read only in abstract or secondary sources:**
  - Christiansen–Winther 2008;
  - Boffi 2010 and Boffi–Brezzi–Gastaldi 1997;
  - Arnold–Guzmán 2021;
  - Dodziuk–Patodi 1976;
  - Demlow 2009;
  - Banerjee–Osborn and Babuška–Osborn;
  - Christiansen–Halvorsen SINUM 2011 and BIT 2009;
  - Halvorsen–Sørensen;
  - Boffi–Conforti–Gastaldi;
  - Čap–Hu.
- **Halla 2021:** the definitions and one theorem.
- **Theorem numbers** are from the arXiv versions and are to be rechecked against the published ones.
