# Replacement reduced-basis budget (draft)

**Verdict:** the basis contribution closes for the replacement chart on
both fixed meshes, conditional on the exact group action on the prescribed
complexes. The lattice paper remains on hold for the full count proof. No
eigenvalue counts, inertia signs or operator assemblies were recomputed.

Registration `2b8f203d` was pushed before implementation. The verifier and
five control tests were committed as `28e644f8` before running either mesh.
The controls were first run without the implementation; they then passed
with the implementation, including refusal of wrong and duplicate basis
proposals. Both scored receipts passed on the first run.

## Bounds

All entries below are rounded upward from the worst of the 41 blocks on
that mesh. The Gram defect is for the exact projected and transported
columns, not the numerically proposed columns. V is the link chart and W
is the site (gauge) chart.

| Mesh | Weighted link/site dimensions | Gram defect | Basis distance V | Basis distance W | A and M, relative | C, relative |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Level 1 | 36,720 / 4,320 | 6.490e-9 | 5.619e-9 | 2.411e-9 | 1.124e-8 | 8.030e-9 |
| V2w | 293,040 / 41,040 | 1.195e-8 | 7.943e-9 | 5.337e-9 | 1.589e-8 | 1.328e-8 |

Each basis distance is below the registered `1e-6` gate; Gram defects are
below `1/100`. All the per-orbit multiplicities are recovered by enclosing
character traces and isolating their integer values. They agree with both
archived receipts, including empty spaces. Exact independent columns then
follow from the Gram bounds, not from the matching totals or the SVD.

The last two columns are coefficients multiplying `||H||`, `||M1||` and
`||G^* M1||`, not absolute error radii or relative errors against the small
reduced matrices. For example, if the exact link chart has norm at most
`v` and its distance from the comparison chart is `delta_V`, expansion
of the two factors gives an `H` compression error at most
`||H|| (2 v + delta_V) delta_V`. The rectangular map uses
`||G^* M1|| (delta_W v + (w + delta_W) delta_V)` with exact site norm
bound `w`. These are bounds for the change in basis alone.

## Why this closes the basis contribution

The exact stabilizer average is an orthogonal projector on the space of
templates. Taking the norm after the left multiplication by `B_h^*` is
valid in Frobenius norm. It would not in general be valid in max-entry
norm. The signed real structure is inherited from the fundamental SU(2)
matrix, not fitted: the fundamental intertwines with its conjugate via
`[[0, 1], [-1, 0]]`, and the normalized monomial basis of each symmetric
power gives the signed reverse permutation. Tensoring the two factors
with the same central sign makes the square +1. The template constraint
is then imposed by exact sign changes and conjugations. The exact
projector preserves this constraint because B is real and D commutes
with the antilinear structure. With `J w = w`, every lifted column is real.

The lift is well defined on the orbit because the exact templates
intertwine the stabilizer. In the lifted inner product, summing over
representatives is the same as averaging over the group: the integrand
is constant on each right stabilizer coset. Unitarity cancels the fibre
factor, and averaging `D_g^* w w^* D_g` gives `I/d`. With the registered
normalization this identifies the lifted Gram matrix with the template
Gram matrix. Different orbits have disjoint row supports, so the
full-chart operator-norm error is the maximum over orbits, not their sum.

The trace, norm aggregation and error propagation use outward ball
arithmetic. For the floating kernels, with real and imaginary coordinates
bounded by 2, a component of a length-k complex dot is a sum of at most
`2k` real products of magnitude at most 4. Applying the usual
`gamma_m = m*u/(1-m*u)` bound separately to the products and additions
fits the deliberately loose `64*(k+3)^2*u` allowance for the difference
of two dots of lengths k and 3, or for a Gram dot minus an identity
entry. A subnormal term is included. In the adjoint calculation each
Pauli factor has one nonzero, pure real or pure imaginary entry per row
of magnitude 1/2. The real part of the trace therefore contains at most
eight real monomials, of magnitude at most 2 including the factor -2.
The `gamma_64` allowance on these monomials costs less than `4096*u`
in 3-by-3 operator norm. Two rounded real 3-by-3 products of the nearly
orthogonal factors fit another `4096*u`; the coefficient perturbations
themselves are propagated separately. No tightness of these bounds is
required by either mesh.

## What remains open

- The archived spectral counts used a different chart. The new bounds
  cannot be substituted into the old receipt or compared to its sign
  margins as though the reduced matrices had not changed.
- A replacement end-to-end count needs the rounded lift and reduced
  assembly errors, the exact equivariance/incidence justification, and
  an outward-rounded bordered-sign verification. The earlier sampled
  invariance and floating rank guards do not prove those statements.
- This is not a convergence result, a rate, a relaxation comparison, or a
  statement about the quantum spectrum.

## Replay

From the repo root with Python, NumPy, SciPy, mpmath and python-flint, use
new output paths (the verifier refuses to overwrite them):

```sh
python -B -m unittest discover -s research/lattice-reduced-basis-20261216 -v
python -B research/lattice-reduced-basis-20261216/basis_budget.py 1 level1-replay.json
python -B research/lattice-reduced-basis-20261216/basis_budget.py 2w level2w-replay.json
python -B docs/papers/lattice-bridge/check_counts.py
```

The last command checks the original receipts and exact smooth reference
without assembling a pencil. For the replacement chart compare verdicts,
the orbit ranks and gate bounds, not byte hashes: the SVD is a proposal
and can differ across numerical libraries. Code and input hashes in the
new receipts identify the actual checkout bytes, including line endings.
Native Windows uses a shim only for the unused POSIX RSS import. No
original receipts or files in the archived research directory were changed.
