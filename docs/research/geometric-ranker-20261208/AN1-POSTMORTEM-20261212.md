# AN1: a conditional development gate was not a prediction of leaderboard gain

Bee Rosa Davis · 12 December 2026

AN1 passed the corrected registration and then scored **0.282**, below B0's **0.295**. Both statements are true. The implementation checks established that the registered procedure ran consistently. The gate made a much narrower claim than the one I wanted from the submission: a positive point estimate under an assumed mixture of missing and listed answers, with development effects assumed to carry over. Neither that mixture nor that transfer was established.

This note uses only frozen, already-open Tier 0 results, the submitted notebook's code and aggregate Kaggle receipts. There is no new encoder inference, molecule generation, model scoring, fitting, submission or sealed-holdout access. The calculations below are explicitly post-hoc; they do not amend the registered verdict.

## 1. What the gate actually tested

Let f be the fraction of evaluated hidden queries whose correct identity is absent from B0's list. Let a be the expected improvement on those queries and d the expected change when the identity is already listed. Then the mean effect is

```text
Delta = f * a + (1 - f) * d.
```

The corrected proxy measured a = 0.0548457143 and d = -0.0347057018. Substituting these numbers gives a positive point estimate only when **f > 0.38755**. [Registration rule 3](REGISTRATION-ANALOG-AN1.md) checked a > |d|, which amounts to testing this point estimate at f = 0.5. It did not estimate f, require a confidence bound above zero, or establish that naturally missing molecules behave like artificially removed proxy truths. The implementation follows that rule at `an1_corrected.py:168–194`.

I calculated a new, explicitly exploratory interval from the saved per-query pairs: 10,000 paired query bootstrap draws, seed 20261212. This preserves the dependence between the two counterfactual arms. It does not replace either registered interval.

| Assumed missing fraction f | Proxy-implied mean change | Paired 95% interval |
|---:|---:|---:|
| 0 | -0.03471 | [-0.05318, -0.01783] |
| 0.25 | -0.01232 | [-0.02689, 0.00143] |
| 0.50 | +0.01007 | [-0.00458, 0.02544] |
| 0.75 | +0.03246 | [0.01440, 0.05281] |

Even at the assumed half-missing mixture, the evidence did not confidently establish a positive effect. These are intervals conditional on this proxy and the chosen f, not prediction intervals for Kaggle. The numerical similarity between the f = 0.25 row and the observed -0.013 is not an estimate of hidden catalog coverage.

The earlier argument from B0's score gap was underidentified:

```text
B0 hidden MRR = (1 - f) * hidden MRR conditional on truth being listed.
```

The public score 0.295 supplies one number for two unknowns. Substituting the proxy's 0.555 for hidden conditional ranking quality suggests about 47% missing, but that substitution is itself an unverified transfer assumption. Harder listed queries can lower the score too. The original note saying the gap was consistent with half missing was not evidence that half were missing.

## 2. The saved rankings show a concrete dilution mechanism

In the truth-present proxy arm, 50 queries worsened and 11 improved. New candidates ranked above the truth in **53/250** queries and took first place in **22/250**. The mean top-25 list contained **8.668 generated identities**. All of these additions are incorrect identities in this arm because the truth is already listed and generation excludes listed identities.

I decomposed the saved ranking without rescoring a model. For each query, remove generated candidates from the saved union order while retaining the relative order of original candidates. The following telescoping identity is exact:

```text
RR(union) - RR(original B0)
  = [RR(union restricted to original candidates) - RR(original B0)]
  + [RR(union) - RR(union restricted to original candidates)].
```

| Saved-order component | Mean MRR contribution |
|---|---:|
| Reordering among original candidates | +0.00364254 |
| Inserting generated competitors | -0.03834825 |
| Total | -0.03470570 |

This is descriptive accounting, not an alternative ranker or a causal intervention. It shows that insertion pressure is the dominant observed proxy cost. Truth-at-rank-one fell from 95 to 88; truth-in-top-25 fell from 241 to 238.

"B0 unchanged" means unchanged scoring code and learned parameters, not unchanged candidate scores. The verified B0 payload standardizes each feature over the current candidate list (`inference_adapter.py:250–259`) and divides the baseline offset by that list's fingerprint-score spread. Appending candidates changes these scales. With fixed ensemble weights alpha and beta, a pairwise score difference has the form

```text
s(c) - s(t) = sum_j alpha_j * (x_cj - x_tj) / sigma_j(C)
              + beta * (x_c,merged - x_t,merged) / sigma_merged(C).
```

Candidate-list means cancel in this difference, but feature-specific spreads need not. Original candidates changed relative order in **214/250** queries; the truth's rank among original candidates changed in **29/250**. The positive reordering term above means this was not the dominant negative term here. It is still a real coupling that a future expansion design must explicitly account for. The B0 payload is hash-bound by the [build receipt](../../../research/geometric_ranker_20261208/an1-corrected-notebook-build.json); the shared mini-pool path is `an1_core.py:128` onward.

## 3. Artificial removal is a limited coverage test

Generation recovered **25/250** truths. Of those, 24 reached the top 25; mean reciprocal rank conditional on successful generation was **0.54846**. But **15 of the 25** had already been B0's top choice before their artificial removal. The counterfactual is useful for testing recovery mechanics; it is not a representative sample of naturally missing, potentially less familiar chemistry.

The exact generator did not recover the truth for 225 queries. Meanwhile, it supplied thousands of competitors. The relevant design problem is selective coverage: recovering useful missing identities without creating a larger ranking cost elsewhere. Generation recall alone cannot answer that question.

The saved product mix is also uneven: hydroxylation supplied **6,087 of 8,476** truth-present products (71.8%), while accounting for 3 of the 25 truth recoveries in the separate removal arm. Methylation and reduction each accounted for seven recoveries. These descriptive counts involve different arms and are not per-operation causal precision estimates. They do not authorize retuning the operations after the fact. They show why a cap of 50 is not a guarantee of balanced evidence.

## 4. Deployment added more competitors; its logs cannot identify their correctness

| Quantity | Tier 0 truth-present proxy | Kaggle inference output |
|---|---:|---:|
| Queries | 250 | 400 |
| Generated products | 8,476 | 18,916 |
| Mean products/query | 33.904 | 47.29 |
| Median products/query | 48.5 | 50 |

The hidden-input run generated about **39% more products per query**. On the proxy, 123 queries reached the cap and 19 produced none. The Kaggle audit contains only total and median counts, so it does not support an exact cap-hit distribution or per-query analysis. Its 400 outputs are also not evidence that all 400 contributed to the public score.

More additions make dilution plausible, but do not prove the cause of the leaderboard loss. There are no hidden labels or saved full per-query score/evidence arrays in that audit. It does not report generated-truth recall, operation-specific hidden gains, polarity-exclusion counts, or a matched no-analog GPU control. The original B0 used CPU float32 and AN1 used GPU float16; that difference remains an unresolved attribution limit. The exact cached-input parity check cannot settle fresh-inference device effects.

The earlier [A3 expansion](TIER-A-A3-RESULTS.md) also lost leaderboard score, 0.280 versus 0.295. Together these results do not support indiscriminate expansion with this frozen ranker. They do not establish that missing hidden truths cannot be found in a catalog: additions can recover some truths and still lose more through dilution.

## 5. What I would change before authorizing another experiment

1. Keep B0 final and close AN1 as the registered negative probe. Passing development controls was not a leaderboard win.
2. Require a defensible target missingness range and a justified proxy for naturally missing molecules. Do not estimate missingness from a score gap without separately estimating conditional ranking quality.
3. Register uncertainty for the net tradeoff, using paired query intervals and an explicit transport limitation. A positive point estimate at one guessed mixture is too weak to call likely improvement.
4. Make candidate admission and list-dependent score normalization explicit design choices. More reaction enumeration is not the first justified change; the saved evidence points to controlling harmful competitors and measuring incremental coverage.
5. In any later authorized probe, preserve matched-device no-addition scores and label-free per-query provenance, product counts, exclusions and full candidate scores privately. Those receipts would distinguish implementation drift, displacement and device effects without opening the reserved holdout.

There is no evidence here that undoing the amendment, changing search methods or widening the 50-product cap would recover the lost score. The audit establishes a weak transfer assumption and a measured dilution mechanism on the proxy. It cannot uniquely identify the hidden-set cause.

## Reproduce this audit from existing artifacts

[Read-only audit script](../../../research/geometric_ranker_20261208/an1_saved_result_audit.py) and [aggregate receipt](../../../research/geometric_ranker_20261208/an1-saved-result-audit-20261212.json). The script checks every frozen result hash and the pinned Tier 0 list and B0 cache hashes. It imports no model, generator or ranking implementation and reads no spectra or reserved data. The only new numerical calculation is arithmetic and resampling of saved results.

```text
python an1_saved_result_audit.py --run <private corrected-run1> --package <private Tier 0 package> --out <new aggregate-audit.json>
```

The original registration, corrected gate, parity, failed early runs and Kaggle receipt remain unchanged. No private identities or per-query outputs accompany this note.
