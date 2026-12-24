# Supplement after the initial checks, 24 December 2026

The first test checked the local boundary inequality only. This second, post hoc check
asks how much of the route capacity survives repeated changes of free directions.
Use the original n=1000 seed 1 endpoint A, its registered 44 free directions and
only the first 2s+2 of those directions, in increasing variable order, s=2,...,8.
Set up a controlled sequence of s-cubes in those directions. A matching at each end
changes a separate pivot. In between, exchange each of the first s free positions for
one of the next s, fixing the departing bit to one (relative to the recorded mask)
and releasing a bit formerly fixed to zero. Retain the within-face edges and the two
prescribed matchings only, not all edges of the original graph. The source and target
are the two outer faces. All assignments must satisfy; every move must change one bit.

Before measuring: require set-to-set unit-vertex maximum flow at least ceil(L_s).
Validate both the disjoint path list and an equal-cardinality separating cut.
Repeat after keeping just the all-zero-lane entrance edge; require exactly one route.
This control violates the matching hypothesis. No statement of bottleneck size in
the unrestricted formula. Include the input pin, graph specification and certificates.
