# Independent review of the compatibility-ledger contract

7 December 2026

The proposed ledger is a defensible next step. Keep the original candidate universe, original annotation-conditioned mass windows and retained spectrum IDs. Record candidate–spectrum compatibility without converting unsupported or uncomputed evidence into a score. This is an availability and comparison contract, not a new ranking result.

## Mass outside the window should remain unknown by default

An `outside_window` flag means that the candidate does not match the supplied annotation under the declared tolerance. It does not establish that the candidate is false. The precursor audit already found conflicting annotations and unmeasured charge. A zero would silently introduce a new hard-negative model: “the annotation is correct, and incompatibility is equivalent to the worst graph explanation.” That model has not been calibrated.

Keep `mass_compatibility = in_window | outside_window | unknown` separate from `graph_capability = supported_adduct | unsupported_adduct | invalid_measurement`. Add distinct graph execution states such as `not_computed`, `scored` and `refused`, with a reason. A supported adduct does not guarantee that candidate fragmentation, provenance checks or bounded search will succeed. Unknown adducts and polarity conflicts need explicit reasons; they must not be silently coerced to a supported ion.

An outside-window cell should not be sent through the existing supported-ion graph as if its precursor were compatible. Its score remains absent. A future, explicitly conditional zero policy would be a separate model comparison, supplied equally to every method. It is not part of this ledger.

## The interval guarantee is valid with a fixed denominator

For a query with a fixed nonempty spectrum set, choose nonnegative weights \(w_s\) once, independently of candidates, availability and outcomes, with \(\sum_s w_s=1\). Uniform weights are sufficient for this contract. A measured score \(q_{cs}\) contributes \([q_{cs},q_{cs}]\); an unavailable cell contributes \([0,1]\). Then

\[
L_c=\sum_{s\in K_c}w_sq_{cs},\qquad
U_c=L_c+\sum_{s\notin K_c}w_s.
\]

Candidate A strictly dominates B only when \(L_A>U_B+\epsilon\), for a fixed numerical tolerance. Overlap and equality mean unresolved, not a tie proven in the underlying chemistry.

Replacing a known value by unknown decreases its lower bound by \(w_sq_{cs}\) and increases its upper bound by \(w_s(1-q_{cs})\). Therefore the set of strict dominance statements can only shrink when observations are masked. This is an algebraic guarantee, requiring no independence assumption about spectra.

**Do not remove the spectrum from the denominator, renormalize each candidate's available cells, select a different comparison subset for each pair, or recompute weights after masking.** Any of these breaks the proof. Keep explicit cells or an equivalent rectangular schema with checked dimensions, candidate IDs and spectrum IDs. Missing a serialized cell should be an error or an explicitly materialized unknown, never implicit zero.

If the query has no retained spectra, its mean is undefined. Return `no_observations` and no dominance claims; do not manufacture a measured zero. A query without candidates also has no winner. If only one candidate exists, availability alone does not make its identity certain.

These intervals are conservative envelopes over possible completions on a declared score scale. They are not confidence intervals or probabilities of molecular correctness. For unsupported chemistry, the latent graph score is not defined by the present graph model; `[0,1]` expresses complete lack of comparable evidence, not a validated chemical prediction.

## Define exactly which score is bounded

The existing objective in `voracity-casmi26/casmi/fragment_score.py:61` can be negative for an arbitrary selected assignment because ancestry penalties may exceed its unary contribution. Its optimized score is in `[0,1]` because peak weights sum to one, at most one explanation is selected per peak, penalties are nonnegative, and the empty assignment has score zero. The search implementation retains that empty assignment among its evaluated incumbents (`casmi/fragment_search.py:104`). A receipt should validate the expected score range rather than silently clamp an invalid result.

A heuristic's returned score is a known point **for that algorithm's output**. It is not a certified optimum. If the comparison target is the optimal graph score, an incumbent is a lower bound and a valid solver upper bound is needed; absent a tighter certificate, use `[incumbent,1]`. A timeout with a valid incumbent differs from a failure to build any graph. Name the target and keep method, budget, graph hash and score parameters in each scored receipt.

Known zero and unknown are different. A successfully built graph with nonempty measured peaks but no matching explanations can have a genuine score of zero. No usable peaks, unsupported chemistry, failed provenance or an uncomputed graph cannot borrow that zero.

## Controls that must change the decision when removed

| Control | Planted outcome and targeted failure |
|---|---|
| Rectangular scope | Two candidates and two spectra, with only diagonal mass compatibility: preserve all four cells and the original candidate list. An `all`-candidate spectrum filter must fail the test. |
| Missingness | A has `[0.9, unknown]`; B has `[0.7, 0.7]`. A's interval is `[0.45,0.95]`, B's is `[0.7,0.7]`; comparison is unresolved. Imputing unknown as zero falsely certifies B; imputing one falsely certifies A. |
| Fixed denominator | With fully observed A=`[0.9,0.1]` and B=`[0.7,0.7]`, B dominates. Mask A's second cell: result becomes unresolved. Available-only averaging falsely makes A win. |
| Monotonic masking | On several small fixtures, enumerate subsets of observed cells to mask. Every post-mask dominance relation must already exist before masking. Include a clear observed win so an always-unresolved implementation fails. |
| True zero | A valid zero-explanation graph produces known zero; unsupported, invalid, refused and uncomputed cells remain unknown. Removing the state distinction must fail. |
| Mass versus score | An outside-window candidate is flagged but not assigned zero, removed, or auto-corrected. A compatible positive control remains eligible. |
| Chemistry versus execution | A supported adduct with a planted graph-build refusal remains unscored; a supported successful graph is scored. Supported-adduct status alone must not manufacture evidence. |
| Bound integrity | Reject nonfinite/out-of-range values, negative weights, mismatched IDs, duplicate cells and a point score advertised as a certified optimum without its certificate. |
| Equal comparison | Greedy, Voracity and MILP receive identical graph hashes, spectrum weights, candidate IDs, score parameters and declared budgets. A different mask or denominator must be detectable. |
| Outcome independence | Renaming opaque IDs or changing answer annotations cannot change the ledger. No answer mass, fresh holdout measurement or Kaggle score is an input. |

The strict-dominance tolerance should protect against floating-point noise; it must not be tuned to create a winner. “Every test passed” needs the actual isolated source-removal receipts, not only conceptual fixtures. This review proposes controls; it does not claim they have run.

## Implications for the existing pipeline

The old F2 rule invalidates a whole spectrum when any candidate fails its precursor/graph requirements (`scripts/build_fragment_f2.py:55,81`; `casmi/f2_fragment_graph.py:21`). F3 intentionally reuses those common indices (`research/fragment_f3_20261207/build_bank.py:100`). The proposed ledger can represent the information that those rules currently discard, but attaching old scores is permissible only where candidate ID, spectrum ID, graph hash, preprocessing and parameters match exactly.

The baseline's mode-only merges and best-view precursor error are separate summary choices. Preserve individual retained spectra in this ledger. Do not count an encoder's merged view as another independent measurement, use a best-view mass match to overwrite a conflicting row, or restore spectra excluded by the earlier identity-overlap safeguard.

The useful immediate deliverable is therefore a complete ledger plus honest unknown states and verified interval arithmetic. It may reveal that additional graph computation is worth doing. It does not yet demonstrate an MRR gain or justify changing the frozen submission.
