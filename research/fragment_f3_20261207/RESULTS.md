# F3 spectrum-resolved fragment ranking: audited development results

Bee Rosa Davis — 7 December 2026

This report transcribes completed, independently audited receipts. It does not fit a model,
choose another hyperparameter, inspect new measurements or recompute performance metrics.
The comparison uses all 1,280 opened development molecules, their original full candidate
lists and five outer folds. The fresh validation and test measurements remain sealed.

**Every MRR in this report is a development score, not a Kaggle leaderboard score.**
Different data and evaluation conditions prevent a direct comparison with the competition
leaderboard. These results establish neither a leaderboard position nor an expected submission score.

See the [frozen protocol](PROTOCOL.md), [pre-fit energy correction](ENERGY_AMENDMENT.md)
and [numerical replay amendment](REPLAY_AMENDMENT.md), plus the
[methodological limits](README.md#what-this-comparison-can-establish).

## Complete prespecified result table

MRR@25 is higher when the correct molecule occurs nearer the top of the candidate list.
Zero choices count outer folds whose inner selection retained the unchanged baseline.

| Pipeline | Columns | MRR@25 | Correct first choices | Zero choices / 5 |
|---|---:|---:|---:|---:|
| B0 saved baseline | — | 0.855370717 | 994 | — |
| B1 nonrelational — means | 4 | 0.860753591 | 1007 | 0 |
| B1 nonrelational — rich | 14 | 0.861567131 | 1008 | 0 |
| B1 nonrelational — rich, energy block removed | 14 | 0.861024596 | 1007 | 0 |
| Greedy — means | 8 | 0.862087296 | 1009 | 0 |
| Greedy — rich | 38 | 0.864697295 | 1016 | 0 |
| Greedy — rich, energy block removed | 38 | 0.864262052 | 1015 | 0 |
| Voracity — means | 8 | 0.861228589 | 1007 | 0 |
| Voracity — rich | 38 | 0.863510597 | 1013 | 1 |
| Voracity — rich, energy block removed | 38 | 0.862214653 | 1011 | 0 |
| Strict MILP — means | 8 | 0.861228589 | 1007 | 0 |
| Strict MILP — rich | 38 | 0.864901967 | 1017 | 0 |
| Strict MILP — rich, energy block removed | 38 | 0.862716064 | 1011 | 0 |
| Parent links removed — means | 8 | 0.861919604 | 1008 | 0 |
| Parent links removed — rich | 38 | 0.864838517 | 1016 | 0 |
| Parent links removed — rich, energy block removed | 38 | 0.864499899 | 1014 | 0 |

These are fixed-kappa (0.5) comparisons. Every fitted pipeline receives the same
training-only scale estimation, listwise objective, penalty grid and zero option.
The rich B1 control has fewer columns than the relational representations; the two
query-level availability columns cancel under candidate centering.

## Every prespecified paired comparison

Intervals use 2,000 paired molecule-bootstrap draws, seed 628431. They condition on
the fitted development models, are not adjusted for all comparisons, and are not fresh
confirmation after repeated development. A positive numerical mean alone is not a passed gate.

| First minus reference | MRR difference | Descriptive 95% interval | Better / worse / equal |
|---|---:|---|---:|
| B1 nonrelational — rich minus B1 nonrelational — means | +0.000813540 | [-0.002115614, +0.003714475] | 16 / 14 / 1250 |
| B1 nonrelational — rich minus B1 nonrelational — rich, energy block removed | +0.000542535 | [-0.001597385, +0.002747776] | 9 / 8 / 1263 |
| B1 nonrelational — rich minus B0 saved baseline | +0.006196414 | [+0.002430176, +0.010013217] | 31 / 18 / 1231 |
| Greedy — rich minus B1 nonrelational — rich | +0.003130164 | [-0.000451293, +0.006862307] | 28 / 16 / 1236 |
| Greedy — rich minus B0 saved baseline | +0.009326578 | [+0.004706165, +0.014228603] | 45 / 18 / 1217 |
| Greedy — rich minus Greedy — means | +0.002609998 | [-0.000699577, +0.005887613] | 22 / 12 / 1246 |
| Greedy — rich minus Greedy — rich, energy block removed | +0.000435243 | [-0.002473235, +0.003429608] | 14 / 13 / 1253 |
| Greedy — rich minus Parent links removed — rich | -0.000141222 | [-0.002788519, +0.002363869] | 14 / 13 / 1253 |
| Strict MILP — rich minus B1 nonrelational — rich | +0.003334836 | [+0.000206922, +0.006762308] | 25 / 16 / 1239 |
| Strict MILP — rich minus B0 saved baseline | +0.009531250 | [+0.005124392, +0.013991402] | 41 / 15 / 1224 |
| Strict MILP — rich minus Strict MILP — means | +0.003673377 | [+0.000407179, +0.007222514] | 23 / 13 / 1244 |
| Strict MILP — rich minus Strict MILP — rich, energy block removed | +0.002185902 | [+0.000011253, +0.004599904] | 17 / 10 / 1253 |
| Strict MILP — rich minus Parent links removed — rich | +0.000063450 | [-0.002868990, +0.003065632] | 16 / 16 / 1248 |
| Parent links removed — rich minus B1 nonrelational — rich | +0.003271386 | [-0.000020313, +0.006850036] | 24 / 13 / 1243 |
| Parent links removed — rich minus B0 saved baseline | +0.009467800 | [+0.004987706, +0.014121042] | 41 / 16 / 1223 |
| Parent links removed — rich minus Parent links removed — means | +0.002918913 | [-0.000214690, +0.006245348] | 21 / 12 / 1247 |
| Parent links removed — rich minus Parent links removed — rich, energy block removed | +0.000338618 | [-0.001863310, +0.002407816] | 10 / 9 / 1261 |
| Voracity — rich minus B1 nonrelational — rich | +0.001943467 | [-0.001775422, +0.005845632] | 24 / 21 / 1235 |
| Voracity — rich minus B0 saved baseline | +0.008139881 | [+0.003304687, +0.013217741] | 38 / 20 / 1222 |
| Voracity — rich minus Greedy — rich | -0.001186697 | [-0.003512123, +0.001243098] | 9 / 17 / 1254 |
| Voracity — rich minus Strict MILP — rich | -0.001391369 | [-0.004419992, +0.001570126] | 11 / 17 / 1252 |
| Voracity — rich minus Parent links removed — rich | -0.001327919 | [-0.004803820, +0.002292027] | 14 / 23 / 1243 |
| Voracity — rich minus Voracity — means | +0.002282008 | [-0.001044689, +0.005958935] | 19 / 13 / 1248 |
| Voracity — rich minus Voracity — rich, energy block removed | +0.001295945 | [-0.002027062, +0.004694561] | 18 / 15 / 1247 |

## Gates recorded by the frozen runner

The representation gate requires a lower interval endpoint above zero against B0,
B1 rich and the method's own mean-feature version. The energy gate compares the rich
pipeline with its independently fitted no-energy version. Neither is a causal chemistry test.

| Method | Representation gate | Energy gate |
|---|---|---|
| Greedy — rich | Does not pass | Does not pass |
| Voracity — rich | Does not pass | Does not pass |
| Strict MILP — rich | Pass | Pass |

## Measurement availability and retained evidence

There are 940 common-spectrum queries and 340 exact baseline fallbacks. The original solver bank contains 3,951 common spectra and 451,872 candidate–spectrum graphs; all 451,872 MILP runs have the stored strict numerical certificates.

The corrected energy audit records:

- 2,542 single-energy spectra;
- 961 mixed-energy spectra, retained in means/variability but excluded from scalar slopes;
- 448 spectra with missing energy;
- 734 slope-eligible queries using 2,458 spectra;
- 0 slope samples using unknown condition strata.

The initial scalar decoder discarded array-valued energies. Its rejected aggregates and
receipts remain archived. The corrected bank preserves original energy lists and unchanged
per-spectrum measurements; only audited energy-v2 aggregates enter this report.

A separate numerical replay correction occurred **after thirteen fold-0 pipelines had
already been fitted and scored**, before complete F3 results. This was not a pre-outcome
amendment. Replay now preserves the fitter's array memory order instead of converting it
to C order before candidate centering. The model-fitting implementation, features, folds,
penalties and selection rules are unchanged; all thirteen prior models, inner options,
choices and predictions match the preserved partial outputs exactly. The energy correction
described above preceded all F3 fits. See [REPLAY_AMENDMENT.md](REPLAY_AMENDMENT.md).

## Computation

These are stored sums of solver elapsed seconds across concurrent workers, not wall-clock
runtime, Kaggle runtime or native GIGI throughput. Greedy/Voracity receive the same maximum
assignment-evaluation allowance; MILP has a separate time/node allowance. Its work measure differs.

| Solver | Sum of solver seconds | Recorded budget exhaustions |
|---|---:|---:|
| Greedy | 1724.779 | 0 |
| Voracity | 14509.616 | 7,384 |
| Strict MILP | 4288.660 | 0 |
| Parent links removed | 2238.324 | 0 |

The corrected ranking run took 153.711 wall-clock seconds.
Its saved timing includes admission, opened-bank loading, all fits, exact replays, paired intervals, partial parity. It excludes initial interrupted run, energy bank construction and independent final audit.


## Verification

The independent ranking audit replayed 300 candidate-score vectors, verified 75 inner selections and reconstructed 299 nonzero-head stationarity certificates. It recomputed 24 paired intervals. The maximum recomputed numerical stationarity gap was 1.55685e-11.

The [full-suite receipt](test-suite-replay-v2.json) records **42 passing synthetic tests**. The renderer checks its test-source hashes; it does not execute tests.

The following hash-checked receipts record **21/21 executed source-removal controls** failing their intended tests, with intact and restored suites passing:

| Receipt | Killed source-removal controls |
|---|---:|
| [feature-controls.json](feature-controls.json) | 7 |
| [ranking-controls.json](ranking-controls.json) | 4 |
| [feature-controls-v2.json](feature-controls-v2.json) | 5 |
| [pipeline-controls.json](pipeline-controls.json) | 4 |
| [replay-controls.json](replay-controls.json) | 1 |

The supplementary graph-to-ranker fixture holds root flags, F2 scores, means and
variances equal. Only rooted relationship–energy slopes distinguish the planted candidates;
deleting parent links removes separation under the frozen fitted head. These controls verify
the instrument, not a claim that real candidate graphs are measured reaction pathways.

## Receipts and notebook

- [Full-precision results](energy-v2/evidence-replay-v2/results.json)
- [Independent ranking audit](energy-v2/evidence-replay-v2/audit.json)
- [Ranking input freeze](energy-v2/evidence-replay-v2/ranking-freeze.json)
- [Corrected-bank admission](energy-v2/evidence-replay-v2/v2-admission.json)
- [Exact parity with original partial models](energy-v2/evidence-replay-v2/partial-parity.json)
- [Corrected ranking runtime](energy-v2/evidence-replay-v2/run-timing.json)
- [Numerical replay correction](REPLAY_AMENDMENT.md)
- [Complete synthetic test receipt](test-suite-replay-v2.json)
- [Solver bank audit](bank-audit.json)
- [Corrected energy audit](energy-v2/energy-audit.json)
- [Feature freeze](energy-v2/full-feature-freeze.json)
- [Private notebook preparation](../casmi_submission_readiness_20261207/README.md)
- [Private Kaggle scaffold](https://www.kaggle.com/code/missgigi/voracity-casmi-spectrum-relationships/edit)

The notebook is a private, unexecuted preparation scaffold. It does not yet contain a trained
inference adapter or frozen submission model. This local report does not upload data, publish
code, submit predictions or open the fresh holdout.
