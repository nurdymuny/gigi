# Independent ranking teardown and numerical rebuild — 2026-12-08

G/V equality is real at the **truth-rank** level, not at the score-vector or full-ranking level. Across all 1,280 opened development queries and 165,444 candidate entries, G/V produce different candidate scores on 929 queries, change the full candidate order on 393 queries, and change 3,135 candidate positions. They change **zero truth/candidate pair orderings, zero true ranks, and zero reciprocal ranks**. Thus their equal MRR is not a stale-cache illusion, ignored scalar column, zero head coefficient, tie-breaking artifact, or a coincidence caused solely by the top-25 cutoff.

The independent rebuild exactly reproduces the SHA256 of **all 120 saved score vectors** (90 inner fits and 30 outer fits), independently verifies all 30 inner selections, and refits all 30 outer models from zero without using a production objective, gradient, fitting, scoring, ranking, or metric function. All independent refits give the same truth ranks and RR as the saved heads. This establishes what the active `full-v4` / `ranking-v4` pipeline actually computes; it does not establish that its one-scalar structural representation is adequate or that the development result generalizes.

## Scope, independence, reproduction

Only the 1,280 already-opened development queries were loaded. The established `rank.load_inputs` admission/data loader was reused to enforce the original source, bank, identity and reservation hashes. The audit then independently read all 1,280 scalar NPZ files and checked every raw scalar, whole-query availability mask, added feature column, common38 block and candidate count against the admitted matrices. Fresh measurements were not accessed. The existing holdout identity reservation was read by admission to check exclusion; this is not a measurement read.

The reference implementations are in [ranking_reference.py](C:/Users/nurdm/OneDrive/Documents/gigi/research/casmi_pipeline_audit_20261208/ranking_reference.py): independent [metric and full rankings at line 47](C:/Users/nurdm/OneDrive/Documents/gigi/research/casmi_pipeline_audit_20261208/ranking_reference.py:47), [baseline offsets at line 56](C:/Users/nurdm/OneDrive/Documents/gigi/research/casmi_pipeline_audit_20261208/ranking_reference.py:56), [transforms at line 72](C:/Users/nurdm/OneDrive/Documents/gigi/research/casmi_pipeline_audit_20261208/ranking_reference.py:72), [prediction at line 83](C:/Users/nurdm/OneDrive/Documents/gigi/research/casmi_pipeline_audit_20261208/ranking_reference.py:83), and [objective/derivatives/refitting at line 94](C:/Users/nurdm/OneDrive/Documents/gigi/research/casmi_pipeline_audit_20261208/ranking_reference.py:94). These functions are importable. Running the script executes the complete audit and writes only `ranking_` artifacts in this audit directory:

```powershell
& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe' -B 'C:/Users/nurdm/OneDrive/Documents/gigi/research/casmi_pipeline_audit_20261208/ranking_reference.py'
```

Production scoring is called **only** in the separately labelled planted wiring controls, never to generate reference replays/refits/metrics. Mutation controls execute modified function-source copies in memory; they do not modify frozen files. No model is tuned on external answers, no penalty grid is extended, and no new winning method is claimed.

## Exact computation and possible short circuits

1. **Input bottleneck is explicit.** [rank.py:173](C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_joint_ranking_20261207/rank.py:173) chooses `old['milp_rich']` as the identical 38-column base for every active method. Greedy/Voracity/MILP differ only in one added scalar. The ranker never receives their complete optimized assignments as separate structured objects. The raw structural differences therefore have to survive this scalar projection before the head can use them.
2. **Whole-query masking.** [rank.py:73](C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_joint_ranking_20261207/rank.py:73) and [rank.py:81](C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_joint_ranking_20261207/rank.py:81) require original evidence, positive actual cross-spectrum pairs, and certification of every candidate. The scalar is zero for all candidates when this mask fails. There are 741 scalar-available queries, 199 original-evidence queries whose joint scalar is masked, and 340 queries with no original evidence and exact baseline fallback.
3. **Within-query centering and training-only scaling.** [shared ranking.py:93](C:/Users/nurdm/OneDrive/Documents/gigi/research/candidate_evidence_fingerprint_20261207/ranking.py:93) subtracts each query's candidate mean, zeros original-unavailable rows, and divides by the root mean of per-query candidate mean squares over available training queries, floored at `1e-6`. Query constants cannot alter candidate ranks. Scale statistics include available nonempty training queries even if they lack a usable truth; fitted likelihood terms require more than one candidate and truth presence. The audit independently reproduces this distinction and every saved scale exactly.
4. **Offsets are fixed strong-baseline predictions with cross-fitting provenance.** [run_fragment_f2.py:28](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/scripts/run_fragment_f2.py:28) reconstructs each offset as `beta * pretrained_score + base8 @ (coefficients / scale)`. The audit independently reconstructs all 10 inner/outer offset vectors, checks unique and complete prediction coverage, checks fit/prediction disjointness and allowed training roles, and reproduces the stored baseline RR. It does not refit the upstream baseline models.
5. **Head fit uses all columns.** [shared ranking.py:108](C:/Users/nurdm/OneDrive/Documents/gigi/research/candidate_evidence_fingerprint_20261207/ranking.py:108) builds a fresh `RankProblem` per trial and fits `range(x.shape[1])`. Its objective is average query-level negative log softmax likelihood plus `lambda/2 * ||theta||²`, not MRR. [rank_certified.py:19](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/rank_certified.py:19) computes the stable loss, gradient and Hessian. [rank_voracity.py:42](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/rank_voracity.py:42) initializes a new per-problem cache, so its support cache does not substitute one method's arrays for another's.
6. **Selection does not zero the active models.** [rank.py:68](C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_joint_ranking_20261207/rank.py:68) selects inner MRR, preferring zero B0 on ties, then stronger penalty. All 30 selected outer models are nonzero. G and V both select penalties `[0.1, 0.1, 0.1, 1.0, 0.1]`. Their inner outcomes need not be identical: fold 1 at penalty 0.1 gives G inner MRR `0.8815410199556539` and V `0.8807280118255727`; both still select 0.1.
7. **Checkpoint reuse is explicit and bounded.** [rank.py:225](C:/Users/nurdm/OneDrive/Documents/gigi/research/layered_joint_ranking_20261207/rank.py:225) reuses frozen outer heads instead of refitting on every invocation, but checks the freeze, partition and baseline, then replays each saved score vector and rank. Independently recreating all 120 saved score hashes and refitting all 30 outer heads rules out stale-method substitution for these artifacts.
8. **Metric uses full sorting, then clips RR.** [bit_fit.py:21](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/bit_fit.py:21) fully sorts candidates but only searches the top 25 for truth. [ranking.py:93](C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/casmi/ranking.py:93) breaks exact score ties lexically by candidate key. The independent evaluator uses NumPy lexsort and records untruncated truth rank and whole candidate permutation before computing RR@25. G/V have **no exact score ties** anywhere. Their 15 truths below rank25 remain at exactly the same ranks; 14 truths are absent from the candidate universe. Those are metric/candidate-universe limitations, but they do not explain away the G/V equality.

## Measured propagation from raw scalars to ranks

| Stage | Executed result |
|---|---:|
| Raw G/V scalar-different candidate entries | 23,454 / 165,444 |
| Queries with a raw G/V scalar difference | 740 / 1,280 |
| Raw-different queries eliminated by whole-query masking | 69 |
| Queries with masked G/V scalar differences | 671 |
| Queries with centered scalar differences | 669 |
| Maximum raw scalar difference | 0.15831814706673542 |
| Queries with different final G/V scores | 929 |
| Queries with different full candidate order | 393 |
| Candidate positions changed | 3,135 |
| Queries with different top25 ordering | 83 |
| Queries with different top1 / truth rank / RR | 0 / 0 / 0 |
| Actual truth-versus-candidate pair crossings | 0 |

The two additional centered-away differences are singleton queries 531 and 1115. There is no widespread cancellation of a discriminative scalar by centering. All 11 original-available queries with identical final G/V scores are singletons. The other 340 identical-score queries are exact original-unavailable B0 fallbacks.

Global refitting explains why 929 score vectors differ even though only 669 queries retain direct centered scalar differences. G and V learn different common38 coefficients, so they also change scores on queries with equal/masked scalars. Per-candidate decomposition into common38 contribution plus added-scalar contribution reconstructs total G/V score differences with maximum error `2.1649348980190553e-14`.

| Fold | Penalty G/V | G scalar coefficient | V scalar coefficient | G scalar scale | V scalar scale | Full rankings changed |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0.1 | 0.0764734114 | 0.0814126143 | 0.1342126646 | 0.1355088760 | 78 |
| 1 | 0.1 | 0.0550046249 | 0.0607270512 | 0.1389870316 | 0.1403481459 | 86 |
| 2 | 0.1 | 0.0754626415 | 0.0758974421 | 0.1367928547 | 0.1380197392 | 72 |
| 3 | 1.0 | 0.0379468024 | 0.0391904741 | 0.1368282069 | 0.1381242803 | 57 |
| 4 | 0.1 | 0.0460605857 | 0.0534015902 | 0.1360205488 | 0.1373221277 | 100 |

The added feature is never zero-weighted. In each G/V head, the only exactly zero coefficients are columns 36 and 37: `known_energy_fraction` and `slope_used_fraction`, query-level disclosure fractions whose candidate differences cancel by design. [features.py:137](C:/Users/nurdm/OneDrive/Documents/gigi/research/fragment_f3_20261207/features.py:137) explicitly documents that behavior.

Across queries, the median maximum absolute final score change is `0.0058227471`, its 90th percentile is `0.0199209943`, and its maximum is `0.0701341252`. The maximum scalar-contribution difference is `0.0845338060`; common38 refitting can partially offset it. These are score-space effects, not improvements in true rank.

G and V both have MRR@25 **0.8640695632492508** and untruncated MRR **0.8643460230565132**, with 1,015 top1 queries. The common38 baseline has MRR@25 `0.8649019665230602`; MILP joint has `0.8657743623563936`. The current data therefore show active computation, changed nontruth rankings, and no G→V truth-order improvement.

## Five query walkthroughs

Complete per-query records are in [ranking_all1280.json](ranking_all1280.json), selected walkthroughs in [ranking_walkthroughs.json](ranking_walkthroughs.json), and candidate-level raw/masked/centered/scaled/contribution/baseline/final-score rows in [ranking_trace_candidates.json](ranking_trace_candidates.json).

1. **Largest raw difference: query 1048, `VMNXCOURLDFYRC`, 231 candidates.** Raw maximum G/V difference `0.1583181471` survives masking and becomes centered `0.1570977286`, scaled `1.1115005513`. The scalar contribution changes by at most `0.0845338060`; common38 contribution changes by at most `0.0201783120`; final maximum score change is `0.0643862966`. Eleven candidate positions change. Truth stays rank1 because its smallest G score margin is `3.2990653146`, versus maximum truth-margin perturbation `0.0518067512`. Along the actual G→V score direction, the first truth crossing would require multiplying the entire perturbation by **92.4086**. This is a large raw structural score change landing far from the answer boundary.
2. **Many changed ranks, same answer: query 1143, `XHOZDWKMEHVJHA`, 475 candidates.** Raw maximum scalar difference `0.0480644325` becomes centered `0.0461143327` and scaled `0.3070057354`. Final maximum score change is `0.0268835433`; **63 candidate positions and the top25 ordering change**. Truth remains rank1. Its nearest margin is `4.9182936457`, and maximum truth-margin perturbation is `0.0271814715`. Actual-direction multiplier to a truth crossing is **1562.5188**. This directly disproves “same MRR means same rankings.”
3. **RR@25 clipping exists but is not the G/V cause: query 484, `JTSKIMMXAAHGJK`, 224 candidates.** Pair count is zero, so both added scalars are zero. Different refitted common38 coefficients still change scores by up to `0.0188749144` and move 17 candidate positions. Truth remains **rank41 in both**; both RR@25 are 0. The nearest absolute truth margin is `0.0118147578`, but the changes are not directed across it: the first actual-direction crossing needs multiplier **7.5496**. This illustrates why comparing only maximum perturbation with minimum margin is sufficient when the bound is small, but not necessary for unchanged rank.
4. **Whole-query mask suppresses existing differences: query 418, `INSRHGMSGJDIKW`, 555 candidates.** It has 28 cross-spectrum pairs and 147 raw-different candidate scalars, with maximum difference `0.0976761324`, but fails the whole-query joint-availability condition. All added scalars are zeroed; raw structural differences cannot directly reach ranking. Common38 refitting alone changes scores by `0.0133979364`, moving 44 candidate positions; truth remains rank1 with nearest margin `4.1331735313`. This is a real coverage bottleneck rather than an unobserved missing-column bug.
5. **Nearest observed answer boundary: query 1153, `XNMDDEKYXHIICS`, 242 candidates.** Raw scalar difference reaches `0.0502706463`; final score difference reaches `0.0245603770`. Eight nontruth positions change, but truth stays rank2 with RR0.5. The nearest absolute G truth margin is only `0.0025125623`. Accounting for the direction of every candidate's perturbation, the first truth crossing needs multiplier **1.6288358216** of the observed G→V difference. This is the smallest finite multiplier over the whole cohort, so at the actual multiplier1 **no truth boundary is crossed**. This is a posthoc sensitivity calculation, not a model selection or claimed improvement.

The separate largest final-score perturbation is query652: maximum `0.0701341252`, truth rank1 in both, nearest G truth margin `1.7218587408`, and first actual-direction crossing multiplier `125.0710`. Its entire candidate ordering remains the same.

## Independent optimizer and derivative evidence

The rebuilt reference objective computes query softmax probabilities directly from the saved offset and centered/scaled design matrix, with an independently expressed residual gradient and covariance Hessian. It starts every outer fit from a new zero coefficient vector, runs SciPy optimization, then independently applies Newton refinement. It never reads fitted coefficients as an initialization.

| Check | Result |
|---|---:|
| Independently replayed saved vectors with exact byte hashes | 120 / 120 |
| Independently checked inner choices | 30 / 30 |
| Independently refitted selected outer heads | 30 / 30 |
| Refitted heads with identical truth rank/RR | 30 / 30 |
| Maximum saved-head reference stationarity gap | 1.5568486893e-11 |
| Required frozen stationarity gap | 1e-10 |
| Maximum independent refit gradient norm | 8.6951364257e-16 |
| Maximum saved-vs-refit coefficient difference | 1.8610594320e-6 |
| Maximum saved-vs-refit external score difference | 3.4603153654e-5 |
| Maximum objective difference | 1.1256551247e-12 |
| Maximum objective directional finite-difference error | 9.5888696289e-12 |
| Maximum Hessian-vector finite-difference error | 6.2156009506e-11 |

Finite differences cover the last coordinate and three deterministic random directions at perturbed nonstationary coefficients for representative common38/G/V outer fits. The saved optimum's stationarity test is checked independently for all 120 models.

The tighter refit changes near-equal **nontruth** ordering in 14 query/model instances across 11 of the 30 fits. None is a G/V fit, and no true rank or RR changes. Thus numerical tolerances matter for exact ordering of some very close distractors; it would be incorrect to claim all 30 refits reproduce every candidate permutation bit-for-bit. The **saved-head replay**, by contrast, reproduces every score byte exactly.

## Planted wiring and source-removal controls

On real query724 (`OORZHQCEPKXDLE`, 24 candidates), using its actual saved baseline, actual Voracity matrix, and saved fold0 head, the true candidate initially ranks2. Adding `47.3900982915` to its raw scalar makes it rank1. The expected score shift is derived in closed form: for an injection `d`, the targeted centered feature rises by `d*(1-1/n)` and every other candidate falls by `d/n`; multiply by the saved coefficient/scale. The measured full score vector matches that expectation within `3.5527136788e-15`.

Five isolated in-memory source-removal mutants are killed: remove added scalar, remove entire correction, remove centering, remove scaling, remove scalar append. The first two prevent the planted truth promotion. Centering/scaling mutants are rejected by exact expected score behavior even where the intentionally very large injection still promotes truth; the gate does not mistake a rank flip alone for proof of correct arithmetic. A masked injection is independently verified to remain zero, and original-unavailable input is independently verified to return the exact saved baseline. See [ranking_injection_controls.json](ranking_injection_controls.json).

## Findings versus limits

**No ranking-stage correctness defect was found in the active frozen artifacts.** There is positive evidence against same-array substitution, persistent cross-method cache reuse, ignored added columns, zero scalar coefficients, wrong offsets, wrong training scaling, wrong objective derivatives, misapplied saved heads, wrong inner selections, score ties, and RR-only cancellation. This conclusion is local to the admitted active bank and saved heads.

**Design limitations are real:** structure is compressed to one scalar atop a shared MILP common38; 539 queries have no usable joint scalar; all-candidate certification can remove partial usable structural differences; regularized listwise fitting optimizes likelihood instead of RR; a strong offset leaves many answers far from rank boundaries; 14 truths are absent and 15 sit below25; MRR hides nontruth reordering; and the cohort has been repeatedly opened. These findings do not establish upstream graph construction or solver validity, which require the other audit workstreams.

The rebuilt reference is a reproducible alternative execution path and a diagnostic basis for an explicit future redesign. It is not a tuned replacement product model or fresh confirmation result.

## Evidence and source hashes

All per-model arrays, choices, objectives, gradients and refits are retained in `ranking_coefficients.json`, `ranking_choices.json`, `ranking_replays.json`, and `ranking_refits.json`. `ranking_score_order_hashes.json` retains per-query G/V score and whole-order hashes. `ranking_offset_checks.json` records all independently reconstructed offset stages. `ranking_run.log` is the actual successful execution log. Frozen inputs were read only.

Full source/artifact hashes are in [ranking_source_hashes.json](ranking_source_hashes.json). Principal SHA256 values:

| Artifact | SHA256 |
|---|---|
| Active `rank.py` | `c8da7fb955975f7bc4aa69f0cd7a230272b507c705ef918ffde5f31112826725` |
| Shared numerical `ranking.py` | `784c529d2f088d8fac950ec53af4250c6c0286338bb3df75455fefdf9f0deaa1` |
| `rank_certified.py` | `cfdd7bdf06899e0f5da266ae87eba9b47c6b1d1818d80177ecfef781568e945d` |
| Active bank census | `ba2f422df4a91bf990e972b3bf1e5636fd11ae24260a936302427326581b2b2a` |
| Active feature freeze | `7bd1f1968a30f4b0cf4efd6be3689347b93853ad1763382ec295e5cbf4d2edb5` |
| Active ranking freeze | `4df55af25ccf3dd2fc02ce0543afed3131ad5df405ca125d1fc13f7e7da26851` |
| Sealed reservation (identity metadata only) | `a875859bb5aaadf5faf83e010f159fcbe48d073543da75d5a7d36bc39ef34e9d` |
| Independent `ranking_reference.py` | `69800df307a1471463e6b9e7fb95311081c21de092d882aa15d1d0f806b389e1` |
