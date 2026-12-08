# Independent review of the layered model and tensor boundary

The supplied layered graph reaches the learned scorer before the scalar output.
The old one-scalar bottleneck is absent from this module. I found no blocking
implementation defect in the inspected boundary. This conclusion concerns wiring
and information retention at the input, not molecule-ranking performance.

The review covered `layered_model.py`, `model_report.md`, `tensor_bank.py`, their
tests and the pinned legacy joint-factor builder. The executable independent
probe is `review_model.py`; its hashes and results are in `model-review.json`.
Only opened-development query indices 0 and 34 were read. No answer labels were
read, no model was fitted, no encoder inference was repeated and no fresh holdout
files were accessed. The probe uses two fixed random initializations and CPU.
The reviewed model and bank were not edited.

## What reaches the model

`tensor_bank.py:77` builds all supplied peak and explanation rows, retaining the
raw energy vector for each acquisition and its condition layer. It records
hydrogen shifts explicitly at line 107. Packing and unpacking preserve ragged
coordinates rather than selecting a top-K subset. The graph scope remains the
previously prepared common-spectrum bank; it does not include every original
peak or unsupported adduct from the competition archive.

`layered_model.py:89` concatenates the complete graph. At line 214 each explanation
receives continuous mass/intensity/residual coordinates, its hydrogen shift,
its measured peak and condition state, and explicit selection/knowledge flags.
All supplied alternatives take part, including unselected ones. Relationship
incidences enter learned message passing at line 185. Peak processing at line 217
combines alternatives; layer processing at line 220 combines measured peaks and
explanations. Only line 228 produces the final candidate scalar.

This is therefore materially different from fitting a model to a previously
optimized scalar. It is not wholly free of the earlier objective: factor
coefficients still encode the fixed parent/identity/energy weights, and the
optional solver assignments are produced by that objective. The learned model
can use or discount those descriptors; it cannot invent missing fragment
chemistry from them. The frozen FPNet information reaches this experiment
through the enclosing candidate-score baseline, not as an additional raw latent
tensor inside `LayeredRanker` itself.

## Conditions and missingness

The bank permits the existing unit-charge `[M+H]+` and `[M-H]-` scope and refuses
contradictory polarity. Charge is therefore genuinely one in this graph scope;
it is not an inferred universal charge for all source spectra. Cross-layer
identity and ordered-energy factors are only constructed for matching, known
adduct/polarity/instrument/source strata. Missing instrument/source does not
make two acquisitions comparable. The `layer_x` completeness coordinate records
known condition fields, not a physical-validity certificate.

Single-valued energy, mixed energy and missing energy remain distinct. Mixed
vectors have no invented scalar mean and do not create ordered-energy factors.
Every recorded finite exposure is encoded nonlinearly before pooling
(`layered_model.py:173`). Repeated exposures retain their count. That represents
an energy multiset, not an inferred temporal ordering within a source record.

An unavailable solver assignment retains its graph and sets the entire
assignment knowledge channel to unknown for every method. Query 34 exercises
this case: 38,585 explanation nodes and 31,403 factors remain available, while
greedy, Voracity and MILP selections are all unknown. A genuinely absent graph
produces exactly zero correction; the enclosing baseline supplies its score.

## Independent real-graph checks

The probe reconstructs axis slicing and permutation maps independently of the
bank's packing helpers. It checks all 248 candidate graphs across query 0
(65 candidates) and query 34 (183 candidates), using two fixed random models.
Source conservation is additionally checked against the archived raw graph and
energy traces for the first candidate in each query; that check is not presented
as a full-cohort independent reconstruction.

| Check | Result |
|---|---|
| Candidate, node, peak, layer, factor, incidence and energy reindexing together | Maximum score difference 5.96e-8. |
| Remove every relationship, leaving all nonrelation rows fixed and assignments unknown | Every candidate score changes in both queries and both initializations. |
| Set H-shift codes to zero | Every candidate score changes; all five observed shift codes were present in the source. |
| Remove raw energy vectors while keeping scalar condition fields | Every candidate score changes. |
| Add arbitrary candidate-ID and answer-like dictionary metadata | Scores remain exactly identical; these extra fields are not inputs. |
| Missing candidate graph | Correction is exactly zero. |
| First-candidate source conservation | Peak coordinates, all alternative coordinates, H shifts and raw exposure vectors match exactly. |

`model-review.json` also reports centered score changes and candidate-order
movement. Relationship removal changes 39/43 of 65 positions on query 0 and
133/166 of 183 positions on query 34 for the two seeds; it is not merely a common
score offset. Permutation changes two near-tied positions in one initialization
at float32 rounding scale, despite score agreement within 2.98e-8 in that run.
The guarantee is numerical score invariance, not exact ordering of numerical
ties. These are untrained wiring diagnostics. They neither establish a
useful learned ranking nor predict which ordering is chemically correct.

No candidate ID, candidate enumeration index or truth flag enters a trainable
feature in the inspected path. Candidate indices are used only to route pooling.
Fragment token indices define within-candidate relationships, not a trainable
identity embedding. Condition vocabularies are label-blind metadata from the
opened cohort, rather than vocabularies inferred separately per outer fold;
this transductive metadata convention should remain disclosed. The probe does
not audit the enclosing fit/selection procedure for fold leakage.

## What the architecture still cannot promise

The model is a finite message-passing network with finite hidden width. It
retains all rows at its input, then deliberately compresses them through means,
moments and attention. Nonisomorphic graphs can receive identical embeddings;
two rounds do not resolve every long-range interaction. This is not an injective
representation of all chemical graphs, nor a solver over all molecular
interpretations. Peak exclusivity is represented as shared peak membership and
alternative processing, not enforced as a hard constraint on the learned score.

The learned positive-definite matrix gates local descriptor differences. It is
not evidence of a calibrated Riemannian manifold over molecules. Its units,
normalizations and factor topology remain modeling choices. Very large energy
values or descriptors can saturate the tanh encoders or exponential gates; the
current review does not establish calibration outside the observed range.

Deleting relationships changes this model, but an empirical gain must still be
measured against the strong baseline and the full relation-free ablation. A
scored relation-free control must also remove relation-derived selection
information; deleting edges while retaining an oracle's selected nodes would
leave a path for that information. The review's own removal probe uses unknown
selections on both sides to prevent this shortcut.

The model is local Python/PyTorch. These results do not establish live GIGI
integration, a new chemical mechanism, a Voracity advantage or a Kaggle score.

## Reproduction

From this directory, with the completed pinned tensor-bank-v2 files present:

```powershell
& 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe' -B review_model.py
```

The command writes only `model-review.json`. It refuses a changed producer or
tensor hash. `model_report.md` accurately states the principal architectural
limits above; its planted training results are separate from this independent,
untrained real-graph probe.
