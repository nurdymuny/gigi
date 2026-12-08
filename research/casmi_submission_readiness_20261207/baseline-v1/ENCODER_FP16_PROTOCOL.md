# Fixed FP16 portability diagnostic

Bee Rosa Davis — 7 December 2026

After declaring the baseline head ensemble, and independently of ranking
outcomes, compare forced `torch.float16` inference with the existing BF16 cache
on exactly the first 64 global prepared development views. Keep the same frozen
checkpoint, preprocessing, seed, batch size 16 and GPU. This probes a numerical
difference expected when Kaggle's T4 uses FP16; a local GPU is not a T4 hardware
test and does not replace the actual Kaggle runtime check.

Report maximum and RMS logit/element-output differences, nonfinite counts, and
candidate-score, full-order, top-25 and top-1 differences for every complete
query within those 64 views. Do not compare true-answer accuracy, retune the
heads, choose a different subset, or change the deployment model from these
outcomes. Partial queries at the end of the view slice are excluded from the
query-level comparison, not completed with cached views.

The original BF16 cache-parity gate remains unchanged. This additional result
is a diagnostic, not a claim of cross-device exact equivalence. It reads only
already opened spectra, pinned public assets and saved baseline coefficients.
It does not open the fresh local holdout or competition inference data.
