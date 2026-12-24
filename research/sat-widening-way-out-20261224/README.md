# Receipts: widening the way out (24 December 2026)

Scripts and outputs for
[`docs/research/sat-hessian-rewrites/widening-the-way-out-2026-12-24.md`](../../docs/research/sat-hessian-rewrites/widening-the-way-out-2026-12-24.md),
the additions to [How Wide Is a Way Out?](../../docs/research/sat-hessian-rewrites/face-transport.md).
The certification is exact interval arithmetic. The instance measurements are exploratory and unregistered, on local CPU.

| file | contents |
|---|---|
| `sharpen_constants.py` | Searches for and certifies the sharpened face dimensions R = 0.00217n and r = 0.000255n (mpmath interval arithmetic); output in `logs/sharpen_constants_certified.log`. |
| `harper_check.py` | Exhaustive or random check of the face-loss bound behind the local cut lemma; output in `logs/harper_check.log`. |
| `faces.c` | The walk tool of the escape-or-margin receipts, plus three new modes. `faces`: greedy safe sets, overlaps, balanced handoffs, cross pairs, and common safe dimensions along a greedy low walk. `auxcore`: the auxiliary core of Wang, Yin, Yu and Zhang (Definition 8.3) between two solutions. `auxvar`: the support-cycle core (no exceptional exemption) and the refined core (only the Horn clauses whose three variables all change). |
| `logs/faces_{n}_{seed}.txt` | `./faces faces random n 4.2 seed 4e9`, for n in {1000, 2000, 4000, 8000} and seeds 1–3. |
| `logs/aux_{n}_{seed}.txt` | `./faces auxcore random n 4.2 seed 4e9`, for n in {1000, ..., 8000} and seeds 1–4. |
| `logs/auxv_{n}_{seed}.txt` | `./faces auxvar random n 4.2 seed 4e9`, for n in {1000, 2000, 4000} and seeds 1–4. One run (n = 2000, seed 4) had not finished at commit time and is omitted. Seed 3 at n = 1000 was not solved within budget. |

Build: `clang -O3 -march=native -o faces faces.c -lm`. Python: `python3.11 -I sharpen_constants.py`, `python3 -I harper_check.py`.
`SHA256SUMS` covers every file in this folder.
