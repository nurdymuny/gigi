# Receipts: the Berger tower at large stretch (26 December 2026)

These runs extend the 17-stretch record in [`../berger-tower-20261225/`](../berger-tower-20261225/README.md) into the region
the current proofs of The Lowest Note do not reach: past 289/64 (t = 5, 5.5, 7, 8) and toward large stretch (t = 12, 15, 20,
30, 50, 100). The note is [The Berger Tower at Large Stretch](../../docs/research/the-tower-at-large-stretch-2026-12-26.md).

- **Method.** `scripts/lowest_note_berger_tower.py sums T OUT.json`, byte-identical to the version at f76ea087 (git blob
  4c1d5ebf). Same seven proper-time cutoffs, same block cut l_max = (6/sqrt(sigma_min)) max(1, sqrt(t/3)), one thread per run,
  python3 -I. For t = 50 and t = 100 the same block function was summed over consecutive spin ranges in 4 and 8 processes
  with `scripts/lowest_note_berger_tower_chunked.py` (it reproduces the archived t = 3 record to 2e-14). Run times are in
  the first line of each `sums_t*.log`.
- **Reading.** `scripts/lowest_note_berger_tower_large.py` gives D(t) with the scan's extrapolation, D/t^(3/2),
  U = K + D/t^(3/2) with K = A_* + I_* = 0.159631 (A_* = (zeta(2) - zeta(3) - 1/8)/2, I_* from its d_k series), and
  optionally the 36-term certified series of the current revision with the envelope 4 s^37/(1-s). That envelope is not a
  bound: it assumes |c_n| <= 4 beyond n = 36, which cannot hold, since it grows like t and the omitted tail like t^(3/2).
  The coefficient file is not part of this repository. Output: `large.log` (all 27 stretches through t = 100, with the
  series columns). At t = 100 the gap between the tower and the series, 110, exceeds the envelope, 96.
- **The approach.** `approach.log` (`scripts/lowest_note_berger_tower_approach.py` on the records with t <= 30) compares
  two extrapolation rules for U at t >= 6, then fits two forms that lead with t^(-1/2). Those forms contradict the rate the
  current revision proves, D(t) = -K t^(3/2) + O(sqrt(t) log t), that is U = O(log t / t); they are kept only as a record.
  Fitted through t = 20 they had predicted U(30) = 0.0037 to 0.0041; the run gave 0.00315. `approach_rate.log`
  (`scripts/lowest_note_berger_tower_rate_fit.py` on the same records) fits (a log t + b)/t, and that plus
  (c log t + d)/t^2, on t >= 8, 10, 12, and predicts U(50) = 0.00265 to 0.00291 and U(100) = 0.00172 to 0.00211, with the
  fitted peak near t = 27 to 29. It was written before the t = 50 and t = 100 runs finished. These fits are descriptive.
- **The outcome.** `prediction_check.log` (`scripts/lowest_note_berger_tower_check_prediction.py`) compares each
  prediction with the t = 50 and t = 100 records: U(50) = +0.002644 and U(100) = +0.001735 (fit spreads 1.8e-4 and 3.1e-4).
  The four-term form is within 1.5e-5 at both; the two-term form is high by 1.2 to 1.5 spreads. It also gives F = t U and
  its slope in log t: 0.087, 0.074 and 0.06 over t = 20-30, 30-50 and 50-100, the last uncertain by about 0.06.
- **What the records show.** D < 0 at every sampled t > 1 (26 stretches), by many spreads. U crosses zero near t = 11,
  peaks near t = 30 (+0.00315), and falls to +0.00264 at t = 50 and +0.00174 at t = 100, as the proved rate requires.

| file | SHA-256 |
| --- | --- |
| `scripts/lowest_note_berger_tower.py` | `34b15be12b2bf2450e2fb909dbb81c543b900ddfb0508f89eca40575c03856b8` |
| `scripts/lowest_note_berger_tower_chunked.py` | `32e20769cbcfb456b1483ee3f2ff08b1435434eb4e2a337fe752c02b6a33f7c3` |
| `scripts/lowest_note_berger_tower_large.py` | `c73016e5a10f0704d72711f22b336ee0196e7e12047a81315748e8c513ef8921` |
| `scripts/lowest_note_berger_tower_approach.py` | `780697b04d9a564dc8a93f5a61f029315be8cb787f8f98bf6d997b0dc44077c5` |
| `scripts/lowest_note_berger_tower_rate_fit.py` | `786ea65b7c93f798c85b5f3987ad44b92eee9a53c633bc684eae3f137082a112` |
| `scripts/lowest_note_berger_tower_check_prediction.py` | `baf05a63deaae442d8d164f7ad4ebfe71dca3892158c9ff99c3b8fb6411af8a3` |
| `research/berger-tower-20261226/approach.log` | `b745b1c03c109f474bf3d2583c410fb86c8544c37e885b3c014ebbf050f0dbdd` |
| `research/berger-tower-20261226/approach_rate.log` | `fc8f39d4e0356b7740b538b333f96d7f53b065c7229259cb657cd8edbd235fe5` |
| `research/berger-tower-20261226/prediction_check.log` | `7a81b83a99aaf7d99128bcb45008b1c61f29cb647343f93c1e7c12f92beedc45` |
| `research/berger-tower-20261226/large.log` | `246d3fc318cc445d1ef8aa89ec24daed2fa4ce088754aa20693dc3780d521817` |
| `research/berger-tower-20261226/tower_t5.json` | `fb72dcd6cced06a954ab02d2e0fdf80a408f7bfd93a0e352f867e1fcb550a99c` |
| `research/berger-tower-20261226/sums_t5.log` | `8d135023de1387400addf2463f2d32e7147a5dd0c8eb6574bfaa2a991ee41b23` |
| `research/berger-tower-20261226/tower_t5.5.json` | `a0c6a012cc021e58f71cb41e9ba4ce80bee5b0b77fd4f77e68819bedf3f2ad4b` |
| `research/berger-tower-20261226/sums_t5.5.log` | `5bc2ebf7b13c756b7e06d87bda5142ad225215ecdc7679186d15809efe15e3eb` |
| `research/berger-tower-20261226/tower_t7.json` | `397094b05fe79f20ca156560849b9f73559b10e598fbb27254a98b8d79e6cdea` |
| `research/berger-tower-20261226/sums_t7.log` | `0b5150e38d8db56c34850946f6a429e75767e6c1256b781a7335cb3bd1cc50e7` |
| `research/berger-tower-20261226/tower_t8.json` | `63f7690c3f89f566ab905935d3928f860ba94121012e2cff824a1a91e56e40f2` |
| `research/berger-tower-20261226/sums_t8.log` | `2a21eb90188d896ad3d2a37824c0a82666e0f779e4615a1507d3a6f86baf60cf` |
| `research/berger-tower-20261226/tower_t12.json` | `2570267c480ecb691ef6827181a20f623d39a646c041bc76981312df73af797e` |
| `research/berger-tower-20261226/sums_t12.log` | `1cc51dbf4280b36a626cc489c146ada416362d4bd3e10489205a6b15c8d3277e` |
| `research/berger-tower-20261226/tower_t15.json` | `8ae92df3f5c13f512f2383f7a7a56331a8b4ba1e8338ef7a09525f5cbb744555` |
| `research/berger-tower-20261226/sums_t15.log` | `a1eac6e8245d825c051d08d9e26956110fb4d1c8077d3e48ea7e93fe6e74583a` |
| `research/berger-tower-20261226/tower_t20.json` | `268b30a2ba1205606c377fef7913f0b0f1847c86637c8841cc446aff69eb692a` |
| `research/berger-tower-20261226/sums_t20.log` | `fc57a781bd82ebf1abab9c3a665ca8208b9508a6cd61e396f20931ab05941ff8` |
| `research/berger-tower-20261226/tower_t30.json` | `e0291407974121d1fc7ac06938f1ee55b30967a263f6998966337253978b9f12` |
| `research/berger-tower-20261226/sums_t30.log` | `893f639e99f9204ce5991dd409eab073d1e4edc4e4be7fb54490c9272105c468` |
| `research/berger-tower-20261226/tower_t50.json` | `3abe67f17c7e4ee188afc82915dcf6f6a7e2ccf4e43814e4b2b121584f0f433a` |
| `research/berger-tower-20261226/sums_t50.log` | `bec5826060392bf4dbb60b5ca9b9aff0942cf493c29384d922286f56c611f9a1` |
| `research/berger-tower-20261226/tower_t100.json` | `44ddef0b8e5e9cad1821d714346acc5f9677b6818e20d0159bd60745ec7331b5` |
| `research/berger-tower-20261226/sums_t100.log` | `72f8511c5e96896f04262849c9cc7e894c63f801ae3da6cd903e1f92a918309d` |
