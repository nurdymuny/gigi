# Registration: G+N decision fusion for the CASMI submission

Bee Rosa Davis · 10 December 2026 · **Registered before any fusion code is written, and before the M5 v2 public
score (submission 59666035) is known.** This implements §5 of
[`voracity-geometric-evidence-fusion-2026-12-10.md`](../voracity-geometric-evidence-fusion-2026-12-10.md) for two
channels:
- **G**, the geometry: M5 distances;
- **N**, neural recognition: B0 scores.

## The channels and the shared candidates

- **Candidates.** Both channels score the same candidate list: B0's 10-ppm catalogue lists, canonically
  de-duplicated. On development, these are the frozen `groups.json` lists, which C1 reproduced exactly.
- **G.** $D_G(q,c)$, the M5 exact-transport distance; smaller is better.
  - On development: the confirmation pipeline's replay scores with the five H3 fold models (C3).
  - On Kaggle: the confirmation model.
- **N.** $s_N(q,c)$, the frozen five-head B0 score; larger is better.
  - On development: each query's held-out fold head, as in `verify_development.py`.
  - On Kaggle: the equal-weight ensemble.
- **Availability.** G is unavailable for a query with no usable [M+H]+/[M−H]− spectrum. That query then uses N alone,
  as the current M5 fallback does. N is available whenever there are candidates.

## Calibration

Each channel becomes a distribution over the query's candidates:
$$p_G(c\mid q)\propto\exp[-D_G(q,c)/T_G],\qquad p_N(c\mid q)\propto\exp[s_N(q,c)/T_N].$$

- $T_G$ and $T_N$ minimise the negative log-likelihood of the true candidate. That is temperature scaling, one scalar
  per channel.
- On development they are fitted **inside the folds**: for each outer fold, on the other four folds' queries whose
  truth is among the candidates.
- For the submission, they are fitted once on all development queries and then frozen.

## The mixture, and how its weight is fixed

$$p_{\rm mix}(c\mid q)=w_G\,p_G(c\mid q)+(1-w_G)\,p_N(c\mid q),$$

ranked by $p_{\rm mix}$, descending. Ties are broken by $s_N$, then by canonical identity.

**The weight rule, fixed now.** Development data are drawn from the training distribution, where N scores 0.855 and
hides its 0.295 on hidden molecules, so development cannot set the weight honestly. The weight comes instead from
each channel's single public score, read once:
$$w_G=\frac{r_G}{r_G+r_N},\qquad r_N=0.295\ \text{(B0, 59522055)},\quad r_G=\text{the M5 v2 public score (59666035)}.$$

- This uses the public leaderboard once per channel, as an estimate of hidden reliability. It is disclosed as such.
- No further submission result changes $w_G$, $T_G$ or $T_N$.
- If the M5 score is unavailable by 23:00 UTC on 12 December, $w_G=0.5$.

## What is computed on development (reported, not gated)

Each item is computed with the in-fold temperatures, by outer fold and pooled:
- **Single channels.** MRR@25 for N alone ($w_G=0$) and G alone ($w_G=1$).
- **The mixture,** at $w_G\in\{0.1,0.2,\dots,0.9\}$. This is descriptive only; development is not used to choose
  $w_G$.
- **Transition tables** of the true rank, N alone against the mixture, at the registered $w_G$ once it is known.
- **The paired query bootstrap** (10,000 resamples, seed 20261210) of the difference from N alone, at the registered
  $w_G$.

## Controls, which must pass before the variant is submitted

- **X1, G removed.** At $w_G=0$ the ranking equals B0's, query by query.
- **X2, N removed.** At $w_G=1$ the ranking equals M5's, query by query, wherever G is available.
- **X3, a duplicated channel.** Mixing G with an identical copy of G, at any weight, equals G alone.
- **X4, availability.** Queries without G use N alone, and are counted.
- **X5, calibration sanity.** Each fitted temperature is finite and positive. In-fold calibration lowers the
  held-out negative log-likelihood against $T=1$ for each channel. A failure is reported, but does not block.
- **X6, Kaggle parity.** On the 400 public-demo molecules, the notebook's fusion ranking equals an offline
  recomputation from the exported raw scores.

## What it does not claim

- No expected leaderboard gain. Development favours N for reasons that do not transfer, and the weight rule is a
  stated choice, not an estimate of the optimum.
- The fused system is a **hybrid**, not geometry-first. G's contribution is reported by removal (X1), as the note
  requires.
- The sealed 2,048-molecule validation set stays closed.

## Implementation amendment and audit — 10 December 2026

The [endpoint and calibration audit](GN-FUSION-AUDIT.md) corrects the endpoint
tie policy to recover B0 and M5 exactly, with executed mechanism-removal tests.
The original registration and development numbers above are preserved. The
audit establishes that calibration of single-head scores does not validate the
deployed five-head ensemble, and that temperature fitting over reused OOF scores
is not end-to-end nested validation. No new temperature fit, weight selection,
encoder run, sealed-holdout access, or fusion submission was performed.
