# Route B, L1: splitting the twisted curl-energy error (registration)

Bee Rosa Davis · 16 December 2026 · Registered before computing. This follows the global checks in the
[L1 results](lattice-routeB-L1-results-2026-12-16.md), where the twisted curl energy of the interpolant did not
converge over the one available step.

## In plain words

The scheme's twisted curl energy of an interpolated field differs from the continuum energy for two reasons. The 2-form
mass is only an approximation of the continuum norm, and the lattice face values differ from the exact twisted face
integrals by the face errors studied at face level. Over one step the total barely moved, while the untwisted control
fell about 3×. That can mean two parts of opposite sign cancelling, or one part that is not converging. This check
separates them.

## The split

For a test field a and its interpolant X = I_h a (variant (c), s = 1/2):
- C = ∫|d_A a|², the continuum energy, as computed in the global checks;
- E_scheme = X·K_W·X, the scheme's curl energy of the interpolant;
- E_exact = the same quadratic form evaluated on the exact twisted face values in place of the lattice ones.

The scheme's form is rebuilt from face values exactly as `routeB_m2.k_average` assembles K_W:
- for each tetrahedron and each of its 24 vertex orderings, each face is read at its first vertex;
- that face value is carried to the ordering's base vertex by the lattice transports;
- the four carried values are paired through the sphere-metric 2-form mass;
- the result is averaged over the orderings.

The lattice face value at a vertex is L^(x)(X), as in K_W. The exact face value is Φ^(x)(a), the integral over the
geodesic face of d_A a carried to x, as in N1, read at the same vertex in the same frame.

Both parts are **signed** and divided by the **same** continuum energy C:
- the interpolation part: r_int = (E_exact − C)/C;
- the face-error part: r_face = (E_scheme − E_exact)/C.

Their sum is the N4 number, (E_scheme − C)/C. The face-error part is a difference of two quadratic energies, so with
face errors e = L − Φ it equals (2⟨Φ, e⟩ + ⟨e, e⟩)/C in the scheme's form: it includes the cross term, and it is not
the energy of the face residual alone.

**Computing Φ.** The density (d_A a)(U, V) = da(U, V) + s(θ(U) × a(V) − θ(V) × a(U)) is used in closed form, with
θ = y⁻¹dy in the TAU basis and da the ambient exterior derivative of the polynomial field. It replaces N1's tiny-loop
extrapolation, which is too slow for every face. It is integrated with N1's 64-point rule and transports, for every
face at each of its three vertices.

**Meshes and fields.** Level 1, V2w, moved level 1 and moved V2w, with level 0 reported but not scored. The three
fields are those of the global checks (seeds 7, 8, 9).

## Gates (all must pass before the split is read)

| gate | check | tolerance |
|---|---|---|
| G1, the density | the closed form against N1's tiny-loop density, at 300 random points on level-1 faces (100 per field) | relative 10⁻⁷ |
| G2, the continuum | C recomputed with the closed form on the global checks' rule, against the recorded values, at s = 1/2 and s = 0 | relative 10⁻⁸ |
| G3, the rebuild | the rebuilt form on the lattice face values against X·K_W·X, every mesh and field, at s = 1/2 and s = 0 | relative 10⁻¹⁰ |
| G4, the quadrature | Φ with the 64-point rule against a 144-point rule, on 2,000 random faces per mesh | relative 10⁻⁹ |
| G5, the s = 0 control | the face-error part at s = 0, every mesh and field | \|r_face\| ≤ 10⁻⁹ |

At s = 0 the lattice face value of the interpolant is the exact face integral of da (abelian Stokes), so the face
errors vanish and r_face may differ from zero only by the quadrature and rounding allowed by G4.

## Predictions (scored on level 1 → V2w and on moved level 1 → moved V2w)

My reading of N4 is a cancellation: an interpolation part that behaves like the untwisted control, and a face-error
part of the opposite sign that falls faster.

| item | prediction |
|---|---|
| S1 | at level 1 and at moved level 1, r_int < 0 and r_face > 0 for every field |
| S2 | \|r_face\| falls by at least 3× on both steps (better than first order) |
| S3 | \|r_int\| falls by at least 2.5× on both steps (the untwisted control's rate) |

## What the outcomes mean

- **S1–S3 all hold.** The N4 stall is a cancellation between two parts that each converge. The energy-level lemma then
  has two separate obligations: the 2-form interpolation estimate, and second order for the face-error part.
- **S2 fails.** The face errors do not cancel at the energy level the way they do at face level. The 24-ordering
  average does not deliver L1c's cancellation in the assembled energy, and the energy lemma for variant (c) needs
  another mechanism, or the scheme needs changing.
- **S3 fails.** The twisted 2-form interpolation is the slow part, and the face errors are not the problem.
- **S1 fails with both parts small.** There is no cancellation: both errors are genuinely small. The total's
  slow fall then has to be read from the parts' own rates.
