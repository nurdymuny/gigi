# Receipts: review additions to How Wide and Where the Doubling Comes From (24 December 2026)

Checks behind the paragraphs marked "added after review" in
[Where the Doubling Comes From](../../docs/research/sat-hessian-rewrites/doubling/paper.pdf) and
[How Wide Is a Way Out?](../../docs/research/sat-hessian-rewrites/how-wide/paper.pdf). No new instances, solver runs or sampling.

| file | contents |
|---|---|
| `check_rigidity.py` | Rebuilds the seven recorded chain graphs ($s=2,\dots,8$) from their definition. Reads the archived packings in `how-wide/data/supplement/chains.json` and checks every full and thin certificate. Recomputes first hits, the complement rule and the length rows. Tests uniqueness of the middle on the residual graph of each stored packing: no residual cycle through a middle arc means every maximum packing has the same middle. Standard library only. Output: `check_rigidity.log`. |
| `effective_size.py` | Where the asymptotic conditions of Theorems 4.1 and 7.1 first hold: the room condition, the degree bound, the bounded-differences reserve, the spare reserve, and the all-reference normalization exponent. mpmath. Output: `effective_size.log`. |

Run from this folder:

    python3 -I check_rigidity.py ../../docs/research/sat-hessian-rewrites/how-wide/data/supplement/chains.json
    python3.11 -I effective_size.py

`SHA256SUMS` covers every file in this folder except itself.
