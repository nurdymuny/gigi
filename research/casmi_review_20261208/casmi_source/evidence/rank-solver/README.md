# Numerical acceptance controls

`summary.json` binds the solver, catalog adapter and tests to their source hashes.
The five removal logs contain assertion failures; intact and restored logs pass.
The original fourteen planted ranking contracts also run against the new solver.

`real-refusals.json` records replays of two optimizer refusals from the opened
development data. The input arrays remain in the local AppData cache, outside
Git. Re-run them with `scripts/check_rank_refusals.py` when that cache is present.

`probe_original_refusal.py` is an archival copy of the session's capture script.
It originally ran from `outputs/` against the initial study sources. Its relative
root and imports are location/version dependent: do not run this archived copy
as a reproduction command. The exact initial study sources are preserved in
`../ranking-development/source_snapshot/`. The original attempt and amended
attempt remain separate; no completed fold is carried across solver versions.

See `docs/RANKING_SOLVER_AMENDMENT.md` for the mathematical acceptance criterion
and the limits of its floating-point interpretation.
