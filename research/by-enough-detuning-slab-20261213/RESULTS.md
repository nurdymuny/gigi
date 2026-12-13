# Draft: one wider detuning slab at e = 0.005

**Refused.** The frozen one-slab run did not certify both adjacent gaps.
The first scientific stop was the even/odd model offset, before either gap
bound was evaluated. This is a limit of the enclosure, not an observed gap
closure. The earlier recentered-slab certificate is unchanged.

The domain was the exact rational center and radius in [SPEC.md](SPEC.md),
outward displayed as [-0.351577988506366029, -0.351575988506366028].
Its exact width is 2e-6. The calculation used $t=3$, $j=4$, $y=3/2$, and
$e=1/200$. There was no sweep, subdivision, or change to the frozen domain
or thresholds.

| Check | Outward enclosure or count | Status |
| --- | --- | --- |
| Gauge rank | 15 | Passed |
| Four complement negative counts | 4, 3, 4, 4 (even charge minus/plus, odd charge minus/plus) | Passed |
| Even Schur remainder norm | at most 3.244081442e-9 | Passed |
| Odd Schur remainder norm | at most 3.01770577e-10 | Passed |
| Rival minus even twist, model | [-1.1395391988906e-5, 1.1395707592905e-5] | Passed |
| Even twist minus odd twist, model | [-1.2554260104e-8, 1.2554260104e-8] | Refused: required absolute bound less than 5e-9 |
| Coupling modulus, model | [4.177507447758e-6, 4.184391074858e-6] | Enclosed inside the target; the gate was not reached |
| Both adjacent gaps and spectral-box placement | Not evaluated | Not certified |

The two twist diagonals have identical interval hulls. Subtracting those
hulls independently allows the common x-dependent contribution to vary
twice. Identical interval hulls do not prove pointwise equality. A fresh
protocol can keep exactly the same slab and threshold, and first verify the
candidate cancellation in the unfurled charge basis: the second-order model
cannot couple charges -4 and +4, and the half-turn interchanges their
diagonal entries. That would address the enclosure rather than change the
acceptance rule; it was not used to pass this run.

## Gates and replay

- Initial planted tests failed on the missing implementation. Six passed
  after implementation. Both designated mechanism removals failed by
  assertion, and all six passed again on restoration.
- [Run 1](refused-run1-input-pin.json) stopped before assembly because the
  runner's input checksum had an extra character. The frozen checksum and
  pinned source were unchanged.
- [Run 2](refused-run2-interval-square.json) stopped because FLINT's real
  power returned a nonfinite value for the zero-straddling h ball. This was
  reproduced in a planted red test and fixed by enclosing the square via
  multiplication and nonnegativity. All controls and mutations were
  rerun before evaluating the model again.
- [Final controls](controls.json) and [final refusal](receipt.json) retain
  exact source hashes, outward bounds, and counts. The two superseded
  control receipts are retained beside them.

Run from this directory with Python 3.12, python-flint 0.9.0, SymPy 1.14.0
and NumPy 2.4.0. The output names must not already exist.

```text
python -B verify_wide_controls.py --output replay-controls.json
python -B run_detuning_slab.py --controls replay-controls.json --output replay-receipt.json
```

The second command returns nonzero for the recorded refusal. No manuscript
or public deposit was changed.
