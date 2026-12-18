# V2w as an exact seed: the geometry certificate (results)

Bee Rosa Davis · 17 December 2026 · **Registered at `69f099e5` before anything was run.**
- **The receipt:** `research/lattice-bridge-20261214/v2w_seed_certificate.json` and `.log`. The script is
  `v2w_seed_certificate.py`.
- **Scope:** geometry only. No spectrum, no rate and no change of scope.

## In plain words

**Every registered check passes.** V2w, rebuilt from its exact recipe, has these properties:
- every triangle shared by exactly two tetrahedra;
- one consistent orientation under which all 84,000 cone determinants are positive;
- a total spherical volume certified below 4π².

By Proposition 7.2 its radial map is therefore a homeomorphism onto S³. So V2w is a valid exact seed for the
refinement family, and Theorem 7.1 applies to it, for the list whose fingerprint is recorded below.

**What the fingerprint identifies.** Only the list certified here. It does not establish that the earlier, unrecorded
list used by W0a and the Step 2 runs was the same. The counts agree, but equal counts are not identity, and I do not
claim it.

## Results

| check | registered criterion | result |
|---|---|---|
| K0, the gate | the exact recipes reproduce the construction's binary64 points within 10⁻¹² | **met**: max deviation 2.220·10⁻¹⁶ |
| K1, the hash | SHA-256 of the canonical tetrahedron list and of the vertex recipes | `v2w_seed_tets.txt`: `b4f8d3184e04c0b6c19fd28e674883e8dfd3361ed0ac89084e752060e4102224`; `v2w_seed_vertices.txt`: `d4769c56c1ab37809f99eb009125b4da42d255c73d6f9e5222df8c1d07c5e59f` |
| K1, the counts | compared with the incidence registration | V = 13,680 (all used), E = 97,680, F = 168,000, T = 84,000, χ = 0, **equal** to the earlier counts |
| K2a, incidence | every triangle in exactly two tetrahedra | **met**: every one of the 168,000 triangles has exactly two |
| K2b, orientation | a coherent orientation, with no conflict, reaching every tetrahedron | **met**: 0 conflicts, 84,000 of 84,000 reached |
| K2c, the signs | every oriented cone determinant certified nonzero, all of one sign | **met**: 84,000 certified positive, 0 negative, 0 undetermined. The smallest certified \|det\| is at least 9.491·10⁻⁴ |
| K3, the volume | S = Σ_K (det Γ_K)²/(6\|det X_K\|³) certified below 4π² | **met**: S ≤ 19.8225923030, against 4π² ≥ 39.4784176043 |

All bounds are Arb balls (python-flint 0.9.0, 128 bits), and the reported numbers are rounded outward.

## Verdict

**PASS.** Proposition 7.2's hypotheses (i)–(iii) hold for the hashed V2w complex. Its radial map is a homeomorphism
onto S³, so it is a valid exact seed, and the refinement family of Theorem 7.1 built on it satisfies Theorem 2.1's
geometric hypotheses.

## Disclosures

- **The first run crashed.** It completed every check with these same values, then stopped while writing the JSON,
  because one flag was a numpy boolean. I fixed the type and repeated the run. The log and the JSON are from the
  repeated run, which took about 30 s.
- **Why S ≈ 19.82 and not 2π² ≈ 19.74.** S bounds each cell's spherical volume by vol(K̂)/d_K³, which slightly
  overestimates it. The bound needs only S < 4π².
- **How the tetrahedra were found does not matter.** The list comes from the construction's run-time convex hull.
  Whether it is the exact hull was not asked and is not needed.
- **Not done:** no comparison with the per-cell arrays of earlier runs, no other meshes, no spectra, no rate.

## Replay

`python research/lattice-bridge-20261214/v2w_seed_certificate.py` (about 30 s) regenerates both hashed files. Compare
their SHA-256 with K1.
