# Forced phosphorus response and real-time trace comparison

GIGI can now calculate what a **supplied phosphorus model** predicts when a
loading schedule changes. It remembers the phosphorus left by earlier phases,
keeps the actual observation times, and accounts for phosphorus entering,
remaining in, and leaving the system. A second calculation compares measured
concentration and flow records without stretching their clocks to make them fit.

These are native Rust library functions and authenticated REST endpoints. They
do not fit a model, infer chemistry, or establish that a biochar behaves as the
model predicts. A closed mass ledger verifies accounting, not chemical truth.
The API is research-grade; pin the tested commit for reproducible research.

## What is available

| Surface | Purpose |
|---|---|
| `GET /v1/physics` | Discover the two calculations and their request schemas |
| `POST /v1/physics/forced-response` | Forced response with a phosphorus ledger |
| `POST /v1/physics/response-trace` | Physical-time concentration/flow comparison |
| `gigi::response::forced_response(&ForcedRequest)` | The same prediction in Rust |
| `gigi::response::response_trace(&TraceRequest)` | The same comparison in Rust |

The JSON request schemas are in `GET /v1/openapi.json`. These stateless routes
use the engine's normal authentication and never create or change bundles.
There is no new GQL syntax. Export measured bundle records into a request with
explicit source identifiers; save the request and response together for an audit.
The request hash identifies the deserialized request, including model revision,
source labels, units and observations. It is not a hash of the raw JSON bytes,
nor independent verification of the source labels.

## Forced-response model

For each constant phase, the submitted matrices specify

```text
dx/dt = A x + B u + source
y     = C x + D u + offset
```

`x` contains **amounts of elemental phosphorus**. Each state declares `ug_P`,
`mg_P`, or `g_P`; the model clock declares `s`, `min`, or `h`. Inputs declare
their own mass/time units. Derivatives and `export_rates` use the model clock.
Matrices are nested rows, with explicit zeros and exact dimensions. Each phase
supplies its own matrices, inputs, source, offset and export rates.

For example, with two mg-P states and an hourly clock:

```text
A = [[-2,  1],    B = [[1],    C = [[2, 0]], D = [[0]]
     [ 0, -1]]        [0]]
export_rates = [2, 0]
```

The retained compartment releases P into the mobile compartment at 1/hour;
the mobile compartment exports it at 2/hour. Feed enters the mobile compartment.
The readout is the outlet flux in mg P/hour. Starting with 1 mg retained and
zero mobile P, with no feed, gives mobile P `exp(-t) - exp(-2t)`. Its outlet
flux peaks at 0.5 mg P/hour at `t = log(2)` hours, although total P inventory
falls throughout. This is a planted mathematical fixture, not a biochar result.

The complete [loading/flush example](../examples/physics/forced_response.json)
adds external feed in the first hour and changes the retained release rate in
the second hour. Its irregular observation times are intentional.

```mermaid
flowchart LR
    Feed[Declared feed] --> Mobile[Mobile P inventory]
    Retained[Retained P inventory] --> Mobile
    Mobile --> Export[Integrated export]
    Mobile --> Readout[Declared outlet readout]
    Retained --> Carry[Carry both inventories into next phase]
    Mobile --> Carry
```

### Units and accounting

`A[i][j]` converts state j per model clock into state i per model clock.
`B[i][j]` converts input channel j into the rate of change of state i.
For mixed state units, a transfer from mg P into ug P needs the factor 1000
in the corresponding off-diagonal coefficient. If the model clock changes
from hours to seconds while an input remains mg P/hour, both A and B must
be divided by 3600. GIGI checks these allocations in canonical mg P/second.

`source[i]` is an explicitly declared external P addition in state-i units per
model clock. Native P already present belongs in the initial state. Internal
transfers belong in A, not in a source that creates P from nothing.

Each state has a nonnegative export fraction per model clock. A's weighted
column sums plus these exports must be zero, and B must allocate each declared
input flux exactly. Missing loss pathways and inconsistent units are refused.
The ledger checks, at every internal integration step:

```text
initial P + accumulated external input = remaining P + accumulated export
```

All ledger values are mg P, regardless of the declared state units. The input
integral comes from the declared inputs and sources. Export is independently
integrated from the instantaneous inventories and export rates; it is not
back-calculated as the amount needed to close the ledger.

Readouts use the caller's C/D/offset coefficients and declared output units.
The denominator can be `amount`, `s`, `min`, `h`, or `L`. For concentration,
the caller must supply the appropriate volume conversion in C. GIGI does not
infer volume, pump flow, speciation, or whether a readout represents the same
outlet as the ledger. Signed linear readouts are permitted; physical inventories,
inputs, transfers and export rates must satisfy the conservation contract.

### Timing and numerics

Observation times must strictly increase, begin at zero, and end at the exact
accumulated phase duration. Build the final time by summing the durations in
the same order; floating-point `0.1 + 0.2` may differ from literal `0.3`.
No sorting, time warping or phase reset is performed. An observation exactly
on an interior boundary uses the next phase's readout/input and the continuous
carried state. The terminal observation uses the final phase.

An augmented matrix exponential integrates constant forcing and export,
including singular A. Inventory is internally normalized by total declared P
and converted back for output. Step subdivision bounds exponential arguments;
it does not invent observations. Numerical checks include finiteness,
nonnegative inventory, mass residuals, and the exponential semigroup identity.
These diagnostics are not predictive confidence intervals or guaranteed
forward-error bounds. Reported peaks cover only the requested samples.

Limits are 32 states, 8 inputs, 8 outputs, 64 phases, 4096 observation times,
and 8192 internal steps. Submitted numbers must be finite and no larger than
1e12 in magnitude in their declared units. The numerical mass tolerance is
1e-12 mg plus 1e-10 times accounted mass; structural allocation checks use a
relative 1e-12 tolerance. Tiny numerical negatives are disclosed rather than
clipped. See the [frozen contract](FORCED_RESPONSE_SPEC.md) for exact rules.

## Comparing measured traces

The [trace example](../examples/physics/response_trace.json) has two triangular
concentration curves with different real durations. At 1 L/second, they export
1 mg and 3 mg P. Their mass-weighted mean arrival times are 1 and 3 seconds.
Their similar shapes do not erase these physical differences.

Each trace declares its clock origin, time and P mass units, observation times,
concentration in declared mass/L, and flow in L per declared time unit. Supply
an explicit comparison window in seconds, a scientifically justified maximum
gap in seconds, and `"interpolation": "linear"`. Both traces must cover the
window. Their clock origins must match; this is an assertion by the caller.
No fitted shifts, missing-flow defaults or extrapolation are allowed. The gap
limit applies to the entire submitted record, including spans outside the window.

Concentration and flow are separately reconstructed as linear between
observations. Their product is quadratic, so the export integral uses the
analytic product integral. For `C(t)=t` mg/L and `Q(t)=t` L/s on [0,1], export
is 1/3 mg, not the 1/2 mg from endpoint trapezoids. A zero-flow record exports
zero; its mass-weighted arrival time is null, not a fabricated zero.

Results include export, mean arrival time, time-weighted concentration MAE/RMSE,
the right-minus-left export difference, window exclusions, and separate
observed-sample versus reconstructed-curve peaks. There is no claim about an
unobserved pulse between samples. Measurement uncertainty remains unquantified.
Actual analytical precision and replicate design are needed for inference.

## Run and reproduce

Use the repository's Rust toolchain and Python 3.11 or later. No additional
Python packages are needed for the verification scripts. From the repository:

```powershell
cargo test --locked --all-targets
cargo build --locked --bin gigi-stream
$env:PORT = '3141'
$env:GIGI_DATA_DIR = "$env:TEMP/gigi-response-demo"
# If GIGI_API_KEY is set, supply it in the X-API-Key request header.
./target/debug/gigi-stream.exe
```

In a second terminal, from the repository:

```powershell
$headers = @{}
if ($env:GIGI_API_KEY) { $headers['X-API-Key'] = $env:GIGI_API_KEY }
Invoke-RestMethod http://127.0.0.1:3141/v1/physics -Headers $headers
Invoke-RestMethod http://127.0.0.1:3141/v1/physics/forced-response `
  -Method Post -ContentType application/json -Headers $headers `
  -Body (Get-Content examples/physics/forced_response.json -Raw)
Invoke-RestMethod http://127.0.0.1:3141/v1/physics/response-trace `
  -Method Post -ContentType application/json -Headers $headers `
  -Body (Get-Content examples/physics/response_trace.json -Raw)
```

As with existing GIGI startup, the server listens on all interfaces; use your
normal authentication and network configuration. The probes below choose a
temporary port and random API key, connect through 127.0.0.1, and stop only
their own process. Put outputs outside the repository to keep logs/builds out
of commits. Replace these example destinations with your preferred directory:

```powershell
python scripts/verify_response_mutations.py --output ../response-mutation-receipts
python scripts/verify_response_live.py --output ../response-live-receipts
```

The mutation script compiles isolated modified copies of the production Rust
module using the same integration tests and locked dependency versions. It
requires a nonempty passing baseline, a **compiled assertion failure** for
each removed mechanism, and a restored passing baseline. A compiler error or
empty filtered test set does not count. It never edits the checkout. Logs
and hashes document exactly what ran. Cargo dependencies must already be
available because this harness runs offline.

The live probe builds `gigi-stream`, records binary/source hashes, starts an
isolated database, and checks actual authenticated requests. Its independent
reference uses closed forms and a small-step Runge–Kutta implementation,
not the production exponential. Complete HTTP request/response receipts are
saved without API credentials. The ordinary all-target suite is required in
addition to these focused checks. `CARGO_TARGET_DIR` is honored by the live
probe; the mutation harness keeps its separate target inside its output directory.

Invalid physics or malformed request fields return 422 with a named reason.
Unknown fields are refused, including nested misspellings. Two concurrent
physics calculations are allowed; a busy calculation pool returns 429.

### Recorded verification

The [6 December 2026 verification receipt](verification/forced_response_v1.json)
binds the calculation source and test fixtures to these local results:

- Default-feature `cargo test --locked --all-targets`: 1,627 passed, zero failed,
  19 explicitly ignored. Feature-gated tests and doctests were not run by this command.
- 24 focused response tests passed, including zero flow, partial windows,
  singular generators, unit equivalence and unobserved phase boundaries.
- All 10 compiled mechanism-removal variants failed their designated behavioral
  tests; restoring the original source passed all 24 again.
- 15 live HTTP checks passed against a freshly built, separately started engine,
  including independent RK4 and closed-form numerical references.

The new CI job repeats the native route, live, and mutation checks and uploads
their logs and JSON receipts. The recorded run above was local on Windows;
hosted Linux CI has not been run for this branch.

## Research boundary

The ODE model, its parameters and its initial/boundary conditions determine
the scientific prediction. The augmented exponential and trace quadrature
are established numerical methods. GIGI supplies an implementation and checked
records; the existing synthetic Python probe verifies numerics and is not a
calibrated chemical instrument. Model discrimination/profile likelihood/design
ranking remain unimplemented. Further Rust work need not block a separately
qualified Python/SciPy or PHREEQC scientific workflow.

### Applying the kernel to a column

The 32-state limit is a numerical work budget, not a validated column
resolution. With one mobile P inventory and one retained pool per spatial
cell it permits at most 16 cells; with two retained pools it permits at most
10. General compartment matrices do not automatically represent a uniform
tanks-in-series model. If that model is chosen, its mixing parameters must
come from qualified tracer records, not from the state cap. A numerical
mesh-refinement check holds physical dispersion fixed. If adequate resolution
exceeds the limit, use a qualified external solver or validate a reduced model;
do not coarsen the physics to make the request fit.

Linear loading/release behavior needs a measured validity envelope in the
intended conditions. A low inlet concentration alone does not establish one.
Obtain separate single-condition calibration columns for A, B and the common
final challenge R; parameterize their generators with physically constrained
rates and uncertainty in a common state basis. Verify the intended transitions
on independent units before the scored crossover. A-only/B-only fits do not
by themselves establish switching validity or the release law under R.

The API checks numerical admissibility, units and conserved P. It does **not**
verify calibration evidence, tracer adequacy, grid convergence, linear-range
validity or separation of calibration/scoring units. A 200 response is not
authorization for a chemical prediction claim. These application requirements
must be evaluated separately; hypothetical models remain legitimate numerical
inputs with their hypothetical status retained.

Any claim that GIGI adds value over SQLite/Python/SciPy needs a declared
workflow benchmark with identical scientific models and validators. The
research protocol selects planted errors caught, paired with false refusals
on valid controls, and an ablation of the claimed backend safeguard. The
current numerical tests do not establish that comparative benefit. Do not
attribute an external chemical solver's predictive accuracy to the database.

This upgrade makes a proposed loading/flush experiment computable and
auditable. Predicting an actual biochar requires independently defensible
rates, initial inventory, input/flow records and readout calibration. Model
comparison, parameter identification, uncertainty propagation, state jumps,
nonlinear chemistry and experimental design optimization are subsequent work.
Existing geometric verbs retain their meanings; no contraction result is
relabelled as evidence that an outlet cannot pulse.
