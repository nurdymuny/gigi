# Why better fragment assignments barely change molecule ranking

This is a post-fit diagnosis of the already opened F2 development cohort. It does not fit a model, select a new hyperparameter, or open a fresh validation or test measurement. The candidate identities in the holdout reservation are read only to verify the seal and reject overlap before development measurements are loaded.

The main finding is that the declared mean assignment objective survives the eight-feature representation exactly. Voracity improves that objective on many candidates, including wrong candidates. Those improvements usually do not change the identity ordering under the existing fitted ranking heads. The files available here cannot establish whether richer, discarded graph structure would have been predictive.

## Frozen inputs and replay

The script reads the CASMI repository at `C:/Users/nurdm/OneDrive/Documents/voracity-casmi26` and its existing local cache at `%LOCALAPPDATA%/DavisGeometric/voracity-casmi26`. It verifies the F2 source freeze, prior baseline fold hashes, development input hashes, census-to-query identity alignment, all 1,280 feature-file hashes, and the reservation hash before calculating diagnostics.

It reconstructs the saved baseline offsets and all fifteen candidate-score vectors for greedy, Voracity, and MILP across five outer folds. Each reconstructed vector must match its archived SHA-256 exactly, and its reciprocal ranks must equal the archive. These checks passed.

The cohort has 1,280 molecules and 165,444 candidate entries. There are 940 queries with common spectra and 340 unchanged baseline fallbacks. Among the usable queries there are 112,934 candidate entries, 934 present true identities, six absent true identities, and ten single-candidate lists. True-versus-wrong diagnostics therefore use 924 queries. No new candidate shortlist is created.

Reproduce in the existing CASMI Python environment:

```powershell
Set-Location C:/Users/nurdm/OneDrive/Documents/gigi
& C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe -B research/fragment_f2_diagnosis_20261207/diagnose.py
```

The local sandbox can make the base Python interpreter inaccessible even when this environment works in a normal terminal. No environment repair was necessary for this run. `diagnostics.json` records the results, source and input hashes, and existing model coefficients. `run.log` is the console receipt. Neither frozen F2 code nor archived F2 results were changed.

## What compression does and does not remove

For an assignment on one spectrum, the first four features are independent of the assignment. In `casmi/f2_fragment_rank.py:7`, the first feature is the sum of the best per-peak unary scores, called \(U\). The fifth feature is \(S-U\), where \(S\) is the assignment objective. Consequently,

\[
S=\phi_0+\phi_4,\qquad
\overline{S}=\overline{\phi}_0+\overline{\phi}_4.
\]

The second identity remains exact when spectra are averaged. For the same candidate and graph, greedy and Voracity have the same \(U\), so

\[
\Delta\overline S=\overline\phi_{4,V}-\overline\phi_{4,G}.
\]

Candidate centering subtracts a constant within the query, which does not change ranking differences. The nonzero stored scales are invertible. A linear ranking head can therefore represent the mean assignment score exactly. This does not mean the fitted head must choose to use that score alone, or that the score identifies the right molecule.

The current summaries do discard node and edge identities, selected-assignment topology, and variation or condition patterns across individual spectra. Those may carry information beyond mean \(S\). The F2 cache stores the already averaged candidate features, so it cannot reveal whether per-spectrum true-versus-wrong advantages cancel, or whether discarded topology is discriminative. Demonstrating either would require a controlled replay that saves those details; it is not an observed conclusion of this diagnosis.

## Assignment gains are real, but they also help wrong identities

The following counts use a tolerance of \(10^{-12}\). Every changed aggregate feature vector in this cache also has a strict increase in mean \(S\); there are zero equal-mean-score/different-feature cases at this tolerance. Thus these particular counts are actual mean objective improvements, rather than changes caused only by equivalent-assignment tie breaking.

| Penalty κ | Candidate vectors with strict mean S gain | True vectors among them | Wrong vectors among them |
|---|---:|---:|---:|
| 0.25 | 26,117 | 492 | 25,625 |
| 0.5 | 27,025 | 513 | 26,512 |
| 1.0 | 27,576 | 537 | 27,039 |

There are far more wrong identities than true identities in each candidate list, so the counts alone do not imply a bias toward wrong identities. At κ=0.5, 6,395 of 20,168 wrong entries inside the baseline top 25 change (31.7%), and 20,117 of 91,832 wrong entries below it change (21.9%). Most changed entries are below the baseline top 25 in absolute number. These entries can still matter after reranking; no cutoff is imposed here.

For the 924 queries with both a present truth and at least one wrong identity, the paired comparison is more useful:

| κ | Mean S gain for truth | Mean S gain for best baseline wrong candidate | Mean paired advantage | Positive / negative / zero paired advantage |
|---|---:|---:|---:|---:|
| 0.25 | 0.0016901 | 0.0012479 | 0.0004421 | 299 / 201 / 424 |
| 0.5 | 0.0035544 | 0.0025898 | 0.0009646 | 311 / 200 / 413 |
| 1.0 | 0.0087755 | 0.0074095 | 0.0013660 | 322 / 199 / 403 |

At κ=0.5, 511 of these true identities improve in \(S\), and 422 of the corresponding strongest baseline wrong identities improve too. The median paired advantage is zero at all three penalties. The positive average is descriptive development evidence; it does not establish a generalization gain.

## Hold the ranking head fixed

The archived comparison refits the ranking head and selects κ separately for each assignment method. That is a fair pipeline comparison, but it does not isolate the effect of replacing the assignments.

This diagnostic freezes each saved host's κ, scale, coefficients, baseline offsets, candidate universe, and fallback behavior. It substitutes the other method's features computed at that same κ. It never fits a replacement head. Results are conditional on the host's existing fitted head; they are not an upper bound on what a retrained model could do.

| Comparison | MRR change | Better / worse / unchanged queries | Top-1 count change |
|---|---:|---:|---:|
| Archived separately fitted Voracity minus greedy | +0.0005338542 | 3 / 1 / 1,276 | +1 |
| Frozen greedy head, replace all assignment summaries with Voracity | +0.0001432292 | 2 / 1 / 1,277 | 0 |
| Frozen Voracity head, replace all assignment summaries with greedy | −0.0001432292 | 1 / 2 / 1,277 | 0 |

On the greedy host, replacing only the objective feature changes MRR by +0.0000130208: one query improves, none worsen, and 1,279 stay equal. Replacing only support gives the same small change; coverage and ppm individually cause no reciprocal-rank changes. These interventions are not additive: rank is a discontinuous function of combined scores.

All saved greedy and Voracity heads give the objective feature a positive coefficient. It is not simply omitted. Under the frozen greedy head, replacing all summaries changes true-versus-best-wrong margins positively on 316 usable queries and negatively on 216, but causes no strict first-place margin crossings. A score can change materially on low-ranked candidates while reciprocal rank stays identical.

The separately fitted comparison combines feature changes, different κ choices in two folds, and changes to fitted coefficients and scales. The difference between its gain and the fixed-head gain should not be described as a clean causal allocation to one of those factors.

## Score candidates by the objective directly

As another unfitted diagnostic, rank the existing candidate list by mean \(S\) on usable queries and retain the same baseline fallback on unavailable queries. This is not a proposed selected pipeline and was not assessed on fresh data.

| κ | Greedy S-only MRR | Voracity S-only MRR | Difference | Better / worse queries |
|---|---:|---:|---:|---:|
| 0.25 | 0.7414941 | 0.7409924 | −0.0005017 | 15 / 31 |
| 0.5 | 0.7473268 | 0.7459801 | −0.0013467 | 23 / 33 |
| 1.0 | 0.7227209 | 0.7221958 | −0.0005251 | 41 / 74 |

Improving the assignment objective does not monotonically improve molecule ranking. This does not prove every objective improvement is unhelpful or that the objective has no useful signal. It does show that objective maximization and identity discrimination are distinct tasks on these candidate sets. Exact MILP S-only ranking also trails greedy S-only ranking at all three κ values. In the archived separately fitted pipeline, MILP and greedy differ by only −0.0000009301 MRR (two queries better, three worse).

## What this supports changing

The current evidence favors improving the discrimination carried by the representation or score before spending more on exact search. The declared mean objective is retained, its gains reach the fitted head, and a stronger optimizer does not by itself deliver a ranking advantage.

A useful next instrument would preserve per-spectrum and graph-level details for a fixed, development-only sample, then test whether they contain candidate-discriminating information that is absent from these summaries. That should compare the same candidates, graphs, evidence, and search budgets; include the current coverage and MILP baselines; separate true-versus-wrong gains from absolute assignment gains; and keep fresh data sealed until a new method is frozen. These are proposed diagnostics, not experiments run here.

This analysis does not establish a universal ceiling, show that compression is harmless for every representation, or prove that Voracity cannot help molecule ranking. It localizes the demonstrated bottleneck: optimizing the present graph score is a weak lever for changing the present identity ranks.
