# Registration: likely-fragment weighting (H3)

Bee Rosa Davis · 8 December 2026 · **Registered before any code for this test is written or run.**

**Background.**
- **Exact peak-to-fragment transport on masses alone** is the best geometric ranker so far: MRR@25 0.401 on 1,280
  development queries ([`RESULT-STRUCTURAL.md`](RESULT-STRUCTURAL.md)).
- **Two registered structural tests were negative.** Both built structure from every possible bond cut.

**The working explanation.** A candidate's catalogue weights every enumerated fragment equally, whether or not it
ever forms. Real spectra show only the fragments that do form.

**This test changes one thing:** how much weight each candidate fragment carries. Nothing else.

## Hypothesis

**H3.** Weighting each candidate fragment by its estimated probability of appearing improves identification over
uniform weights, with everything else held fixed:
$\mathrm{MRR}@25(\mathrm{M5})>\mathrm{MRR}@25(\mathrm{M0})$.

It is tested one-sided at level 0.025, and reported beside H1 and H2.

| Label | Score | Fragment weights |
| --- | --- | --- |
| **M0** | Exact transport, $\alpha=0$ (`tlb_arm.score`), as registered for H1 | Uniform over mass classes (the H1 baseline, recomputed by the same code) |
| **M5** | The same exact transport, $\alpha=0$ | $\kappa_A\propto\big(\sum_{f\in A}\hat p(f)\big)^{\gamma}$ over each mass class $A$ |

Everything else is identical to M0:
- the objects, void, H-shift nodes, precursor and root;
- $\tau$, $\lambda$, $\rho$ and $\nu$;
- the data, folds, metric, ties and degenerate rules.

The root keeps its weight $\rho$; only the $1-\rho-\nu$ shared among fragment classes is redistributed.

## The fragment-probability model

**What it predicts.** A logistic regression for the probability that a fragment of a molecule is observed. The
label is whether its mass class matches some peak of the molecule's own spectra under the frozen legacy rule:
`fragment_graph.match_mask`, tolerance $\max(0.01\,\text{Da},15\,\text{ppm})$, the adduct deltas and H shifts
$-2..2$.

**Features** (declared now; nothing else):
1. the number of cuts, one-hot for 1 and 2 (the uncut molecule is the root and is not modelled);
2. for each cut bond, its RDKit type, counted: single acyclic, single in ring, double, aromatic, triple;
3. for each cut bond, its atom pair, counted: C–C, C–N, C–O, C–S or C–P, and heteroatom–heteroatom;
4. the fragment's share of heavy atoms, and its square;
5. whether the fragment contains N, and whether it contains O;
6. the fragment's neutral mass divided by the molecule's neutral mass;
7. an intercept.

**How it is fitted.**
- L2-regularised maximum likelihood, penalty 1.0 on every coefficient except the intercept.
- Separately for each outer fold.
- Using only that fold's **training identities** (`outer_stage/training_ids`) and their true molecules' fragments
  and spectra.
- The fold's external queries and the sealed reservation are never read in fitting. This is enforced by an
  assertion that the fitting set and the external set are disjoint.

**The exponent.** $\gamma\in\{0.5,1,2\}$, chosen per fold to maximise MRR@25 on that fold's inner training
identities, as before. $\gamma=0$ reproduces M0 exactly.

## Gates

- **G0-L, before any real score.**
  1. On synthetic fragments with planted coefficients, the fit recovers their signs and ranks them correctly.
  2. $\gamma=0$ reproduces the M0 scores bit for bit on synthetic objects.
  3. Every fold's fitting set is disjoint from its external set, and from the reservation.
  4. Fitting and scoring are deterministic: two runs give identical coefficients and scores.
- **G2-L, development result.** Pool the outer predictions and take a paired query bootstrap (10,000 resamples, seed
  20261208) of $\mathrm{MRR}(\mathrm{M5})-\mathrm{MRR}(\mathrm{M0})$.
  - H3 is supported only if the one-sided 97.5% bound is above 0 **and** improved queries outnumber worsened ones.
  - The counts are always reported.
- **Diagnostics, reported but not gates.**
  - The model's AUC for "this fragment appears", on each fold's external queries' true molecules. That shows
    whether the weighting is calibrated at all.
  - The size-bias control as before.
  - The coefficients.
- **Not in this run.** The sealed holdout. It is considered only if H3 is supported, and only by a separate decision.

## What each outcome would mean

- **Supported.** Knowing which fragments really form turns structure from noise into signal, and the geometric score
  improves with nothing learned outside the fragment weights.
- **Not supported.** Even with fragment formation estimated from data, this fragment-level weighting adds nothing to
  exact mass transport. The remaining structural option is the explained-subgraph representation, which would be
  separately registered.
