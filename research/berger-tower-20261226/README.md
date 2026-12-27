# Receipts: the Berger tower at large stretch (26 December 2026)

These runs extend the 17-stretch record in [`../berger-tower-20261225/`](../berger-tower-20261225/README.md) into the region
the current proofs of The Lowest Note do not reach: past 289/64 (t = 5, 5.5, 7, 8) and toward large stretch (t = 12, 15, 20,
30, 50, 100, 200, 500). The note is [The Berger Tower at Large Stretch](../../docs/research/the-tower-at-large-stretch-2026-12-26.md).

- **Method.** `scripts/lowest_note_berger_tower.py sums T OUT.json`, byte-identical to the version at f76ea087 (git blob
  4c1d5ebf). Same seven proper-time cutoffs, same block cut l_max = (6/sqrt(sigma_min)) max(1, sqrt(t/3)), one thread per run,
  python3 -I. For t = 50 and t = 100 the same block function was summed over consecutive spin ranges in 4 and 8 processes
  with `scripts/lowest_note_berger_tower_chunked.py` (it reproduces the archived t = 3 record to 2e-14). Run times are in
  the first line of each `sums_t*.log`.
- **The fast, deep pass.** `scripts/lowest_note_berger_tower_fast.py sums T OUT.json OUT_DEEP.json 12 10` evaluates the same
  block formula for all sectors of a block at once and makes one pass that writes two records: `tower_tT_fast.json` (or
  `tower_tT.json` at t = 200, 500) with exactly the standard cutoffs and block cut, and `tower_tT_deep.json` with the cutoffs
  1e-2/2^k, k = 0..10, and the block cut moved to the smallest of them. `fast_check.log` holds its block-by-block check against
  `block_values` (1e-12 or better for t >= 3, 1.6e-11 at t = 1.02) and the comparison of its standard records with the
  archived ones (at most 1.1e-12, t = 8 to 100). Logs: `sums_t200.log`, `sums_t500.log`, `sums_tT_deep.log`.
- **Reading.** `scripts/lowest_note_berger_tower_large.py` gives D(t) with the scan's extrapolation, D/t^(3/2),
  U = K + D/t^(3/2) with K = A_* + I_* = 0.159631 (A_* = (zeta(2) - zeta(3) - 1/8)/2, I_* from its d_k series), and
  optionally the 36-term certified series of the current revision with the envelope 4 s^37/(1-s). That envelope is not a
  bound: it assumes |c_n| <= 4 beyond n = 36, which cannot hold, since it grows like t and the omitted tail like t^(3/2).
  The coefficient file is not part of this repository. Output: `large.log` (all 29 standard records through t = 500, with
  the series columns). At t = 100 the gap between the tower and the series, 110, exceeds the envelope, 96.
  `scripts/lowest_note_berger_tower_deep.py` reads the deep records on three windows of seven cutoffs (`deep_readings.log`);
  the deepest window is the deep reading. The standard reading drifts high with stretch, by 2e-6 in U at t = 20, 6.5e-5 at
  t = 100 and 1.5e-4 at t = 500, inside its spread.
- **The approach.** `approach.log` (`scripts/lowest_note_berger_tower_approach.py` on the records with t <= 30) compares
  two extrapolation rules for U at t >= 6, then fits two forms that lead with t^(-1/2). Those forms contradict the rate the
  current revision proves, D(t) = -K t^(3/2) + O(sqrt(t) log t), that is U = O(log t / t); they are kept only as a record.
  Fitted through t = 20 they had predicted U(30) = 0.0037 to 0.0041; the run gave 0.00315. `approach_rate.log`
  (`scripts/lowest_note_berger_tower_rate_fit.py` on the same records) fits (a log t + b)/t, and that plus
  (c log t + d)/t^2, on t >= 8, 10, 12, and predicts U(50) = 0.00265 to 0.00291 and U(100) = 0.00172 to 0.00211, with the
  fitted peak near t = 27 to 29. It was written before the t = 50 and t = 100 runs finished. `approach_rate_200_500.log`
  (the same script with `--at 200,500` on the standard records through t = 100) was written before the t = 200 and t = 500
  runs finished. These fits are descriptive.
- **The outcome.** `prediction_check.log` (`scripts/lowest_note_berger_tower_check_prediction.py`) compares the first
  predictions with the standard t = 50 and t = 100 records (U = +0.002644 and +0.001735), and gives the slope of F = t U on
  the standard records. Against the deep readings (`deep_readings.log`: U(50) = +0.0026192, U(100) = +0.0016704,
  U(200) = +0.0009505, U(500) = +0.0004146) the four-term form was high by 1.2%, 3.6%, 7% and 13%, the two-term form by
  11% to 69%. `deep_fit.log` (`scripts/lowest_note_berger_tower_deep_fit.py`) fits F = t U on the deep records: its slope in
  log t peaks near 0.098 at t = 12-15 and falls to 0.019 over 200-500.
- **The partial sums.** With the coefficient file, `scripts/lowest_note_berger_tower_tail.py` gives the tail
  f(t) = t (A(x) - P(x)) beyond the certified polynomial (`tail.log`), and `scripts/lowest_note_berger_tower_partial_sums.py`
  fits the partial sums S_n, n >= 37, to G(t) = f(t) + B t x^37 (`partial_sums_fit.log`). In all four models,
  max(n S_n - 36 B) = -0.0015 and sup(S_n - B) = -7.5e-5, both at n = 37, and (sum S_n^2)^(1/2) = 0.0043. These are fits
  over t <= 500, not bounds.
- **What the records show.** D < 0 at every sampled t > 1 (28 stretches), by many spreads. U crosses zero near t = 11,
  peaks near t = 30 (+0.00314 deep), and falls to +0.00041 at t = 500. This is consistent with the proved rate, which
  requires U -> 0 but not a monotone fall.

| file | SHA-256 |
| --- | --- |
| `scripts/lowest_note_berger_tower.py` | `34b15be12b2bf2450e2fb909dbb81c543b900ddfb0508f89eca40575c03856b8` |
| `scripts/lowest_note_berger_tower_chunked.py` | `32e20769cbcfb456b1483ee3f2ff08b1435434eb4e2a337fe752c02b6a33f7c3` |
| `scripts/lowest_note_berger_tower_fast.py` | `85248eedf3696a3638469833d88eb18c7b2eda6df4f6eaf1829a09d072178751` |
| `scripts/lowest_note_berger_tower_large.py` | `c73016e5a10f0704d72711f22b336ee0196e7e12047a81315748e8c513ef8921` |
| `scripts/lowest_note_berger_tower_deep.py` | `8f62ec42cecd2e43492088e932fb86ca1f700782d61f584ce0b2a27d6419093f` |
| `scripts/lowest_note_berger_tower_deep_fit.py` | `475111d0863223a81b6ec50d4ca274dc089cd0da07becf225b568887e33e5a83` |
| `scripts/lowest_note_berger_tower_approach.py` | `780697b04d9a564dc8a93f5a61f029315be8cb787f8f98bf6d997b0dc44077c5` |
| `scripts/lowest_note_berger_tower_rate_fit.py` | `a5b75e8de4115906b0aea7e4f6a4c7c7bccd404a8a81ffcc67e4370f2d15763a` |
| `scripts/lowest_note_berger_tower_check_prediction.py` | `7e4ba20356586018ec872b1a093e820b848fa3b2c3700e44ef96672c0caef6fa` |
| `scripts/lowest_note_berger_tower_tail.py` | `c5261a1e80c783aa5fd0919e3ccf7aca76bd92d6ca0dfb2096b4365828ed68a0` |
| `scripts/lowest_note_berger_tower_partial_sums.py` | `fd88105fbd78e714040bebce8c1b3f8ab32ea1d303a7bc6b3f199769dc3d7e17` |
| `research/berger-tower-20261226/fast_check.log` | `a1f8b2db73048a8c6fbd8d5acd751ef992a9b2ea4cb043f978a1bfdb0922fedb` |
| `research/berger-tower-20261226/approach.log` | `b745b1c03c109f474bf3d2583c410fb86c8544c37e885b3c014ebbf050f0dbdd` |
| `research/berger-tower-20261226/approach_rate.log` | `fc8f39d4e0356b7740b538b333f96d7f53b065c7229259cb657cd8edbd235fe5` |
| `research/berger-tower-20261226/approach_rate_200_500.log` | `8720546cc6166a3fc4cd31ede0be4052ab83ff4fa316489bf91ff77313ec52e8` |
| `research/berger-tower-20261226/prediction_check.log` | `7a81b83a99aaf7d99128bcb45008b1c61f29cb647343f93c1e7c12f92beedc45` |
| `research/berger-tower-20261226/large.log` | `fd93fba6ee7a3e5a9f38ef3279b96f5535e9adde076da77d7392c3b99bc20c2a` |
| `research/berger-tower-20261226/deep_readings.log` | `60c97d950b55d2baa233cd849ee824aab3437f9e1909f4ec0e89948936350a65` |
| `research/berger-tower-20261226/deep_fit.log` | `6f8d42e7b38900117a4c6ed704aa1f7e085da0c55fa193ca5fe3fae72b1967ed` |
| `research/berger-tower-20261226/tail.log` | `2d89ebd97728cd905c38227793b4fd558bbb5c7a4e670bc8b470a7d01a0399fd` |
| `research/berger-tower-20261226/partial_sums_fit.log` | `a8515383cf8b5461a1df687b9969efbba7f279432fe96d4905de0021d536f82c` |
| `research/berger-tower-20261226/tower_t5.json` | `fb72dcd6cced06a954ab02d2e0fdf80a408f7bfd93a0e352f867e1fcb550a99c` |
| `research/berger-tower-20261226/sums_t5.log` | `8d135023de1387400addf2463f2d32e7147a5dd0c8eb6574bfaa2a991ee41b23` |
| `research/berger-tower-20261226/tower_t5.5.json` | `a0c6a012cc021e58f71cb41e9ba4ce80bee5b0b77fd4f77e68819bedf3f2ad4b` |
| `research/berger-tower-20261226/sums_t5.5.log` | `5bc2ebf7b13c756b7e06d87bda5142ad225215ecdc7679186d15809efe15e3eb` |
| `research/berger-tower-20261226/tower_t7.json` | `397094b05fe79f20ca156560849b9f73559b10e598fbb27254a98b8d79e6cdea` |
| `research/berger-tower-20261226/sums_t7.log` | `0b5150e38d8db56c34850946f6a429e75767e6c1256b781a7335cb3bd1cc50e7` |
| `research/berger-tower-20261226/tower_t8.json` | `63f7690c3f89f566ab905935d3928f860ba94121012e2cff824a1a91e56e40f2` |
| `research/berger-tower-20261226/sums_t8.log` | `2a21eb90188d896ad3d2a37824c0a82666e0f779e4615a1507d3a6f86baf60cf` |
| `research/berger-tower-20261226/tower_t8_deep.json` | `25250b7b645dbb50a3fa71b8f75ec18f313e927d4a070fbac40da337a4efca89` |
| `research/berger-tower-20261226/sums_t8_deep.log` | `083320f9fc78c51cbda46329a62d567ab5fff4f3d2c2000cc9a2a9e71d5a875c` |
| `research/berger-tower-20261226/tower_t8_fast.json` | `94ce0b2d13cccc0d89ba803473952766b6dae7ceb64970414421e3bcaacbf559` |
| `research/berger-tower-20261226/tower_t10_deep.json` | `f47294aa30d78e6b544be807a9c6fa82f45ee37c7f4b2362e1085e6aae54b4a1` |
| `research/berger-tower-20261226/sums_t10_deep.log` | `8deb72c86a258052722eb7cdefb33071bcef57bde13566ef3067bff0d5c68d20` |
| `research/berger-tower-20261226/tower_t10_fast.json` | `05a7eb231ce94d90be793a12b21dd14ce3674657507064af3932c0ae5151cc58` |
| `research/berger-tower-20261226/tower_t12.json` | `2570267c480ecb691ef6827181a20f623d39a646c041bc76981312df73af797e` |
| `research/berger-tower-20261226/sums_t12.log` | `1cc51dbf4280b36a626cc489c146ada416362d4bd3e10489205a6b15c8d3277e` |
| `research/berger-tower-20261226/tower_t12_deep.json` | `cdfde4f8c06e6965983e15712400dc7bf6155c1c4bc6e9640463992e09c8f122` |
| `research/berger-tower-20261226/sums_t12_deep.log` | `50926f72cb094140c4c55bda50a88096853dab34d29a158b3a544ce1a4755c03` |
| `research/berger-tower-20261226/tower_t12_fast.json` | `60e8482440147c68c50ac8714159435b903f792c5d0fca64fdb0497f54dca025` |
| `research/berger-tower-20261226/tower_t15.json` | `8ae92df3f5c13f512f2383f7a7a56331a8b4ba1e8338ef7a09525f5cbb744555` |
| `research/berger-tower-20261226/sums_t15.log` | `a1eac6e8245d825c051d08d9e26956110fb4d1c8077d3e48ea7e93fe6e74583a` |
| `research/berger-tower-20261226/tower_t15_deep.json` | `b33058927118ca493c812c74b2ecc4186699ccf99005f21aa55e4be4b119f48d` |
| `research/berger-tower-20261226/sums_t15_deep.log` | `d80670920eadfa43834d9cfe0e6ac3ab7879db7449bb70e300fa77bd8286e31d` |
| `research/berger-tower-20261226/tower_t15_fast.json` | `29c70f790542de35b5da7872fd25c4c76c9dcc48bfc4a8433abe8e6e485bee1b` |
| `research/berger-tower-20261226/tower_t20.json` | `268b30a2ba1205606c377fef7913f0b0f1847c86637c8841cc446aff69eb692a` |
| `research/berger-tower-20261226/sums_t20.log` | `fc57a781bd82ebf1abab9c3a665ca8208b9508a6cd61e396f20931ab05941ff8` |
| `research/berger-tower-20261226/tower_t20_deep.json` | `63a4977fd2d03e3ecb07fe5f5527fa50c30a5c971b38c89797438d6303594249` |
| `research/berger-tower-20261226/sums_t20_deep.log` | `525869db4abdd8a42bdbef93b7626202f93a84a105f1c389461543f288c2af40` |
| `research/berger-tower-20261226/tower_t20_fast.json` | `9572bf6cfe1f0ff66e38f88cdf313a32251a0db6f9189718b1210715387f53b2` |
| `research/berger-tower-20261226/tower_t30.json` | `e0291407974121d1fc7ac06938f1ee55b30967a263f6998966337253978b9f12` |
| `research/berger-tower-20261226/sums_t30.log` | `893f639e99f9204ce5991dd409eab073d1e4edc4e4be7fb54490c9272105c468` |
| `research/berger-tower-20261226/tower_t30_deep.json` | `20090befb9ec89d8af51657ca8b53d1b00fcbfb179deac68de977744558c1d01` |
| `research/berger-tower-20261226/sums_t30_deep.log` | `af998270f092c03e2e8d7574156a58421cf895032af242d06561201908f14a10` |
| `research/berger-tower-20261226/tower_t30_fast.json` | `e545b482d8c4ad4a59f9909d05b7c85dad5b8d981ea59d39fb9e2905d961dc6c` |
| `research/berger-tower-20261226/tower_t50.json` | `3abe67f17c7e4ee188afc82915dcf6f6a7e2ccf4e43814e4b2b121584f0f433a` |
| `research/berger-tower-20261226/sums_t50.log` | `bec5826060392bf4dbb60b5ca9b9aff0942cf493c29384d922286f56c611f9a1` |
| `research/berger-tower-20261226/tower_t50_deep.json` | `3a33bc959f23421b7a526fe80f6b16ee708dc5f30569fc4a21262174b065de70` |
| `research/berger-tower-20261226/sums_t50_deep.log` | `39d7e8ae9f469c4f986fef56698446fdc5153d5c2a61f9f54daa726174f4fc1f` |
| `research/berger-tower-20261226/tower_t50_fast.json` | `a907f299d7dd019e6edc63d7341ea21bd99c31405223f6fee610d66bbb04de2c` |
| `research/berger-tower-20261226/tower_t100.json` | `44ddef0b8e5e9cad1821d714346acc5f9677b6818e20d0159bd60745ec7331b5` |
| `research/berger-tower-20261226/sums_t100.log` | `72f8511c5e96896f04262849c9cc7e894c63f801ae3da6cd903e1f92a918309d` |
| `research/berger-tower-20261226/tower_t100_deep.json` | `0ba465be4ba66a81bab761ca39fe0c57f83b7dce1f63af46054a170b0690144f` |
| `research/berger-tower-20261226/sums_t100_deep.log` | `fcc724cebc2f47a47a33948f743509c0f0618920090be31a78e88673bf28c24e` |
| `research/berger-tower-20261226/tower_t100_fast.json` | `c77247880d429ac1066150cfaa64689c9ef4bac0e99e7d64340ee1eab05f8bef` |
| `research/berger-tower-20261226/tower_t200.json` | `864b1759a9db96ca5432f0f45b6fa3e70697327085705996707a7599e3fa43b5` |
| `research/berger-tower-20261226/sums_t200.log` | `40823e8029df732c1777455f016588a4cca31857beee1070670f2af42c13ef01` |
| `research/berger-tower-20261226/tower_t200_deep.json` | `095822a139a332d663807783c7dd09a97ce728c06ec2d576ee7bad49b2045a23` |
| `research/berger-tower-20261226/tower_t500.json` | `6a83844dbac067835c51b6be204c04bcbe9aa8bb3ff6a60291b0b13642968c59` |
| `research/berger-tower-20261226/sums_t500.log` | `83b599ae5e993a2d36ca8887cae465288711138f11a80e9c3d235d22a8d04aff` |
| `research/berger-tower-20261226/tower_t500_deep.json` | `1cec0a83c23cffced0221f3a79c5b3bdb928544a14793b20bb3fd227f220c909` |
