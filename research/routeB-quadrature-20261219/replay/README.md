# Replay and review checks (19 December 2026)

Bee Rosa Davis · for [A second look at V2w](../../../docs/research/lattice-routeB-V2w-quadrature-2026-12-19.md),
Sections 5.1, 5.3 and 5.4.

These files read the prototype and its receipts in the folder above. They never write them; the ten archived files
keep their `SHA256SUMS`.

| File | What it does | Output |
| --- | --- | --- |
| `replay.py` | Copies the prototype's four programs to an empty temporary folder, runs its ten tests, regenerates both receipts there and compares every exact rational field with the archived ones | `replay.log`, `results.replay.json`, `metric_results.replay.json` |
| `rule_identity.py` | Checks that the prototype's binary64 rule is byte-identical to the repository's `routeB_m2c.symmetric_rule(4)` in this environment, and runs the prototype's exact moment audit on it | `rule_identity.log` |
| `check_real_cells.py` | Exploratory, binary64: compares the pinned degree-7 rule with a degree-15 rule of the same construction on every local block of every level-0 and level-1 cell, using the repository's own `metric_masses` | `check_real_cells.log` |

**Environment:** Python 3.11.15, NumPy 1.26.4, SciPy 1.15.3, SymPy 1.14.0. These are the library versions the route-B
receipts were made with.

Run from the repository root:

```sh
python research/routeB-quadrature-20261219/replay/replay.py
python research/routeB-quadrature-20261219/replay/rule_identity.py
python research/routeB-quadrature-20261219/replay/check_real_cells.py   # tens of minutes
```

**What to compare:**
- **Exact rational fields:** they should reproduce in any environment.
- **The regenerated JSON receipts:** each records its own run time, so their bytes change from run to run.
- **The binary64 diagnostics and the rule identity:** they depend on the NumPy and SciPy versions.
- **`check_real_cells.py`:** it is an exploratory binary64 comparison, not a certificate. A degree-15 rule is not exact
  for the rational mass integrand either, so its mass difference approximates the pinned rule's truncation rather than
  equalling it.

`SHA256SUMS` lists every file in this folder.
