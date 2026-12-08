# CASMI teardown: where the structure goes, what moves, and what does not

8 December 2026. Opened development data only. The fresh holdout remains sealed.

The unchanged headline metric was hiding substantial activity. Greedy and Voracity produce different final scores on **929 of 1,280 queries**, reorder **393 candidate lists**, and change **3,135 candidate positions**. They move **zero true molecules past another candidate**. Their identical MRR is therefore reproducible, but describing the result as simply “nothing changed” concealed the information needed to diagnose it.

There is also a material difference between the representation we wanted and the implementation we built. The optimizer receives the complete supplied layered explanation graph. The final molecule ranker receives **one scalar from that optimization**, appended to 38 shared features. It does not receive the layered fingerprint itself. Calling this a full layered-fingerprint ranker overstated what survives into the decision.

The audit found a real search restriction, a weak upstream cache contract, and substantial loss of measurement conditions. It did **not** find an ignored feature, zero coefficient, mistaken candidate alignment, or incorrect ranking arithmetic in the frozen results examined. These are separate conclusions; a correct implementation of a restrictive representation can still be the wrong architecture for the intended task.

## Read the teardown in this order

| Document | What it contains |
|---|---|
| This note | Findings, mathematical path, information losses, rebuild and decision points. |
| [Upstream audit](upstream_report.md) | Sources, frozen encoder, cache, candidate identities, eight baseline features, energy reconstruction, submitted notebook and active/inactive components. |
| [Graph and search audit](graph_report.md) | Every function in the joint objective, search and bank, relevant fragment-generation functions, independent optimization and failure cases. |
| [Ranking audit](ranking_report.md) | Offsets, transforms, objective, derivatives, selections, independent refits, all-query movement and worked examples. |
| [Observed runtime](RUNTIME_PATH.md) | Actual calls during a saved-head replay, including cache use. |
| [Function catalog](FUNCTION_CATALOG.md) | 220 project Python files and 1,199 function definitions, with source lines and hashes. A static inventory, not a claim that every old prototype executes. |
| [Audit scope](AUDIT_SCOPE.md) | Preservation, admission and independence requirements. |
| [Verification receipt](AUDIT_RECEIPT.json) | Final source/receipt integrity checks and the hashes of this audit's files. |

The detailed reports identify the active computation function by function. Earlier experiments are catalogued and distinguished from active dependencies. This is an audit of the molecule-ranking pipeline, not every unrelated feature in the GIGI repository or every implementation detail inside PyTorch, NumPy, SciPy and RDKit.

## 1. What actually runs

No matching experiment process was still running when this audit began. The completed bank is `layered_joint_ranking_20261207/local-work/full-v4`; its fitted heads and rankings are in `local-work/ranking-v4`. Those are the paths inspected here. Bare CLI defaults in the old ranker point to earlier directory names and are not the reproduction command for this result.

```mermaid
flowchart TD
  A[Opened measured spectra and acquisition metadata] --> B[Select and prepare individual and merged views]
  B --> C[Frozen FPNet: 10226 logits plus 10 element outputs]
  D[Candidate structures, fingerprints and fragment catalog] --> E[Eight candidate evidence scores]
  C --> E
  E --> F[Cross-fitted strong baseline offset]
  A --> G[Candidate-specific fragment explanation graphs]
  D --> G
  G --> H[Same layered graph and objective for G, V and MILP]
  H --> I[One optimized scalar per candidate and method]
  G --> J[Shared 38 MILP-derived features]
  I --> K[Whole-query availability mask]
  K --> L[Center, scale and regularized listwise head]
  J --> L
  F --> L
  L --> M[Full candidate scores and ordering]
  M --> N[True rank and MRR at 25]
```

The active ranking execution is Python over saved measurements and numerical artifacts. It does not call the native GIGI engine. Importing a previous module does not mean that module's search algorithm runs: the saved-head trace records both imports and executed functions. The old geometric working-set/folding studies are not secretly active inside this graph ranker.

The current pipeline also does not implement a Prism-style shared learned geometric matching space. Its fixed encoder predicts molecular fingerprint evidence from spectra; candidate fingerprints are compared with those predictions. The new graph branch supplies a hand-specified compatibility objective. Neither operation establishes that different molecules are gauge copies, or that the score is a calibrated Riemannian distance. Those would need an explicit representation and invariance contract.

The submitted Kaggle notebook is another distinct path: **frozen B0**, averaging five saved heads. It does not contain this joint fragment correction. The recorded public score of 0.295 therefore cannot evaluate the new joint graph method. This audit did not rerun a submission or read competition answers.

## 2. The measurement and encoder boundary

The opened cohort contains 1,280 queries and 165,444 candidate entries. After the existing per-polarity selection, there are 8,074 individual spectra. The encoder adds 1,724 polarity-merged views, giving 9,798 views.

FPNet has 10,226 fingerprint outputs and ten element outputs. For a candidate with binary fingerprint \(f_c\) and an encoder logit vector \(z_s\), a basic evidence score is

\[
u_{cs}=f_c^\top z_s.
\]

The eight evidence columns summarize individual-view mean, maximum and minimum dot products; the mean merged-view dot product; a soft fingerprint intersection-over-union; element-count agreement; precursor mass agreement; and fragment mass coverage. Their exact conventions and upstream source lines are in the upstream report. This is already a large reduction from the original spectra and their acquisition conditions.

Two important findings sit before Voracity:

1. **Cache identity was too weak at the producer.** The original encoder-cache reuse checks the spectrum file hash, but does not bind cached outputs to the checkpoint, preprocessing source and ordered view construction together. Changing those while reusing the spectrum file can leave old outputs admissible. The present audit did not establish that this happened: 64 reopened views, recomputed in their original batch positions, reproduce cached logits and element predictions exactly. All 9,798 view positions were reconstructed. The new reader adds an explicit, independently pinned binding; it does not invent historical provenance that the original producer failed to store.
2. **Some merged views collapse incompatible metadata.** Merging groups by polarity combines multiple adduct labels in 511 merged views, while supplying the first row's adduct and precursor to encoder preprocessing. Among those mixed-adduct merges, 130 have merged peaks above that first precursor plus 2 Da; 9,861 merged peak positions meet that clipping condition. Mixed instrument/source/energy metadata also occurs. This is observed preprocessing behavior, not evidence that retaining every clipped peak would improve identification. Some peaks can be invalid. The missing piece is explicit condition alignment and a test of which information is legitimate to combine.

The representation audit independently reconstructed all eight features on all 165,444 candidate rows. Maximum raw error was \(1.94\times10^{-16}\), confined to soft-Tanimoto roundoff; standardized maximum error was \(5.53\times10^{-14}\). Flattened feature alignment and merged offsets matched exactly. The encoder itself was re-executed on 64 views, not all 9,798; these two validation scopes must not be conflated.

Eight selected rows across three queries have known adduct sign opposite to their recorded polarity. The baseline encoder receives both conflicting fields. All eight are excluded from the common graph mask. The audit preserves row-level witnesses in [upstream_polarity_mismatches.json](upstream_polarity_mismatches.json) and does not guess which field is correct.

## 3. What the graph means mathematically

For each candidate and spectrum, a node is one possible explanation of one measured peak: fragment enumeration identity plus hydrogen shift. The graph retains alternative explanations and candidate-generated parent–child hypotheses among observed peaks. Those links are not independently measured reaction pathways. The graph is generated from the restricted fragment catalog and mass tolerance; it is not a complete physical fragmentation simulator.

Let \(x_{sj}\in\{0,1\}\) select explanation \(j\) in spectrum \(s\). At most one explanation can be selected for each measured peak. Let \(w_{sj}\) be that peak's normalized square-root intensity, \(\rho_{sj}\) its normalized mass residual, and \(P_{sj}\) its set of observed parent explanations. With \(\kappa=\lambda_m=0.5\), the single-spectrum score is

\[
B_s(x)=\sum_j w_{sj}x_{sj}
\left[1-\lambda_m\rho_{sj}^2
-\kappa\,\mathbf1\{j\text{ is nonroot and no selected parent is in }P_{sj}\}\right].
\]

This penalizes a missing supporting explanation. It does not independently identify a physical contradiction. A parent penalty disappears when any admissible observed parent is selected; it is not a chemical rate or bond-energy estimate.

For an exact fragment/H-shift token \(t\), let \(a_s(t)\) be the total selected peak weight carrying that token in spectrum \(s\). Identity persistence between compatible spectra is

\[
I_{su}(x)=\sum_t\min\{a_s(t),a_u(t)\}.
\]

For a compatible low/high collision-energy pair, the ordered-parent term is

\[
E_{\ell h}(x)=\sum_{t\text{ child}}
\min\left\{a_h(t),\sum_{p\in\operatorname{parents}(t)}a_\ell(p)\right\}.
\]

Here the parent-token links are the union of allowed links in the low- and high-energy graphs, including links whose nodes were not selected. The joint objective averages \(B_s\) over common spectra, adds 0.25 times mean \(I\) over compatible spectrum pairs, and adds 0.25 times mean \(E\) over known ordered-energy pairs. A missing pair set contributes zero. All methods receive this same objective and graph.

This is a valid, explicit optimization problem. Its physical interpretation is limited:

- Actual collision-energy separation is lost. Preserving low/high order while changing the size of the gap leaves this term unchanged.
- Absolute intensity and acquisition quality do not determine spectrum weights; common spectra are averaged equally.
- Squaring mass residuals removes their sign after matching.
- Exact enumeration tokens retain cut-history aliases; they are not a learned chemical equivalence relation.
- Parent evidence is binary support. No ion-current conservation, reaction-rate model or general multi-stage reaction mechanism is enforced.
- The final scalar does not retain which spectrum or relation supplied the evidence, which alternatives were close, or how uncertain an assignment was.

The independent reference implements the original node ledger, a separate factor form, exhaustive enumeration and a monolithic MILP. Small exhaustive tests agreed to \(2.22\times10^{-16}\). Independent real-case checks agreed with the selected certified results. A correct solution to this objective is evidence of objective optimization, not automatically evidence of correct molecule identification.

The scalar reduction is an information bottleneck. Its existence does not prove that the discarded layers contain additional transferable identity signal; that question remains to be tested with a representation that actually exposes them to ranking.

## 4. What greedy, Voracity and MILP each do

Greedy repeatedly scans feasible singleton additions and accepts the best positive gain seen. Voracity starts from that answer, then tries strict-improvement deletions/replacements and linked pairs. It does not try arbitrary-sized groups, accept a temporary loss, or maintain an unrestricted beam of alternatives. MILP optimizes the same discrete objective with certification checks and a separate solver budget.

The shared 100,000-proposal G/V cap includes greedy's initial work. This creates a demonstrated starvation case:

| Archived query / candidate | Greedy | Voracity | Independent optimum |
|---|---:|---:|---:|
| 0 / 0 | 0.504138 | 0.504784 | 0.504784 |
| 0 / 6 | 0.394671 | 0.403717 | 0.403717 |
| 9 / 4 | 0.402152 | 0.402152 | 0.845259 |

In 9/4, greedy spends the entire cap and the refinement branch is never entered. Equal budgets do not guarantee that a method's distinctive mechanism has an opportunity to run. The audit exposes stage work, rather than interpreting this forced tie as evidence against joint refinement.

A second planted case requires three coordinated changes. Every singleton and pair move loses, so both heuristics stop at 1.00 while the exact optimum is 1.05. A third demonstrates that a partially scanned budget can make the heuristic sensitive to layer ordering, despite an invariant exact objective. These limits are in the code, not speculation.

Six independent source-removal controls verify parent support, identity, the energy term, pair proposals, assignment exclusivity and component coupling. Removing each mechanism breaks the relevant planted expectation. A separate planted fixture checks energy ordering. These establish that those mechanisms work in tested cases; they do not establish general search completeness.

## 5. The availability gate removes real structure

Of 8,074 selected spectra, 3,951 survive the original common-across-candidates graph mask. The 4,123 refusals comprise 2,405 unsupported adducts, 1,695 all-candidate precursor inconsistencies, 18 no-candidate cases, two node-limit cases and three empty-peak cases. These are refusals under the existing rules, not silent successful predictions.

At query level:

| Scope | Queries |
|---|---:|
| Opened development cohort | 1,280 |
| Original graph evidence available | 940 |
| Compatible cross-spectrum pairs available | 819 |
| All candidates jointly certified; added scalar active | 741 |
| No original graph evidence; exact B0 fallback | 340 |
| Original evidence but no compatible pair | 121 |
| Pair-eligible but whole-query certification failed | 78 |

This shared mask avoids comparing methods on favorable candidate subsets. Its cost is that one unresolved candidate can remove the new channel for an otherwise informative query. The right repair cannot be “turn unavailable into zero-quality evidence” or give different methods different candidate universes. Missingness needs an explicit representation and fair scoring rule.

## 6. Why the final MRR does not move

For each method \(m\), the active feature matrix is

\[
X^{(m)}_{qc}=[R_{qc,1:38},\ A_qJ^{(m)}_{qc}],
\]

where \(R\) is the same MILP-derived common38 matrix, \(J\) the optimized scalar and \(A_q\) the all-candidate availability mask. Within-query centering removes candidate-independent values; scales come only from the training partition. The score is

\[
s^{(m)}_{qc}=o_{qc}+\theta_m^\top
\frac{X^{(m)}_{qc}-\overline X^{(m)}_q}{\sigma_m}.
\]

The baseline offset \(o\) is cross-fitted. The correction minimizes query-averaged negative log-softmax likelihood plus an L2 penalty:

\[
\mathcal L(\theta)=\frac1{|Q|}\sum_q
\left[\log\sum_c e^{s_{qc}}-s_{q,y_q}\right]
+\frac\lambda2\|\theta\|_2^2.
\]

Penalty selection is confined to inner folds. The audit independently reconstructed offsets, scales, derivatives, inner selections and all 120 saved score vectors; all score hashes matched exactly. Thirty fresh independent outer refits recover the same true ranks and reciprocal ranks. Tight numerical refits can change very close nontruth orderings in other heads, which the detailed report records.

The graph objective and the identification target are different mathematical objects. Improving each candidate's explanation score can improve wrong candidates as well. It does not imply widening the true molecule's margin. The downstream head can learn a relation between the retained scalar and identity, but it cannot recover which specific relationships were compressed away. Objective alignment and representation sufficiency therefore need separate tests from optimizer correctness.

The actual propagation is:

| Boundary | Measured G/V difference |
|---|---:|
| Raw joint scalar | 23,454 candidate entries across 740 queries |
| After whole-query masking | 671 queries |
| After centering | 669 queries; two removed differences were singletons |
| After separately fitting the heads | 929 queries have different final score vectors |
| Full sorting | 393 lists reorder; 3,135 candidate positions change |
| Top-25 lists | 83 differ |
| Top candidate | Zero changes |
| True molecule's full rank | Zero changes |
| MRR@25 | Both 0.8640695632492508 |

Separately fitted common38 coefficients explain why more final score vectors change than directly centered scalar channels. The scalar is not ignored: every G/V head has a nonzero scalar coefficient. There are no exact score ties. Even untruncated MRR is identical, so the result is not just clipping at rank 25.

For the true molecule \(y\) and competitor \(c\), define its greedy margin \(m_c=s^G_y-s^G_c\) and the G→V margin change \(d_c=(s^V_y-s^G_y)-(s^V_c-s^G_c)\). Their ordering changes only when \(m_c+d_c\) crosses zero. The audit checks every such pair. None crosses.

For example, query 1048 has a raw scalar change as large as 0.1583 and a final score change as large as 0.0644. Eleven candidate positions change. The true molecule remains first because its nearest original margin is 3.2991, while its largest pair-margin perturbation is 0.0518. Query 1143 changes 63 positions while leaving truth first. These are visible changes far from the decision boundary that controls MRR.

Across the whole cohort, the earliest truth boundary along the observed G→V score direction would require scaling that perturbation by 1.6288. This is a posthoc geometric diagnostic, not permission to multiply scores or a predicted improvement. An actual-query injection separately proves that a sufficiently directed scalar change propagates through the saved head and promotes truth from rank two to one; removing that injection removes the promotion.

The updated methods also need to be compared with their actual strong baseline. Common38 MRR is 0.864902; G/V joint is 0.864070; MILP joint is 0.865774. These repeatedly opened development results do not establish a Voracity ranking advantage. They also do not show that *all* structural changes throughout the project did nothing: common38 changes 60 true ranks relative to B0. The exact tie diagnosed here is G versus V on the final joint bank.

## 7. What was rebuilt and repaired

The old source, banks, fitted heads and results are preserved. The replacement audit path is independently written and lives in this directory:

| Component | Responsibility |
|---|---|
| [rebuild_inputs.py](rebuild_inputs.py) | Explicit identity admission, frozen digest binding, layout checks, candidate certificate validation and availability projection. |
| [graph_reference.py](graph_reference.py) | Independent original-node score, factor form, exhaustive search, monolithic MILP and components. |
| [rebuild_graph_bridge.py](rebuild_graph_bridge.py) | Raw cached graph → full per-layer and relation ledger → archived candidate scalar, without production numeric imports. |
| [ranking_reference.py](ranking_reference.py) | Independent baseline offsets, transforms, objective, gradient, Hessian, fitting, scoring, ordering and metrics. |
| [rebuild_pipeline.py](rebuild_pipeline.py) | Clean admitted-input → 30 saved outer heads → complete rankings and movement diagnostics. No original numerical helper chain. |
| [upstream_provenance_checks.py](upstream_provenance_checks.py) | Explicit checkpoint/source/input/view-order cache binding, encoder canaries and notebook/source parity checks. |

“Rebuilt” means independent implementations of the audited contracts. It does not mean training FPNet again, silently replacing the historical objective, or deploying an unvalidated new molecular encoder. Reusing the frozen encoder and observed measurements is necessary to distinguish implementation discrepancies from a new experiment.

During review of the new reader, the audit itself caught missing frozen-cache binding, malformed pair-count admission and incomplete certificate shape checks. These were fixed in the reconstruction, with recorded failing tests before repair. A weak mutation fixture was replaced with one that actually admits invalid data when its guard is removed. The reserved-identity test now exercises the loader and a measurement-read sentinel, not just the isolated helper. These are development repairs to the new reader, not retroactive claims that the old study had those particular defects.

The reconstructed graph bridge retains each layer's base score, selected weight and supported weight, plus per-pair identity/energy contributions in its output. It does not separately serialize each residual-cost or support-penalty term. The replay adapter still uses the historical scalar on purpose, and labels it as such. We can now see what that adapter discards instead of confusing complete graph optimization with complete representation at ranking time.

## 8. How to reproduce

Use the existing CASMI environment; the local caches and frozen experiment directories are required. No download, login, engine launch or holdout access is needed. Set the working directory to this audit folder:

```powershell
Set-Location 'C:/Users/nurdm/OneDrive/Documents/gigi/research/casmi_pipeline_audit_20261208'
$auditPython = 'C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/.venv/Scripts/python.exe'
& $auditPython -B inventory.py
& $auditPython -B rebuild_contract_controls.py
& $auditPython -B rebuild_pipeline_controls.py
& $auditPython -B rebuild_graph_bridge.py
& $auditPython -B rebuild_inputs.py
& $auditPython -B rebuild_pipeline.py
& $auditPython -B verify_audit.py
```

The clean ranking runner sets BLAS thread configuration before importing NumPy, so summation order matches the frozen score-hash contract. A mathematically negligible change in summation order must not be mislabeled a candidate-identity failure.

For the full independent optimizer and ranking audits:

```powershell
& $auditPython -B graph_audit.py
& $auditPython -B ranking_reference.py
```

Those comparison harnesses import the old implementation only as a comparison or mutation target; their reference arithmetic remains independent. The clean reconstruction entries do not import the production numeric modules. Upstream commands and write-once receipt behavior are documented in [upstream_report.md](upstream_report.md); do not rerun an encoder-cache producer or old bank writer to reproduce this audit.

The audit reads the reservation CSV only to exclude identities. It does not read fresh holdout spectra, encoder outputs or answers. Source copies and isolated mutants live under ignored `local-work/`. No old-result rewrite, commit, push or Kaggle submission is part of this audit.

Final executed checks:

| Check | Coverage / result |
|---|---|
| New input contract | 19 tests pass; 15 isolated source mutations make their gates fail; restored code passes. |
| New pipeline wiring | Six tests pass; five isolated source removals make their gates fail. |
| Graph mechanisms | Six source removals detected; 40 exhaustive random fixtures; six substantive real candidates plus missing/incompatible cases. |
| Original ranker wiring | Five independent source removals detected; actual-query injected feature moves truth rank 2→1. |
| New encoder cache contract | 16 field/dependency swaps refused; removing the validator makes the refusal gate fail. |
| Independent ranking arithmetic | 120 saved score hashes exact; 30 independent outer refits retain true ranks and reciprocal ranks. |
| Chemical identity and peak integrity | 124,426 distinct admitted candidate structures canonicalized; all 165,444 candidate identities, 1,289 opened query structures and 10,678 peak digests match. |
| Clean reconstruction runner | 30 outer head score hashes and reciprocal ranks exact; no production numeric imports. |
| Preserved original evidence | 220 source files and ten principal frozen result/configuration/model artifacts unchanged. |

The rebuilt input contract pins the strengthened [cache binding](upstream_cache_binding_v2.json), including checkpoint, helper code, preprocessing, ordered views, array shapes, cached outputs and fingerprint-bit ordering. These are current audited bindings. The [clean execution ledger](rebuilt-pipeline-ledger.md) exposes stage outputs and the [graph bridge](rebuilt-graph-bridge.json) exposes the candidate-level components.

## 9. What is established, and what comes before another experiment

The all-bank alignment/hash checks, all-query numerical reconstruction, selected graph re-optimizations and planted controls cover different risks. They do not amount to independent chemical validation of every fragment or a full new MILP solve of all 451,872 original graph cells. The graph report states its selected real-case coverage; the encoder audit states its 64-view forward coverage. The feature and score reconstructions cover the entire opened cohort.

Three concrete requirements follow from the teardown:

1. **Make the representation the actual ranking input.** Preserve condition-indexed layers, relation identity, competing explanations and missingness into the scoring model. Explicitly define the equivalences that should leave a match unchanged and the contrasts that must survive. A learned metric needs those targets and controls; declaring a manifold is not enough. Keep the scalar adapter as a baseline so the effect of replacing it is measurable.
2. **Align conditions before pooling.** Audit precursor/adduct/charge and energy handling at the encoder boundary. Preserve separate views unless a declared transformation makes them comparable. A correction must be checked against frozen B0 under the same candidate universe and folds; the clipping census alone cannot choose the winning transform.
3. **Expose search opportunity and residual gap.** Report how much budget reaches refinement, whether the graph admits a multiway escape, and the certified/analytic gap. A future equal-total-budget comparison should explicitly allocate or adapt the search stages. It must retain the ordinary greedy result as a candidate and cannot claim a gain from extra work hidden outside the budget.

The immediate deliverable is now an inspectable, independently executable account of the system. The next representation or search change can be evaluated against a stable path with visible intermediate outputs, rather than another final MRR whose internal movement is invisible.
