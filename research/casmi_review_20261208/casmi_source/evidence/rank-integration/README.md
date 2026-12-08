# Initial engineering run

This is the initial check before whole-catalog greedy retention was added.
`source_snapshot/` contains every source named by `freeze.json`, reconstructed
and verified byte-for-byte against its frozen SHA-256 before archival.

The current final implementation is checked in `../rank-integration-v1/`.
See `docs/RANKING_CATALOG_GUARD.md` for the contract correction. Neither run is
a full accuracy experiment, and neither touches fresh reserved data.
