# What the prepared CASMI evidence preserves and loses for a geometry-first ranker

Bee Rosa Davis · 8 December 2026 · Review of the private prepared-state transfer (`voracity-casmi26-prepared`,
release `prepared-2026-12-08`). All 23,544 files were verified against the manifest hashes and restored. This note
answers the handoff's question, measured against the representation actually defined in
[`mathematics.pdf`](mathematics.pdf).

## The representation needs four things

From the mathematics:
- **Φ(spectrum).** Every measured peak's mass and intensity, per spectrum and condition, plus the precursor.
- **Ψ(candidate).** The candidate's **own** fragment catalogue, independent of any spectrum, plus its cut structure:
  - parent→child bond cuts, for the loss density of the Riemannian arm;
  - cut sets, for the metric of the fused Gromov–Wasserstein arm.
- **The cohort.** The candidate lists, the truth labels, the folds and the sealed reservation.
- **Nothing learned.** No encoder or fitted head enters the score.

## Preserved, and used directly

| Need | Where it is | Check |
| --- | --- | --- |
| Prepared peaks per spectrum (m/z and √intensity from `fpnet.prep_peaks`), adduct, energy, source row | `fragment_f3_20261207/cache/full/queries/*.jsonl.gz` header, with its energy `.npz` | Identical to the layered study's tensor-bank peaks on 76 of 76 sampled queries |
| Candidate lists and truth (key match) | `cache/bits-v1/development/groups.json` | 1,280 queries, 165,444 entries; 1,266 contain the true molecule |
| Full fragment-mass catalogue per pool molecule | `casmi26-v2-pool/pool_frag_mass.npy`, `pool_frag_off.npy` | Identical (stored float32) to a fresh enumeration on 200 of 200 molecules |
| Folds and inner splits | `casmi/evidence/ranking-development-v2/fold-k.json` | The outer external sets partition the 1,280 queries |
| Sealed reservation | `casmi/evidence/bit-holdout/reservation.csv` | Used only as an exclusion list; no overlap with the development keys |

## Regenerated, because it was never stored for full catalogues

- **Cut sets and parent→child links for whole catalogues.** These are rebuilt from the pool SMILES with the
  repository's own `enumerate_fragments` and `valid_loss`. The indexed edge finder equals a brute-force
  `valid_loss` scan on 199 of 199 molecules.
- **Precursor m/z for each spectrum.** The pilot's `spectra.parquet` was excluded from the transfer, so this is read
  from the competition's `train.parquet` by source row. The true molecule's computed precursor ion matches to
  within 1 mDa on every query checked, including one with both polarities.

## Preserved but not right for this design

- **The layered tensor bank.** Its explanation nodes are only the candidate fragments that match some peak.
  - A candidate object built from them depends on the spectrum. That breaks the requirement that Ψ is computed from
    the candidate alone, so the bank cannot serve as Ψ.
  - Its peak tensors are correct, and they serve as the parity reference.
- **Encoder outputs, the 38 conventional features, assignments and saved ranker states.** These belong to the
  residual-ranking architecture. The geometry-first ranker must not use them. They remain useful as reported
  references.

## Lost or limited

- **Fragmentation is at most two cuts.** Deeper fragments are not in the catalogue, so peaks that need three or
  more cleavages cannot be explained. Both arms inherit this.
- **Rounding.** Masses are rounded to 0.001 Da and stored as float32, an error of about 3e-5 Da. That is negligible
  against the 0.01 Da kernel.
- **Peak preprocessing.**
  - Top-*k* peaks, an intensity floor of 1e-3 relative, and only peaks below the precursor plus 2 Da.
  - The geometry sees only what `prep_peaks` kept.
- **Adduct scope.** The F3 graphs cover only `[M+H]+` and `[M-H]-`. Spectra with other adducts are absent from the
  common set, and a query with no supported spectrum has no Φ. Its candidates tie and it scores 0.
- **Queries without the true molecule.** 14 of 1,280 score 0 for every method, as before.
- **Energy.** Collision energies are preserved, but the first Riemannian run does not use them. The spectra of a
  query are averaged. An energy-resolved Φ is a natural next arm.
- **Intensities.** Only the square-root, relative intensity survives, as in the legacy weighting.

## What the earlier negative result can and cannot say

It concerns the residual architecture: score = FPNet baseline + linear head + learned graph correction. There,
geometry moved scores by about 1/1,000 of their spread. It says nothing about ranking by a distance between Φ and
Ψ.

The prepared evidence is enough to test that directly, with no encoder in the score. The only missing pieces
(whole-catalogue cut structure and precursors) were regenerated from sources and checked exactly.
