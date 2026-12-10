# M5 numerical ranking policy — 10 December 2026

The first private Kaggle run completed and wrote valid output for all 400 public
demonstration molecules. B0 was byte-identical to the previous baseline. M5
reordered lower guesses in eight lists; fusion reordered six. All first guesses
and all top-25 candidate sets were unchanged. Every changed M5 position compared
candidates whose **local** distances differed by at most 8.882e-16. Kaggle's raw
distances were not exported, so this was evidence of numerical tie sensitivity,
not a direct measurement of cross-platform score equality. The exact-byte gate
failed and that receipt is retained. No submission was made.

## Policy fixed before the second private run

This is an inference ranking convention, not a model refit, an accuracy-driven
hyperparameter search, or a revision of the previous confirmation result.

1. Keep the original double-precision distances unchanged.
2. Use `round(distance, 12)` (NumPy float64 decimal rounding) as the primary M5
   ranking key, ascending. The absolute grid spacing is 1e-12 on these
   dimensionless distances. It is a numerical convention, not a claim about
   experimental measurement precision.
3. Break equal keys by descending B0 score, then ascending unique canonical
   candidate identity. The original B0-only exporter is unchanged.
4. If M5 is undefined for a query, use the original B0 ordering, including its
   canonical-identity tie-break.
5. For the optional fused audit output, use the two resolved full permutations.
   Minimize their integer rank sum, then break equal sums by B0 rank. This is
   equivalent to averaging ordinal percentiles and avoids independently sorting
   the raw M5 floats again. `submission.csv` remains **M5**, not fusion.

Implementation: `m5_submission.distance_keys`, `m5_submission.rank`, and
`run_m5.fuse_orders`. Policy identifier: `m5-decimal12-b0-canonical-v1`.

A fixed grid produces a transitive sorting key. It does **not** guarantee
invariance to every possible perturbation: values on opposite sides of a grid
boundary can still receive different keys. It also cannot resolve chemical
ambiguity. Windows/Kaggle byte parity remains a required empirical gate for this
run. We do not waive a mismatch merely because it looks small.

## Controls and evidence

`test_m5_ties.py` tests opposite one-ULP perturbations, a resolvable difference
that must outrank B0, identity ties under input permutation, missing-spectrum
fallback, preservation of raw scores, the grid-boundary limitation, and integer
fusion. Replacing `distance_keys` by the identity function makes the planted
roundoff assertion fail. `test_m5_export.py` checks invariance through the actual
frozen CSV writer and verifies the raw-score audit bindings. All 14 focused
notebook, export and numerical tie tests passed before deployment.

```powershell
$env:CASMI_BASELINE_PACKAGE = 'path/to/verified-b0-payload'
python -m unittest discover -s research/geometric_ranker_20261208 -p 'test_m5_*.py' -v
```

These are Python deployment tests; they are not a claim that the Rust engine's
test suite was run or that this notebook uses a live GIGI engine.

The next run additionally exports `m5-score-audit.npz`: ordered query IDs,
candidate offsets, pool IDs, canonical candidate identities, B0 scores and raw
two-column transport distances. These are inference artifacts, not query answer
labels. They permit candidate-aligned numerical comparisons instead of inferring
the size of a discrepancy from CSV order alone.

The Windows replay reuses all 400 checksum-pinned M5 score arrays and rebuilds B0
before applying the new export policy. It is **not** a fresh Windows M5 inference
run. Kaggle recomputes the complete pipeline. Model and scientific source hashes
remain unchanged; only the two deployment modules change in the bundle.

No labels or remaining sealed validation measurements are needed. The policy was
fixed before looking at a new Kaggle score. Private-run verification and an
actual competition submission remain separate steps.

## Second private run: passed

Kaggle notebook version 2 completed on 10 December 2026. The automatic verifier
downloaded its outputs and passed the predeclared comparison. See
[`m5-kaggle-v2-verification.json`](m5-kaggle-v2-verification.json).

- All three variant CSVs match their Windows references byte-for-byte, including
  the root `submission.csv`, which is M5. All 400 molecules are covered.
- Pool IDs, canonical candidate identities, query IDs and offsets match exactly
  for 57,962 candidate entries. Nine queries use the declared B0 fallback.
- The maximum raw transport-distance difference is 7.994e-15, below the fixed
  1e-12 absolute comparison tolerance. Raw B0 scores differ by up to 1.0431e-4;
  their exported rankings nevertheless match exactly. We claim CSV parity,
  not bit-identical internal floating-point computation.
- Kaggle's inference/export runtime is 2,211.3 seconds (36 minutes 51 seconds),
  excluding notebook setup. Windows reused its checksum-pinned M5 arrays and
  rebuilt B0; its replay timing is not fresh M5 inference timing.
- The remaining sealed validation data were not opened. No competition
  submission or new leaderboard score is implied by this preflight pass.
