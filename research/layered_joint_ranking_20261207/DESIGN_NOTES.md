# Pre-solve implementation clarifications

Recorded before the feasibility pilot and new real-data ranking. These clarify
the protocol's implementation; coupling weights, source scope, work limits,
selection, candidate lists, fitting rules and statistical comparisons are unchanged.

- The search is explicitly the **joint Voracity variant** specified in the
  protocol: shared forward greedy, strict single reassignment and factor-derived
  pair escape. It is a new sparse extension to the joint min-factor objective,
  not byte-identical replay of the older single-spectrum F2 implementation. The
  older code also had other seed/escape policies; those are not silently claimed
  as tested here. The MILP reference checks the joint objective independently.
- Common fallback means the **new joint scalar is zero** for every candidate
  and method in an ineligible query. The common 38 rich columns are retained.
  Each 39-column ranking head refits its shared coefficients, so predictions on
  those queries need not equal the separately fitted 38-column head. Only original
  F3-unavailable queries retain byte-exact B0 predictions. Do not call the joint
  mask an exact common-prediction fallback.
- The 2-second MILP budget is cooperative across components, not a process-kill
  deadline. Native and construction overhead is separately observable. Trial
  evaluation caps likewise do not bound wall time or skipped proposal scans.

After two pre-ranking certification incidents, known numerical inconsistencies
are returned as explicit `numerical_refusal` results rather than aborting the
whole study. They are uncertified and trigger the same predeclared shared query
mask as any unresolved candidate. A canonical feasible assignment and analytical
upper bound replace a contradicted numerical certificate; raw diagnostics remain
available. Coding/shape errors still raise. This changes refusal handling, not
the objective, certificate tolerance, candidate universe or ranking rules.
