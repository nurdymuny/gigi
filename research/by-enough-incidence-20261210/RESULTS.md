# A determinant root is not necessarily a handoff

10 December 2026. Local replay of the published [By Enough v2](https://doi.org/10.5281/zenodo.25068826)
slice `t=3, y=3/2` for the unit-penalty classical operator `H+GG*`. Each charge
block is compared with the exact Helike value **in its own sector**. The
computation never includes the protected mirror modes as competitors.

## Ordered gates

1. The [specification](SPEC.md) was written and SHA-256 frozen before adding
   the tests or running the exact replay. Its hash is
   `56f88b17b6319004dccb8d258507f55fa972b6ef8ce7aa9a24becb9a2455be2b`.
2. The initial suite failed on the missing implementation. After green,
   removing the requirement that a handoff have no negative rival on one
   side made the planted excited tie report `floor_gain`. That targeted test
   failed while the genuine-handoff control still passed; restoring the
   requirement restored green. The other controls refuse multiple roots,
   nonsymmetric input and zero endpoints, filter a conjugate-only root, and
   count a planted exact zero with both inertia calculations.
3. [Stage 1](stage1.json) matched the published sector-0 cubic exactly, was
   saved before the larger-block scorer was written or called, and unlocks
   stage 2. The larger-block tests then went red on the missing module and
   green after implementation; they include a missing/tampered stage-1
   receipt, restricted polynomial parsing and a deliberately wrong verdict
   for the second root. The combined suite passed 10 tests.
4. [Stage 2](stage2.json) read the published archive, assembled just the
   sector-4 charge-0 block, and matched its saved determinant exactly after
   scaling by `3^9`. The matrix assembly is reused, not an independent
   rebuild of the Hessian. The sign decision is new to this replay; exact
   characteristic-polynomial sign variation and a separate exact symmetric
   congruence agree at every scored rational sample.

## What the incidence and signs say

Inertia is written `(below, equal, above)` relative to the relevant
Helike eigenvalue. At a simple determinant root the nullity is one: if the
rank dropped by at least two, the adjugate would vanish and so would the
determinant's first derivative. At that root the untied eigenvalues retain
their signs from the adjacent intervals. All root brackets in the receipts
are rational; decimals below are for reading only.

| Block | Approximate x | Below just before / at / just after | Inertia at the tie | Decision as x increases |
| --- | ---: | --- | --- | --- |
| Sector 0, charge -1 | -4.611584248322 | 1 / 0 / 0 | (0,1,1) | Helike regains the floor against this block |
| Sector 4, charge 0 | -0.371581725150 | 0 / 0 / 1 | (0,1,8) | Helike loses the floor against this block |
| Sector 4, charge 0 | -0.008268340672 | 1 / 1 / 2 | (1,1,7) | Excited-state tie, not a floor handoff |
| Sector 4, charge 0 | +0.125968298610 | 2 / 2 / 3 | (2,1,6) | Excited-state tie, not a floor handoff |

For sector 0 the root is also the smallest real root of the published cubic;
the witness checks at `-4.62` and `-4.60` agree. For sector 4, the complete
real-root enumeration on `[-3,1]` gives three actual incidences. The rational
norm also gives eight conjugate-only candidates in this window. Those are
not singularities of the real block in the chosen embedding and were rejected
before scoring inertia. Of the three actual incidences, only the first
changes whether the block has a lower rival. The other two change the number
of lower rivals, not the winner against this block. This distinction is not
a new all-sector floor theorem. Nothing here certifies the gauge-orthogonal
slice, another parameter slice, or a quantum energy or gap.

## Rerun

Use Python with SymPy 1.14.0 and the deposited archive's NumPy, SciPy and
mpmath dependencies. Run in this folder and choose fresh output paths; the
drivers refuse to overwrite an existing receipt. Set `$z` to the folder
containing the two ZIPs downloaded from the v2 record linked above.

```powershell
$z = 'path/to/by-enough-v2-downloads'
python -B -m unittest -v test_incidence test_larger
python -B incidence.py --stage 1 --output stage1-replay.json
python -B larger.py --stage1 stage1-replay.json --archive (Join-Path $z 'by-enough-v2-code-and-data.zip') --latex (Join-Path $z 'by-enough-v2-latex.zip') --output stage2-replay.json
```

The reread from fresh paths reproduced both receipt hashes exactly:
`9b5ca4d259626fa193a49b7700901ab488dd4450d0ef2c8a281e734bec2a7f08` (stage 1)
and `21cb4fa53e242b6823e7be8102a1356a289d30e23b69c34eb732e97b1bf4f043`
(stage 2). One small exact CPU replay per stage plus the byte-for-byte
repeat; no sampled grid, wider slice, GPU, engine run, publishing or
changes to the original deposit.
