# V2w as an exact seed: a geometry certificate (registration)

Bee Rosa Davis · 17 December 2026 · **Registered before anything is run.** This serves Proposition 7.2 and Remark 7.3
of *When the Lattice Earns the Spectrum* (version 1, branch `docs/lattice-spectrum-convergence`, `8bc48762`).
- **Geometry only.** No spectrum, no rate and no change of scope.
- **The convergence theorem does not depend on this.** It already stands through the 600-cell refinement family.

## In plain words

The paper says V2w is a valid starting mesh for the refinement family, but only "according to receipt W0a". That
receipt never recorded which list of tetrahedra it checked, kept no per-cell numbers, and rounded its volume endpoints
to nearest.

This certificate rebuilds V2w from its exact recipe, writes the list of tetrahedra down and fingerprints it, then proves
the three conditions of Proposition 7.2 for that exact list, in exact and rigorous interval arithmetic:
1. every triangle is shared by exactly two tetrahedra;
2. one consistent orientation makes every cone determinant positive;
3. the total spherical volume is below 4π².

If all three hold, V2w (this list) is a valid seed without conditions.

**What the fingerprint does not do.** It identifies the mesh certified here. It cannot retroactively identify the
earlier, unrecorded list used by W0a and the Step 2 runs. I will not claim that the two are the same.

## The object

**The construction.** `stageD_level2.ComplexV2(ALPHA_V2W)`, exactly as the earlier runs build V2w through
`routeB_R1.make_mesh("2w", False)`.
- **Vertices** 0–1439 are level 1:
  - 0–119 are the 600-cell's vertices (V);
  - 120–839 are its edge points (E), normalised edge midpoints;
  - 840–1439 are its cell centres (C), normalised.
- **Vertex** 1440 + e is the split point of level-1 link e, in the order `C1.edges`. It is the normalisation of
  (1 − α)a + αb, measured from the lower point type in the order V < E < C, with
  - α = 557/1000 for V–E links;
  - α = 6425/10000 for V–C links;
  - α = 523/1000 for E–C links;
  - α = 1/2 for same-type links.
- **Tetrahedra.** The list the construction produces (`M2.tets_of`): the facets of the run-time binary64 convex hull,
  each sorted. That list, and nothing about how it was found, is the certified object. Whether it equals the exact convex
  hull is not asked.

**The exact recipes.** The 600-cell's vertices are the binary icosahedral group, with coordinates in
{0, ±(√5 − 1)/4, ±1/2, ±(1 + √5)/4, ±1}. Each one is matched to the construction's binary64 coordinate, and the match
must be within 10⁻¹². Level-1 points and split points follow the recipes above, using the construction's own index
order. Edge points and cell centres are matched to the construction's binary64 points by nearest neighbour, and each
match must be unique and within 10⁻¹².

**The arithmetic.** Arb ball arithmetic (python-flint), at 128-bit working precision. Every ball contains the exact
value, √5, the normalisations, the rational α and π included.

## The three pinned checks

**K0, gate: the recipe is the construction.** Every exact vertex ball's midpoint lies within 10⁻¹² of the
construction's binary64 point, componentwise. If this fails, nothing else is run.

**K1, the hash.**
- **What is written.**
  - The sorted tetrahedron list, as canonical text with one line `a b c d` per tetrahedron, a < b < c < d,
    lines in lexicographic order.
  - The vertex recipes, as canonical text with one line per vertex giving its type and, for derived vertices, its
    parents and α.
- **What is recorded.** The SHA-256 of both files.
- **Counts.** V, E, F and T are recorded, with the Euler characteristic V − E + F − T.
- **What I expect.** The incidence registration's counts: V = 13,680, E = 97,680, F = 168,000, T = 84,000, χ = 0.
  - A mismatch would be reported. It would not by itself fail K2 or K3; it would mean the regenerated list differs in
    size from the one recorded earlier.

**K2, incidence and orientation.** These follow Proposition 7.2 (i)–(ii).
- **K2a, integer check:** every triangle of the complex lies in exactly two tetrahedra.
- **K2b, integer check:** a coherent orientation exists. Propagate σ_t ∈ {±1} across shared triangles so that
  neighbours induce opposite orientations. There must be no conflict, and every tetrahedron must be reached
  (connectedness).
- **K2c, interval check:** with σ_t from K2b, every oriented cone determinant σ_t · det[x_a, x_b, x_c, x_d] of the exact
  vertices is certified nonzero, all with one sign. If that sign is negative, one global flip makes them positive.
  - The smallest certified |det| is recorded.

**K3, the volume bound.** This is Proposition 7.2 (iii).
- **What is certified.** S = Σ_K (det Γ_K)² / (6 |det X_K|³) < 4π², in ball arithmetic.
  - Γ_K is the Gram matrix of the edge vectors x_b − x_a, x_c − x_a and x_d − x_a.
  - X_K is the vertex matrix.
- **What is recorded.** The certified upper end of S.
- **What I expect.** About 20, against 4π² ≈ 39.48.

## Verdicts

- **Pass.** K0 holds, and K2a, K2b, K2c and K3 all hold. By Proposition 7.2, the radial map of the certified V2w complex
  is then a homeomorphism onto S³.
  - V2w, with the recorded hashes, is then a valid exact seed, and Theorem 7.1 applies to it.
  - The paper's Remark 7.3 would then say so, with the hashes, in place of "according to receipt W0a".
- **Fail.** Any failure is reported as it stands, and V2w stays "according to receipt W0a".
- **In either case:** the K1 counts are reported against the earlier counts. The identity of the earlier unrecorded list
  is not established.

## Outputs

In `research/lattice-bridge-20261214/`:
- `v2w_seed_certificate.py`;
- `v2w_seed_certificate.json` and `v2w_seed_certificate.log`;
- `v2w_seed_tets.txt` and `v2w_seed_vertices.txt`, the hashed files.

## Not in scope

Spectra, rates, comparison with the per-cell arrays of earlier runs, other meshes, and changes to the convergence
proof.
