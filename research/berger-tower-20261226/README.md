# Receipts: the Berger tower at large stretch (26 December 2026)

These runs extend the 17-stretch record in [`../berger-tower-20261225/`](../berger-tower-20261225/README.md) into the region
the current proofs of The Lowest Note do not reach: past 289/64 (t = 5, 5.5, 7, 8) and toward large stretch (t = 12, 15, 20,
30). The note is [The Berger Tower at Large Stretch](../../docs/research/the-tower-at-large-stretch-2026-12-26.md).

- **Method.** `scripts/lowest_note_berger_tower.py sums T OUT.json`, byte-identical to the version at f76ea087 (git blob
  4c1d5ebf). Same seven proper-time cutoffs, same block cut l_max = (6/sqrt(sigma_min)) max(1, sqrt(t/3)), one thread per run,
  python3 -I. Run times are in the first line of each `sums_t*.log`.
- **Reading.** `scripts/lowest_note_berger_tower_large.py` gives D(t) with the scan's extrapolation, D/t^(3/2),
  U = K + D/t^(3/2) with K = A_* + I_* = 0.159631 (A_* = (zeta(2) - zeta(3) - 1/8)/2, I_* from its d_k series), and
  optionally the 36-term certified series of the current revision with a crude tail bound. The coefficient file is not part
  of this repository. Output: `large.log` (all 25 stretches through t = 30, with the series columns). `approach.log`
  compares two extrapolation rules for U at t >= 6 and fits two simple forms for its approach. Those fits are descriptive
  only. Their predictions for t >= 30 were not borne out at t = 30.
- **What the records show.** D < 0 at every sampled t > 1, by many spreads. U crosses zero near t = 11 and is positive through
  t = 30 (+0.00315), rising ever more slowly. The approach of D/t^(3/2) to its limit is not observed in this range.
- **Still running.** t = 50 and t = 100, with `scripts/lowest_note_berger_tower_chunked.py` (the same block function summed
  over consecutive spin ranges in parallel; it reproduces the archived t = 3 record to 2e-14). They will be added here.

| file | SHA-256 |
| --- | --- |
| `scripts/lowest_note_berger_tower.py` | `34b15be12b2bf2450e2fb909dbb81c543b900ddfb0508f89eca40575c03856b8` |
| `scripts/lowest_note_berger_tower_chunked.py` | `32e20769cbcfb456b1483ee3f2ff08b1435434eb4e2a337fe752c02b6a33f7c3` |
| `scripts/lowest_note_berger_tower_large.py` | `ef1383566d3db0a860d7dc66b62616cb67035a14fb62f171c10e1966843a9f3e` |
| `research/berger-tower-20261226/approach.log` | `c9ba853fd1cf15072c11d9df008ce00afe83877fd76eab5265dd249cec2f8b36` |
| `research/berger-tower-20261226/large.log` | `290775e64a2467ba41522a175b714caca8708ba3f44d045b04095ab98f04fe7f` |
| `research/berger-tower-20261226/sums_t12.log` | `1cc51dbf4280b36a626cc489c146ada416362d4bd3e10489205a6b15c8d3277e` |
| `research/berger-tower-20261226/sums_t15.log` | `a1eac6e8245d825c051d08d9e26956110fb4d1c8077d3e48ea7e93fe6e74583a` |
| `research/berger-tower-20261226/sums_t20.log` | `fc57a781bd82ebf1abab9c3a665ca8208b9508a6cd61e396f20931ab05941ff8` |
| `research/berger-tower-20261226/sums_t30.log` | `893f639e99f9204ce5991dd409eab073d1e4edc4e4be7fb54490c9272105c468` |
| `research/berger-tower-20261226/sums_t5.5.log` | `5bc2ebf7b13c756b7e06d87bda5142ad225215ecdc7679186d15809efe15e3eb` |
| `research/berger-tower-20261226/sums_t5.log` | `8d135023de1387400addf2463f2d32e7147a5dd0c8eb6574bfaa2a991ee41b23` |
| `research/berger-tower-20261226/sums_t7.log` | `0b5150e38d8db56c34850946f6a429e75767e6c1256b781a7335cb3bd1cc50e7` |
| `research/berger-tower-20261226/sums_t8.log` | `2a21eb90188d896ad3d2a37824c0a82666e0f779e4615a1507d3a6f86baf60cf` |
| `research/berger-tower-20261226/tower_t12.json` | `2570267c480ecb691ef6827181a20f623d39a646c041bc76981312df73af797e` |
| `research/berger-tower-20261226/tower_t15.json` | `8ae92df3f5c13f512f2383f7a7a56331a8b4ba1e8338ef7a09525f5cbb744555` |
| `research/berger-tower-20261226/tower_t20.json` | `268b30a2ba1205606c377fef7913f0b0f1847c86637c8841cc446aff69eb692a` |
| `research/berger-tower-20261226/tower_t30.json` | `e0291407974121d1fc7ac06938f1ee55b30967a263f6998966337253978b9f12` |
| `research/berger-tower-20261226/tower_t5.5.json` | `a0c6a012cc021e58f71cb41e9ba4ce80bee5b0b77fd4f77e68819bedf3f2ad4b` |
| `research/berger-tower-20261226/tower_t5.json` | `fb72dcd6cced06a954ab02d2e0fdf80a408f7bfd93a0e352f867e1fcb550a99c` |
| `research/berger-tower-20261226/tower_t7.json` | `397094b05fe79f20ca156560849b9f73559b10e598fbb27254a98b8d79e6cdea` |
| `research/berger-tower-20261226/tower_t8.json` | `63f7690c3f89f566ab905935d3928f860ba94121012e2cff824a1a91e56e40f2` |
