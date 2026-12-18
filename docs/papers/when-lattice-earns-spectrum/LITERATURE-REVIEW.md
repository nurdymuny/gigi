# Literature and attribution audit

17 December 2026. Literature audit for *When the Lattice Earns the Spectrum*.
The question was not whether anybody had used finite elements for Yang--Mills,
but whether spectral correctness (including eventual counts and subspace
convergence) for this particular nonflat, transport-averaged Whitney form and
its discrete Coulomb slice was already established. The literature gives a
substantial part of the machinery. No matching result was located in the
sources examined; that is not a priority claim or exhaustive bibliographic
proof of novelty.

## Closest work: gauge discretizations

| Primary source | What is established there | Relation to this manuscript |
|---|---|---|
| Christiansen & Halvorsen, [A simplicial gauge theory](https://arxiv.org/pdf/1006.2059), J. Math. Phys. 53 (2012), [033501](https://doi.org/10.1063/1.3692167), Theorem 2 and consistency section | Simplicial gauge-invariant action; estimates for the action and its first derivative. | The closest precedent for transported simplex interactions. Does not establish spectral correctness of the specific quadratic form and mass/slice used here. Do not claim to introduce simplicial gauge theory. |
| Christiansen & Halvorsen, [Second order gauge invariant discretizations to the Schrödinger and Pauli equations](https://arxiv.org/pdf/1505.08040), particularly the connection-dependent spaces and Sec. 5 | Connection-dependent finite element spaces and eigenvalue approximation with a rate for magnetic operators. | The closest precedent for connection-aware reconstruction and spectral approximation. Different differential operators, and no nonflat adjoint-valued Yang--Mills Coulomb constraint of the present kind. Do not claim that gauge-dependent interpolation or gauge eigenvalue convergence in general is new. |
| Halvorsen & Sørensen, [Simplicial gauge theory on spacetime](https://arxiv.org/pdf/1107.1420), Numer. Math. 125 (2013), [733–760](https://doi.org/10.1007/s00211-013-0552-6), consistency section | Consistency of a discrete gauge-invariant action and continuum numerical comparisons. | Action and first variation, rather than spectral exactness of the fixed-background sliced second-variation form here. |
| Christiansen & Hu, [Finite element systems for vector bundles: elasticity and curvature](https://arxiv.org/abs/1906.09128v2) | Vector-bundle cochain methods, discrete Bianchi identity in the curved setting, cohomology results in the flat setting. | Important counterweight to any assertion that twisted finite element theory is missing. Nonflat covariant exterior derivatives do not constitute the usual exact de Rham complex. The present proof avoids requiring twisted exactness. |
| Milton & Grose, [Non-Abelian gauge theory on a finite-element lattice](https://doi.org/10.1103/PhysRevD.41.1261), Phys. Rev. D 41 (1990) | Non-Abelian equations of motion on a finite-element lattice coupled to fermions. | Historical precedent, inspected publisher abstract, not a claim to have checked its complete analysis. |
| Halvorsen & Sørensen, [Simplicial gauge theory and quantum gauge theory simulation](https://arxiv.org/abs/1107.1405), Nucl. Phys. B 854 (2012), [166–183](https://doi.org/10.1016/j.nuclphysb.2011.08.016) | Numerical continuum action checks and Monte Carlo experiments on simplicial lattices. | Earlier physical application; not this classical sliced spectral limit. |
| Bogfjellmo, Curry & Myklebust, [Finite element discretization of Yang--Mills connections](https://arxiv.org/abs/2608.02108), August 2026 | Variational connection approximation on nontrivial bundles with **abelian** structure group, with a mixed problem and convergence estimate. | Recent related numerical analysis; different abelian connection problem, not the non-Abelian fluctuation Hessian. |

## Imported spectral and geometric tools

| Primary source | Exact use and limitation |
|---|---|
| Arnold, Falk & Winther, [Finite element exterior calculus: from Hodge theory to numerical stability](https://arxiv.org/abs/0906.4325), Bull. AMS 47 (2010), [281–354](https://doi.org/10.1090/S0273-0979-10-01278-4), Sec. 3.6 | Hilbert complexes, bounded cochain projections, discrete compactness and eigenvalue approximation. Our ordinary Whitney part uses that framework; it does not automatically justify treating d_A as a differential or identify the discrete and continuous slices. |
| Licht, [Smoothed projections over manifolds in finite element exterior calculus](https://arxiv.org/html/2310.14276v2), September 2026 revision, Sec. 3.2, Thms. 3.4, 6.7, 6.11 and Remark 6.9 | **Direct imported theorem**: intrinsic ordinary d-commuting bounded projections. The normalized Lipschitz and second-order mesh bounds, incidence and size-comparison constants must be uniform. Radial map estimates and the new geometric family provide those; the proof still requires confirmation of the exact interpretation of the intrinsic smooth triangulation. Cite v2 specifically (the current manuscript depends on numbering in that version). |
| F. Kikuchi, [On a discrete compactness property for the Nedelec finite elements](https://doi.org/10.15083/00039406), 1989 | Classical compactness for ordinary divergence-constrained edge elements. The new argument needs the zeroth-order twist handled by a Poisson problem. Historical citation, not a substitute for Licht's manifold theorem. |
| Christiansen & Winther, [On variational eigenvalue approximation of semidefinite operators](https://doi.org/10.1093/imanum/drs002), IMA J. Numer. Anal. 33 (2013) | Classical compactness/vanishing-gap conditions and variational spectral approximation. Used as conceptual attribution; our own proof uses the common subsequence, min–max and gap arguments explicitly. |
| Boffi, [Finite element approximation of eigenvalue problems](https://doi.org/10.1017/S0962492910000012), Acta Numerica 19 (2010), 1–120 | General compact-operator and mixed eigenproblem approximation, including Maxwell. Not a new min–max method in this manuscript. |
| Holst & Stern, [Geometric variational crimes](https://arxiv.org/abs/1005.4455), especially the approximation framework on hypersurfaces | Reason to distinguish exact sphere metric from flat geometry. Here use intrinsic radial Whitney spaces with the sphere metric, not an unproved convergence claim about the flat-facet operator. |
| Arnold & Li, [FEEC with lower-order terms](https://arxiv.org/abs/1509.06463v2), Thms. 3.1–3.4 | Lower-order perturbations in mixed finite element problems; stability and convergence under appropriate assumptions. Related to the Hodge–Poisson treatment of the connection, but not the exact discrete gauge map/slice of this form. |
| Guzmán & Potu, [A framework for analysis of DEC approximations to Hodge–Laplacian problems using generalized Whitney forms](https://arxiv.org/abs/2505.08934v2), [doi:10.1090/mcom/4245](https://doi.org/10.1090/mcom/4245) | April 2026 v2, ordinary generalized Whitney/DEC Hodge–Laplacian convergence with rates on well-centered meshes. The new scheme does not require circumcentric stars and the background is nonflat. Do not borrow its rate. |
| Edelsbrunner & Grayson, [Edgewise subdivision of a simplex](https://www.graysonfamily.org/dan/Papers/Esd-scan.pdf), Discrete Comput. Geom. 24 (2000), [707–719](https://doi.org/10.1007/s004540010063), Main Theorem, Face/Congruence/Volume Lemmas | Direct imported subdivision construction: compatibility on ordered faces, equal child volumes and finitely many shapes (in dimension three, at most three congruence classes for a fixed parent). Consecutive ordered shape vectors are permuted, not arbitrary edges; the new proof corrects the registration's diameter coefficient, then proves shape bounds after radial normalization. |

## Related Yang--Mills constraints and smooth spectroscopy

- Christiansen and Winther, [On constraint preservation in numerical simulations of Yang--Mills equations](https://doi.org/10.1137/040616887), SIAM J. Sci. Comput. 28 (2006), 75–101. Temporal-gauge nonlinear evolution constraint, distinct from static spectral approximation. The Galerkin divergence constraint issue is directly relevant historical context.
- Berchenko-Kogan and Stern, [Charge-conserving hybrid methods for the Yang--Mills equations](https://arxiv.org/abs/2003.10054v2), SMAI-JCM 7 (2021), [97–119](https://doi.org/10.5802/smai-jcm.73). Local conservation during time evolution, not slice spectral exactness.
- Droniou and Qian, [Two arbitrary-order constraint-preserving schemes for the Yang--Mills equations on polyhedral meshes](https://arxiv.org/abs/2306.09751v2). Discrete de Rham schemes and a nonlinear constraint, convergence observations for manufactured time-dependent fields. Not an eigenvalue theorem for the present operator.
- Volkov, [Computation of the winding number diffusion rate due to the cosmological sphaleron](https://doi.org/10.1103/PhysRevD.54.5014), Phys. Rev. D 54 (1996), 5014, Sec. V; [preprint](https://arxiv.org/abs/hep-th/9604054) and [Sphaleron on S³](https://arxiv.org/abs/hep-th/9609200). The known round fluctuation spectrum is the smooth benchmark. A new calculation of that spectrum is not asserted.

The references in the manuscript are selected from this audit. Titles/versions were checked against their publisher or arXiv records. The named theorem/section checks are the deeper reads; entries described by abstracts are not represented as full-text proof audits. All comparisons use paraphrases, no copied source prose.

## Searches and limits

Searches used primary publisher/arXiv results, combination and citation searches for simplicial gauge theory, Yang--Mills Hessian discretizations, non-Abelian spectral convergence under gauge constraints, connection-dependent finite elements, vector-bundle FEEC, Maxwell discrete compactness, DEC generalized Whitney forms, manifold smoothed projections, and edgewise subdivisions. Follow-up queries included:

- `"Yang-Mills" "spectral convergence" finite element Hessian gauge lattice simplicial`
- `nonabelian gauge field fluctuation spectrum finite element convergence Hessian Coulomb gauge lattice Whitney discrete compactness`
- `"Yang-Mills" "eigenvalue" finite elements gauge Hessian numerical analysis discretization`
- `"covariant" "discrete compactness" finite element gauge connection eigenvalues`
- author/title searches for Christiansen–Halvorsen, Milton–Grose, Christiansen–Winther, Licht, Guzmán–Potu, Christiansen–Hu, and Edelsbrunner–Grayson, including 2026 sources.

Quantum continuum limits, random matrix eigenvalue distributions, gauge-fixing algorithms, and smooth background spectra are different questions. No matching theorem surfaced in this pass. Independent review should search further if a priority statement is proposed; this draft makes none.

## Proposed contribution register

- Imported: ordinary de Rham commutation/compactness, standard geometric and interpolation estimates, scalar elliptic arguments, min–max, edgewise subdivision, and the known smooth spectrum.
- Scheme-specific claims for review: exact midpoint edge cancellation; arbitrary-field relative energy and mass consistency; covariant graph-norm gauge-lift estimate; the ordinary Hodge–Poisson conversion of the discrete slice; assembly into spectral correctness for this form; admissible projected edgewise family, with V2w's specialization conditional on the archived base data.
- Computed/certified finite-mesh context only: step 2 vs 2b intervals, gauge diagnostic and the replacement-chart counts. The theorem does not rely on those computations. No rate claim, no fixed-binary64 limit, no claim for the Wilson operator or quantum theory.

## Addendum after the external referee report (17 December 2026)

Version 1 adds the following references. Each was checked as stated.
- **Christiansen–Halvorsen 2012.** Props 2, 3 and 5 and Thm 2 were read on pp. 15 and 17 of arXiv v4. Now cited by
  proposition in Lemmas 3.2–3.3.
- **Christiansen–Halvorsen 2011,** *A gauge invariant discretization on simplicial grids of the Schrödinger eigenvalue
  problem in an electromagnetic field*, SIAM J. Numer. Anal. 49 (2011) 331–345 (Crossref). The paper itself was not
  read; it is cited for what its title states.
- **Dobson–Pasciak 2001,** *Analysis of an algorithm for computing electromagnetic Bloch modes using Nédélec spaces*,
  Comput. Methods Appl. Math. 1 (2001) 138–153 (Crossref).
- **Kikuchi 1989,** J. Fac. Sci. Univ. Tokyo Sect. IA Math. 36 (1989) 479–490 (University of Tokyo repository record).
- **Boffi 2000,** Numer. Math. 87 (2000) 229–246 (Crossref).
- **Caorsi–Fernandes–Raffetto 2000,** SIAM J. Numer. Anal. 38 (2000) 580–607 (Crossref).
- **Hanada–Kadoh–Matsuura–Sugino 2018,** Nucl. Phys. B 929 (2018) 266–297 (Crossref). The midpoint prescription,
  §2.3, Eq. (2.35), was read in arXiv:1711.02319.
- **Carlsson 2003,** PhD thesis, arXiv:hep-lat/0309138. Eq. (3.11), the midpoint interpolation error a²/24, was read on
  p. 26.
- **Tinarrage 2026,** arXiv:2606.25854. The sharp edgewise diameter bound min{1, ⌊(d+1)/2⌋/k}, §1.2.1, Eq. (2), was
  read in the arXiv HTML.
- **Completions** (Crossref or publisher pages): Holst–Stern (FoCM 12), Arnold–Li (Math. Comp. 86), Christiansen–Hu
  (FoCM 23), Droniou–Qian (Math. Eng. 6), Berchenko-Kogan–Stern (SMAI JCM 7), and Christiansen–Winther pp. 164–189.
  Arnold–Falk–Winther's pp. 281–354 is confirmed.
- **Licht v2.** Pp. 10–16 and 39–41 were read directly, for the hypotheses of Thm 6.11 (Appendix A).
- **Not added:** Boffi–Conforti–Gastaldi 2006, because its metadata could not be retrieved.
- **Edelsbrunner–Grayson.** The lemma names cited (Face, Congruence, Measuring) follow the authors' scan.

