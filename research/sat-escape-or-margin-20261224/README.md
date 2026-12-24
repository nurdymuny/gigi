# Receipts: escape or margin in random 3-SAT (24 December 2026)

Scripts and printed outputs for
[`docs/research/sat-hessian-rewrites/escape-or-margin-2026-12-24.md`](../../docs/research/sat-hessian-rewrites/escape-or-margin-2026-12-24.md)
and its review record
[`escape-or-margin-review-2026-12-24.md`](../../docs/research/sat-hessian-rewrites/escape-or-margin-review-2026-12-24.md).
Everything here is exploratory and unregistered. Local CPU only.

## Scripts

| file | what it checks | needs |
|---|---|---|
| `scripts/verify_triple.py` | six-clause triple identities; rounding constants 3/16 and 96/3125 | SymPy |
| `scripts/verify_extra.py` | diagonal flow; sharpness of 13/768; Rayleigh identity of the support certificate | SymPy, NumPy |
| `scripts/rebuild_obstruction.py` | outward-rounded interval rebuild of the two-support obstruction certificate | mpmath |
| `scripts/obstruction_controls.py` | one-support control; density and strength scans | NumPy |
| `scripts/planted_first_moment.py` | first moment of exact solutions around a planted one | standard library |
| `scripts/joint_core_first_moment.py` | conditional first moment of the joint system inside a full core | standard library |
| `scripts/barrier.c` | walks and probes: `greedy`, `relink`, `closure`, `whiten`, `xorbasis`, `subform`, `spectrum`, `fixdist`, `anatomy` | C compiler, libm |

Build: `clang -O3 -march=native -o barrier scripts/barrier.c -lm`.
Usage: `./barrier MODE FAMILY n PARAM SEED [budget] [extra]`, where `FAMILY` is one of `random`, `xorsat`, `expander` or `prism`.

## Logs

| log | source |
|---|---|
| `logs/verify_triple.log`, `logs/verify_extra.log`, `logs/rebuild_obstruction.log`, `logs/obstruction_controls.log`, `logs/planted_first_moment.log`, `logs/joint_core_first_moment.log` | the Python scripts, run with `python3 -I` |
| `logs/arith.log`, `logs/lemma_r_constant.log` | one-line constants: 18α², e^{-3α}, and 1/(2e²α) |
| `logs/anatomy.log`, `logs/xorbasis.log`, `logs/whiten.log`, `logs/control_alpha1.5.log`, `logs/control_equality_graphs.log`, `logs/fixdist.log`, `logs/relink_calibration.log`, `logs/closure.log` | `barrier`; the commands are in Section 15 of the note |
| `logs/runs/g_*.txt` | `greedy`: random at 4.2 and 3.5, XORSAT at 0.9 and 0.7; n from 250 to 4000; seeds 1–4 |
| `logs/runs/sf_*.txt` | `subform`: random at 4.2 (n = 1000, 2000, 4000; seeds 1–3), random 2000 at 3.5, expander 1200 |
| `logs/runs/sp_*.txt` | `spectrum`: random at 4.2, n = 2000 and 4000, seeds 1–2 |

The batch outputs in `logs/runs/` came from intermediate builds of the same source. The functions behind them are unchanged in the final `barrier.c`, and every regenerated log reproduced the earlier printed values exactly. `SHA256SUMS` covers every file in this folder except itself.
