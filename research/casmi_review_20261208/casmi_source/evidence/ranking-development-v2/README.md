# Frozen, amended five-fold development comparison

- `freeze.json`: source, protocol, input, reservation and split hashes frozen
  before the workers ran. Each worker checks them before and after fitting.
- `environment.json`: numerical package versions and worker scheduling.
- `fold-0.json` through `fold-4.json`: all inner candidate scores, model choices,
  baseline provenance, training catalogs, selected outer coefficients and work
  receipts. Every score belongs to the previously opened development cohort.
- `results.json` and `per-molecule.json`: complete five-fold aggregation and
  paired descriptive intervals; no model is chosen from these outer scores.
- `audit.json`: independent reconstruction of catalogs, coefficient predictions,
  objectives, numerical stationarity, choices, access, work limits and scores.
- `diagnostics.json`: mechanism use, contrast access, training improvement and
  validation transfer derived from the saved runs.
- `logs/`: completed worker logs, final test output and audit output.

See `docs/RANKING_DEVELOPMENT_RESULTS.md` and
`docs/RANKING_DEVELOPMENT_REPRODUCTION.md` from the repository root.
The initial incomplete attempt remains in `../ranking-development/`; its
completed fold is not reused here. The numerical amendment changes fitting
arithmetic and acceptance, not the declared statistical model or selection rule.

The fresh validation and test identities are sealed. This evidence is a Python
reference study, not a native GIGI deployment or a competition submission.
