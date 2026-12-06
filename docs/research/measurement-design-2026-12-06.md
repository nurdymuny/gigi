# Voracity measurement-selection component — 2026-12-06
Status: COMPUTED / engineering validation, not a new geometry theorem.

The [structural-consumption contract](../specs/VORACITY_STRUCTURAL_CONSUMPTION.md)
records the subsequent clarification: preserve greedy's existing capabilities,
add recognition/decomposition of input parts and their relationships, route them
to component-specific transformations, and compare under the same task utility.
It is a proposed architecture, not a claim that the current endpoint implements
the whole process.

The native /v1/design/next-measurement endpoint now supports exact finite-menu
Bayesian model-information design and the Voracity geometric lookahead
prototype. It preserves shared nuisance states, updates from observations,
respects costs and availability, distinguishes missing predictions, and refuses
unsupported observations or oversized searches. The [API spec](../specs/NEXT_MEASUREMENT.md)
states the complete assumptions and bounds.

Voracity embeds model predictive distributions by their square roots and uses
posterior-weighted Hellinger spread. It considers singleton/pair extensions by
marginal spread per cost. This objective has direct prior art in Bingham and
Chipman's predictive Hellinger design criterion, not an exclusive GIGI invention.

The [paired biochar-repository record](https://github.com/nurdymuny/gigi-biochar/tree/feat/measurement-design-benchmark/experiments/measurement_design)
contains 14 planted cases, frozen protocols and independent NumPy/SciPy
comparators. Voracity exceeds plain greedy information selection on three cases,
ties eleven, and has no losses to that plain comparator. Against strong
pair-seeded information design it ties thirteen and loses one. The native
exhaustive mode matches the independent exact information oracle on every case.
No new real biochar calibration or laboratory performance is claimed.

Ten distinct compiled source removals are caught across eleven single-gate
live runs (one posterior mutant is checked twice). Every counted failure is an
executed assertion, with zero test errors and successful HTTP calculation.
Exact source bytes are restored and the full fifteen-gate live suite passes.
The source-removal controller is ../../scripts/verify_measurement_design_mutations.py.
Raw records are archived in the linked biochar experiment's evidence.zip.

The user's clarified definition of consumption is transformation into a native
representation, decomposition, assimilation of useful components and exclusion
of waste. This endpoint accepts already-prepared likelihood tables. It is a
measurement-selection/observation-update component, not that complete digestion
layer. The companion MATH_REVIEW.md distinguishes the implemented objective,
a separately derived expected-ambiguity identity, and a proposed geometric
decomposition/sufficiency contract. Unexplained residuals are not automatically
waste; they need a retained source and review path.
