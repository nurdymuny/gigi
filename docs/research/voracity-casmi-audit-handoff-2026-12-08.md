# Where the Voracity molecule-ranking work stands

Bee Rosa Davis — 8 December 2026

I stopped the current training run after the interim results. I want the code,
the audits and the limits in one place before deciding what to do next.

The subsequent [architectural postmortem](voracity-geometry-first-postmortem-2026-12-08.md)
makes the central limitation explicit: the geometry-first ranker I intended was
never directly tested. The implemented residual ranker answered a different
question. I take responsibility for letting search improvement organize the
project before establishing the geometry of the comparison.

The [complete review handoff](../../research/casmi_review_20261208/README.md)
collects the biochar origin, original CASMI workbench, subsequent fragment and
fingerprint methods, pipeline audit, repaired graph ranker and saved evidence.
It includes the previously local source, with hashes, rather than asking a
reviewer to reconstruct the implementation from a description.

On the same 768 opened development molecules, the rebuilt Voracity arm scores
0.851036 MRR@25, greedy 0.851144 and the strongest archived common38 baseline
0.858762. The assignment and score paths are active, but I do not have a
demonstrated Voracity ranking advantage. The result is interim: 14 of 25
method/fold runs completed before the requested stop. The fresh holdout remains
sealed, and these numbers do not predict the Kaggle score.

The [independent audit](../../research/layered_geometry_ranker_20261208/evaluation-interim-review-v2.md)
recomputes ranks and paired comparisons separately from the training code.
The [method documentation](../../research/layered_geometry_ranker_20261208/README.md)
sets out the equations, conditions, budgets, loss and removal controls. It also
makes the execution boundary explicit: this rebuild is a local Python/PyTorch
research implementation, not a live GIGI engine experiment.

The next decision should be based on this evidence. Finishing more of the same
run is not a substitute for identifying what additional information or
representation would actually distinguish the molecules that remain confused.
