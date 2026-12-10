# Registration E2-i: are unseen natural products a few biotransformations from a known molecule?

Bee Rosa Davis · 10 December 2026 · **Registered before any code for this count is written or run.** This tests
Conjecture C2 / Hypothesis E2-i of the [needle note](needle-in-the-haystack-2026-12-10.md) (§2.5, §6.3). It is a
descriptive count: nothing is ranked, fitted or submitted.

## Question

For the 250 Enveda NP identities of Tier 0 (unseen by every model), how many have a **known relative** in the training
library? A known relative is a molecule whose formula differs from theirs by at most $k$ steps of a fixed set of
biotransformations, **and** that is structurally similar. Is that more than chance would give?

If the fraction is small, an analog channel is not worth building for this kind of molecule. If it is large, and
clearly above the null, the lattice is where to look.

## Fixed inputs

- **Queries.** The 250 `enveda-np-examples` identities. Formula and fingerprint come from each one's training-label
  SMILES (`normalized_smiles`), via the pool's `chem.mol_props` and `chem.raw_fingerprint` with the pool's `fp_bits`.
  These are training labels, not the hidden test.
- **The library.** Pool rows with `src == 1` (structures with training spectra), excluding every identity in the
  fold-safe `np` fold (265 identities, which include all 250 queries). Formula and fingerprint are the pool's stored
  ones.
- **Transformations $T$** (formula vectors over C, H, N, O, S), fixed here:

  | | |
  | --- | --- |
  | O (hydroxylation) | CH₂ (methylation) |
  | H₂ (reduction) | H₂O (hydration) |
  | C₂H₂O (acetylation) | SO₃ (sulfation) |
  | C₆H₁₀O₅ (hexose) | C₅H₈O₄ (pentose) |
  | C₆H₁₀O₄ (deoxyhexose) | C₆H₈O₆ (glucuronide) |
  | C₃H₂O₃ (malonyl) | C₉H₆O₂ (coumaroyl) |
  
  Each may be applied in either direction (added or removed), since we don't know which molecule is the parent.
- **Steps.** $k\in\{1,2\}$: signed multisets with $\sum_i|n_i|\le k$, and $n\neq0$. The relative must differ from the
  query.
- **Similarity.** Tanimoto on the pool's packed fingerprints. **Primary threshold $\tau=0.7$; $\tau=0.5$ is also
  reported.**

## What is counted

For each query $q$:
- **(A)** $q$ has some library molecule with Tanimoto $\ge\tau$ (any formula): "q has a similar known molecule at
  all".
- **(B$_k$)** $q$ has a library molecule $\ell$ with $f_q-f_\ell\in D_k$ (the reachable formula differences of at most
  $k$ steps) and Tanimoto$(q,\ell)\ge\tau$.

The headline is **B$_2$ at $\tau=0.7$**, as a fraction of 250 and as a fraction of (A).

**Null.** Ten random transformation sets (seeds 20261210 to 20261219). Each replaces every $t\in T$ by a random formula
vector with the same total number of heavy atoms (C+N+O+S), H count drawn to keep the step's mass within ±30% of the
original, and non-negative entries. B$_k$ is recomputed with each, and the real B$_2$ is reported against the null's
range and mean.

## Reading (fixed now)

- **"Worth building"** requires both:
  - B₂(τ=0.7) ≥ 25% of the 250;
  - B₂ above the maximum of the ten null sets.
- **"Not worth building for this set"** applies if B₂(τ=0.7) < 10%, or if B₂ is within the null's range.
- **In between** is reported as inconclusive.
- **This is a necessary condition, not a demonstration.** A formula-and-similarity relative does not prove the query is
  that relative transformed. It also says nothing about whether such analogs would rank well (E2-ii).

## Data handling

- Only aggregate counts and the per-transformation tally are committed. Per-query identities stay private.
- No hidden-test data is read. The Tier A build is not touched.
