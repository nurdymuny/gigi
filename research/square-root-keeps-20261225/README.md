# Receipts: what the square root keeps (25 December 2026)

These are the raw outputs behind [What the Square Root Keeps](../../docs/research/what-the-square-root-keeps-2026-12-25.md).
Each `lowest_note_<name>.log` here is the complete standard output of `scripts/lowest_note_<name>.py`.
To regenerate them all, run

    scripts/lowest_note_square_root_keeps_run_all.sh

with a Python 3 that has numpy, scipy, sympy and mpmath (set `PYTHON` to choose the interpreter).
The scripts take no input files. The Monte Carlo and random-instance checks use fixed seeds.

| log | what it shows |
| --- | --- |
| `lowest_note_projection_checks.log` | chord decomposition on 2,000 random products (1.6e-13); Theorem 7.1 on 500 weight sets (1.0e-9, c- lowest every time); Theorem 8.1 at t = 3 |
| `lowest_note_berger_blocks_isolation.log` | Berger curl blocks j = 1..7 at five stretches (1.6e-14); W1 = 32(t+3)^2/t and W2 = 0; the b-branch vertex; the isolation distance delta(t) at seven stretches |
| `lowest_note_splitting_algebra.log` | the splitting -(4/D)(1 + B/(At)), its independence of C, the g_R^4 expansion and its shift -16z/3 |
| `lowest_note_ruler_theorem41.log` | the kernel K_s two ways (6e-13); the 120 (exact count and Monte Carlo); the ratio's monotonicity and range; inversion (3e-15); l_1 - l_2 = 0.759; the third-time sensitivity (0.034 against 0.484) |
| `lowest_note_ruler_ratio_monotone.log` | monotonicity with 13-digit quadrature and 40-digit mpmath; E_tau2 r - E_tau1 r > 0 |
| `lowest_note_ruler_prop51.log` | Section 5 and Proposition 5.1 of the ruler note, symbolically |
| `lowest_note_ruler_weighted_roundtrip.log` | exact weighted harmonic data returns x = g^2/D and m = B/(tD) (2e-15) |
| `lowest_note_square_root_exact_states.log` | H (w^n e^-Phi) = (E0 + 2nv) w^n e^-Phi identically for n = 0..3; the cubic drift does not kill the neutral pair |
| `lowest_note_square_root_fock_pt2.log` | second-order Rayleigh-Schroedinger at t = 1.5, 3, 4.5, 7: vacuum 0, charge two 0, charge four 0, neutral -4(1 + 1/t) |

## SHA-256

| file | SHA-256 |
| --- | --- |
| `scripts/lowest_note_berger_blocks_isolation.py` | `f4cb09d691a8ad83d452c6b593ae61ab1c0b30c5f909e9cee5de6f727b678f90` |
| `scripts/lowest_note_projection_checks.py` | `1ba4399c63b873367cb864bf58324b75263fdcea2fb828fd79790c391f83ae74` |
| `scripts/lowest_note_ruler_prop51.py` | `dad51ee52c409b86e91de909128b428efcb758863b8c8f759304841935f39cd3` |
| `scripts/lowest_note_ruler_ratio_monotone.py` | `add86e6bef2149dfc2de8c7c40d2782889164d7dadea85618b64abbe4cda62fe` |
| `scripts/lowest_note_ruler_theorem41.py` | `e3178627c9d9227d15a70312feea775392de8678a324441db21f3eb2ca0e5ee0` |
| `scripts/lowest_note_ruler_weighted_roundtrip.py` | `270537a231b6e4d66ce36ced49269da36af795eba2eb31518f5e5523c14e3b9b` |
| `scripts/lowest_note_splitting_algebra.py` | `9875afc372a9eebfbb4395666b8e977146f6fc8992baff8584d125f5eed74e55` |
| `scripts/lowest_note_square_root_exact_states.py` | `cbc59270e09a3e33248d0d8fd86484bb6d7ade62673994227bc963724967e29c` |
| `scripts/lowest_note_square_root_fock_pt2.py` | `f2966a323e530fb141ca499c293a3b3b5e8648f37b7391061dd2769d0689c7ef` |
| `scripts/lowest_note_square_root_keeps_run_all.sh` | `45207f2f0a43feb695be14a4f1f53d334365659cd35e0973fdaf397c1ca2bef9` |
| `research/square-root-keeps-20261225/lowest_note_berger_blocks_isolation.log` | `b28dca46b7ca0dbb7e651e1f788adc3b4d93e113832cb38ce5652b33e2a1d80d` |
| `research/square-root-keeps-20261225/lowest_note_projection_checks.log` | `40bd52e7eef45abf1c1e6a7fbbaad886d14b4e852966f53660abb1ab1ac36bf8` |
| `research/square-root-keeps-20261225/lowest_note_ruler_prop51.log` | `030c9da8f78b04dd318a8110e2ac2fd0759b1f11eedfae1ca0b60d4e1d616f6a` |
| `research/square-root-keeps-20261225/lowest_note_ruler_ratio_monotone.log` | `17a27dac67012f8bf26196bd9e6e7f01d1343e8d28d23bd55e89bd147bcb334e` |
| `research/square-root-keeps-20261225/lowest_note_ruler_theorem41.log` | `3afa638cc5857a13cddb724a16100aeb1cf68a3682699da2b76d985360ecd827` |
| `research/square-root-keeps-20261225/lowest_note_ruler_weighted_roundtrip.log` | `1ab7659f7b02173b9baeb958922b603e0c111e1bf37e587d55ab9c7704a4751f` |
| `research/square-root-keeps-20261225/lowest_note_splitting_algebra.log` | `7da4d9af86c97180bc5ea5532b92dd71c89120191a2d3b3ec1f748d794680d84` |
| `research/square-root-keeps-20261225/lowest_note_square_root_exact_states.log` | `768daf6434933891d63a5363039e342072db16b424c84f978689091cc83eaef1` |
| `research/square-root-keeps-20261225/lowest_note_square_root_fock_pt2.log` | `74a9f4cd3aad52b3a133a744ab46cbb91d0923e07ddd736de07fa7ee56dbfbe6` |
| `docs/research/what-survives-the-projection-2026-12-24.pdf` | `b90807ef69d1d0b2cc8943ef2e6202a1f3a29ca168a02197c514f5f6a837ceb7` |
| `docs/research/does-the-matching-survive-2026-12-25.pdf` | `f4ece6010bdef1b704e89081d653da75ec506178d5836d61b024a3539ae7263d` |
| `docs/research/a-ruler-in-charge-four-2026-12-25.pdf` | `14af8566e950426af2f15c6e0d3f9aef64e3f73889e39dba9568e5dfc5abab86` |
