# What the geometry taught me: from a residual ranker to a registered result

Bee Rosa Davis · 9 December 2026 · Research note. Every number here is in a receipt on this branch
(`feat/geometric-ranker-registration`). The confirmation on the sealed test set came
after this note was first written: H3 is **confirmed**, 0.491 → 0.626 on 4,096 fresh molecules
([`RESULT-HOLDOUT-CONFIRMATION.md`](RESULT-HOLDOUT-CONFIRMATION.md)).

## Where I started

I wanted a ranker in which the structure of a spectrum and the structure of a candidate molecule make their match
measurable: geometry first, with search and selection serving it. In
[the postmortem](https://github.com/nurdymuny/gigi/blob/cd8df4ca01326e290e452ab0a8d36176d8e080eb/docs/research/voracity-geometry-first-postmortem-2026-12-08.md) I had to admit that I never tested that. The
system I built scored

$$
s_{qc}=b_{qc}+\tilde x_{qc}^{\mathsf T}\theta+g_\phi(G_{qc},z_{qc}),
$$

a frozen neural baseline, plus a conventional linear head, plus a learned graph correction.

When I measured the saved fold-0 scores:
- across 33,991 candidates, the score spreads by **7.5**;
- replacing greedy assignments by Voracity's moves it by **0.0066**;
- removing the assignments entirely moves it by **0.037**.

The geometry was about one part in a thousand of a score decided by something else. That is why the correct
molecule's rank moved on 1 of 768 queries, and why rebuild after rebuild gave the same numbers. The code was not
broken. The architecture had no room for the idea.

## Step 1: say what the objects are, and prove what the ranking will rely on

Before any code, I wrote down the mathematics ([`mathematics.pdf`](mathematics.pdf)).
- A spectrum and a candidate become the **same kind of object**: finite weighted points with a feature (a mass),
  and a metric between the points that carries structure.
- A void point absorbs peaks with no explanation.
- The ranking is a distance and nothing else.

**Proved, not asserted:**
- every ingredient is a metric;
- with a true distance, two candidates' scores can differ by no more than the candidates differ from each other;
- scores are stable under mass error;
- with structure switched off ($\alpha=0$), the problem is **exactly** the assignment problem that greedy, Voracity
  and the MILP solve.

The last point made the experiments clean: "structure on" against "structure off" changes one thing.

## Step 2: the Riemannian arm (H2), with no correspondence, and a clean no

I mapped each object into the Fisher–Rao manifold of densities: one density for masses, one for mass differences
(losses). I ranked by its closed-form geodesic distance.
- **Before data.** The mechanism gates passed. One numerical fix (a stable arcsine form for $\arccos$ near 1) went
  in before any data, and is recorded.
- **On 1,280 development queries.** MRR@25 was **0.357** with masses alone and **0.361** with structure. The 97.5%
  bound was −0.002, so **H2 is not supported**.
- **What I took from it.** A pure distance, with nothing learned, finds the right molecule far above chance (about
  0.03). Summarised structure added nothing.
- **Reproducibility.** The Mac and Windows shards agreed to $1.8\times10^{-15}$. The true molecule's rank was
  identical in all 1,128 overlapping cases. My own merge helper correctly refused a byte-exact merge over last-bit
  rounding, which made me check that rounding moved no rank.

## Step 3: fused Gromov–Wasserstein, which I could not compute honestly

Gromov–Wasserstein keeps full structure: matched pairs must keep their mutual distances.
- I checked Vayer et al.'s metric theorem against the journal version.
- The exactly-metric version is not computable at this size, and the squared version is a non-convex matching
  problem.
- My gates compared the standard solver with the global optimum from SCIP. Even at 5×8 nodes it landed **8–10%
  high**, and it failed the planted-structure test (11 of 30).
- An entropic start then failed its own marginal check, which my code caught.
- I did not run it on data. The theorems would have described a number we could not compute.

## Step 4: an exact structural arm (H1), and a clear no that pointed somewhere

I replaced it with something exactly computable and provably a pseudometric.
- **The construction.** Each node carries its **local profile**: the distribution of its distances to the rest of
  its own object. The ground cost mixes mass and profile. The score is an exact linear program, equal to a
  Wasserstein distance between the objects' images, so the triangle inequality holds with constant 1 for the
  computed value.
- **The gates** all passed, including planted structure 30 of 30.
- **On data.** Masses alone scored **0.401**, the best geometric score so far. Adding structure gave **0.390**.
  Every fold got worse the more structure it was given (0.40, then 0.39, 0.34, 0.21). **H1 is not supported.**
- **Why.** Both structural tests built structure from **every possible** bond cut. Real spectra show the few
  fragments that actually form. The catalogue's shape was a combinatorial artifact the spectrum could match by
  chance. My earlier F3 finding, that removing parent links barely mattered, said the same thing.

## Step 5: likely fragments (H3), a registered yes

The failures suggested the next hypothesis, which I registered before writing any code.
- **The change.** Keep the exact transport, and change only how much each fragment counts: weight it by the
  probability that it forms.
- **The model.** A small declared logistic model reads the cut bond types, the atoms at the cut, and fragment size
  and composition. It was fitted per fold on training molecules only, with leakage made impossible by assertion.
- **How well it predicts.** On held-out molecules it predicts which fragments appear with AUC **0.81–0.84**.
- **Gates.** $\gamma=0$ had to reproduce the baseline **bit for bit**. The gate caught an $8.7\times10^{-19}$
  difference from arithmetic order. I fixed it to be exact, as registered.
- **Result.**

  | | Uniform weights | Likely-fragment weights |
  | --- | ---: | ---: |
  | MRR@25, 1,280 queries | 0.401 | **0.487** |
  | Gain (97.5% bound) | | **+0.086 (+0.073)** |
  | Correct molecule moved up / down | | **371 / 98** |

- **Breadth.** Every fold improved, and size-matched candidates improved too.
- **Correction (9 December).** Every registered run above weighted peaks ∝ I, not the registered √I: the trace field I
  read as √I was I itself. Rerun as registered, H3 is +0.101 (bound +0.085), 409 up and 134 down, from 0.369 to 0.470.
  It is still supported, on development. H2 and H1 will be rerun the same way. The details, and two pipeline fixes
  found by the confirmation gates, are in [`CORRECTION-2026-12-09.md`](CORRECTION-2026-12-09.md).
- **On the 940 queries with a usable spectrum,** that is about **0.66**, with no neural encoder in the score.

## What I learned

1. **Define the object before the optimiser.** The months spent making the search better (greedy, Voracity, the
   MILP) could not help while the representation was a residual on someone else's score.
2. **Structure helps through formation, not through possibility.** The same geometry, with the same transport,
   moves from worse to clearly better when fragments are weighted by whether they form.
3. **The negatives were information.** H2 and H1 each said "no" for a reason I could name. The reason produced H3.
4. **Gates are where honesty lives.** They caught, before any result counted:
   - a $\sqrt t$ in a Chern–Simons code;
   - a solver 10% off its optimum;
   - a non-feasible warm start;
   - float32 against float64;
   - a numba that would not build;
   - last-bit cross-platform ties;
   - an $8.7\times10^{-19}$ weight difference.

   None of them changed the science. Each would have made it untrustworthy.
5. **Register, then compute, then report either way.** Two of three registered hypotheses failed. Writing that down
   is what makes the third worth believing.

## What is still open

- **Confirmation on the sealed fresh test set** (4,096 molecules, one look, registered at c0a8c6c6).
  - It runs on the exact RDKit the official identity rule requires (2026.03.3).
  - Before any reserved data is read, parity gates require the rebuilt pipeline to reproduce the development
    candidate lists and peaks exactly.
  - **Correction (9 December).** This line said that no reserved data had been read. That was too strong. The
    duplicate-peak audit the frozen extractor requires hashed the peaks of every row, reserved test and validation
    rows included. Its only effect on development was 2 of 50 exclusions. No reserved candidate list, answer or score
    has been read. See [`CORRECTION-2026-12-09.md`](CORRECTION-2026-12-09.md).
- **The 340 out-of-scope development queries.** Their adducts fall outside the prepared scope.
- **Richer structure.** Formation-weighted local profiles, energy-resolved spectra, or the explained subgraph. Each
  is a new hypothesis, and gets its own registration.

## The record

| Step | Registration | Result |
| --- | --- | --- |
| Mathematics | [`mathematics.pdf`](mathematics.pdf) | — |
| Riemannian arm | [`REGISTRATION-RIEMANNIAN.md`](REGISTRATION-RIEMANNIAN.md) | [`RESULT-RIEMANNIAN.md`](RESULT-RIEMANNIAN.md) |
| Fused Gromov–Wasserstein | `g0f-gates.json` (failed gates; not run) | — |
| Exact structural arm | [`REGISTRATION-STRUCTURAL.md`](REGISTRATION-STRUCTURAL.md) | [`RESULT-STRUCTURAL.md`](RESULT-STRUCTURAL.md) |
| Likely fragments | [`REGISTRATION-LIKELY-FRAGMENTS.md`](REGISTRATION-LIKELY-FRAGMENTS.md) | [`RESULT-LIKELY-FRAGMENTS.md`](RESULT-LIKELY-FRAGMENTS.md) |
| Confirmation | [`REGISTRATION-HOLDOUT-CONFIRMATION.md`](REGISTRATION-HOLDOUT-CONFIRMATION.md) | [`RESULT-HOLDOUT-CONFIRMATION.md`](RESULT-HOLDOUT-CONFIRMATION.md): **confirmed**, 0.491 → 0.626 |
| What the prepared data preserves | [`PREPARED-EVIDENCE-REVIEW.md`](PREPARED-EVIDENCE-REVIEW.md) | — |
