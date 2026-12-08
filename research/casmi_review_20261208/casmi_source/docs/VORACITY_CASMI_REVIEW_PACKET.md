# Voracity on real mass spectra: complete review packet

Prepared for Bee Rosa Davis. Experiment: CASMI local pilot v1, protocol v1.1.
This packet freezes an unsuccessful superiority test for independent review.
It does not contain an amended method or a second independent test.

## 1. The finding, before the explanation

**Voracity computed its specified answer correctly, but did not improve molecular
ranking over plain greedy or the comparator selected on validation.** Its two
accepted swaps reduced training error while lowering test ranking accuracy.
We can amend the approach and run a fresh test. This result is not evidence that
a win is imminent, and changing the method cannot erase the original result.

| Method | Pairwise training loss (lower better) | Validation MRR@25 | Test MRR@25 | Test correct first |
|---|---:|---:|---:|---:|
| FPNet merged | not fitted here | 0.843505 | 0.821024 | 370/512 |
| Forward OLS greedy | 149.006900 | 0.870420 | 0.840053 | 385/512 |
| Forward + swaps | 148.244627 | 0.862252 | 0.832523 | 379/512 |
| Backward alone | 149.164895 | 0.871120 | 0.842505 | 388/512 |
| Hybrid, no swaps | 149.006900 | 0.870420 | 0.840053 | 385/512 |
| **Voracity V2** | **148.244627** | **0.862252** | **0.832523** | **379/512** |
| V2, no context | 148.287565 | 0.859804 | 0.838272 | 384/512 |
| Elastic net, validation-selected | different regularized objective | 0.871967 | 0.839184 | 385/512 |

The primary comparison is V2 minus `elastic_0.0001`: **−0.00666084 MRR**,
95% paired molecule-bootstrap interval **[−0.01580149, +0.00180880]**.
It establishes neither superiority nor statistically resolved inferiority to
that comparator. The intervals are conditional on this trained model and local
test cohort; they do not include training-seed or dataset-shift uncertainty.
Secondary ablations are exploratory, with no multiple-comparison correction.

Every declared configuration, including unsuccessful ones, remains in
`docs/RANKING_PILOT_RESULTS.md` and `evidence/ranking-pilot-v1/results.json`.
Backward's higher test score is an ablation result, not permission to rename
backward as the original winning method after opening the test.

## 2. Start reviewing here

The exported folder has this document at `START_HERE.md`, the actual reranker
inputs, source snapshots, evidence and a small replay program. Read sections
5–8 for the mathematics and the decision that produced the outcome. Read
sections 9–12 for validity limits and a proposed next experiment.

To replay the six sparse methods from the exported folder:

```powershell
py -3.12 -m venv .review-venv
./.review-venv/Scripts/python.exe -m pip install -r requirements-review.txt
./.review-venv/Scripts/python.exe replay_inputs.py
```

The replay verifies every manifest hash, refits from the actual numerical
training matrix, compares supports/coefficients/losses with the archived live
engine results, and reproduces every top-25 test list and score for forward,
forward+swaps, backward, hybrid, V2 and V2 without context. It needs NumPy and
SciPy, not Kaggle, a GPU, RDKit or a running GIGI engine. It does **not** rerun the
encoder or dense baselines. Their original source, configurations, rankings and
scores are included; full native/encoder/baseline reproduction is documented in
`docs/REPRODUCING_PILOT.md`.

| Packet path | Contents and alignment |
|---|---|
| `inputs/fit-inputs.npz` | `dictionary` D (3890×30), `target` y (3890), `active` original column indices, `scales`, `owners`, original 3890×32 unscaled pairs |
| `inputs/training-pairs.csv` | One row per D row: group index, positive/negative chemical identity, weight |
| `inputs/features.npz` | `x_i`: candidate×32 standardized/context features; `base_i`: candidate×8 raw features |
| `inputs/groups.json` | 1280 ordered query records; record i binds x_i/base_i, role, ordered candidate identities and original catalog row IDs |
| `inputs/candidate-catalog-subset.parquet` | All catalog rows referenced in these groups; includes SMILES, formula/mass, original pid and official identity |
| `inputs/spectra.parquet` | 10,678 retained selected raw measurements, stable source-row IDs and identity/peak-hash audit fields |
| `inputs/predictions.json` | Method → test identity → ordered top-25 candidate identities, including dense baselines |
| `evidence/ranking-pilot-v1/` | Frozen selection, coefficients, training candidate lists, final metrics, per-molecule scores and compact native receipts |
| `evidence/live-replay-full-receipts.json` | Full requests/responses from unchanged live-engine reproduction, including D and y; distinct from the original-run compact receipts |
| `source/workbench/` | Original evaluation, feature, fitting, audit and test scripts plus review export/replay code |
| `source/reference/` | Pinned Python V2 implementation and its V1 dependency, with original license files |
| `source/native/` | Relevant Rust implementation and runtime documentation; a source excerpt, not a standalone engine build |
| `source/upstream/` | Actual public encoder/chemistry/spectra/fragment source and model configuration |
| `diagnostics.json` | Descriptive post-result audit: singular values, paired wins/ties/losses, excluded fitting groups, remaining identities |
| `SOURCE_REVISIONS.json`, `MANIFEST.json` | Source revisions, omitted heavy-asset locations, and SHA-256/size of every bundled file |

This is a **private local review bundle containing derived competition data**.
It is not automatically a public distribution artifact. Original component
terms remain in `THIRD_PARTY_NOTICES.md` and copied license files. Credentials
and authentication files are not included. The full 3 GB training archive,
full catalog arrays, model checkpoint and 181 MB encoder-output cache remain
outside the packet; hashes, fetch instructions and local locations identify
them. The bundle is self-contained for numerical sparse-ranker replay, not for
recomputing the entire chemical encoder pipeline offline.

## 3. What is being identified, and what GIGI actually does

A mass spectrum lists charged fragments and their intensities. A published
FPNet model converts these measurements into evidence about a molecule's
fingerprint and element counts. Candidate molecules come from a known catalog.
Each candidate receives eight evidence scores plus context interactions.
Voracity fits a four-feature linear combination of these scores.

```mermaid
flowchart TD
  A[Original measured spectra] --> B[Identity and exact-copy audit]
  B --> C[Frozen published FPNet encoder]
  B --> D[Measured precursor and adduct: 10 ppm candidate windows]
  C --> E[Eight candidate evidence features]
  D --> E
  E --> F[Three context interactions: 32 columns]
  F --> G[Training molecules only: weighted positive-negative pairs]
  G --> H[Shared rank basis and column normalization]
  H --> I[Forward / backward / swaps and standard baselines]
  I --> J[Validation selection frozen before test]
  J --> K[512 test molecules: identical candidates, MRR at 25]
```

The atoms of this Voracity problem are **evidence-feature columns**, not
molecules, fragment peaks or paths through a chemical manifold. D's geometry
describes correlations among candidate evidence differences. The algorithm
uses Euclidean linear projections and a dual frame. It does not discover a
chemical manifold, compute geodesics, adapt online to acquisition timing, or
decompose raw spectra into molecular parts. Those would be additional methods
requiring their own definitions and tests. This distinction is central to
reviewing whether this deployment tests the intended idea of Voracity.

The pretrained model supplies chemical predictions. GIGI supplies native
prepared geometry, persistent frame/observation bindings and subset selection.
Reference agreement verifies implementation; it is not evidence of additional
chemical information or better ranking. DHOOM is not the ranking mechanism and
no accuracy claim depends on converting Parquet to another wire format.

## 4. Data, split and exposure boundaries

Source: the authorized Enveda CASMI 2026 ZIP, with 2,539,608 training spectra
and 275,810 supplied structure identities. The downloadable competition test
is a placeholder; this local experiment uses labeled training measurements
and makes no hidden-leaderboard claim.

The evaluated public component is the **fold-excluded FPNet checkpoint**, not
the full Fox ensemble. Public notebooks and their assets were downloaded and
inspected without executing opaque notebook payloads. Full Fox includes other
models trained on the complete archive and additional resources. Those cannot
be claimed as an unseen-positive-spectrum baseline on this local split.

Canonical identity follows the obtained official metric: parse SMILES, remove
stereochemistry, canonicalize tautomers, then take the first 14 InChIKey
characters, with RDKit 2026.03.3. All 275,810 published structures were re-keyed.
No held-out canonical alias crossed the published positive-pretraining
boundary; unparseable counts were zero. This is a molecule-disjoint split,
**not a scaffold-disjoint split**.

From the published hold fold, identity-hash assignment with seed 628431 creates
train/validation/test roles (60/20/20). Within each role, sorting the SHA-256 of
`cohort-v1:628431:{key}` selects the fixed cap: 512 train, 256 validation, 512
test. Canonical identities can have several supplied raw IDs: 1288 raw members
represent these 1280 molecules. The cohort was frozen before inference and
score calculation.

The published encoder excludes positive labeled spectra from this fold and
the publisher's natural-product panel. **Catalog fingerprints, including
held-out structures, can have appeared as training negatives and in the bit
vocabulary.** This is closed-catalog identification, not zero-exposure novel
structure discovery. Historical model training was not independently rerun;
upstream held-out evaluations may have informed upstream development.

An audit scanned all source spectra for identical peak lists across chemical
identities. It sorted paired float64 m/z and intensity values and hashed their
bytes. Fifty conflicting measurements among 10,728 selected rows were excluded,
leaving 10,678. This detects exact copies, not near duplicates. No scored
molecule was discarded. Selected raw SMILES agreed with the official identity
table. At most eight spectra per polarity were used, selected by source-row ID;
single spectra and same-polarity merges produced 9798 encoder views. The public
merge routine's first-row precursor/adduct convention is retained, not a new
physically validated merge rule.

Candidates are the canonical-deduplicated union of ±10 ppm windows around
**measured** neutral precursor masses inferred from supported adducts. Unknown
adducts contribute no window. The answer's true mass is not used and the answer
is never forcibly inserted. Deduplication retains the first catalog row for a
canonical identity. The pool has 710,701 rows (training structures plus COCONUT).
Five test answers were absent: recall 507/512, median 104.5 candidates. Missing
answers score zero. All 512 test molecules had retained measurements.

## 5. Exact evidence features and transformations

For candidate c let f_c be its binary fingerprint, z_s the FPNet fingerprint
logits for single spectrum s, z_merge a merged-spectrum logit vector, and e_s
the predicted log element-count vector. Only the checkpoint's selected 10,226
bits are used. Features are ordered as follows (zero-based indices):

| Index | Feature | Definition |
|---:|---|---|
| 0 | fp_mean | Mean over singles of f_cᵀ z_s |
| 1 | fp_max | Maximum over singles of f_cᵀ z_s |
| 2 | fp_min | Minimum over singles of f_cᵀ z_s |
| 3 | fp_merged | Mean over same-polarity merges of f_cᵀ z_merge |
| 4 | soft_tanimoto | (f_cᵀ p)/(sum(f_c)+sum(p)−f_cᵀp), p=sigmoid(mean z_s), denominator floor 10⁻¹² |
| 5 | element_agreement | Negative mean absolute difference between e_s and log(1+formula counts), over spectra and C,H,N,O,P,S,F,Cl,Br,I |
| 6 | precursor_agreement | Negative minimum absolute ppm mass error over valid observed neutral masses |
| 7 | fragment_coverage | Public `frag_features(...)[1]`, using candidate fragment masses and measured peaks prepared by the original FPNet routine |

Soft-Tanimoto logits are clipped to [−60,60] before the sigmoid. Fragment input
intensities are the square of `prep_peaks` output intensities; exact matching
details and tolerances are preserved in `source/upstream/frag.py` and
`source/upstream/fpnet.py`, not replaced by a generic cosine approximation.

Within each query's candidate list, each base column is centered and divided by
its population standard deviation; a standard deviation ≤10⁻¹² uses denominator
1. This normalization is label-free but **candidate-set dependent**: altering
the candidate pool can alter a candidate's score. Raw features remain in base_i.

Append three copies of the eight standardized columns, each multiplied by one
query context: positive-spectrum fraction (indices 8–15), indicator of known
mean collision energy ≥30 eV (16–23), indicator of more than one spectrum
(24–31). Unknown energy sets the high-energy indicator to zero and is counted
in the audit; this conflates unknown with low energy and merits review. Context
is fixed within a query but changes the relative weights of evidence across
queries. It is a hand-coded interaction model, not learned geometry over
continuous acquisition conditions.

For the original frozen cohort, some columns are exactly redundant. Before any
ranker fit or score, protocol v1.1 added a deterministic **training-only** span
basis: scan original columns in order, omit norms ≤10⁻¹², retain a column only
if it increases SVD rank using relative tolerance 10⁻¹² after column
normalization. This removes columns 25 and 26 here, leaving 30. Near-collinear
columns remain. Every learned comparator uses this same basis.

An important review concern: preserving the full linear span does **not**
preserve every k-sparse model. Choosing a coordinate basis can change which
four-feature combinations are available. The fixed-order choice avoids test
adaptation, but it is not geometrically neutral for sparse search.

## 6. Training objective: the part most worth questioning

For training molecule g, keep its true candidate and up to eight incorrect
candidates with highest raw fp_mean, ties broken by canonical identity. These
hard negatives are frozen before fitting and shared by all learned methods.
Missing-answer or single-candidate groups supply no pairs, but remain in all
evaluation denominators. There are 503 usable training molecules, 3890 pairs.

Let x_g+ and x_gj be the 32-feature positive and negative rows and m_g the number
of selected negatives. Define

\[
u_{gj}=(x_{g+}-x_{gj})/\sqrt{m_g},\qquad y_{gj}=1/\sqrt{m_g}.
\]

After the shared basis I, let s_l be the Euclidean norm of training column l,
and D_:l=u_:I_l/s_l. Every D column has unit norm. The sparse problem is

\[
L(S)=\min_a\|y-D_Sa\|_2^2,\qquad |S|\le4.
\]

Equivalently it fits each positive-negative margin toward **1**, with equal
total squared-target weight per molecule. It is not a pairwise logistic loss,
not an MRR objective, and not a nonnegative chemical mixture model. Coefficients
can be negative. Improving a margin from 1 to 2 can increase this loss even
though candidate ordering remains correct. Improving numerous easy margins can
also outweigh one consequential top-rank reversal. A negative coefficient on
element agreement is a conditional regression weight, not proof that chemical
disagreement is biologically useful.

At inference the candidate score is

\[
q(c\mid g)=\sum_{l\in S}a_l\,x_{gc,I_l}/s_l.
\]

Sort descending by q, break exact ties by canonical identity, retain the first
25. No parameters or normalization scales are fitted to validation/test labels.

## 7. Voracity's actual geometry and algorithm

Prepare D=QR once, with Q having orthonormal columns, then store w=Qᵀy and
e_perp=||y−Qw||². For every subset S:

\[
L(S)=\min_a\|w-R_{:S}a\|^2+e_\perp.
\]

This is exact orthogonal compression up to floating-point error, not a
projection that discards unexplained energy. Frame hashes bind coordinates to
the actual QR operator. Compression reduces repeated work; it cannot add
chemical information.

**Forward OLS.** Start empty, test each possible added column with a refit,
take the largest loss reduction, repeat to budget or no improvement. For
r_S=(I−P_S)y and v_j=(I−P_S)d_j, the ideal full-rank gain is

\[
\Delta(j\mid S)=(v_j^Tr_S)^2/\|v_j\|^2.
\]

**Backward dual-frame search.** Begin with all columns when n≥p, full column
rank holds and condition number ≤10⁶. For current set T, fit a_hat and compute
the cost of deleting j:

\[
L(T\setminus\{j\})-L(T)=
\frac{\hat a_j^2}{[(D_T^TD_T)^{-1}]_{jj}}.
\]

The displayed inverse is a mathematical identity; implementation uses QR and
triangular solves rather than explicitly forming an inverse Gram matrix.
Delete the smallest-cost column until four remain. The native implementation
updates QR after deletions; the pinned Python reference refactorizes. Deletion
costs are checked against measured loss differences. Rank, conditioning or
identity failures produce a refusal, not guessed coefficients. Here D had
rank 30 and condition about 1934.985: backward was eligible and completed.

**Hybrid and swaps.** Retain the better forward/backward result under training
loss. From it, enumerate every selected/unselected single-column exchange;
accept the best strict loss reduction, refit and repeat. A 100-pass cap is
reported, not silently treated as convergence. Final forward retention keeps
the greedy answer available. V2 differs from forward+swaps only when the
backward proposal changes the selected starting point or final solution.

```text
forward = OLS_greedy(D, y, budget=4)
backward = dual_delete(D, y, budget=4) if eligible else refusal
selected = better_training_fit(forward, backward) if eligible else forward
selected = strict_single_swap_refinement(selected)
return better_training_fit(forward, selected)
```

Tolerance is 10⁻¹² max(1,||y||²); tied losses prefer shorter then
lexicographically smaller supports. Thus the forward safeguard is numerical
training-loss non-degradation **within tolerance**, not a theorem about test
MRR, support truth or completeness. Rank tolerance is 10⁻¹². The backward
deletion identity uses a 10⁻⁸ max(1,||y||²) consistency tolerance. The current
residual route is `unresolved_residual`: zero declared noise allowance does
not make a nonzero training residual a software failure.

## 8. The actual selection trace

1. Forward chose original features [0,3,21,31], loss 149.00690003095065.
2. Backward completed 26 deletions and chose [0,7,21,27], loss
   149.16489501018248. It was discarded because that training loss was larger.
3. Two accepted swaps led to [3,28,29,31], loss 148.24462684685204.
4. V2 and forward+swaps produced identical test ranking lists and scores.

The final coefficients in the training-normalized frame are:

| Original index | Feature | Coefficient |
|---:|---|---:|
| 3 | fp_merged | 13.313946024891678 |
| 28 | soft_tanimoto × multiple spectra | 1.3192127519219854 |
| 29 | element agreement × multiple spectra | −1.5900847606594892 |
| 31 | fragment coverage × multiple spectra | 7.336062602442743 |

Do not multiply these directly by raw base features: query standardization,
context expansion, active-column mapping and training scales are required.
The replay prints the Python deletion/swap trace and verifies native final
decisions. `diagnostics.json` gives paired per-molecule wins, ties and losses;
a six-molecule difference in top-1 totals is not six total changed predictions.

For MRR on the same molecules, V2 wins/ties/loses against forward on
10/480/22, against backward on 20/458/34, and against the selected elastic net
on 15/467/30. Against forward+swaps all 512 tie. These are descriptive paired
outcomes, not an additional independent evaluation.

## 9. Baselines, scoring and control sensitivity

All methods share the same measurements, candidate lists and evidence. Learned
methods share training molecules, hard negatives, active columns and scales.
They do not all have the same number of coefficients: dense regularized models
and nonlinear ranking trees are intentionally strong, different-capacity
comparators. This is not a matched-compute hyperparameter-search contest.

The predeclared grid contains: eight individual evidence scores; FPNet
mean/merged aliases; reciprocal-rank fusion sum 1/(60+rank); the five sparse
methods at k=4; ridge alpha .001/.1/10; elastic net alpha .0001/.001/.01,
l1_ratio=.5, no intercept, max_iter=50000, tol=10⁻⁸; LambdaRank 7/15/31 leaves,
200 trees, learning rate .05, minimum child samples 10, seed 628431, four
threads, deterministic/force_col_wise. Ridge also has no intercept.
The complete exact configurations are in `scripts/run_ranking_pilot.py`.

Validation chooses the strongest eligible comparator by MRR, then name for
ties. Backward, hybrid and no-context V2 are reserved diagnostics; primary V2
is fixed in advance. Selection, source hashes, coefficients and scales were
written before opening the test. Elastic alpha .0001 won validation. Elastic
.001 later scored higher on test but cannot replace that selection retroactively.

MRR@25 gives 1/r for the first correct candidate at rank r≤25 and zero
otherwise. Average equally over molecules; duplicates do not compress rank
positions. The paired bootstrap resamples the same molecules for both methods,
2000 repetitions, seed 628431. Top-1/5/25 and candidate recall are separate
reported quantities.

The completed work has 19 passing unit/integration tests, 10 official metric
doctests and seven additional metric golden cases. Eighteen deliberately
broken variants fail their intended controls: five original scoring/split
mutations, nine ranking mutations, one end-to-end test-feature contamination
mutation and three live decision-path ablations. Intact and restored controls
pass. Full logs and assertions are in `evidence/` and `source/workbench/tests/`.

Load-bearing examples include canonical identity overlap, using measured
rather than answer mass, preserving molecule weights, retaining context,
rejecting redundant columns while preserving near-collinearity, and fitted
parameter invariance when test features change. The live planted controls
remove backward search, swaps or forward retention on examples where each
changes the answer. Real-data backward removal happens to tie V2 here; that
does not invalidate the planted sensitivity test or prove backward useful here.

The shuffled-reranker-label diagnostic has MRR .268687 versus uniform .108982.
It removes new reranker labels while preserving pretrained chemical signal and
informative hard-negative groups. It is **not** an end-to-end chance null or a
certificate of no leakage. The model's historical exposure limitations remain.

## 10. What may have gone wrong — hypotheses, not findings

**Objective mismatch is the first hypothesis.** Training squared margin error
and held-out rank quality disagree in the observed trace. That motivates a
rank-aware selection criterion; it does not prove that changing the loss wins.

**Context complexity may be hurting generalization.** V2 without context scored
higher than full V2 here. The sample is small, the context indicators are crude,
and multiple-spectrum interactions create exact dependencies. This is evidence
to investigate, not a universal conclusion that context is harmful.

**The representation may not expose a task that requires geometric group
selection.** These are eight already engineered evidence scores. Forward+swaps
duplicates V2. The result does not test raw-spectrum decomposition, collective
fragment evidence, or an acquired metric on chemical states.

**The training and candidate setup can be improved independently.** Only eight
hard negatives per training molecule are used. Fixed margins, catalog-dependent
standardization, missing-energy conflation, first-row merge metadata and
fixed-order redundant-column deletion each deserve scrutiny. None should be
changed silently in v1. Candidate-generation errors cannot be repaired by a
reranker that only sees the existing list.

There is no detected numerical disagreement to repair in this run. Agreement
with a reference and mutation gates do not prove all conceivable bugs absent.
There is also no speed superiority claim from the chemistry run: recorded query
times include Python parity overhead, and the 418-second feature build reused
caches. It is not a clean end-to-end performance benchmark.

## 11. A defensible amendment and fresh test

Recommended review target: **use geometric search to propose supports, then
choose the support/refinement with a ranking-aligned development criterion**.
Keep the original least-squares V2 unchanged as a comparator. A proposed
geometry-plus-ranking version should be a named new method, not an edited v1.

Possible controlled amendments, in increasing scope:

1. Keep forward, backward and swap-path supports as a small fixed candidate
   set. Choose among them on grouped inner validation MRR instead of training
   loss. Tune the same option for the plain-greedy comparator; otherwise the
   comparison gives Voracity an unfair validation-selection advantage.
2. Refit coefficients for proposed supports with a regularized pairwise
   logistic objective or a specified ranking loss. The dual deletion formula
   above is exact for least squares, **not** automatically for that new loss.
   It may remain a proposal heuristic, with acceptance evaluated under the new
   objective and safeguards restated accordingly.
3. Test context encoding, missingness handling and sparse-coordinate policy
   one change at a time. If the representation is revised, test strong
   baselines on the identical revised inputs. Do not feed improved features
   only to Voracity.
4. Only then consider a larger representation from fragment relationships or
   calibrated acquisition context. Define its metric, invariances, prediction
   target, computational cost and leakage boundary before calling it manifold
   geometry. It requires a new specification, not metaphor alone.

Retire all 1280 currently scored/fitted identities to development use. The
published excluded fold contains additional identities not scored by this
project: 53,501 eligible canonical identities remain after excluding these 1280.
`diagnostics.json` records that count without selecting or scoring a new cohort.
They are fresh to this local experiment, not guaranteed untouched by
upstream model development. Apply the same canonical and peak-copy exclusions
across old development and new evaluation groups. Freeze the amended method,
candidate rules, tuning budget, primary comparator and fresh test IDs before
calculating new test scores. A larger sample size should follow a declared
precision or detectable-effect target, not repeated trials until significance.

The primary endpoint can remain paired molecule MRR@25 against the strongest
validation-selected standard comparator. Also retain plain greedy and
greedy+swaps, top-1, candidate recall, coverage/completeness and isolated runtime
costs. Keep every declared result. If the amendment fails, report it rather
than testing successive variants on the same allegedly untouched test.

## 12. Questions for the reviewer

1. Does selecting evidence columns test the intended decomposition capability,
   or should the dictionary represent fragment/component relationships instead?
2. Which mismatch is dominant: surrogate loss, support selection rule, feature
   geometry, context encoding, negative mining or data quantity?
3. Can geometric proposals improve a ranking objective after equally strong
   greedy-plus-refinement and regularized baselines get the same inputs/tuning?
4. Does the fixed-order basis unfairly remove useful sparse representations?
   How should exact redundancy be handled while retaining a meaningful budget?
5. Which alternative has a test that demonstrably fails when its proposed
   geometric mechanism is removed, beyond merely changing final scores?
6. What held-out effect and uncertainty would justify the additional complexity?

## 13. Provenance and complete setup

Full Windows commands, asset fetching, native build and all control commands
are in `docs/REPRODUCING_PILOT.md`. Runtime: Python 3.12.10, NumPy 2.4.0,
SciPy 1.16.3, scikit-learn 1.9.0, LightGBM 4.7.0, RDKit 2026.03.3.
The encoder ran with torch 2.11.0.dev20260108+cu128 on an RTX 5070 Laptop GPU.
The installed nightly is recorded; a different build is a different numerical
configuration, and a clean encoder install has not been certified here.

Pinned GIGI source: `6ba1fce45805144eddfbec6b0f40dea9351436b8`.
Pinned Python reference: `4b74505d77870809b20cbfe7bdc77ce9ed2b77b4`.
The workbench's prescore feature freeze was commit `da56408`, following
prescore rank amendment `09b78dc`. The exact frozen protocol is preserved
unchanged; its hash is in the pre-test selection. Final source bytes and
evidence are bound by the packet manifest, independently of later packaging
commits. No changed method was fitted to prepare this packet.

Primary source locations and pinned copies:

- [Competition](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra)
- [Official metric notebook](https://www.kaggle.com/code/metric/casmi-mean-reciprocal-rank)
- [Fold-excluded FPNet assets](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet)
- [Attributed reproduction assets](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets)
- [Public Fox notebook, inspected but not fully reproduced](https://www.kaggle.com/code/prvsiyan/casmi-fox-analog-propagation)
- [Pinned GIGI source](https://github.com/nurdymuny/gigi/tree/6ba1fce45805144eddfbec6b0f40dea9351436b8)
- [Pinned reference source](https://github.com/nurdymuny/gigi-biochar/tree/4b74505d77870809b20cbfe7bdc77ce9ed2b77b4)

This packet makes no new literature-priority claim. Its purpose is to make the
actual experiment inspectable and the next amendment falsifiable.
