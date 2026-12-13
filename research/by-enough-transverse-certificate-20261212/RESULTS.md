# Certified nonzero quadratic coupling at the physical sector-4 tie

12 December 2026. The same transverse split `(3/2+e,3/2-e)` at
`t=3, j=4`, with the gauge-orthogonal Hessian. The complete pinned
rational root bracket
`[-1001332/2848089, -748955/2130253]` was used once as a single
outward-rounded interval: no subdivision, refinements, or parameter
sweep.

| Coupling | Certified modulus enclosure |
| --- | ---: |
| Rival to charge -4 | [0.118255288776, 0.118255288799] |
| Rival to charge +4 | [0.118255288780, 0.118255288796] |
| Euclidean norm of the pair | **[0.167238233212, 0.167238233240]** |

These bounds are rounded outward. Because the rival is normalized in the
field norm and the two twist lines are orthonormal, the pair norm is
independent of phase and of basis changes within the twist plane. Its
lower bound is strictly positive. The earlier floating-point diagnostic
0.16723823322584244 lies inside the interval.

## What the certificate proves

Write `B0 + e B1 + e^2 B2` for the bordered pencil at the baseline
twist eigenvalue, with field mass `diag(I,0)`. The charge-zero determinant
is an exact degree-13 polynomial over `Q(sqrt(3))`. It has opposite signs
at the two pinned endpoints and a strictly positive derivative over the
bracket. The invertible deleted principal minor yields the charge-zero
nullvector at its unique root. Verified gauge rank and invertibility of
the other charge blocks account for exactly the rival and two twist
lines at that eigenvalue.

The exact charge support makes the first-order matrix on those three
modes zero: one insertion of the split changes charge by two. If a
bordered eigenvector is expanded in e, its first-order response solves
`B0 z1 = -B1 z0` outside the cluster; a kernel component in z1 does not
affect the second-order matrix because the projected B1 vanishes. At
second order, projection onto the baseline kernel therefore gives
`B2 - B1 B0_inverse B1` with the inverse taken on the intermediate
charges. The off-diagonal gauge derivative is included in B1. For
each of the two requested entries only one charge (respectively -2 or
+2) can mediate the response. The bordered normalization uses only
the physical part of the rival, not its gauge multiplier.

The [certificate](certificate-final.json) records exact dyadic
endpoints for the bounds, the determinant coefficients, and the
invertibility checks (all contraction bounds below `1.18e-12`,
against the required 1/2). This is a certificate of the nonzero
coefficient of `e^2` at the pinned root. It does not certify a
finite-perturbation gap or rule out crossings elsewhere.

## Gates and replay

- [SPEC.md](SPEC.md) was frozen first. Six planted controls passed
  after the initial missing-module failure. Removing either the
  virtual correction or the gauge derivative failed its designated
  test; the unchanged mechanism passed again. See
  [controls-final.json](controls-final.json).
- Two implementation refusals were preserved: [receipt.json](receipt.json)
  (an immutable SymPy accumulator prevented matrix construction) and
  [certificate.json](certificate.json) (the determinant matrix entries
  require sqrt(2) as well as sqrt(3)). The latter correction changes
  the entry field only: the result still has to descend to
  `Q(sqrt(3))[x]`. Neither changed the bracket, precision, direction, or
  numerical gates. The completed certificate passed without retuning.
- Final certificate SHA-256:
  `2c965a547ef303087747a07cfbb6df8daa41c9f2868f68a433b153ce039a6475`.

From this directory, with the pinned Git object present and the
[published By Enough v2 Code/Data archive](https://doi.org/10.5281/zenodo.25068826):

```powershell
python -B verify_controls.py --output replay-controls.json
python -B run_certificate.py --archive 'path/to/by-enough-v2-code-and-data.zip' --controls replay-controls.json --output replay-certificate.json
```

Arithmetic used 160-bit outward [FLINT balls](https://python-flint.readthedocs.io/en/latest/acb_mat.html).
No engine, paper or deposit change, push, publication, or outreach.
