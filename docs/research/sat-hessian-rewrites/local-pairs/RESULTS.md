# Local pairs and the halfway test

The [registered test](REGISTRATION.md) (91ea234c) asks whether a pair relation forces a violation where both single-bit tests see none. It does on the two structured controls. **It did not do so on any of the 17 eligible random cases.** This tests one specified matching, not all local observables.

## What the cuts measure

I count changes of the XOR of two variables, compared with the starting solution. In a disjoint matching, changing any one bit changes this count by at most one. A path must visit the integer midpoint, but it need not pass through a particular assignment there. I therefore minimize the number of violations over the entire midpoint slice, including variables on which the endpoints agree. The exact slice minimum is a lower bound on the path peak. A satisfying midpoint witness only rules out that particular lower bound.

| Control | Hamming | Matched singles | Local XOR | Rotated XOR | Direct walk peak |
|---|---:|---:|---:|---:|---:|
| K4 | 0 | 0 | 4 | 0 | 6 |
| Triangular prism | 0 | 0 | 3 | 3 | 8 |
| joint9 | 1 | – | – | – | 2 |

The first two are the parity construction of [Theorem 3](../missing-pattern-review-2026-12-24.md#7-challenging-the-premise). Their local pairs span two vertex triples rather than a single clause. At half phase, the cut costs at least four edges in K4 or three in the prism. Changing b and d on the selected vertices attains the cost. The single-bit minima are zero because the free variables can realize the required counts without changing phase.

**Why rotation did not erase the prism signal.** Rotating partners preserves the parity of the count, since the XOR of all pair readings is the XOR of all their individual bits. In the prism the midpoint is three, so an odd number of vertices have changed phase. This forces a nonempty proper cut, with at least three edges. Taking one triangle as the changed set realizes three even after rotation, since all a bits stay zero. On K4 the midpoint is two, which is even. Setting a and b to one at just one vertex, adjusting t and incident edge variables to satisfy the constraints, gives two rotated changes at zero cost. The prism result alone would not establish a locality advantage.

## Random panel

All 24 formulas were retained. Five were unsatisfiable, and two of the 19 satisfiable cases had just one differing variable, so only Hamming was tested there. There were no timeouts or capped minima.

| n | Draws | Satisfiable | Matched | Positive Hamming | Positive singles | Positive local | Positive rotated |
|---|---:|---:|---:|---:|---:|---:|---:|
| 24 | 8 | 7 | 6 | 1 | 1 | 1 | 1 |
| 32 | 8 | 6 | 6 | 1 | 1 | 1 | 1 |
| 40 | 8 | 6 | 5 | 3 | 2 | 1 | 1 |
| Total | 24 | 19 | 17 | 5 | 4 | 3 | 3 |

All positive random minima were one. The local and rotated tests agreed case by case. The three positive cases (420240, 420327, 420401) were already positive on both single-bit tests. Hamming alone caught 420404; Hamming and matched singles caught 420406, which the pair tests missed. The rotated lists retain some co-clause contacts, recorded in the evidence.

For 420240 and 420401 the direct walk also peaks at one, so the **exact discrete barrier is one**. For 420327 it lies between one and two, and for 420404 and 420406 between one and three. Six other direct walks have peak zero, proving connectivity at zero for those endpoints. The remaining eight have a zero lower bound and a positive upper bound. A positive walk cost by itself does not prove a barrier. The known joint9 path from the earlier study attains one even though this greedy walk reaches two.

## Reproduction and limits

Run `python -B verify.py` with z3-solver 5.3.1 to check [evidence.json](evidence.json). The [generator and solver](run.py) regenerate the panel and write new evidence; use a scratch copy for regeneration. The file records signed one-based literals, bit strings in index order, the ordered matching, local and rotated co-clause counts, midpoint minima and witnesses, and the walk as a list of flip indices. The verifier checks 79 slice witnesses directly, all 22 walks, and 43 unsatisfiability queries using a separate cardinality encoding in the same solver. These queries cover the five unsatisfiable formulas, 19 distance maxima and 19 positive slice minima. They are solver checks, not independently checked proof traces.

SHA-256 of evidence.json: `49c1884ea10307245abc8970343ffbc223dbb99a83b3c9ae33f61144bdb5a659`.

The random endpoints were selected for distance from the first model. The random matching uses co-clause pairs, whereas the positive controls use known relations two triples apart. The result does not test recovery of those relations from the formula. It does not establish or exclude a linear barrier at density 4.2, and says nothing about P versus NP. A single midpoint discards information about which witnesses can be reached from one another.
