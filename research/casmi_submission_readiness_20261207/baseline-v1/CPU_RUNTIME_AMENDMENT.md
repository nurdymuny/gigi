# CPU runtime fallback — 7 December 2026

Kaggle's corrected GPU synthetic preflight (version 3) remained queued while
the complete local development replay finished. The first attempt (version 2)
had properly refused a Python ABI mismatch before reading competition spectra;
the same RDKit version now has verified 3.12 and 3.13 wheels.

Use a CPU synthetic preflight to measure the actual offline Linux environment.
The existing frozen encoder supports CPU FP32 without changing weights, views,
candidate policy or ranking heads. A local fabricated canary with 160 masked
peak slots took 3.766 seconds for 48 views on four CPU threads. That supports
trying CPU; it is not a whole-pipeline time guarantee for Kaggle's hardware.

If that preflight succeeds and measured runtime remains feasible, the first
baseline submission may use CPU. This choice is based on availability and
runtime before any official ranking feedback. It is not selection by accuracy.
The baseline and subsequent augmented comparison must use the same deployed
encoder precision and candidate pipeline.

CPU FP32, local GPU BF16 and T4 FP16 are not numerically identical. The local
synthetic CPU/BF16 comparison has maximum logit difference 0.0471. The separate
fixed 64-view FP16 development diagnostic changed three of seven complete-query
top-25 orderings. No true-answer accuracy was evaluated in that diagnostic.
Do not claim byte-identical predictions across devices or silently reuse the
published development score as a CPU deployment score. Record the actual runtime
and compare synthetic arrays in the same precision across Windows and Linux.

The complete local gate remains intact: all 1,275 nonempty development queries
reproduce archived candidates, raw/normalized features, offsets and held-out
scores byte-for-byte with the original cache. The original BF16 encoder check
on the first 64 views also matches exactly. Fresh local holdout stays sealed.
