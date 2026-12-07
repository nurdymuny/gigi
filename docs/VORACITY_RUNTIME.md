# Voracity prepared runtime

Voracity searches for a small set of dictionary components that jointly explain
an observation. It retains the forward greedy candidate, checks a backward
candidate using normalized dual deletion costs, and accepts strictly improving
single-component swaps. It reports unexplained residual energy. This is linear
sparse recovery, not manifold discovery or a general guarantee of completeness.

The native runtime prepares geometry once, persists projections, updates QR
factorizations during backward elimination, projects observations in batches,
and returns compact results unless detailed output is requested. It preserves
the V2 search policy; speed measurements compare it with a refactor-every-step
native kernel using the same inputs, tolerances, fit routine and response shape.

## Contract

For a unit-column dictionary D, prepare D = QR. For each observation y, store
w = Q transpose y and e = norm(y - Qw) squared. For support S the measured loss
is norm(w - R_S a) squared + e. The perpendicular term is retained even though
it cannot be explained by any dictionary component.

Backward removal costs are a_j squared divided by the squared norm of row j of
the inverse triangular factor. Column deletion applies Givens rotations to Q
and R. Each predicted removal cost is checked against a residual measured using
the original compact dictionary R, rather than inferred from the cost alone.
No recursive inverse-Gram update is used. The inverse triangular solve is still
recomputed at each step: this version does not claim an O(p cubed) total bound.

Forward and swap fits use QR when the entire dictionary passes the full-rank
conditioning gate. Other cases retain SVD fits. Backward refuses wide or
rank-deficient dictionaries and condition numbers above 1e6. V2 retains its
forward-plus-swap fallback and reports the reason. Ties use the original V2
1e-12 times max(1, norm(y) squared) tolerance and deterministic support ordering.
Swaps require strict improvement and report whether the 100-pass cap was hit.

Bounds: 1 to 4096 observation coordinates, 1 to 64 dictionary columns, support
budget 0 to min(4, columns), 1 to 128 observations per batch, at most 524288
values per projection. HTTP requests are limited to 16 MiB and two blocking
calculation workers; excess concurrent calculations receive 429. Unknown request
fields are refused rather than silently ignored.

## HTTP use

Authenticate with the existing X-API-Key or signed bearer-token mechanism.
Non-owner tokens use their own namespace; prepared object identities grant no
cross-workspace access. GET /v1/voracity describes the runtime.

1. POST /v1/voracity/prepare with `{"dictionary": [[...], ...]}`. Each inner
   array is one observation coordinate across the dictionary columns. Preserve
   any column-normalization scales separately for physical interpretation.
   The result includes `frame`, `rank`, and `condition` (null if not full rank).
2. POST /v1/voracity/project with `{"frame": "...", "observations": [[...]],
   "noise_bounds": [0.0]}`. Noise bounds are optional and default to zero.
   The result includes an immutable `batch` identity. Each inner array is one
   complete observation, unlike the dictionary's row-major layout.
3. POST /v1/voracity/query with `{"frame": "...", "batch": "...", "budget": 2}`.
   This searches all observations in the saved batch. Default method is `v2`;
   other methods are `forward`, `forward_swap`, `backward`, and `hybrid`.
   The optional `kernel` is `updated` (default) or `refactor` (comparison).

Results include support indices, coefficients, observed loss, residual route,
backward status, selected branch, swap status, and work counts. `detail: true`
adds a reconstructed prediction in the original coordinates and the deletion
and swap trace. Compact queries do not reconstruct that full-length prediction.
The residual route compares the residual norm with the caller's declared noise
bound; it is not a fitted statistical confidence interval or proof of chemistry.

## Persistence and reuse

Frames and observation batches are immutable JSON objects under
`GIGI_DATA_DIR/voracity-v1`. Their SHA-256 identities bind the exact serialized
QR frame and version; a batch explicitly names its frame. Changing a dictionary
requires preparing a new frame and reprojecting observations. There is no mutable
alias whose change could silently reinterpret existing coordinates.

The entire projection batch validates before a temporary file is written.
The file is synced before an atomic no-clobber publish; Linux additionally syncs
the parent directory. The response acknowledges the complete batch, never a
prefix. Retrying the same content is idempotent. The storage layer is dedicated
to immutable prepared objects; it does not modify the bundle WAL or add a
cross-bundle transaction guarantee. Windows process-restart persistence is
tested; this does not establish Windows hardware power-loss durability.
Bundle snapshots and bundle exports do not contain these objects. Back up the
`voracity-v1` directory as well, or use a full-volume snapshot; recovery from a
bundle-only backup requires preparing frames and projecting observations again.

JSON float-roundtrip parsing is enabled to preserve persisted f64 values exactly.
On cache misses, files are bounded and checksum-verified. A process-wide cache
holds at most 32 immutable objects with least-recently-used eviction and is
partitioned by root and workspace.
Cache entries can be discarded without changing results. Projection is paid at
ingest. A cold cache miss reads the saved Q as well as R, so reload time still
depends on observation length; only the warm compact search avoids that cost.
Rebuilding a full prediction still costs work proportional to its
length. This is not constant-time ingestion or a table-wide search index.

## Reproduction and acceptance

Use the pinned Cargo.lock and Python with NumPy for the benchmark. The comparison
with the original Python implementation also needs the biochar repository at
commit 4b74505d77870809b20cbfe7bdc77ce9ed2b77b4 and its pinned NumPy/SciPy packages.
The unchanged source cohort has archive SHA-256
`5ac82e59cb9f6a37616bb230c429a2f16136e18fffa5aafa925166eb74a7ec9f`.
The exported fixture contains 140 archived cases and six separately labelled
development controls with five Python-policy answers each.

```powershell
cargo test --locked --release --all-targets --features "kahler imagine sharded transactions patterns causal_states wish halcyon post_kahler_phase1" -- --test-threads=1
cargo build --locked --release --features "kahler imagine sharded transactions patterns causal_states wish halcyon post_kahler_phase1" --bin gigi-stream --bin voracity_probe
python scripts/voracity_mutations.py --output build/voracity-mutations
python scripts/voracity_live.py --binary target/release/gigi-stream.exe --output build/voracity-live
python scripts/voracity_benchmark.py --binary target/release/voracity_probe.exe --bio-repo PATH_TO_BIOCHAR --output build/voracity-benchmark
python scripts/voracity_transport.py --engine target/release/gigi-stream.exe --probe target/release/voracity_probe.exe --output build/voracity-transport
```

On Linux, omit `.exe`. Use new output directories on reruns.
The full engine suite runs sequentially because existing gauge tests share a
process-wide registry. No additional test filters are applied; existing
`#[ignore]` declarations remain in effect and their count is reported. Export reference
fixtures only deliberately: `python scripts/voracity_export.py PATH_TO_BIOCHAR`.
Release mode also exercises the larger fixture sizes selected by the existing
spectral tests; it avoids spending most verification time in unoptimized dense
reference calculations.
Tests compare support, coefficients, loss, branches and refusal status, and
require exact before/after-reopen results. The live test kills and restarts a
fresh server, checks authentication and namespace separation, and verifies that
an invalid projection batch publishes no partial object. Mutation tests alter
copied production sources in a temporary minimal crate; every designated gate
must compile and fail an assertion, with the original and restored suites green.

The predeclared speed gate uses paired measurements on the archived cases:
median updated/refactor ratio below 1, bootstrap 95 percent upper bound below 1,
and 95th-percentile ratio at most 1.05. Both native kernels include identical
prepared-object lookup and result assembly. Python timings, HTTP timings,
initial preparation, durable projection and scaling workloads are separate.
Speed does not replace any correctness or refusal gate. Deployment requires
the gates, a fresh live-engine check, and production backup and health checks.

## Interpretation

The quality result remains the previously examined synthetic cohort result,
not external chemistry validation. Backward alone already solved those 140
cases; separate noisy controls justify retaining forward and swap safeguards.
The runtime does not acquire data from Kaggle or establish a leaderboard result.

The broader Voracity objective is to assess what components contribute together,
reconsider choices, and account for the unexplained remainder. Context-dependent
or time-varying value would require explicit state, measurements, and additional
validation. Graph degree and geodesic distance are not used by this linear solver.
