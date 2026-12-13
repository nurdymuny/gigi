# The physical sector-4 tie opens quadratically

12 December 2026. One reduced classical sector at `t=3, y=3/2`, based on
the pinned gauge-orthogonal floor loss at `x0=-0.35158030525021...` (the
midpoint of its certified rational bracket). Replace the two transverse
coefficients by `y+e` and `y-e`. The metric does not change. Recompute
the gauge-orthogonal slice as the field changes. No unit-penalty or
quantum comparison is made.

The three levels at the tie are Helike's two real directions and one
rival. The perturbation changes the surrounding operator at first order
(norm 15.4177), but has no first-order shift or mixing inside that
three-dimensional cluster (norm `2.14e-15`). A single charge-`+/-2`
insertion cannot connect or act diagonally on charges `-4, 0, +4`.
Two insertions can mix the rival with the twist pair. The total mixing
norm at second order is `0.1672382332`. It includes the effect of the
moving slice and transitions through the other physical modes.

For a detuning `x=x0+s e^2`, the second-order model consists of two equal
twist diagonals, one rival diagonal, and a coupling vector from the
rival to the twist pair. The combination parallel to that vector mixes
with the rival. The orthogonal combination remains at the twist diagonal
in this model. For nonzero coupling, the two mixed eigenvalues lie
strictly on opposite sides of that middle value. At equality of the
diagonals, `s=0.1326697538`, both adjacent gaps have quadratic coefficient
`0.1672382332`. This center is predicted from the coefficients, not
fitted to the perturbed spectra.

| Transverse split e | Recentered x | Lower gap | Upper gap |
| ---: | ---: | ---: | ---: |
| 0.010 | -0.351567038275 | 1.672768965e-5 | 1.672230115e-5 |
| 0.005 | -0.351576988506 | 4.181197609e-6 | 4.180860487e-6 |
| -0.005 | -0.351576988506 | 4.181197605e-6 | 4.180860478e-6 |

Every row is a direct eigensolve after rebuilding the nullspace by SVD,
independent of the moving-chart Taylor solver. The worst relative gap
error is 0.0232%, against the registered 2% gate. The sign-reversal check
agrees to `1.34e-14` in the three eigenvalues. The cluster remains about
2.013 below the next level. Halving the split makes either gap about
one quarter as large.

This is a numerical local result with a charge-selection explanation.
It certifies neither a global avoided crossing at finite perturbation
nor a floor for other sectors. In particular the uncoupled combination
in the second-order model is not a claim of an exact mode of the full
perturbed operator. No parameter sweep was run.

## Gates and replay

- [SPEC.md](SPEC.md) was frozen first (SHA-256
  `296f1925b290be85e4cec386894274eb85fb22012d860c23b82fe22ddf1f23df`).
- The test suite first went red on the missing implementation. Six planted
  controls went green, both in-memory mechanism removals failed their
  designated tests, and all six passed again after restoration. See
  [controls.json](controls.json).
- The pinned physical baseline, input and chart jets, first-order charge
  mask, second-order model and all three finite witnesses passed.
  [receipt.json](receipt.json) SHA-256:
  `c0c65b70db23f657d511330b8c64c938fb383dcc475db8cefe628b3321864489`.

From this directory, using the published [By Enough v2](https://doi.org/10.5281/zenodo.25068826)
Code/Data ZIP and the pinned Git object:

```powershell
python -B -c "import verify_controls; print(verify_controls.run())"
python -B run_transverse.py --archive 'path/to/by-enough-v2-code-and-data.zip' --output replay.json
```

The driver refuses to overwrite a receipt. No engine, manuscript or
deposit change, push, publication, or outreach.
