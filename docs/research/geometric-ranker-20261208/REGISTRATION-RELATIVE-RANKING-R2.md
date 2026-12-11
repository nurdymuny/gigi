# R2: can retrieved relatives identify the correct candidate?

Bee Rosa Davis · 11 December 2026 · v0.1

**Status: specification only. No R2 scores, fitting or submission have been run. The fresh reserved holdout remains sealed.** Commit this protocol before implementing and scoring it. A change to an equation, input, comparator or decision rule requires a dated amendment before scoring; preserve any earlier result.

## The question I want answered

R1 found a qualifying relative in the top 25 for 63 of 250 natural products, against 17 for mass alone. That is useful, but it does not identify the molecule. A relative is an anchor, not an answer. The next question is whether the relationship between that anchor and each possible answer separates the correct molecule from the decoys.

The first experiment is deliberately small: keep the existing candidate lists, compare their structures with the frozen retrieved relatives, and rank those same candidates. Nothing is generated. If this works, we have a reason to investigate generating missing structures from relatives. If it does not, adding thousands of plausible products would make the identification problem larger without showing that we can solve it.

I want the relationship score tested on its own as well as combined with B0. I do not want another experiment where an unmeasured, tiny correction gets hidden behind the baseline and we call that a test of the representation.

The claim under test is:

> On these already-open development molecules, fixed candidate-to-relative evidence improves molecule ranking beyond B0 and ordinary structural-neighbor ranking on the same evidence.

This is not a claim about a new Riemannian distance, Voracity, chemical synthesis, missing-candidate recovery, or Kaggle performance. There is no combinatorial search in this gate: every allowed candidate-parent pair is evaluated. Greedy, Voracity and MILP are therefore not different methods here.

## 1. Freeze the population and the evidence

Use all **250 Tier 0 Enveda NP queries**, the original Tier 0 candidate lists, the original B0 five-head scores, and the first **25 PIDs** in each query's frozen R1 `predicted` ranking. If fewer than 25 exist, use all of them. Do not refill, deduplicate-and-refill, reretrieve, select only the 85 oracle-feasible queries, or select only B0's mistakes. The A3 expanded catalog is outside this gate.

The NP cohort was excluded from encoder training and the original development/reservation sets. It has now been inspected repeatedly. Consequently R2 is **adaptively motivated development evidence**, even though this protocol precedes its scores. It is not independent confirmation. No validation or test reservation is opened for preparation, scoring, diagnostics or tuning.

The original R1 library exclusion remains in force: `src == 1`, excluding all 265 NP-fold identities. Catalog source membership is an eligibility constraint, not a ranking feature. This protocol does not activate the separately deferred NP-source-prior experiment.

| Input | SHA-256 |
|---|---|
| R1 `FREEZE.json` | `b5547465a08b883a2c476018f022ba1af831dd83f0f313958488949ac8cc5176` |
| R1 `retrieval.json` | `d3609202eded2fdca25cabf4c1ac52e99686fb83bae4e975cad4689a5a358c00` |
| Tier 0 `np_lists.json` | `d6bbb34ce974f23d14523572e7dfa226c1809ce91f3159b92b8d35b6e38b5d10` |
| Tier 0 `np_b0.npz` | `d1d6e651175988a29542f3ec8192c9f47c491a62136702acd0180e464616abca` |
| Measured `np_rows.parquet` | `01a352f64dbfad1ae2d5bfe7e3c45b332cf2c82f41d23b1dcb43ca88c012874e` |
| B0 asset manifest | `e4f4624f3938ccd254bccab2f476f3fc136e2e942996097ac0392603074a0035` |
| B0 heads | `e9f549f50f6dacb74f6c5e4fd9d0ad53922b05ce8372dbd45d8a5b939588b8e3` |
| Fold-safe split | `dd62549f81b9540890e0da17a06d0dcd216a2781b2c31687bd333445fe57d45e` |

Verify the original freeze's complete file inventory and the asset manifest, not just the hashes printed here. B0 offsets, opaque query IDs, candidate identities and row order must match the candidate export exactly. A mismatch stops execution; do not intersect lists to make them agree. Use the cached B0 scores unchanged; no new encoder execution is needed.

`np_lists.json` contains answers. A separate packaging step must export only an explicit allowlist: opaque query ID, ordered candidate PIDs and ordered official identities. Hash and freeze that candidate-only artifact before the ranker runs. Do not pass the original file or `truth`, `truth_pos`, `truth_src`, source SMILES, or oracle-relative sets to the ranker. Candidate structures are allowed evidence; the identity of the correct candidate is not.

The evaluator may later read the already-open Tier 0 answers. Optional R1-feasibility diagnostics may use the authenticated oracle (`87fd19f4bcdb5fc3dd312b2637596d9b4fe83786141b75ce60785d66b378501c`) only after R2 rankings are frozen. The scorer must not import or open it. No raw `train.parquet` is needed.

## 2. Represent the relationships explicitly

For query q, let C_q be its unchanged candidate list and P_q its frozen parent list. Parent p has its original one-based retrieval rank j_p. Use the existing 10,226-bit catalog fingerprints, verified bit order and pinned chemistry helpers. Do not create fingerprints from the hidden query structure.

For every candidate c and parent p, compute binary-fingerprint Tanimoto:

\[
T(c,p)=\frac{|f_c\cap f_p|}{|f_c\cup f_p|}.
\]

An empty union is unavailable, not similarity one. Store availability explicitly. Nonfinite values, malformed packed arrays, inconsistent bit order or asset hash failures are integrity errors and stop the run. Valid structures with unsupported formula elements have unavailable formula evidence, not a fabricated zero-element formula.

Let V be the **unchanged R1 set of nonzero integer formula displacements**: the twelve E2-i transformations in both signs, one or two steps, deduplicated by net elemental vector. Define

\[
A(c,p)=\mathbf 1\{\mathrm{formula}(c)-\mathrm{formula}(p)\in V\}.
\]

This requires exact CHNOS element counts, not merely matching masses. Unknown formula evidence contributes no formula edge and retains its reason code. Candidate-parent pairs with the same official identity are excluded from every relationship channel, including the ordinary-similarity comparators. Zero net transformations remain excluded.

Store a candidate-by-parent matrix with T, A, availability, parent rank, official-identity binding and the matching net formula vector. Store a deterministic transformation witness where one exists; multiple witnesses for the same pair do not multiply its score. Keep the complete matrix privately, not only its summary scores.

An allowed formula displacement is **not** an atom-mapped chemical reaction. It does not establish a bond-edit site, viable mechanism, stereochemistry or synthesizability. Two different structures can share a formula and fingerprint. This gate asks whether this limited representation is informative, not whether those ambiguities have disappeared.

The R1 oracle used original-source query structures; some differ from catalog tautomer representations. R2 uses the permitted catalog candidate structures. Do not force its relationship census to reproduce R1's 63 hits or repair a candidate representation from the known answer. Record representation differences only after the ranking freeze.

## 3. Fixed scores and mandatory baselines

Use parent weight a_p = 1/(60+j_p). For an eligible pair define its thresholded similarity as T(c,p) times the indicator T(c,p) >= 0.7; unavailable and excluded pairs contribute zero. The threshold is inherited from R1, not selected on R2 results.

Compute these four candidate scores:

\[
\begin{aligned}
R_q(c)&=\max_{p\in P_q} a_p T(c,p)\,\mathbf 1\{T(c,p)\geq0.7\}\,A(c,p),\\
U_q(c)&=\max_{p\in P_q} a_p T(c,p)\,\mathbf 1\{T(c,p)\geq0.7\},\\
M_q(c)&=\frac{1}{|P_q|}\sum_{p\in P_q} T(c,p),\\
F_q(c)&=\max_{p\in P_q} a_p A(c,p).
\end{aligned}
\]

Empty maxima and an empty-parent mean are zero. For M, unavailable or self-identity pairs contribute zero and the denominator stays the original parent count. For F, unsupported formula pairs contribute zero. All channels use the same parents, candidates and exclusion mask. Max aggregation prevents extra equivalent transformation witnesses from increasing R, U or F. It does not solve correlated-parent uncertainty; no channel is called a probability.

| Method | Purpose |
|---|---|
| Cached B0 | Existing deployed reference, unchanged |
| R alone | Direct test of formula-constrained relative evidence |
| U alone | Ordinary nearest-relative similarity with the same rank weights and threshold |
| M alone | Ordinary mean similarity, with no threshold or formula restriction |
| F alone | Formula compatibility without structural similarity; mechanism control |
| B0 fused with each of R, U, M, F | Identical, fixed fusion rule for every channel |

These are structural-neighbor baselines, not reproductions of MS2Query or NAP. Report every method even if a comparator wins. There is no learned parameter, model selection, epoch choice, new calibration or coefficient grid.

For standalone methods, sort by decreasing score, breaking exact ties by ascending official identity. Do not use B0 as their tie breaker. Record tie groups and also report expected reciprocal rank under uniform ordering within each tied group, so arbitrary identity order cannot masquerade as discriminative evidence.

For a truth tied across positions a through b, that diagnostic contribution is `sum(1/r for r in a..min(b,25)) / (b-a+1)`, with an empty sum equal to zero. This diagnostic does not replace the registered deterministic ranking endpoint.

For fusion, let r_N(c) be the one-based rank from B0's frozen deployed ordering. Let r_X^+(c) be the **midrank among candidates with X > 0**, with descending X and exact-equality tie groups. Define

\[
S_X(c)=\frac{1}{60+r_N(c)}+
\begin{cases}
\frac{1}{60+r_X^+(c)},&X(c)>0,\\
0,&X(c)=0.
\end{cases}
\]

Sort descending S_X, resolving exact final ties by r_N. Thus an entirely unavailable channel reproduces B0 exactly, while a positive relationship channel has a declared full rank-fusion contribution. This is an abstaining, tied-rank variant of reciprocal rank fusion, not a likelihood or an assertion of statistical independence. Both B0 and retrieval depend on the same encoder; improvement must be measured rather than assumed.

## 4. Endpoint, uncertainty and decision

Primary endpoint: mean reciprocal rank at 25 over **all 250 queries**. A missing answer or an answer below rank 25 contributes zero. Never restrict the denominator to available parents, supported formulas, R1 hits, or queries whose rank moved. Use the official identity and evaluation convention already used by Tier 0; verify candidate identity uniqueness before ranking and refuse an unexpected duplicate rather than changing the list.

The three primary paired contrasts are:

1. B0+R minus B0.
2. B0+R minus B0+U.
3. B0+R minus B0+M.

Use 10,000 paired **query-level** bootstrap resamples with NumPy PCG64 seed 20261211; apply each index draw to all methods. Each contrast uses a two-sided percentile interval with tails 0.05/(2*3), approximately a **98.3333% interval**, adjusting across these three comparisons. No candidate-row bootstrap, unpaired resampling or post-result choice of interval. Publish the resample implementation and its hash. Individual method intervals and all other contrasts are descriptive 95% intervals.

The ranking gate passes only if all three primary lower bounds exceed zero. Otherwise the registered advantage is not established. Passing this small, reused-cohort gate authorizes proposing an independent confirmation, not opening the holdout automatically or predicting a Kaggle score.

Also report B0+R versus B0+F descriptively. A result explainable by formula compatibility alone does not establish a contribution from structural similarity. Report point differences, intervals, absolute MRR, top-1 accuracy and candidate recall. Existing lists already contain these 250 answers; this experiment cannot establish increased catalog coverage.

## 5. Diagnostics that explain success or failure

Before opening answers, freeze and report candidate/parent counts, availability reasons, nonzero-edge counts, fractions with constant R, tie sizes, candidate-order changes and agreement among methods. Preserve all matrices and rankings. If every query has constant R, stop with an unavailable/discriminatively-empty representation finding; do not select another threshold to manufacture variation.

After the freeze, the evaluator additionally reports:

- Better, worse and unchanged reciprocal ranks; top-1 rescues and top-1 damage; changes from inside/outside rank 25.
- All-query results first; R1-feasible and R1-hit strata only as descriptive diagnostics.
- Whether the truth has any R edge, and how many wrong candidates share its exact complete relationship row, including missingness. Equal rows are indistinguishable by this representation, regardless of search effort.
- Whether distinct full rows collapse to the same R maximum. That is a possible aggregation bottleneck, distinct from identical input evidence. It does not authorize a new aggregation model in this run.
- Standalone and fused effects, including expected reciprocal rank for standalone tie groups. A standalone signal that adds nothing to B0 may be redundant or poorly fused; it is not proof that relationships contain no signal.
- Wall time, pair counts, peak memory, and provenance. This is a Python reference experiment, not a live GIGI performance result.

Two negative-evidence controls reuse R1's frozen **mismatched** ranking and its **32 random rankings**, taking the same first-25 budget within each query's original mass pool. Apply R and the same fusion, averaging random per-query reciprocal ranks across the 32 draws before intervals. These are evidence-replacement controls, not equal-evidence competitors. Do not swap parents across incompatible mass pools. Their measured effects are reported honestly; a real-data control is not required to worsen every individual query.

## 6. Gates that must fail when safeguards or relationships are removed

Write synthetic tests before the implementation, then run source-removal mutations against the actual scoring and evaluation path. A mutant must fail an assertion about the intended mechanism, not merely crash on import. Keep production and mutation outputs separate.

| Planted check | Removal that must turn it red |
|---|---|
| A true candidate needs both high T and the allowed elemental displacement; separate distractors satisfy only one | Remove the formula gate; separately replace structural similarity with a constant |
| Two candidates have equal mass displacement but only one has the correct element-count vector | Replace exact formula-vector matching with mass-only matching |
| A query's own frozen parents change its winner; another query's parents do not explain it | Remove query/parent binding verification or substitute mismatched parents |
| A known bit-order permutation changes the structural comparison and is refused | Remove fingerprint schema/order verification |
| R alone and fused R must change a planted rank in the expected direction | Zero out R or omit its fusion contribution |
| No usable parents returns exactly the original B0 order | Remove zero-evidence abstention; separately alter B0 fallback |
| Equal relationship scores receive equal midranks; candidate input permutation cannot change results | Break midrank or deterministic final tie handling |
| Repeated transformation witnesses cannot increase support | Count paths instead of one pair edge |
| Forbidden NP/self parents, changed candidate lists and excess parent budgets are rejected | Remove each eligibility/list/budget check separately |
| An answer-bearing field/file cannot reach the ranker; hashes bind every input and frozen ranking | Remove field/path rejection, hash validation or freeze verification separately |
| Empty-evidence queries remain in the denominator and paired uncertainty resamples whole queries | Drop unavailable queries; separately bootstrap candidate rows |

Use hand-computable fingerprint and formula fixtures, not only random matrices. Include a small independent implementation of all four scores and fusion, and compare complete candidate orders, not just aggregate metrics. Demonstrate each removal control in a receipt before real scoring. File/path guards supplement process separation; they are not an operating-system security boundary.

One required scoring fixture has one parent with ten set bits and three candidates whose bit sets are subsets of sizes eight, nine and four. Their T values are 0.8, 0.9 and 0.4. Plant an allowed formula displacement for the first and third only. R must select the first; dropping A selects the second. In a separate structural-removal fixture, put the third first in the identity tie order: replacing T and its threshold by uniform support must lose the correct first candidate. Choose distinct official identities and valid synthetic element vectors. These are algebraic fixtures, not claims that arbitrary planted bitsets represent real molecules. Include a fusion fixture with the correct candidate second under B0; positive R must move it first, while zeroing R must restore B0's order.

## 7. Execution boundary and deliverables

1. Commit this specification. Implement the separate candidate-only exporter, scorer, evaluator and controls; commit them before the real run.
2. Verify pins, export the candidate-only package, run synthetic gates, and record those hashes and the implementation commit. Refuse changed identities, missing assets or an incompatible environment.
3. Compute candidate-parent evidence and all registered rankings without labels. Use a new private R2 directory; do not write into the frozen R1 directory. Freeze the complete output inventory and publish its hash receipt before evaluation.
4. Evaluate the frozen outputs with the existing Tier 0 answers. Publish aggregate metrics, intervals, control receipts, provenance and the registered verdict. Keep spectra, labels, candidate identities, matrices and per-query scores private.
5. Verify R1's complete before/after hash inventory is unchanged. Record explicitly that no reserved measurements/labels were read, no model was fitted, and no Kaggle action occurred.

No additional data download, encoder run, catalog generation or GPU job is required. Any later learned weighting would require its own training/evaluation separation; calling the current fixed scoring rule cross-validation would be inaccurate.

## 8. What would actually turn a relative into a new molecule?

R2 chooses among existing molecules. If the answer is absent, the next research problem is **structure generation**, not merely moving a score.

A later R3 would need atom-mapped reaction templates applied to explicit sites on a parent structure, bounded enumeration of products, valence/sanitization checks, and measured precursor/adduct consistency. Formula arithmetic alone cannot decide which oxygen was added or which bond changed. Two operations may commute in formula space and produce different structures in opposite orders, so a formula witness is not a reaction sequence.

That later protocol must freeze its reaction library, parent/step/product budgets and truncation behavior before evaluation. It must give all rankers the identical generated union and report candidate recall separately from ranking quality and added-decoy damage. A hard cap must be recorded as incomplete enumeration, never repaired by adding the known answer. Ranking evidence must discriminate valid positional isomers as well as recognize a molecular family.

I want evidence that we can choose the right answer before paying to generate more possible answers. A negative R2 is also useful: it tells us whether the missing ingredient is candidate availability, distinguishable structural evidence, the aggregation of that evidence, or its combination with the spectrum model.

## 9. Prior work and the limits of the claim

Structural-neighbor reranking already has prior art. [Network Annotation Propagation](https://pmc.ncbi.nlm.nih.gov/articles/PMC5927460/) uses molecular-network context and structural similarity to rerank candidate annotations. [MS2Query](https://pmc.ncbi.nlm.nih.gov/articles/PMC10060387/) addresses exact and analogue retrieval from spectra. These support taking relatives seriously; they do not establish that this particular frozen fingerprint pipeline identifies the exact molecule. R2 does not reproduce either system or claim that neighbor-assisted annotation is new.

The fixed fusion derives from [Cormack, Clarke and Buttcher's reciprocal rank fusion](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf). Its rank constant 60 is borrowed, not optimized here; abstention and midrank handling are explicit modifications. Information-retrieval results are not evidence of improvement on CASMI.

Local starting points: [R1 registration](REGISTRATION-RELATIVE-RETRIEVAL.md), [R1 results](RELATIVE-RETRIEVAL-R1-RESULTS.md), [authenticated oracle adapter](RELATIVE-RETRIEVAL-ORACLE-ADAPTER.md), and [research code and receipts](../../../research/relative_retrieval_20261210/README.md). The R1 result remains intact whatever R2 finds.
