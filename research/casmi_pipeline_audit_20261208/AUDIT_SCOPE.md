# CASMI pipeline teardown and independent reconstruction

8 December 2026

The question is why a large change to fragment assignments produced identical
greedy/Voracity MRR@25. Neither a bug nor a valid scientific explanation is
assumed. The audit must locate the change at every boundary and make it possible
to inspect and rerun the mathematics without trusting the previous helper chain.

The scope is every project-code stage that produces the current molecule-ranking
result: source/candidate preparation, frozen encoder and its cache, baseline
features and offsets, fragment graphs and measurement metadata, joint objective,
search, certification and masks, ranking features, fitting, model selection,
candidate ordering and evaluation. Earlier inactive Voracity/geometry prototypes
and the submitted Kaggle B0 are distinguished from this active path. This is not
an audit of unrelated GIGI engine features.

The completed `layered_joint_ranking_20261207` study stays unchanged. Audit and
reconstruction code goes here. All old result, model and source hashes are
recorded before reconstruction. The workspace has unrelated edits; none are part
of this audit. No matching experiment Python process was running at the start.

Fresh validation/test measurements and labels remain sealed. Only the previously
opened 1,280-query artifacts may be read, with the reservation manifest used for
exclusion. Candidate-catalog rows for admitted candidates are allowed. Source code
may be inspected without executing loaders for full training or competition data.

## Required outputs

1. A source/function inventory and the actual runtime path, including cache reuse.
2. Independent input/identity/row/measurement checks, not only old manifest replay.
3. An independently written graph objective and small optimizer/reference checks.
4. Independently written ranking mathematics, refits and metrics, with all-query
   signal tracing and concrete examples explaining any unchanged metric.
5. End-to-end perturbations and removal controls that must fail if information
   is dropped, misaligned, masked incorrectly or ignored.
6. A clean reconstruction runner and a report distinguishing confirmed defects,
   design bottlenecks, unsupported claims and remaining unverified boundaries.

No performance tuning or new scientific experiment is silently substituted for
this audit. Repairs live in the reconstruction first; old evidence remains
available for comparison. Any repaired pipeline is tested against the old one
and an independent reference, with a record of exactly what changed.
