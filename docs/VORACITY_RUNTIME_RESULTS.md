# Voracity runtime verification

On the unchanged 140-case synthetic cohort, the updated native kernel reduced
query time by 25.8 percent at the median paired ratio relative to the native
refactor-every-step kernel. The paired ratio was 0.742, with a bootstrap
95 percent interval of 0.733 to 0.762; the 95th percentile of per-case ratios
was 0.823. All supports and numerical acceptance checks were preserved.

Median native query times were 0.139 ms updated and 0.188 ms refactoring. The
ratio of these two marginal medians differs from the median of paired ratios;
the latter is the predeclared comparison. These are local release-build library
measurements including prepared-object lookup and response assembly, not
internet request latencies. The Python reference median was 3.189 ms on the same
run; that comparison combines language, numerical-library and implementation
differences and does not isolate QR deletion.

## Quality and scope

Both native kernels were compared against five frozen Python search policies on
140 archived cases plus six development controls: 1460 policy/kernel outcomes.
The strengthened reference and runtime tests also pass under `cargo test
--release` with the production feature set: eight tests, including all 1460
comparisons. [Release-test log](../research/voracity-runtime/release-voracity-tests.txt).
The archived cohort still has 140 exact V2 recoveries versus 138 for OLS plus
swap refinement. Speed engineering does not create a new accuracy result or
external validation. Backward alone already solves that cohort.

The development controls exercise noisy cases where the retained forward answer
or the final swap pass matters, and planted complementary components hidden by
distractors. Separate tests check rank/conditioning refusals, namespace
separation, zero budget, perpendicular energy, compact/detailed output and batch
equivalence. Exact reload tests compare before/after prepared-object cache
eviction. A fresh release HTTP server was killed and restarted; committed
results returned identically, and a rejected batch left no partial object.

## Larger prepared queries

These are separate seeded scaling workloads with random dictionaries and
observations, not additional recovery-success cases. Each query contains 32
observations with support budget four.

| Coordinates | Dictionary columns | Updated batch query | Refactor batch query | Compact response | Detailed response |
|---:|---:|---:|---:|---:|---:|
| 64 | 18 | 6.70 ms | 8.83 ms | 15,081 bytes | 110,935 bytes |
| 1,024 | 32 | 18.71 ms | 29.91 ms | 15,138 bytes | 826,048 bytes |
| 4,096 | 64 | 85.08 ms | 196.71 ms | 15,134 bytes | 3,097,587 bytes |

On the largest workload, one durable batch projection took 6.59 ms; committing
the 32 observations individually took 141.58 ms in total. This includes file
commit overhead and repeated projection setup, so it is not a pure matrix-kernel
speedup. Batch and individual results were checked for agreement. Response sizes
use the same Python JSON serialization for both modes.

## Transport diagnostic

A separate seeded workload measures the layers without attributing all request
latency to the numerical kernel. The 32-observation, 4096-coordinate, 64-column
case produced these medians (milliseconds):

| Response | Native query and result assembly | Native JSON encoding | Loopback HTTP through body read | Client JSON decoding | Wire bytes |
|---|---:|---:|---:|---:|---:|
| Compact | 145.67 | 0.021 | 144.53 | 0.27 | 14,071 |
| Detailed | 200.53 | 7.978 | 225.80 | 69.12 | 2,946,274 |

Each HTTP response was checked against the native answer; encoded byte counts
also matched. Native encoding uses the same serde_json library as the server.
HTTP includes authentication, request parsing, worker scheduling, computation,
encoding and loopback transfer. Client decoding is timed separately. These
independent medians are not an additive latency decomposition: sampling noise
can make an HTTP median smaller than a separately sampled native median.
This diagnostic ran alongside the full Rust regression suite, uses different
seeded observations, and is not the speed acceptance run. It supports measuring
and exposing the cost of detailed output; it does not measure internet latency.
The [raw transport samples](../research/voracity-runtime/transport.json) and
[machine/compiler versions](../research/voracity-runtime/environment.json)
are retained.

## Removal tests

Fourteen actual source changes are compiled in an isolated minimal crate. The
gates cover backward search, QR rotations, dual normalization, swaps,
perpendicular energy, frame binding, file checksums, condition refusal,
workspace scoping, persistence, exact float parsing, forward retention, and
least-recently-used cache eviction, and returned coefficient completeness.
Each designated test fails an assertion; original and restored suites pass.
The strengthened forward-retention control removes both comparisons and checks
the wrong support and higher loss on the noisy fixture, rather than relying on
a branch-label difference. The final sweep includes this strengthened control.

The QR-removal gate checks reconstruction of the actual surviving dictionary
and orthogonality directly. The persistence gate clears process caches before
reopening. The float-parsing gate fails exact restart equality when roundtrip
parsing is removed. No success is inferred merely from a nonzero process exit.
The cache regression first failed against the old eviction rule; removing
recency updates from the replacement also fails its designated assertion.
The final additional control replaces returned coefficients with an empty
array. An explicit length check catches this; a zipped element comparison alone
would not. The reference test also asserts 146 cases, including 140 archived
cases, and all five policies per case. This output-shape control has its own
baseline/mutation/restored receipts alongside the 13-control sweep; production
numerical sources were unchanged.

## Measurement record

The primary record measures implementation commit
`56acda19474a5776a843637e54e0969ce3c6ea3e`, including the corrected cache.
Two earlier runs, before that cache fix, also passed: paired median ratios
0.810 and 0.830. A mutation-test process overlapped the first run's beginning;
the second was quiet. All three are retained without changing inputs or
acceptance thresholds. Neither earlier run is substituted for the final result.
The final run had no competing local build or test process. Timing can vary
with hardware and load; this is a measured workload result, not a universal
speed guarantee.

The full engine's initial parallel test run had two gauge-registry failures;
both passed individually. The complete suite runs sequentially because those
tests share process-wide registry state. An overlapping rebuild encountered a
Windows executable lock; that attempt is retained separately from the final run.
The complete release-mode run finished with **3336 passed, zero failed and 32
pre-existing ignored tests**, across 244 test executables. It includes the larger
spectral fixture sizes used in release mode. The redundant debug run was stopped
after this successful completion; its partial log is retained and is not a
second full-suite pass. [Complete release log](../research/voracity-runtime/all-targets-release.txt).

GitHub Actions did not execute this implementation commit: the
[workflow run](https://github.com/nurdymuny/gigi/actions/runs/47724256670)
reports, "The job was not started because your account is locked due to a billing
issue." Hosted CI is not being reported as green. The evidence here is from the
local release build, local complete engine suite, and production smoke checks.

## Production deployment

The verified numerical implementation, commit `56acda19`, was deployed to
`gigi-stream.fly.dev` on December 7, 2026 UTC (December 6 Pacific). The running
machine's image digest and revision label match the pinned build. Readiness is
passing, and the live planted complementary-pair example returns support
`[0, 1]` with residual loss `0.0625`, including the deliberately unexplained
perpendicular component.

A completed volume backup and a fresh engine checkpoint preceded the restart.
The final before/after census agrees at 5,110 bundles and 12,766,451 records:
no bundle is missing, no per-bundle count decreased, no field count changed, and
every existing ML catalog route remains present. This is a count/schema check,
not a bytewise audit of the entire production database. The earlier initial
census had eight more records; that change was already present in the fresh
pre-deployment checkpoint and is not attributed to this rollout. Exact prepared
object persistence across a forced process restart was separately verified on
the isolated local release engine, not inferred from these production counts.
[Deployment receipt](../research/voracity-runtime/deployment.json).

See [the API and reproduction contract](VORACITY_RUNTIME.md),
[final timing samples](../research/voracity-runtime/timing-final.json),
[pre-cache-fix samples](../research/voracity-runtime/timing-before-lru.json),
[initial samples](../research/voracity-runtime/timing-initial.json),
[live restart receipts](../research/voracity-runtime/live-restart.json), and
[artifact hashes](../research/voracity-runtime/manifest.json).
