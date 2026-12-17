# Route B, L1: the scheme's error against the exact Hessian on Whitney fields (registration)

Bee Rosa Davis · 17 December 2026 · **Status: draft for review. Not yet registered; nothing has been computed.** This
is step 2 of the plan after Amendment 4: consistency for discrete fields, in the global norm the spectral argument
uses.

## In plain words

The convergence argument needs the scheme's forms to be close to the exact ones on every lattice field, not only on
interpolants of smooth fields. Here the scheme's forms are its curl-plus-curvature energy and its mass. This check
takes each lattice field X, rebuilds from it an honest field w(X) on the sphere, and compares:
- the scheme's energy a_h(X, X) with the exact Hessian energy a(w, w) = ∫|d_A w|² + ⟨F, [w ∧ w]⟩;
- the scheme's mass m_h(X, X) with ∫|w|².

Each comparison is certified tetrahedron by tetrahedron, as a relative bound against a positive local norm. The worst
local bound is then a global bound, with no factor for the number of cells.

## What is pinned

- **The field.** w(X) = Σ_e X_e W_e, where the X_e are the edge values in the lattice gauge (one global frame) and the
  W_e are the Whitney 1-forms of the flat tetrahedra, carried to the sphere by radial projection.
- **The forms compared.**
  - The scheme's local blocks as computed: k_average and cw_average for the energy, m1_average for the mass, the same
    blocks the assembled K_W, C_W and M1W sum.
  - The exact forms, integrated over each pulled-back tetrahedron with the sphere metric and the background A = sθ at
    s = 1/2, with F(e_i, e_j) = (s² − s) θ(e_i) × θ(e_j).
- **The norm.** N_t(X) = ∫_t (|d_A w|² + |w|²). It is positive definite on each tetrahedron's 18 edge values, because
  the Whitney forms are independent. The possibly indefinite Hessian energy is never used as the norm.

## Tangential agreement (checked before any comparison is called the whole error)

The comparison accounts for the whole variational error only if w(X) is conforming: its tangential components must
agree across every shared face. For this w that holds by construction. The Whitney traces on a flat face depend only
on that face's edge values, and one radial map carries the whole polytope surface to the sphere. Gate W0 checks it
numerically anyway.

If W0 failed, the cellwise comparison would still be reported, but labelled as not accounting for the jumps.

## The reference, enclosed independently of the quadrature being tested

The scheme integrates with a fixed 1536-point rule, so the reference must not use that rule. On each flat
tetrahedron, every reference integrand is a rational function P(x)/(x·x)^k with x·x ≥ d_t² > 0, where d_t is the
distance from the origin to the tetrahedron's hyperplane:
- the radial-projection volume element is √det Γ · d_t / |x|⁴;
- the pulled-back inverse metric is |x|² (Γ⁻¹ + Γ⁻¹Eᵀx xᵀEΓ⁻¹ / d_t²), a polynomial;
- θ at the projected point is rational of the same kind.

So each reference integral is enclosed by:
- a tensor Gauss–Legendre rule in collapsed coordinates, of a different order from the scheme's rule;
- every operation in ball (midpoint–radius) arithmetic;
- a rigorous remainder from the analytic bound for Gauss quadrature (Trefethen, *SIAM Review* 2008, Theorem 4.5),
  with M, the bound on the integrand over a complex neighbourhood, itself enclosed in complex ball arithmetic.

This is the hardest part of step 2, and the main implementation risk.

## The certificate

For each tetrahedron t, with the reference matrices A_t (energy) and N_t (norm) enclosed, and the scheme's local
matrices S_t (energy) and M_t (mass):
- **energy:** ε_t is certified so that ε_t N_t − (S_t − A_t) and ε_t N_t + (S_t − A_t) are both positive definite, by
  verified inertia on the 18×18 matrices, with every radius included;
- **mass:** μ_t is certified so that μ_t L_t ∓ (M_t − L_t) are both positive definite, where L_t = ∫_t |w|².

Then for every lattice field X:
- |a_h(X, X) − a(w, w)| ≤ (max_t ε_t) (‖d_A w‖² + ‖w‖²);
- |m_h(X, X) − ‖w‖²| ≤ (max_t μ_t) ‖w‖².

The scheme's local matrices are taken as computed. Their distance from exact-arithmetic quadrature is the operator
bound already in the replacement-chart receipts.

## Gates

| gate | check | tolerance |
|---|---|---|
| W0, conformity | for random X, the tangential components of w from the two tetrahedra on each shared face agree at sample points on all meshes | relative 10⁻¹² |
| W1, the densities | closed-form d_A W_e against the tiny-loop density of the earlier checks, at random points | relative 10⁻⁷ |
| W2, the reference | radii of the enclosed A_t, N_t, L_t | relative 10⁻⁶ on every tetrahedron |
| W3, the sums | the per-tetrahedron scheme values sum to X·(K_W + C_W)·X and X·M1W·X for random X | relative 10⁻¹⁰ |
| W4, the control | at s = 0 the scheme is the untwisted Whitney scheme, whose only difference from the exact forms is quadrature | max_t ε_t and max_t μ_t at most 10⁻⁶ |

## Predictions (level 1 → V2w and moved level 1 → moved V2w; level 0 reported)

| item | prediction |
|---|---|
| R1 | W0 passes on all meshes (conformity by construction) |
| R2 | at s = 1/2, max_t ε_t and max_t μ_t fall by at least 1.6× per step on the symmetric family, with max_t ε_t / h_t within 1.3× between level 1 and V2w |
| R3 | on the moved family both constants are larger, driven by the worst-shaped tetrahedra (reported, as in the mass check) |

## The two targets, kept separate

- **Target 1, the tested meshes.** Certified constants. If max_t μ_t < 1, the mass bound is also a positive lower
  bound.
- **Target 2, the theorem.** max_t ε_t and max_t μ_t must tend to zero along a shape-regular family. That needs a proof
  of ε_t ≤ C h_t from the local estimates:
  - the lattice coboundary against d_A on Whitney fields;
  - the carries;
  - the lattice curvature against the exact F;
  - the mass lemma.

  The check gives evidence on two steps. It is not the proof.

## Not in scope

- Discrete compactness (step 3).
- The rate.
- The quantum track.
