# Before the next experiment: population, relatives and energy

Bee Rosa Davis · 10 December 2026

I needed to ask what population the hypothesis was about before treating another score as a verdict. The natural-product argument in the needle note was about natural products. Buoyancy D0 used the general development population. Its negative result is real, but it did not settle that argument. The new NP density result makes the distinction concrete: within-list AUC is 0.407 on development and 0.660 on the Enveda natural products. That does not yet establish an incremental ranking benefit over B0.

I have now closed three smaller checks before spending more compute. No new empirical ranking, encoder inference, holdout evaluation or Kaggle action was performed. The NP-prior ranking test remains deferred until **after 14 December**, as registered.

## 1. The scorer difference is line endings

The Windows `npscorer.py` hash and the Mac receipt's hash differ. Converting Windows CRLF to LF reproduces the Mac hash exactly; reversing that conversion reproduces the original bytes. The model file also matches.

I sampled 200 existing development descriptor records with seed 20261210. Recomputing them with both source encodings reproduced the cached NP scores and confidence values with **maximum absolute error 0**. This resolves the source-content discrepancy and verifies a Windows replay. It is not a replay inside the Mac's RDKit environment.

The hashes, sample hash and runtime version are in the [cached-input receipt](../../../research/hypothesis_checks_20261210/cached-input-audit.json). No sampled structures or query-level results are published.

## 2. Relatives exist; retrieving them is a different test

E2-i found 85 of 250 queries with a sufficiently similar library structure at an allowed formula displacement. That is an **oracle feasibility** result: its query formula and fingerprint come from the known answer. It tells me there are targets to retrieve. It does not tell me that the measured spectrum will find them.

The exported Tier 0 `np_b0.npz` has only molecule IDs, candidate identities, B0 scores and offsets. It does not contain the encoder's predicted fingerprint logits. Those same-mass candidate scores cannot substitute for fingerprint predictions when searching different-mass relatives. This finding applies to that export, not every cache on either computer.

I implemented and tested a small blind-input boundary, not a production retriever. Its query fields are exactly an opaque ID, measured neutral-mass hypotheses and predicted fingerprint logits. True query formulas and true query fingerprints are refused. Library structures and their fingerprints are allowed: those are the objects being searched.

For measured mass hypothesis \(m\), allowed product-minus-parent mass displacement \(\delta\), and tolerance \(\epsilon\), retrieve library masses satisfying

\[
|M_\ell-(m-\delta)|\leq\epsilon m.
\]

Within that pool, the minimal predicted-bit score is \(s(\ell)=f_\ell^Tz_q\). Under the independent Bernoulli-bit model this is log likelihood up to a query-only constant. It is a starting baseline, not a new geometric metric. The synthetic check verifies that both the mass displacement and the predicted fingerprint actually affect the output.

**The next artifact I need** is an opaque-query encoder-output cache with its view plan, input hashes and model hashes. An exact field whitelist cannot establish that someone did not put a true fingerprint into a field called “predicted”; provenance must establish that separately.

Before running retrieval, I will freeze a protocol with:

- The whole NP fold excluded from the library, fixed transformation displacements, adduct/charge conversion and mass tolerance. Missing or ambiguous measurements remain explicit.
- A fixed top-K budget and tie rule shared by fingerprint ranking, mass-only ranking and a seeded random ranking within the same mass pool. Any additional geometry gets exactly the same evidence and budget.
- Predicted-only retrieval, saved and hashed before a separate evaluator reads the oracle relative sets. Report parent recall at K over all 250 queries and, separately, the 85 oracle-feasible queries; report pool size, availability and cost as well.
- Checks that fail if answer fields enter retrieval, mass shifts are ignored, predicted logits are ignored, library exclusions disappear or query/view order is corrupted.

This is a **draft next gate**, not a registered or executed ranking experiment. It tests whether measured evidence can locate the known relatives before building a reaction generator. Finding a parent still does not establish that a reaction rule generates the right product.

## 3. Depth does not impose a global energy-onset order

The short-time expansion in Proposition 9 is useful. At fixed generator, a fragment at shortest path depth \(d\) first enters the time expansion at order \(t^d\). But that is not a theorem that deeper fragments cross a detection threshold at higher collision energy than every shallower fragment. Different branches can have different barriers.

I constructed a five-state, column-conservative CTMC. The precursor has two hard one-step branches, with barriers 10 and 12, and an easy two-step branch with barrier 1 on each edge. Rates are \(k_e=\exp(-B_e/\theta)\), all prefactors are 1, and effective time is 0.01. Populations are computed with the matrix exponential. Relative intensity uses the strongest nonprecursor fragment at each setting. The threshold is \(10^{-4}\).

| Fragment | Depth | First detected model temperature |
| --- | ---: | ---: |
| Hard A | 1 | 1.00 |
| Hard B | 1 | 2.00 |
| Easy parent | 1 | 0.25 |
| Easy child | 2 | 0.50 |

The correct graph has **Kendall tau = -0.235702**, despite \(\max_\theta t\|Q(\theta)\|_1=0.018214\). The grid is 0.25, 0.5, 1, 2, 4. These are dimensionless model temperatures, not predicted experimental eV. Erasing barrier heterogeneity makes tau **+1**. The negative result therefore depends on the branching-rate mechanism, not a reversed sign convention.

I also checked conservation and agreement with an independent ODE integrator. A separate fast-intermediate example has parent population 0.00009049 and child population 0.095072 at a detection threshold of 0.001. That example is outside the uniform short-time regime. It warns against replacing the global depth rule with an unconditional requirement that an ancestor must be visibly detected first.

My decision is to **keep energy-resolved evidence, but not impose positive depth/onset tau as a correctness requirement**. Monotone recalibration preserves observed onset order; it does not establish which order the correct molecule should have. The threshold, detection process, competing branches and depletion remain part of the model. A single-path barrier-sum statement applies to its leading term, not an exact finite-time slope or every branch comparison.

## 4. What the measured energy metadata actually supports

The Tier 0 package has 1,184 rows: 773 carry exactly one finite energy and 411 carry multiple energies. None has an empty finite-energy list. Excluding mixed-energy rows gives 124 queries with at least three distinct settings across conditions, and **123 within one adduct and ionization mode**. This corrects the note's earlier count of 133 for this package and rule.

There is no instrument-named metadata field in this exported schema. Matching adduct and mode alone is therefore not proof of matching instrument conditions. The count is an availability ceiling for a proposed energy analysis, not a count of validated trajectories. I have not inspected peaks or scored candidates in this census.

## Verification and limits

The [code and reproduction instructions](../../../research/hypothesis_checks_20261210/README.md) contain six passing tests and four actual source-removal controls. All four mutated implementations fail by assertion: erase barrier heterogeneity, admit answer fields, ignore predicted fingerprints, and ignore transformation mass shifts. The [synthetic receipt](../../../research/hypothesis_checks_20261210/checks.json) records each failure.

These checks establish a mathematical counterexample, a minimal retrieval boundary and cache readiness. They do not establish better molecule ranking. The productive next question is narrower: can the measurements retrieve the relatives that the oracle census says exist? I want that answered before investing in product generation, and I want an observation model before using energy order to penalize a candidate.
