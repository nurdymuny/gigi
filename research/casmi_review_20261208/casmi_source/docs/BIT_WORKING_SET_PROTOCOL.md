# Working-set comparison details, frozen before its first fit

This supplements BIT_LEVEL_PROTOCOL.md without changing the dense development
gate. Both remain development studies on the same old 1280 molecules. The fresh
reservation remains sealed. Run this controlled comparison even if the dense
gate is negative, but do not proceed to fresh encoder inference or test scoring
without demonstrated development headroom and a separately frozen final plan.

All methods share each fold's screen: 64 highest training-only, label-free
within-query variances, or 64 variable bits ordered by seeded SHA-256. No
marginal-gain or target-correlation screening. The screen is not asserted to be
universally neutral; the two rules expose sensitivity. After screening, remove
columns with zero training pair norm for every working-set method. Do not drop
correlated columns to conceal backward refusal. Record the exact bit IDs.

Each outer training fold has its own inner 20% split (same IDs as the dense
gate). Compute screens and native supports independently on inner training and
full outer training. For each sparse method tune budgets 1,2,4 and penalties
0.001,0.01,0.1,1 by inner MRR; ties prefer smaller budget, then larger penalty.
Recompute that method's native support on full training at the chosen budget
and fit the chosen listwise penalty. Scores are always baseline plus correction.

Methods are forward, forward_swap, backward, hybrid and v2. Verify every native
support, least-squares loss, coefficient and backward status against the pinned
Python reference. Backward-only refusal is reported; its prediction explicitly
falls back to the baseline, retaining all evaluation molecules. V2's documented
forward fallback remains active. Report refusal rates, not just aggregate MRR.

Dense working-set references: full-working-set listwise L2 correction with the
same four penalties; pairwise ridge alpha [0.01,0.1,1,10]; pairwise elastic net
alpha [0.00001,0.0001,0.001,0.01], l1_ratio .5, max_iter 50000, tol 1e-8, no
intercept. Pairwise models use exactly the same normalized columns and residual
targets as native geometry. Ridge uses sum-of-squares. Elastic net uses mean
square loss: multiply the compact QR problem by sqrt(compact_rows/source_rows)
so its regularization has the original, not compressed, row-count convention.
Disclose their different training objective. Report the full-bit dense gate as
a further accuracy reference; it has access to more columns.

Fold-specific tuning and every out-of-fold reciprocal rank are archived. Pair
the same test molecules. Sparse comparisons are at equal available budget grids;
also retain all per-budget native support diagnostics. No selected method is
called the winner of a fresh test. This working-set implementation is a bounded
subset experiment, not a claim of globally searching 10226 bits.
