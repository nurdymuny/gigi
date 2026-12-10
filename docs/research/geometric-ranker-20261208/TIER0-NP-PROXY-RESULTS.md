# Tier 0 results: on unseen natural products, the network ranks and the fusion hurts

Bee Rosa Davis · 10 December 2026 · Scored against
[`REGISTRATION-TIER0-NP-PROXY.md`](REGISTRATION-TIER0-NP-PROXY.md) (daf395a6), committed before any proxy score. The
fusion parameters were frozen beforehand (`gn-fusion-params.json`, e2344eff). Receipt:
[`tier0-np-proxy.json`](../../../research/geometric_ranker_20261208/tier0-np-proxy.json).

## Provenance

- **Mac:**
  - built the candidate lists and scored M5 (`tier0_np.py build`);
  - lists SHA-256 `d6bbb34c…`, M5 scores `3500f0f6…`.
- **Windows:**
  - scored B0 exactly as deployed (`tier0_b0_windows.py`, commit 00f5ffd4, RTX 5070, BF16 autocast default, 603 s, no
    glue changes);
  - all 250 lists matched the Mac's in identities, order and pids, and all 22,523 scores are finite;
  - `np_b0.npz` SHA-256 `d1d6e651…`, verified on arrival.
  - CPU–GPU parity was not tested.
- **Nothing was fitted, tuned or calibrated on these molecules.**

## Result

250 queries; truth in the candidate list for all 250 (249 through pool source 3, one through source 1). M5 distances
are available for 234; on the other 16, G falls back to N's order.

| Method | MRR@25 |
| --- | ---: |
| **N**, the B0 five-head ensemble | **0.5550** |
| G, M5 geometry | 0.3010 |
| Registered G+N fusion, $w_G=0.3867$ | 0.5121 |

- **Fusion − N = −0.0429,** paired query bootstrap 95% interval **[−0.0605, −0.0259]** (10,000 resamples, seed
  20261210). The fusion improves 15 queries and worsens 86.
- **G − N = −0.2540.**

## How I read it

- **The fusion hurts here.** On development it was +0.0014 with an interval spanning zero. On molecules none of the
  parts had seen, it costs four points, and the interval excludes zero. **It is not a candidate for submission.**
- **On these molecules, the geometry ranks far worse than the network.** This is the same order as the public scores
  (0.186 against 0.295). H3's sealed confirmation (0.491 → 0.626) compared geometry with geometry, not with the
  network, and stands as it was.
- **The network ranks unseen natural products well when the truth is in the list: 0.555.** The public score is 0.295.
  This proxy's coverage is 100% because the Enveda examples sit in the catalog, so the gap between the two numbers is
  the measure of what candidate coverage costs on the hidden set. The registration warned that proxy coverage does
  not transfer. The conditional ranking does, and it says ranking is not the bottleneck.
- **What follows for the remaining days:**
  - effort goes to candidate coverage (Tier A, then a minimal analog channel if time allows);
  - **B0 stays the default final selection.**

## What is not claimed

- That the hidden molecules behave like the Enveda examples in every respect. They are the closest labelled set, not
  a sample of the test.
- That no fusion weight could help. The registered one does not. Searching weights on these 250 molecules would turn
  them into a development set, so I will not.
