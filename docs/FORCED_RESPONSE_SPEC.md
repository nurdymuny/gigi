# Forced phosphorus response and physical-time traces v1

Contract frozen 6 December 2026, before the implementation and behavioral RED run.

Scope: two native Rust calculations and authenticated JSON REST routes:
`POST /v1/physics/forced-response` and `POST /v1/physics/response-trace`.
No GQL syntax, inferred parameters, database writes, chemical speciation,
statistical confidence intervals, or model discrimination is introduced here.
Inputs are explicit request snapshots; hashes bind results to the supplied
model, sources and observations, not to verified scientific truth.

**Application clarification, 6 December 2026 (no numerical-contract change):**
these established numerical methods calculate the supplied model's prediction.
The 32-state bound is not a physical column-resolution rule. A chemical
application additionally needs tracer-based transport, resolution and
linearity evidence, disjoint A/B/final-challenge calibration and validation,
and independently frozen scoring. Those checks are not enforced by this API.
Qualified reference-software chemistry may proceed without further native
integration. See [research boundary](FORCED_RESPONSE.md#research-boundary).

## Forced response

State variables are amounts of elemental phosphorus, individually declared in
`ug_P`, `mg_P`, or `g_P`. Model clock is `s`, `min`, or `h`. Each input declares
its own mass/time units. Readout channels declare a mass unit and denominator
`amount`, `s`, `min`, `h`, or `L`. Coefficient dimensions follow their row/column
quantities; no silent per-trace normalization. Internally all inventory is mg P
and the numerical clock is seconds.

For each constant phase, x'=A x+B u+source, y=C x+D u+offset, with derivatives
per model clock unit. A/B/C/D are complete row-major nested matrices including
explicit zeros; source/offset/input/export vectors are required. A is Metzler,
all physical input/source/export rates are nonnegative. `export_rates[i]` is
the fraction of state i exported per model clock unit. Weighted column sums of
A plus these exports must vanish; weighted columns of B must allocate exactly
one declared input flux. Readouts may be signed linear contrasts and are not
used as a substitute for the explicit conserved-P ledger.

Bounds: 1–32 states (one-pool controls are essential), 1–8 inputs and outputs,
1–64 phases, 2–4096 observation times. Names, revision, clock origin and source
identities are nonblank. Every structure denies unknown fields. Numbers are
finite, magnitude <=1e12 in supplied units. Observation times must be strictly
increasing, start at zero and end at the exact accumulated phase duration.
Durations must advance the representable clock. No sorting, warping, fabricated
samples, or fitted time shifts. Output is right-continuous at an interior phase
boundary and uses the last phase at the terminal boundary; state is continuous.

Integrate a constant-forcing and export augmentation with a matrix exponential,
never A inverse. Singular A is valid. Carry state and cumulative inventories
across phases. Internal integration steps may subdivide time without adding
observations. Scale inventory by total initial+declared input to avoid a unit-
dependent augmented exponential. Bound each exponential's matrix 1-norm at 32
by subdivision; at most 8192 subdivisions over a request. Compare exp(H) with
exp(H/2)^2 at relative Frobenius residual <=5e-10; check finite values, positivity
and conservation at every internal step. Refuse excessive work rather than
silently shorten the horizon. Numerical checks are not forward-error certificates.

Structural balance tolerance is 1e-12 times the relevant column scale, with no
absolute tolerance permitting an entirely unaccounted tiny transfer. Numerical
mass residual tolerance is 1e-12 mg + 1e-10 times the accounted mass at that step.
Never clip an inventory. Materially negative state/export or a residual above
tolerance is a refusal. Tiny numerical negatives remain disclosed in diagnostics.
All proposed uncertainty stays unknown; no predictive interval is manufactured.
Sample withdrawals and volume/state jump maps are unsupported and must not be
encoded as silently reset initial states.

Return requested samples (real time, phase, state in declared units, readouts,
mg-P input/export/remaining/residual), phase ledgers, sampled readout peaks,
request SHA-256, work/numerical diagnostics, scope and plain-English notes.
Sampled peaks are not continuous-time extrema. A correct ledger says nothing
about whether the supplied kinetic model describes a real biochar.

## Response trace

Compare two observed concentration/flow traces on an explicit common clock and
window. Each has strictly increasing times, a declared time unit and P mass
unit; concentration is mass/L and flow is L per that trace's time unit. Require
positive maximum gap and explicitly selected `linear` interpolation. Negative
concentration or flow is refused, not clipped; the difference between two valid
export integrals can be negative. No missing-flow replacement.

Convert to seconds, mg/L and L/s. Both records must cover the entire requested
window; refuse gaps above the declared cap. The union of knots and window edges
defines the piecewise-linear comparison. Integrate the *product* of linear
concentration and linear flow analytically (quadratic flux), not trapezoids of
their product. Return mg-P export, first arrival moment when mass is positive,
time-weighted concentration MAE/RMSE, interpolated-curve extrema and observed
sample peaks separately. Report excluded outside-window spans and assumptions.
No interval is interpreted as a measured continuous trajectory or a calibrated
uncertainty bound. Max 4096 points per trace; all inputs finite and bounded.

## Locked gates

F1: singular forced model and exact one-pool loading/flush answers.
F2: two phases carry state; actual nonuniform observation times change answers.
F3: coupled transfer produces an outlet peak while total inventory falls.
F4: right-continuous direct feedthrough and nontrivial readout/offset.
F5: unit-equivalent requests give the same canonical mass/physical response.
F6: missing export, wrong B mass allocation, negative transfers, unknown keys,
bad clocks and excessive work are refused with a named corrective reason.
T1: identical shapes on different clocks have unequal physical export.
T2: varying flow gives the analytic product integral, including nonuniform knots.
T3: equivalent physical records in different units agree; no extrapolation,
unknown interpolation, missing flow, duplicate clocks or large-gap acceptance.
W1: fresh live HTTP returns actual samples; malformed/invalid requests return
422; both routes appear in OpenAPI and discovery; normal auth still applies.
M1: actual source mutations remove forcing, phase carry, real time, readout,
unit scaling, structural balance, export integration, product integration,
boundary convention, and unknown-field refusal. Each must compile and fail a
named behavioral assertion; compiler failures and empty test sets do not count.

The independent live oracle uses closed forms and a separately implemented
small-step RK4 reference for coupled forced phases, not the production matrix
exponential recurrence. Save requests/responses, binary/source hashes, test
counts and mutation outcomes. Run all-target cargo tests before claiming green.
