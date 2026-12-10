# Physical floor: the if-and-only-if through sector 12

10 December 2026. Fix `t=3` and `y=3/2` in the SU(2) family in
[By Enough v2](https://doi.org/10.5281/zenodo.25068826). On `[-3,1]`,
the twist is a lowest eigenvalue of the **gauge-orthogonal compression**
in every sector `j<=12` **if and only if** `x<=x_S`, where `x_S` is
the first physical root of the sector-4, charge-zero bordered determinant:

```text
-1001332/2848089 < x_S < -748955/2130253
x_S = -0.351580305250...   (decimal)
```

Before the edge no non-twist mode ties it in these reduced sector blocks.
At the edge, the sector-4 charge-zero block supplies one extra equality
beyond the twist pair. To the right that block always supplies a strictly
lower physical rival, including at the later excited tie.

## What closed the proof

1. **Left of the strip.** Item 2 of the published two-slices theorem gives
   positivity in every other competing block, after subtracting the
   sector's twist value, on `[-3,x_A+1/50]`. We inherit its published
   transcription qualification there. The subtracted form is also
   positive on the gauge-orthogonal slice: on `ker(G*)` the gauge
   penalty has zero form. The charge decomposition respects that
   restriction. No claim that the uncompressed Hessian preserves
   `ker(G*)` is needed.
2. **The missing strip.** With `a_L<=x_A` and `x_S<=s_U` from the exact
   root enclosures, certify the entire closed slab `[a_L+1/50,s_U]`.
   Its endpoints are `-4256723/12107350` and `-748955/2130253`;
   its width is about `1.4199003e-6`. The slab overlaps item 2 and
   includes the exact equality point. All **116** other blocks (784
   uncompressed dimensions, both charge signs) passed interval LDL^T
   and the archived interval Cholesky, with one slab and no subdivision.
   Both passes used outward-rounded 96-bit arithmetic. In both, the
   smallest recorded pivot lower bound came from `(j,q)=(1,3/2)`:
   about `0.142480` and `0.142486`, respectively. These are pivot
   bounds, not eigenvalue gaps. All 26 one-dimensional twist blocks
   were exact equalities before compression, as expected.
3. **The deciding block.** The [pinned physical inertia](../by-enough-slice-incidence-20261210/slice.json)
   gives no rival below up to `x_S`, one equal at `x_S`, and at least
   one strictly below throughout `(x_S,1]`. The count excludes a return
   to the floor at the second physical tie. This uses no eigenvector
   tracking or penalty-continuation assumption.

This certifies the Table 2 physical edge for the stated cutoff, not
only the crossing in its reported competitor block. It does not change
the status of another table row, prove anything for `j>12`, or make a
claim about a quantum gap.

## Gates and reproduction

The [specification](SPEC.md) was frozen first. The test import failed
before implementation; all six focused tests passed afterward. Using
only the midpoint incorrectly certified a planted interior negative
value, and skipping the inventory equality let a missing block pass;
each mutation failed its designated test. Both mechanisms were restored
before reading the real matrices.

[Receipt](receipt.json), SHA-256
`78cfc2f75b23876a2f897fe17d10ecebfde298dedd17e9a8e4fbc63c8ceebdc3`,
contains the exact hull, all LDL^T pivot lower bounds, the archived
per-block Cholesky minima, and all input hashes. No refusals.
To replay from this folder using the published ZIPs:

```powershell
python -B -m unittest -v
python -B run_strip.py --archive 'path/to/by-enough-v2-code-and-data.zip' --latex 'path/to/by-enough-v2-latex.zip' --output replay.json
```

One bounded run. No broad sweep, engine change, manuscript edit, push,
or publication.
