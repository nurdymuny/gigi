# F2 fragment ranking: review packet

Bee Rosa Davis · 7 December 2026

Source workbench commit: `8d796219559fcbae5b78e68fc46eaad0f53f38c6`, branch
`feat/fragment-ranking`, in the local `voracity-casmi26` repository.
The [research note](../../voracity-fragment-ranking-f2-2026-12-07.md) explains
the result: fragment-derived features improve development ranking over the
saved baseline, but a separate relationship or Voracity advantage does not
clear the declared gates. This is not a native GIGI deployment.

## Inspect the evidence

- [Results](results.json): all seven methods, paired intervals, gate outcomes.
- [Common-spectrum census](common-spectrum-census.json): all 1,280 molecules,
  eligibility witnesses, shared spectra, graph counts, timings and hashes.
- [Diagnostics](diagnostics.json): changed features and reciprocal ranks,
  fallback equality, exclusions and exhausted search budgets.
- [Audit](audit.json): 270 fitted candidate-score vectors replayed exactly;
  unchanged baseline inputs, fallbacks, model choices and intervals verified.
- `fold-0.json` through `fold-4.json`: every inner option, selected outer model,
  fitting certificate, score digest and per-molecule reciprocal rank.
- `prior_baseline/`: the five exact saved baseline-fold receipts and their
  original freeze. These contain fitted-model/score evidence, not raw spectra.
- [Baseline replay](baseline-replay.json): all ten original stages reproduced.
- [Frozen F2 protocol](FRAGMENT_F2_PROTOCOL.md), [feature freeze](feature-freeze.json)
  and [ranking freeze](ranking-freeze.json): declared rules and hashes.
- [Controls](controls/summary.json): twelve executed source mutants and their
  intended assertion failures, with intact/restored passes and literal diffs.
- [Full tests](full-tests.txt): 123 workbench tests passing.
- [Strict oracle replay](strict-oracle-f1-replay.json): all 600 old F1 scores
  unchanged. The rejected initial freeze, numerical counterexample and its
  successful replay are retained separately.
- `source_snapshot/`: exact implementation, fitting/audit dependencies,
  runners, tests and numerical controls.
- [Manifest](MANIFEST.json): SHA-256 hashes of all 96 exported source/receipt
  files. The packet README and manifest itself are not entries in that list.

## Reproduction boundaries

Follow [REPRODUCTION.md](REPRODUCTION.md) inside the existing workbench, using
the authorized original inputs. This packet is a review export, not a standalone
molecular dataset or a complete copy of every historical workbench script.
The saved baseline-fold receipts belong under
`evidence/ranking-development-v2/` when reconstructing that workbench layout.

No raw spectra, encoder weights, fingerprints, fragment mass tables, full
derived graphs or feature-array NPZ files are published here. Those remain in
the local cache. See [the upstream notices](THIRD_PARTY_NOTICES.md).

All 1,280 opened molecules remain in the denominator. The 340 without a common
usable spectrum retain their baseline predictions exactly. The fresh 4,096
test and 2,048 validation measurements remain sealed. Intervals are descriptive
development evidence. The sixteen degree-preserving rewiring permutations
were explicitly deferred before fitting and have not been run; the no-edges
diagnostic is not a substitute for them.
