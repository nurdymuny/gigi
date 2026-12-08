# Registration: the Riemannian arm, run first

Bee Rosa Davis · 8 December 2026 · **Registered before any competition data is read for this study.**
This fixes the Riemannian arm (M2 and M3) of
[`REGISTRATION-DRAFT.md`](REGISTRATION-DRAFT.md) to run alone, as decided today. The mathematics is in
[`mathematics.pdf`](mathematics.pdf), Section 5. The code is in `research/geometric_ranker_20261208/fr_arm.py`. The
mechanism gates (`g0r_mechanism.py`, receipt `g0r-mechanism.json`) all pass on synthetic data.

## Hypothesis

**H2.** Within the Fisher–Rao arm, adding the loss structure improves identification:
$\mathrm{MRR}@25(d_{\beta^\ast})>\mathrm{MRR}@25(d_0)$.

H2 is tested at level $0.025$, the first Holm step of the two-contrast family. That keeps the later H1 test valid.

## Fixed choices

- **Kernel width.** $\tau=0.01$ Da, fixed.
- **Weights.** The precursor node and root node each get $\rho=0.1$.
  - Fragment weights are uniform.
  - Peak weights are $\sqrt I$, normalised within each spectrum. The spectra of a query are averaged with equal
    weight.
- **Spectra.** All valid spectra of a query, in the condition-safe selection of the layered study.
  - Peaks go through the legacy `fpnet.prep_peaks`, and its returned intensity squared is the $I$ above, as in
    `build_fragment_inputs.py`.
  - The precursor is the query's precursor m/z.
- **Candidate ion masses.** The cached neutral fragment masses (`pool_frag_mass.npy`, `pool_frag_off.npy`), turned
  into ion m/z by the same adduct deltas and hydrogen shifts ($-2..2$) as `frag.explain_peaks`.
  - Each variant gets an equal share of its fragment's weight.
  - The root is the candidate's precursor ion m/z under the query's adduct.
- **Candidate losses.** Parent→child edges from the RDKit cut enumeration of the fragment-graph code: the child's
  cut set is the parent's plus one cut, inside the parent's component, and the root parents every one-cut fragment.
  - A loss is the parent's neutral mass minus the child's.
  - Every edge gets equal weight.
- **Degenerate cases.**
  - A candidate with no edges, or a query with fewer than two distinct peaks, has an undefined loss density. Its
    loss term is set to the maximum, $\pi$.
  - Such candidates are counted and reported.
- **The grid.** $\beta\in\{0,0.1,0.25,0.5,0.75,0.9\}$.
  - For each outer fold, $\beta^\ast$ maximises MRR@25 on that fold's inner training identities.
  - Nothing else is fitted.
- **Data.** The same 1,280 opened development identities, 165,444 candidate entries, frozen `groups.json` order,
  and five outer folds with inner splits as in the layered study. The fresh reservation is used only as an
  exclusion list.
- **Metric.** MRR@25 over the original candidate lists. A tied group takes its mean rank. A query whose correct
  candidate is absent scores 0, as before.

## Gates

- **G0-R (done).** The mechanism gates on synthetic objects, all passed. One fix was made before any data and is
  recorded in the gate script: the stable arcsine form of the distance.
- **G0-R7, adapter parity (before any score).**
  - On 1,000 random (query, candidate) pairs, the adapter's ion masses must reproduce `frag.explain_peaks` matches
    exactly: the same explained-peak masks.
  - On 200 RDKit graphs, its edge losses must agree with the fragment-graph code's parent links.
  - Any mismatch stops the run.
- **G2-R, development result.**
  - Pool the outer-fold predictions.
  - Take the paired query bootstrap (10,000 resamples, seed 20261208) of
    $\mathrm{MRR}(\beta^\ast)-\mathrm{MRR}(0)$.
  - H2 is supported only if the one-sided 97.5% bound is above 0 **and** the correct candidate's rank improves on
    more queries than it worsens.
  - Improved, worsened and tied counts are always reported.
- **Size-bias control.** Report:
  - the within-query Spearman correlation between score and catalogue size;
  - MRR on size-matched candidate sets, those within 10% of the correct candidate's size.

  If the advantage disappears there, it is reported as size-driven.
- **References.** The legacy greedy explained-intensity MRR and the FPNet-alone MRR on the same identities, quoted
  from existing receipts. They are never combined with M2 or M3.
- **G3-R, sealed holdout.** This is **not** part of this run. The fresh reservation is opened only by a separate,
  later decision of mine, once, on the frozen method.

## Reporting

The report gives:
- MRR for every $\beta$ on every outer fold, and the chosen $\beta^\ast$;
- the paired interval and the rank-movement counts;
- the size-bias control and the degenerate-case counts;
- the code hash and the input file hashes.

The result is reported whether it supports H2 or not.
