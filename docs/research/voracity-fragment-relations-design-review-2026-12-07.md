# Fragment relations as ranking evidence: design review

Bee Rosa Davis | Davis Geometric

7 December 2026 | Design review, written before any code or data run. Companion to
[What Voracity has to preserve](voracity-what-the-representation-must-preserve-2026-12-07.md).

## Status

This is a design, not a result.
- No model, split, cache or experiment has changed.
- The fresh 4,096-molecule test and 2,048-molecule validation sets stay sealed.

It replaces a first proposal that rested on several incorrect premises. Section 2 records them, so that this design
does not inherit them.

Items marked **[verify]** depend on code I have described but not re-read line by line. Each must be checked against
the CASMI repository (`voracity-casmi26`) before the stage that uses it runs.

## 1. The question

> Do chemically supported relationships among fragment explanations carry ranking information beyond the fragment
> coverage the baseline already uses? If they do, does Voracity exploit those relationships better than strong
> standard search on the same objective?

These are two questions, and they are answered in that order:
- **Stage A** asks whether the relationships carry information, using only the simplest solver.
- **Stage B** asks whether search matters, and runs only if Stage A passes.

A Stage A result is a representation result. It belongs to every solver, not to Voracity.

## 2. What is already known, and what the first proposal got wrong

| Premise in the first proposal | What the code and the physics say |
| --- | --- |
| A fragment explained-intensity score would be new evidence. | Baseline feature 8 (`scripts/candidate_features.py`, line 74) is already fragment coverage: one- and two-bond cuts, hydrogen shifts, several ion/adduct forms, mass matching, square-root-intensity weighting. Re-implementing it adds nothing. The new object is the *relationships* that coverage collapses. |
| FPNet scores each fingerprint bit independently and ignores peak relationships. | FPNet uses shared transformer attention across peaks and embeds precursor-to-peak mass differences. Its documented objective includes candidate-ranking comparisons. Only the final fingerprint score is additive across bits. Candidate-specific fragment evidence may still add something, but its absence from FPNet cannot be assumed. |
| A fragment and its neutral loss are two observed peaks that should co-occur. | For ordinary singly charged fragmentation the charged product is detected and the neutral is not. A loss is inferred from a mass difference with charge and adduct accounting. Treating it as a second observation double-counts. Complementary products need not both appear. |
| Overlapping fragments recreate the synthetic complementary-pair problem. | Plain coverage has diminishing returns, not cancellation. The synthetic least-squares guarantee used signed coefficients, while fragment intensities are nonnegative. Joint structure must come from a defended coupling, and greedy's failure under it must be shown, not assumed. |
| The exhaustive audit means no joint structure remains. | The audit found positive pair interactions. It established only that no permitted two-of-sixteen support beats greedy on the current training objective. |

Verified prerequisites:
- 10,678 cached development spectra with m/z and intensity arrays.
- Precursor and adduct fields, with no nulls. Supported values and physical consistency are still unchecked.
- Collision energy, missing in 1,449 rows.
- Cached fragment-generation resources.
- No rule found prohibiting RDKit-based features. That is not blanket clearance for every dependency or for redistribution.

Precedent:
- **MetFrag** ranks candidate structures by generated-fragment matches.
- **SIRIUS** explains spectra with globally consistent fragmentation trees, solved exactly by integer programming.

Both are comparators and sources of design checks. Neither rules out this extension.

## 3. The explanation object

The current cache stores sorted fragment masses, which discards provenance. The new object keeps it.

For candidate $c$ and query spectrum $q$:

- **Peaks** $i\in I_q$: $(m_i, \text{intensity}_i)$, after a fixed preprocessing shared with the baseline. That covers
  intensity floor, top-$k$, deisotoping and precursor-peak handling. **[verify]** the baseline's exact preprocessing;
  the same rule must be used, not a new one.
- **Admissible explanations** $e=(i,\ f,\ K,\ \iota,\ h,\ \hat m,\ \delta)$:
  - $f$: the fragment, as a canonical substructure of $c$;
  - $K$: the generating cut set, $|K|\in\{1,2\}$;
  - $\iota$: the ion/adduct form;
  - $h$: the hydrogen shift;
  - $\hat m$: the theoretical m/z;
  - $\delta$: the signed mass error in ppm.

  Admissibility uses the baseline's tolerance, cut depth, shift set and adduct set **[verify]**, so the new object
  is a refinement of feature 8, not a different matcher.
- **Pathway relation** $e\to e'$ when $f(e)$ arises from $f(e')$ by one further cut, so that
  $K(e')\subset K(e)$, $|K(e)|=|K(e')|+1$ and $f(e)\subset f(e')$. One-cut fragments have the precursor ion as
  their parent.
- **Losses** are mass differences between an explanation and its parent, or the precursor, with charge and adduct
  accounting. They are labels on edges, never additional observations. No co-occurrence of complementary products is
  required or rewarded.

**Bookkeeping rule:** every observed peak is counted at most once in any score.

## 4. A common scoring rule

An **assignment** $A$ picks at most one admissible explanation per peak. All solvers optimise the same score:

$$
S_c(A)=\sum_{e\in A}\Big[w_{i(e)}-\lambda_\delta\,\ell(\delta_e)\Big]-\kappa\,\big|\{e\in A:\ \text{parent of }e
\text{ is neither the precursor nor in }A\}\big|.
$$

- $w_i=\sqrt{\text{intensity}_i}$, normalised per spectrum, as in feature 8 **[verify]**.
- $\ell(\delta)$ is a mass-error penalty, for example $\delta^2/2\sigma^2$, with $\sigma$ estimated on training folds.
- $\kappa\ge0$ is the **event cost** for an explanation whose parent fragment is not itself explained. This is the
  only term that couples peaks. At $\kappa=0$ and $\lambda_\delta=0$ the score reduces to coverage. That reduction is
  a required control: the code must reproduce feature 8 there **[verify]**.
- $\lambda_\delta$ and $\kappa$ are fixed from training folds only, by a pre-declared grid, before any validation
  score is read.

**The size null.** Larger candidates admit more fragments, so "more explainable" can just mean "bigger". Each score
is reported against a per-candidate null: the same optimisation on decoy explanation sets. These are candidate
fragment masses shifted by a fixed offset outside the tolerance, keeping the candidate's own fragment-count and mass
distribution. The ranking features use the excess over that null.

## 5. Candidate features, beyond coverage

Each is defined from the optimised assignment $A^\star_c$, or from a solver's assignment in Stage B:

1. **Consistent score** $S_c(A^\star_c)$ minus its size null.
2. **Contradiction residual**: coverage, which is feature 8, minus the intensity explained in $A^\star_c$. This is the
   intensity that matches only through explanations that cannot be made pathway-consistent at cost $\kappa$.
3. **Pathway support**: the fraction of explained intensity whose parent is also explained, or is the precursor.
4. **Ambiguity**: the intensity-weighted fraction of peaks with more than one admissible explanation, and the score
   change when the second-best explanation of each ambiguous peak is forced.
5. **Mass-error coherence**: the dispersion of $\delta_e$ over $A^\star_c$ relative to a single calibration offset.

Feature 8 stays in every model. Every test below is a test of increment over it.

## 6. Stage A: do the relationships carry information?

**Solver:** greedy only. Assign peaks in decreasing marginal score, with a fixed tie rule.

**Data:**
- the five development folds, cross-fitted exactly as in the ranking work;
- no outer outcome used for any choice;
- the sealed holdouts untouched.

**Gates, all fixed now:**

- **A1, reduction control.** At $\kappa=\lambda_\delta=0$ the consistent score equals feature 8. Tolerance:
  floating-point agreement, after the preprocessing is confirmed identical.
- **A2, association beyond the baseline.** The partial association of each feature with correctness, conditional on
  the cross-fitted baseline score, on query-level true-versus-competitor pairs. Report:
  - rates on baseline-error and baseline-correct pairs **separately**;
  - the prevalence-weighted effect;
  - not a raw count of rescues minus harms on equal-sized samples.
- **A3, ranking increment.** The cross-fitted listwise model with the baseline plus features 1–5 against the baseline
  alone, both with feature 8. Report the paired MRR@25 difference with a bootstrap interval over queries, and full
  candidate-list MRR, not only pairwise preference.
- **A4, controls, which must behave as stated or the stage is void:**
  - **Shuffled provenance:** keep each candidate's matched masses but permute the pathway relation. Effects in A2
    and A3 should vanish.
  - **Size null:** the features without null subtraction should be no better than with it. If they are better, size
    is doing the work.
  - **Collision-energy stratum:** report the 1,449 rows without collision energy separately. Do not impute.

**Decision:**
- If A3's interval excludes zero in favour of the features, go to Stage B.
- If not, stop, and record the relational features as non-informative at this tolerance and this $\kappa$ grid. Voracity
  cannot improve features that carry nothing.

## 7. Stage B: does search matter on this objective?

**Solvers,** all with the same admissible set, score $S_c$, budget and tie rules:

1. greedy;
2. greedy plus single-peak reassignment swaps, accepted only if $S_c$ rises;
3. **Voracity assignment adapter**:
   - start from the full admissible set with each peak's best explanation;
   - backward removal by exact marginal loss under $S_c$;
   - joint proposals that add a parent and child together, or reassign two peaks at once;
   - every move accepted only on the recomputed $S_c$;
   - the greedy candidate retained.

   The signed least-squares endpoint is not used; this is a new adapter with its own tests.
4. **Exact oracle**: an integer program, or exhaustive enumeration, on instances small enough to solve to proven
   optimality. The instance-size cap is recorded.

**Measurements:**
- **B1.** The distribution of objective gaps: each solver against the oracle, where solvable, and against each
  other. Report how often greedy is strictly suboptimal and by how much. If greedy is optimal or within tolerance on
  almost all instances, the search question is closed for this objective, whatever happens to MRR.
- **B2.** Only if B1 shows material gaps: recompute features 1–5 from each solver's assignment and repeat A3. A search
  advantage requires both a better objective **and** a better external metric than greedy-derived features.
- **B3.** Runtime and failure counts per solver.

**Planted control.** Spectra built so that the oracle's assignment differs from greedy's by a known margin. Every
solver comparison must detect that planted gap before its real-data result is read.

## 8. What this design does not claim

- That relational fragment evidence identifies the correct molecule, or that more complete explanation means more
  likely correct.
- That this is Voracity's natural winning domain. A Stage A pass is a representation result shared by all solvers.
- That FPNet lacks this information. It may already carry much of it.
- That the work can be settled quickly. Provenance regeneration and the controls are the bulk of the cost.

## 9. Items to verify against the code before Stage A

1. Feature 8's exact parameters: cut depth, hydrogen-shift set, adduct set, mass tolerance, intensity weighting and
   normalisation.
2. Whether fragment provenance (substructure, cut set, ion form) can be regenerated deterministically from the
   cached resources, or must be recomputed. And whether the regenerated masses match the cache bit for bit.
3. The baseline's peak preprocessing, so the new object uses the identical peak set.
4. Whether precursor/adduct values are all supported by the fragment generator, and are physically consistent with
   the precursor m/z.
5. The fold assignments and cross-fitting routine reused from the ranking work, unchanged.

## References

- MetFrag: S. Wolf, S. Schmidt, M. Müller-Hannemann and S. Neumann, *In silico fragmentation for computer assisted
  identification of metabolite mass spectra*, BMC Bioinformatics 11 (2010) 148.
- Fragmentation trees: S. Böcker and F. Rasche, *Towards de novo identification of metabolites by analyzing tandem
  mass spectra*, Bioinformatics 24 (2008) i49–i55.
- Exact tree computation: I. Rauf, F. Rasche, F. Nicolas and S. Böcker, *Finding maximum colorful subtrees in
  practice*, J. Comput. Biol. 20 (2013) 311–321.
- SIRIUS 4: K. Dührkop et al., *SIRIUS 4: a rapid tool for turning tandem mass spectra into metabolite structure
  information*, Nat. Methods 16 (2019) 299–302.

Bibliographic details are from memory and are to be checked before this note is cited elsewhere.
