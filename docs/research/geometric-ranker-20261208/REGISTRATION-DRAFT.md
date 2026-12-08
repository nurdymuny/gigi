# Registration (draft): ranking molecules by structured distance alone

Bee Rosa Davis · 8 December 2026 · **DRAFT for review. Not registered; no code written; nothing run.**
The mathematics is in [`mathematics.pdf`](mathematics.pdf), built from [`mathematics.tex`](mathematics.tex). Every
method choice below refers to a definition or theorem there.

## Why start again

The previous pipeline scored candidates as a frozen neural baseline, plus a linear head on 38 older features, plus
a small graph correction. In the saved scores the geometry moved the score by about 1/1,000 of its spread. That
explains the 1-in-768 rank change and the identical results across rebuilds (mathematics, Section 1).

The idea was never tested: a geometric fingerprint for each molecule, with the ranking read from distance. This
study tests that idea with nothing else in the score.

## The question

For a measured spectrum, does ranking the candidate molecules by a **structured distance**, $\mathrm{FGW}_\alpha$
between the spectrum object and each candidate object, find the correct molecule better when molecular structure is
included ($\alpha^\ast>0$) than when it is not ($\alpha=0$)? Nothing else changes between the two: the same objects,
the same data and the same solver family.

- **H1 (structure helps, compared directly).** $\mathrm{MRR}@25(\alpha^\ast)>\mathrm{MRR}@25(0)$ in the
  fused Gromov–Wasserstein arm.
- **H2 (structure helps, Riemannian).** $\mathrm{MRR}@25(\beta^\ast)>\mathrm{MRR}@25(0)$ in the Fisher–Rao arm
  (mathematics, Section 5).
- **H3 (which geometry), secondary.** The paired difference between M1 and M3.
- **H0.** No reliable difference.

H1 and H2 are the two primary contrasts, tested with a Holm correction at family-wise level 0.05. H3 is reported
with its interval and is not used to declare success.

**Prior evidence leans to H0.** In F3, removing parent links nearly tied the full method. This study must be able
to report H0 as plainly as H1.

## Data

The data is the same admitted development cohort as before:
- 1,280 opened identities and 165,444 candidate entries;
- the frozen `groups.json` order;
- the original five outer folds with their inner splits.

The inputs are:
- the measured peaks with the legacy preprocessing;
- the precursor mass;
- each candidate's RDKit fragment catalogue (at most two cuts), with cut sets and ion masses.

**Not used:**
- FPNet or any pretrained model;
- the 38 common features;
- learned heads;
- answer flags, except to score.

**The fresh reservation stays sealed.** It is opened once, at the end, on a frozen method.

## Methods

| Label | Score | Purpose |
| --- | --- | --- |
| **M0** | $\mathrm{FGW}_0(S_q,K_c)$, exact LP | Structure-free control: the assignment problem (Theorem 2) |
| **M1** | $\widehat{\mathrm{FGW}}_{\alpha^\ast}(S_q,K_c)$, Frank–Wolfe | Structure on |
| **M2** | $d_0(q,c)$: Fisher–Rao on mass densities, closed form | Riemannian, structure off |
| **M3** | $d_{\beta^\ast}(q,c)$: Fisher–Rao on mass and loss densities | Riemannian, structure on |
| R-greedy | Legacy greedy explained-intensity score | Reference only: links to earlier work |
| R-FPNet | Frozen FPNet baseline alone | Reference only: what a learned model gets |

References are reported, never combined with M0 or M1.

**Hyperparameters.** $\alpha,\lambda,\nu,\rho,\Lambda,\tau'$ are chosen on **inner** folds only, from a grid fixed
in this registration before freezing.
- $\alpha$ ranges over $\{0.1,0.25,0.5,0.75,0.9\}$, and $\beta$ over the same grid.
- The Riemannian arm's kernel width is the instrument tolerance $\tau$. It is fixed, not tuned.
- M0 tunes its own parameters on the same inner folds, so neither method gets more tuning.

## Gates

**G0, mechanism (before any real data).**
1. Lemmas 1–2 checked numerically on random objects (triangle inequality, symmetry, zero only on identical
   objects).
2. $\mathrm{FGW}(X,X)=0$.
3. Permuting peaks, fragments or the candidate order leaves every score unchanged.
4. A **planted-structure test.** In synthetic data where the correct candidate differs from decoys only in
   cut-set structure, $\alpha>0$ must rank it first and $\alpha=0$ must tie.
5. A **planted-mass test**, where only masses differ: both must rank it first.
6. Theorem 3 checked numerically: the shift stays within the bound under random mass perturbations.

**G0-R, Riemannian mechanism.**
1. $d_\beta$ checked as a metric on random objects.
2. The stability bound (mathematics, Section 5) checked under random mass shifts.
3. The planted-structure test as in G0, with $\beta$ in place of $\alpha$.
4. Quadrature: grid step $\tau/8$ against $\tau/16$ changes no score by more than $10^{-6}$.

**Size-bias control, both arms.** Report the within-query rank correlation between score and catalogue size
$|F_c|$. Also report each method's MRR on queries whose candidates are size-matched (catalogue sizes within 10%
of the correct one's). A method whose advantage disappears there is reported as size-driven.

**G1, exactness (first arm only; the Riemannian arm is closed form).** On 200 random small (query, candidate) pairs solved exactly as a MIQP, the Frank–Wolfe excess
$\widehat{\mathrm{FGW}}-\mathrm{FGW}$ must have median $\le1\%$ and 95th percentile $\le5\%$ of the within-query
score spread. If this fails, the theorems do not describe the computation, and that is reported.

**G2, development result.** Over the five outer folds, H1 (and separately H2) is supported only if the paired query-bootstrap 95%
interval for $\mathrm{MRR}(\alpha^\ast)-\mathrm{MRR}(0)$ excludes 0 **and** the correct molecule's rank improves on
more queries than it worsens. The counts of improved, worsened and tied queries are always reported.

**G3, sealed holdout.** The method is frozen (parameters, code hash) and run once on the fresh reservation. Same
criterion as G2. There is no second look.

## Anti-masking rule, for any later combination

Only if G2 and G3 both pass may M1 be combined with anything else, and then only under its own registration. In
that registration:
- the share of within-query score variance carried by the geometric term must be reported;
- removing the geometric term must change the correct molecule's rank on at least the fraction of queries fixed
  there.

A combination where geometry moves scores by about 1/1,000 of their spread is refused by construction.

## Execution and cost

- **Where it runs.** Python with POT (network simplex for M0; Frank–Wolfe for M1), deterministic, CPU.
- **Cost.** Estimated 0.05–0.2 s per pair, so 165,444 pairs take about 3–9 core-hours per configuration. G1 times
  this before any fold runs.
- **GIGI.** This does not run in a GIGI engine. If you want it in GIGI, that is a separate port, checked against
  this reference.

## Decisions needed from Bee before registering

1. **The neutral-loss library $L$**, used by the first arm. The Riemannian arm uses every observed mass difference
   and needs no library. Options:
   - a cited literature list;
   - a declared formula enumeration with chemical constraints.

   It must be fixed before data.
2. **The parameter grids** above.
3. **The tolerance.** Absolute 0.01 Da (as drafted) or the exact legacy maximum rule. The legacy rule needs a new
   metric proof.
4. **Fragment weights.** Uniform (as drafted) or from a declared fragmentation model.
5. **Whether to port to GIGI** for the final run.
6. **Whether to keep both arms**, or run the Riemannian arm alone first. It is exact and much cheaper: no
   optimiser, no G1 gate, and about a millisecond per pair.

## What success and failure mean

- **G2 and G3 pass.** Molecular structure, as defined here, improves identification over the best structure-free
  assignment. It does so with geometry as the whole score and a proved stability guarantee.
- **They fail.** Structure, as defined here, does not help ranking on this data. That would be a clean answer for
  the first time, and the record would show it.
