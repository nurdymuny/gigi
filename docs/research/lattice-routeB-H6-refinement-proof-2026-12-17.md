# Route B: an admissible infinite refinement family (H6)

December 17, 2026. Base registration `d4871f4c`, with Amendment 1 and the
parallel proof at `84fbe1d1` in `lattice-routeB-H6-refinement-2026-12-17.md`.
This supplementary proof gives the base degree argument in detail and a packing
alternative to the direct adjacency bound. No hull, new mesh or spectrum is
computed. The prior geometry receipt is an input, not a fresh certification.

## Two precisions to the registration

1. The Edelsbrunner--Grayson construction permutes the consecutive shape
   vectors of the ordered parent, not all its edge lengths. An edge of a child
   can sum several of those vectors. Amendment 1 replaces the unproved
   coefficient `H_P/(k d_P)` in P2 by `c_P/(k d_P)`, where `c_P <= 2 H_P`.
   No convergence target changes.
2. P1 uses a genuine single-sheeted spherical base complex. Rather than assume
   that a computed convex hull is the exact hull, use the existing W0a receipt
   and the degree argument below. The refinement also works starting from any
   finite, exact spherical radial triangulation, independently of that receipt.

## Lemma 1 (the pinned base is single-sheeted, subject to W0a)

Use the exact V2w vertex recipes and prescribed tetrahedral incidence in
`stageD_level2.build("2w")` and `incidence_exact.py`. The attached archived
`research/lattice-bridge-20261214/routeB_L1_crime.json`, run `2w_sh`, reports
84,000 tetrahedra; W0a attests nonzero cone determinants, a common coherent
orientation sign, and a total unsigned spherical-volume enclosure
`[19.739208801299988, 19.73920880305768]`. The implementation's
`coherent_orientation` checks that every triangle has two incident
tetrahedra, induces opposite boundary orientations, and traverses all tets.
The volume interval lies strictly between 0 and `4*pi^2` even if its printed
endpoints are enlarged to `[19,20]`. These are inputs to this lemma; the
reviewer should examine their certification and their identity with this
base. Three provenance limits (added after the referee report):
- the tetrahedron list is regenerated at run time by a binary64 convex hull (`stageD_level2.ComplexV2`), and no
  hash of the sorted list is archived;
- the per-cell arrays behind W0a are not archived;
- the volume endpoints were formed in round-to-nearest arithmetic. Only the bound below `4*pi^2` is used, so this
  does not matter.

The manuscript states this lemma as Proposition 7.2, with checkable hypotheses (i)–(iii), and the V2w application
as Remark 7.3. After version 1, the V2w seed certificate (registered `69f099e5`, results `ff87d8e4`) proved (i)–(iii)
exactly for a rebuilt and hashed V2w list (tetrahedra `b4f8d318…`). That removes the receipt condition for that list.
The hash does not identify the earlier, unrecorded list. We do not need a proof that the prescribed tetrahedra are exact hull facets.

Let M be the abstract complex. Radial normalization of affine barycentric
combinations defines a global continuous map `r: |M| -> S^3`: restrictions
agree on common faces. Nonzero cone determinants make each tetrahedron's four
vertices linearly independent, so the map on that closed simplex is a smooth
embedding (inverse by intersecting a ray with its affine plane). All top
simplices have the same orientation, after one global reversal if necessary.
The oriented sum of the top simplices is a 3-cycle, whether or not one has
already proved that M is a manifold. Push it to S^3. Its degree m is an integer;
away from the images of the 2-skeleton, m equals the number of preimages in
top-simplex interiors (all signs are positive). Integration of the spherical
volume form over the cycle gives `2*pi^2*m`. The receipt bounds this between 0
and `4*pi^2`, so m=1. In particular, almost every point has exactly one
preimage, and the image is all of S^3 because it is closed.

It is important also to exclude identifications on the skeleton. A point y
has finitely many preimages, by injectivity on each closed tetrahedron. Insert
each of those points as a vertex in an auxiliary finite simplicial subdivision
of the abstract complex. After making the subdivision sufficiently fine, the
closed stars of those vertices are pairwise disjoint and no boundary of a star
maps to y. (The boundary chain of the sum of oriented incident top simplices has
only faces not containing the vertex, by cancellation on faces containing it.)
The image of each such oriented local 3-chain has boundary outside some small
ball B around y. Thus it has a constant integer local multiplicity in B,
expressed in relative homology `H_3(S^3, S^3\{y'})` for regular y' in B, or by
the degree of the relative cycle there. The multiplicity is positive: an
incident top simplex has interior images arbitrarily close to y, and every
top-simplex contribution is nonnegative. If there were two different
preimages of y their two disjoint stars would contribute at least two to the
global degree, impossible. Therefore r is injective also on the skeleton.
By compactness, r is a homeomorphism. Its cellwise embeddings, with their
common restrictions under globally ordered vertices, give a smooth spherical
triangulation. The argument uses the archived W0a evidence, not hull
combinatorics inferred from rounding.

## Lemma 2 (subdivision, radial partition and shape)

Let P range over the finitely many flat tetrahedral parents of a base as in
Lemma 1. Write `H_P=diam P` and `d_P=dist(0,aff P)>0`. Every x in P has
`d_P <= |x| <= 1`. The radial map is `nu(x)=x/|x|`.

For integer `k>=1`, use Edelsbrunner and Grayson, *Edgewise subdivision of a
simplex*, Discrete Comput. Geom. 24 (2000), 707--719,
doi:10.1007/s004540010063, Main Theorem; Measuring, Congruence and Face Lemmas (names as in the authors' scan;
the Measuring Lemma gives the equal child volumes).
Take the globally ordered subdivision of each P; the Face Lemma makes the
subdivisions agree on shared faces (P0). In a parent, the unnormalised
children have volume `vol(P)/k^3`, and all their shapes are drawn from a fixed
finite set scaled by `1/k`. In particular, for each child edge matrix E,
`sigma_min(E)>=a/k`, `||E||<=b/k` with a,b>0 uniform across parents and k.
Writing `V_i=P_i-P_(i-1)`, a child edge is a signed sum of a nonempty subset of
these three vectors divided by k. Six subset sums are parent edges; the
remaining one is `V_1+V_3`, the sum of two parent edge vectors. Hence every raw
child edge has length at most `c_P/k`, where
`c_P=max(H_P,|V_1+V_3|)<=2 H_P`, as in Amendment 1.

Normalize the four vertices x_i of each child t to y_i=nu(x_i), and take the
flat simplex t' spanned by the y_i. Each x_i is in the same nonzero-offset
parent plane and the four are affinely independent, hence linearly independent.
Independent positive scaling preserves this independence. Moreover the cones
generated by the x_i and the y_i coincide, including every labelled face.
Their spherical sections are therefore identical. Since r on the base is a
homeomorphism, all child radial cells cover S^3 once with exactly the inherited
intersections. The new chordal complex is also embedded: in a common cone
face its chordal pieces intersect in the very same convex hull of the shared
normalized vertices. This proves P1; no new hull or genericity assumption.

At x in P let n_P be the unit plane normal chosen with n_P dot x=d_P positive.
For v in its tangent plane, the derivative satisfies

```
D nu(x) v = (I - y y^T)v / |x|,
 (d_P/|x|^2)|v| <= |D nu(x)v| <= |v|/|x|.
```

Indeed |y dot v| <= sqrt(1-(n_P dot y)^2)|v| and n_P dot y=d_P/|x|.
In particular the singular values on that tangent plane lie between d_P and
1/d_P. The second derivative is bounded uniformly on P by `6/d_P^2`.
The bound on the first derivative along straight edges gives
`diam(t') <= c_P/(k d_P)` (corrected P2).

The new edge matrix `E'=[y_1-y_0,y_2-y_0,y_3-y_0]` satisfies
`E'=D nu(x_0)E+R` with `||R||<=C/k^2` by Taylor's formula, with C independent
of parent and k. Set `d_* = min_P d_P>0`. Weyl's singular-value inequality
gives `sigma_min(E')>=d_* a/k-C/k^2 >= d_* a/(2k)` for sufficiently large k,
and `||E'||<=C'/k`. The affine image of an inscribed ball in the reference
tetrahedron contains a plane ball of radius at least its reference radius
times `sigma_min(E')`. Thus the child inradius is at least c/k and its
longest edge at most C/k. The finitely many smaller k have nondegenerate
children by linear independence, so uniform shape regularity follows for
the entire family (P3).

For a child inscribed tetrahedron t', put `q_i=y_i-y_0`. Its circumcenter
relative to y_0 is the vector c in span(E') with
`E'^T c=(|q_i|^2/2)_i`. Thus its circumradius satisfies
`R_c <= (sqrt(3)/2) h^2/sigma_min(E') = O(1/k)`; alternatively the Ciarlet
bound gives the registered `R_c <= (sqrt(6)/2) (h/rho) h`. The affine-plane
distance is `sqrt(1-R_c^2)` because all vertices are unit and the orthogonal
projection of zero onto their plane is their circumcenter. Hence `d_t' >= d_0`
for all sufficiently large k, for example d_0=1/2. This completes P2.

## Lemma 3 (uniform adjacency and comparison, P4--P5)

The child diameters are comparable to 1/k above and below. The lower bound
on E' also bounds every nonzero face edge from below by c/k; on the unit
sphere the geodesic distance is at least chord distance and at most pi/2
times chord distance. Upper diameters of the radial cells are O(1/k) by the
radial derivative bound and the plane-distance bound. Thus every simplex
of positive dimension has geodesic diameter comparable to 1/k; the vertex
size in Licht's definition, the smallest incident positive-dimensional
diameter, has the same bounds. This proves uniform C_rho.

Each spherical child tetrahedron has volume at least c/k^3: it is the radial
image of a raw child of volume vol(P)/k^3, and the three restricted singular
values of the radial derivative are at least d_*. Their interiors are
disjoint. All tetrahedra meeting a fixed simplex lie within a spherical ball
of radius C/k about any one point of that simplex (use the diameter bounds
twice). The volume of such a ball is at most C'/k^3 for large k. Packing by
the lower volume bound limits the number of incident tetrahedra uniformly.
Every lower-dimensional simplex belongs to a top tetrahedron and a tet has
only finitely many faces (15 nonempty simplices), so all incidence counts
in Licht's C_kappa are bounded as well. The finitely many small k cause no
problem. This proof also treats parents' boundary vertices, without an
assumption about the number of boundary patterns in the subdivision.

## Consequence (P6)

The family has h_max -> 0, nondegenerate inscribed cells, uniform shape,
uniform size comparison and adjacency, and a global radial homeomorphism.
The background is fixed and smooth; every sufficiently small face has
holonomy angle O(h^2) by the local curvature bound, so the logarithm branch
condition of H2 holds eventually. First/inverse/second derivative bounds of
C2 apply uniformly to the new cells, and Licht's Theorem 3.4 supplies the
normalized Lipschitz shape constant from these quantities. Thus all H1--H3
and H6 assumptions of Theorem B hold eventually. With Q' (ideal quadrature
or vanishing energy and mass quadrature errors), Theorem B applies to this
concrete family. It does not prove preservation of the base symmetry group,
positivity of circumcentric stars, a numerical rate, or spectral convergence
of the fixed binary64 implementation. Divisibility of k gives nested
spherical partitions, not automatically nested radial Whitney spaces.

The proof works for any exact finite spherical radial seed as in Lemma 1;
the specialization to the saved V2w seed uses the stated archived
geometry receipt. No new numerical runs or modifications to that receipt.
