# Mathematical sensitivity artifacts

These files contain **no molecular observations, answer labels or fitted ranking
results**. They belong to [the research note](../../voracity-geometric-evidence-fusion-2026-12-10.md).

- `scenarios.json` records every stipulated assumption and computed scenario.
- `scenarios.csv` is the comparison table in machine-readable form.
- `lift-sensitivity.png` and `.pdf` visualize the conditional expectations.
- `checks.json` records eight analytic checks and four actual in-memory source
  mutations, each of which triggers an assertion failure rather than an import
  or execution error.
- `source-inspection.json` identifies the public notebooks inspected without
  running them. Their reported leaderboard performance was not reproduced here.

The two independent integration methods agree. A 192-node cross-check initially
missed its tolerance; 512-node Gauss–Hermite integration exposed a binomial-PMF
overflow at extreme probabilities. Evaluating probabilities through `logpmf`
resolved that numerical issue. Adaptive quadrature generates the scenario values.

Reproduction commands and isolated-environment instructions are in the note.
No new empirical experiment, model fitting or holdout access occurred.
