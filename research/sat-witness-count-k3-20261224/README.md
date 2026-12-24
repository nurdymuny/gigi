# Receipts: counting witnesses at k = 3 (24 December 2026)

Scripts and outputs for
[`docs/research/sat-hessian-rewrites/witness-count-k3-2026-12-24.md`](../../docs/research/sat-hessian-rewrites/witness-count-k3-2026-12-24.md),
the follow-up to [Widening the Way Out](../../docs/research/sat-hessian-rewrites/widening-the-way-out-2026-12-24.md).
Everything here is exploratory and unregistered, on local CPU. The first moments are asymptotic upper bounds in double precision.

| file | contents |
|---|---|
| `witness_first_moment.py` | Planted first moments of witnesses at density 4.2: the $(S,B)$ count with the refined exceptional set, the $(S,R)$ counts with used and with needed unforced flips, the Horn core, and the Horn core at the measured solver profile. Exact clause counts via the clause-density tilt. Also three checks (occupancy dual, surjection rate against exact counts, classical planted count at distance $d$), the AND-OR repair fixed point, and the forcing-digraph branching. Output: `witness_first_moment.log`. |
| `horn_structure.py` | The tilted structure at the optimum: supports per vertex and forcing clauses per forced vertex for Horn witnesses, and where the coverage of $S$ comes from in the needed-$R$ count. Output: `horn_structure.log`. |
| `faces.c` | The walk tool of the earlier receipts plus four modes. `census`: solutions from perturbed restarts and the sources of their forced disagreement. `rotate`: growth of fully supported flip sets by forcing cycles and repair closures (`GUIDED=1` repairs by least whitening depth; `DIAG=1` prints rejected closures); it also prints the forcing-count profile. `dclosure`: closure sizes inside the disagreement of two solutions. `rotwalk`: flat-face moves plus repair closures inside the disagreement, from one solution to the other. |
| `run_all.sh` | The commands that produced every log here. |
| `profiles.log` | Forcing-count histograms and clause-class rates at 12 solutions (6 planted, 6 solver solutions of random formulas). |
| `runs/` | `census_*`, `dclosure_*`, `rotate_*`, `rotate_unguided_*`, `rotate_diag_*` and `rotwalk_*` logs. Seed 3 at $n=1000$ was not solved within budget. |
| `summarize.py` | Aggregates `runs/` into `instances_summary.log`. |

Build: `clang -O3 -march=native -o faces faces.c -lm`. Python: `python3.11 -I` with NumPy, SciPy and mpmath.
Usage: `./faces MODE FAMILY n 4.2 SEED [budget] [extra]`, where `FAMILY` is `random` (two solver solutions) or `planted` (the planted solution and a solver solution).
The census logs came from an earlier build of `faces.c`. The current build reproduces `runs/census_random_2000_1.txt` byte for byte, and one line of `profiles.log`.
`SHA256SUMS` covers every file in this folder except itself.
