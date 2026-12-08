# Registration: the exact structural arm (local-profile transport)

Bee Rosa Davis · 8 December 2026 · **Registered before any competition data is scored for this arm.**
The fused Gromov–Wasserstein arm could not be computed exactly: conditional gradient lands 8–10% above SCIP's
global optimum even at 5×8 nodes (`g0f-gates.json`). As decided today, it is replaced by the exact structural arm
of [`mathematics.pdf`](mathematics.pdf) (amended section, Proposition 1).
- **Code:** `research/geometric_ranker_20261208/tlb_arm.py` (score), `fgw_arm.py` (objects),
  `tlb_casmi.py` (runner).
- **Mechanism gates:** all seven pass on synthetic data (`g0t-gates.json`).

## Hypothesis

**H1.** Including structure, as each node's local distance profile, improves identification over masses alone:
$\mathrm{MRR}@25(\Delta_{\alpha^\ast})>\mathrm{MRR}@25(\Delta_0)$.

$\Delta_0$ is exactly the structure-free assignment problem. H1 is tested at level $0.025$, a Bonferroni share of
the two-contrast family; H2 was tested at $0.025$ and not supported.

## Fixed choices

**Objects** (`fgw_arm.py`):
- **Features.** $d_\Omega$ with $\tau=0.01$ Da and void cost $\lambda=1.5$.
- **Weights.** Precursor/root weight $\rho=0.1$ and void weight $\nu=0.3$ on each side. Peak weights are $\sqrt I$
  per spectrum, with spectra averaged.
- **Candidate structure.**
  - Nodes are (mass class, H shift $-2..2$, adduct).
  - $C_c$ is the Hausdorff cut distance between classes plus $|\Delta\text{shift}|$, CAP across adducts, capped
    at $\Lambda=6$.
  - The root class gets $\rho$.
- **Spectrum structure.** $C_q$ is shortest paths with edge cost $1+\min_\ell|\Delta m-\ell|/0.01$ over the frozen
  50-loss library (`fgw-loss-library.json`: structure-only, from 2,000 pool molecules), capped at 6.
  Precursor nodes are per adduct.
- **The void.** At distance 6 from every node, on both sides.
- **Inputs.** As in the Riemannian arm (G0-R7 parity passed): F3 prepared peaks; precursors from
  `train.parquet` by source row; cached fragment classes; RDKit cut enumeration with the repository's
  `enumerate_fragments`.
  - Ion masses use `frag.ion_deltas(adduct)[0]` for each adduct present. The F3 scope is `[M+H]+` and `[M-H]-`
    only.
  - A refused enumeration would get the cached classes with no structure (all off-diagonal $C_c=6$), counted and
    reported.

**The grid.** $\alpha\in\{0.25,0.5,0.75\}$.
- $\alpha^\ast$ maximises MRR@25 on each outer fold's inner training identities.
- Nothing else is fitted.

**Data, folds, metric, ties and degenerate queries.** Identical to the Riemannian registration:
- 1,280 opened identities and the frozen `groups.json`;
- the outer folds and inner training ids of `ranking-development-v2`;
- MRR@25 with mean rank for ties;
- the sealed reservation used as an exclusion list only;
- queries without spectra or without the true molecule score 0.

## Gates

- **G0-T (done).** W1 exactness, pseudometric on computed values, LP exactness against HiGHS, invariance, planted
  structure 30/30, planted mass 30/30, and the stability bound.
- **G2-S.** Pool the outer predictions and take a paired query bootstrap (10,000 resamples, seed 20261208) of
  $\mathrm{MRR}(\alpha^\ast)-\mathrm{MRR}(0)$.
  - H1 is supported only if the one-sided 97.5% bound is above 0 **and** improved queries outnumber worsened ones.
  - The counts are always reported.
- **Size-bias control.** As in the Riemannian registration.
- **Not in this run.** The sealed holdout.

## Reporting

The report gives:
- MRR for every $\alpha$ on every fold, and $\alpha^\ast$;
- the paired interval and the movement counts;
- the size control;
- the degenerate counts;
- the code hashes;
- the cross-machine agreement, if sharded.

The result is reported either way.
