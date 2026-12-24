# The flat faces and the connections between them

The [proof](PROOF.md) and [registration](REGISTRATION.md) were pushed as 97760d4a before the checks. The two questions have different answers. Local flat directions are abundant on the larger examples. Connectivity requires keeping the possible transitions between faces, even when the faces do not intersect.

## The finite calculation

The rational gate passed. The displayed decimals are rounded, not inputs to the decisions.

| Quantity | Value from the enclosure | Required |
|---|---:|---:|
| Free-coordinate exponent upper bound | -0.000242112869 | below -0.00024 |
| Pair-count exponent upper bound | -0.023530644585 | below -0.023 |
| Unused-coordinate exponent upper bound | -0.000238970963 | below -0.00023 |
| Minimum dimension fraction from the graph bound | 0.001840559500 | above 0.0018 |

In particular, for the independent model with n a multiple of five and at least one million, the chance of any exception to the simultaneous face guarantee is less than $10^{-90}$. This is an analytic bound on the unconditional formula law. It does not give a probability of satisfiability, and the smaller calculations below do not estimate this tail.

## What must be kept to preserve connectivity?

The full Boolean cube and the partial-assignment graph with at most one conflict gave **identical component labels for every low vertex in 44 of 44 comparisons**, including four empty sublevels. Requiring literal intersection instead disagreed in 26 of 44, with no disagreements at zero budget.

| Formula and budget | Low vertices | Maximal admissible cubes | True components | Intersection only |
|---|---:|---:|---:|---:|
| Six mixed clauses, 0 | 2 | 2 | 2 | 2 |
| Six mixed clauses, 1 | 8 | 6 | 1 | 2 |
| joint9, 0 | 2 | 2 | 2 | 2 |
| joint9, 1 | 530 | 320 | 1 | 50 |
| 631701, 0 | 6 | 5 | 2 | 2 |
| 631701, 1 | 59 | 34 | 2 | 5 |
| 631701, 2 | 208 | 114 | 1 | 17 |

For the six mixed clauses, at budget one the whole Boolean cube is available. Only the six edges incident to constant corners guarantee five clauses. The two stars do not intersect, but a flip between their leaves is legal. This is why one conflict matters. For joint9 the single mobile violation joins two otherwise isolated solutions. An intersection-only graph loses that connection.

The panel checked 2,556 low vertices and 5,799 low edges at the largest registered budget for each formula. Each was checked once; a face at a smaller budget has the same clausewise condition. The exact maximum in §5 was computed by branching on forbidden sets and cross-checked by enumerating subsets for n at most 12. For joint9 the recursion was checked directly. All parallel endpoint failure sets agreed. The single positive triple gives a simple warning: all three coordinates can be flipped individually from all true, but only two can be free together. The mutation freeing all three failed as required, with normalized energy 1/64 at the center and 1 at all false.

## Larger archived examples

The generator and endpoint search were replayed from [the earlier source](../../../research/sat-escape-or-margin-20261224/scripts/barrier.c). The first three endpoint distances matched the archived logs. At n=2000, seed 2, the first search reached the registered cap of two million flips. The second succeeded; its starting random state follows the capped search, so that solution is not identified with the old second endpoint. No distance comparison is claimed for this row. No replacement or budget change was made.

| n | Seed | Endpoint | Free single flips | Simultaneous dimensions | Additional dimensions on incident edges: min / median / max |
|---:|---:|:---:|---:|---:|---:|
| 1000 | 1 | A | 73 | 44 | 42 / 43 / 44 |
| 1000 | 1 | B | 89 | 44 | 40 / 43 / 45 |
| 1000 | 2 | A | 84 | 48 | 46 / 47 / 50 |
| 1000 | 2 | B | 95 | 59 | 56 / 58 / 59 |
| 2000 | 1 | A | 163 | 97 | 94 / 96 / 98 |
| 2000 | 1 | B | 162 | 103 | 98 / 102 / 103 |
| 2000 | 2 | A | capped | — | — |
| 2000 | 2 | B | 161 | 103 | 100 / 102 / 103 |

All seven solutions and all 827 incident satisfying edges passed the exact polynomial checks. The larger dimensions are lower witnesses from a greedy independent set, not maxima. The listed directions all occur in the formula. The 103-dimensional face, for example, certifies $2^{103}$ distinct satisfying corners within one connected region without enumerating them.

For the polynomial check write $r_i=1-a_i s_i$. The energy numerator over 64 is $(r_1r_2r_3)^2$ per clause; the mixed numerator for i,j is $4a_i a_j r_i r_j r_l^2$, and the diagonal numerator for i is $2r_j^2r_l^2$. The comparisons use exact integers at the original and displaced points, including the midpoint of the pivot for an edge. The fixed-true-literal condition, not those point samples, establishes constancy throughout the face.

## Reproduction and limits

Run `python -B run.py` from this directory in the full checkout with Python 3.12. It regenerates [receipt.json](receipt.json), SHA-256 `44efd628d8450e09a11f7f692f147952425510458737aa76667d04797e9ed318`. The [arithmetic](bounds.py), [small panel](small.py), [replay](replay.py) and [polynomial evaluator](check.py) are separate. The receipt records the complete small-case histograms, component counts, search budgets used, and large endpoint and face masks, with variable 1 in the least significant bit.

The large replays cover selected endpoints, not all low assignments. Neither the local dimension nor preservation of the component relation estimates the size of a separating barrier in random 3-SAT at 4.2. No spectral analysis or new random panel was used.
