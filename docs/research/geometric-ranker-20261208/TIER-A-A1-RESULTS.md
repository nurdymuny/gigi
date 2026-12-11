# Tier A, A1: the expanded catalog costs 0.011 MRR on development, within the registered 0.015

Bee Rosa Davis · 11 December 2026 · Scored against [`REGISTRATION-TIER-A-CANDIDATES.md`](REGISTRATION-TIER-A-CANDIDATES.md)
and Amendments 1–3. The scorer `tier_a_eval.py` (a1) was committed before the run. Receipt:
[`tier-a-a1.json`](../../../research/geometric_ranker_20261208/tier-a-a1.json).

**A1 passes.**

## Setup

- **Queries:** the 1,280 development queries; 1,278 have measured views.
- **Encoder outputs:** the cached, hash-pinned development encoder outputs; the development spectra were verified by
  hash on arrival from Windows.
- **Arms:** B0 evidence built twice, from the deployed rule on `casmi26-v2-pool` ("base") and from the capped Tier A
  rule on the merged pool ("A", hash-pinned by `MANIFEST-A.json`).
- **The primary score:** each query's held-out fold head, trained without that query.
- **Expansion:** a median of 22 added candidates per list (maximum 150).

## Controls

- **C3:** the base arm reproduces all 1,280 archived development candidate lists, pids and identities.
- **C4:** in all 1,280 queries, every base identity is present in the expanded list.

## Result

| | Base lists | Expanded (Tier A) | Difference |
| --- | ---: | ---: | ---: |
| MRR@25, held-out fold head (primary) | 0.8554 | 0.8442 | **−0.0112** [−0.0160, −0.0065] |
| MRR@25, deployed five-head ensemble (descriptive) | 0.8583 | 0.8452 | −0.0131 |

- **The gate** is MRR_A ≥ MRR_base − 0.015, and −0.0112 is within it.
- **The expansion improved 12 queries and worsened 71.**

## How I read it

- **The cost is real but bounded.** On molecules whose answer was already listed, the extra candidates cost about one
  point of MRR. That is the price the leaderboard probe has to beat through added coverage.
- **The interval's lower end (−0.016) reaches past −0.015.** The registered gate is on the point estimate, so A1
  passes. But the margin is thin, and I report it as such.
- **What follows, as registered:** one leaderboard probe (A3) of B0 on the expanded lists against 0.295, submitted by
  Bee. It becomes a final selection only if it scores above 0.295.
