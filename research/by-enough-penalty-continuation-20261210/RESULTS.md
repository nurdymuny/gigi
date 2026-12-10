# The third sector-4 tie exits through x = 1

10 December 2026. At `t=3, y=3/2`, in sector 4, charge zero, the rank-3
tie moves out of the fixed window `[-3,1]` through its right endpoint at
gauge penalty `alpha = 2.001781568177...`. It does not collide with
another tie on its way to the boundary. Two rivals are already below the
twist there, so this is not a floor handoff.

The rank-1 branch reaches the exact gauge-orthogonal crossing
`x_S = -0.351580305250...`, from `x_A = -0.371581725150...` at unit
penalty. This connects the two readings behind the rounded `0.020`
shift in Table 2 of [By Enough v2](https://doi.org/10.5281/zenodo.25068826).
The [slice note](../by-enough-slice-incidence-20261210/RESULTS.md) gives
the rational enclosure, the strengthened gauge-fixed floor theorem,
and the remaining scope of the physical statement.

## Count, don't track

Here a branch means a connected set of determinant zeros, not a choice of
eigenvectors. In each root-free interval, exact inertia counts rivals
below the exact sector-4 twist. At the sole boundary event the inertia at
fixed `x=1`, in order of increasing penalty, is
`(3,0,6) -> (2,1,6) -> (2,0,7)` in `(below,equal,above)` order.
The rational penalty enclosure is
`(6958495/3476151, 1107876/553445)`, of width about `5.20e-13`.
There is no boundary event at `x=-3`. We make no claim beyond `x=1`.

| Gauge penalty | Rank 1 (floor loss) | Rank 2 (excited tie) | Rank 3 (excited tie) |
| ---: | ---: | ---: | ---: |
| 1 | -0.371581725150 | -0.008268340672 | +0.125968298610 |
| 5/4 | -0.366797440313 | +0.056475854835 | +0.313992065043 |
| 3/2 | -0.363851595210 | +0.065572588174 | +0.544648258047 |
| 2 | -0.360420608111 | +0.070403656828 | +0.998401714286 |
| 3 | -0.357246447951 | +0.072962611064 | none in window |
| 5 | -0.354876856151 | +0.074323779586 | none in window |
| 10 | -0.353191571489 | +0.075120268067 | none in window |
| Slice limit | -0.351580305250 | +0.075786873624 | none in window |

## Gates and reproduction

- The [frozen specification](SPEC.md) preceded the controls and the
  real-data run. Four planted tests passed after red and green; removing
  the no-collision requirement let the planted fold through and failed its
  test. Removing `(1-z)` from the direct border failed the independent
  determinant check. Both mechanisms were restored before the archive run.
- The published determinant, rank-three gauge map, direct compact border
  at `z=1/2`, and all five pinned endpoint brackets and signed inertias
  agreed. The compact determinant has degrees `(14,3)` in `(x,z)`.
- The Bernstein certificate excludes simultaneous zeros of `F,F_x` on
  the whole closed rectangle: 163 boxes visited, depth 13, 42 leaves
  discharged by `F` and 40 by `F_x`, no unresolved boxes. Simple roots
  therefore cannot merge or appear in the interior. The signed boundary
  event accounts for the rank-3 loss; the conclusion does not rely on
  interpolating the table.

[Exact receipt](receipt.json), SHA-256
`463727d12ca5d8c4ba6b547ed7ce56aace43d883ad75faaf81f1100385e188e9`.
From this directory, using the Code/Data ZIP and SymPy 1.14.0:

```powershell
python -B -m unittest -v
python -B run_penalty.py --archive 'path/to/by-enough-v2-code-and-data.zip' --output receipt-replay.json
```

One real-data run, eight fixed stations, no larger block or parameter
grid. No engine, manuscript, or deposit changes.
