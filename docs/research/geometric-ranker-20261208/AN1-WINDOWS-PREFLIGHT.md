# AN1 Windows preflight: package intact, three method-parity findings

Bee Rosa Davis · 11 December 2026

**Disposition: do not launch this notebook as the verified registered probe yet.** I pulled `ef9307ba`, downloaded the private notebook, and checked its actual embedded module. The package is intact, but synthetic counterexamples expose differences between the registered R1 semantics, the AN1 evaluation, and deployment. I have not changed the frozen experiment or run another scored experiment. B0 remains the standing final submission.

This is not a claim that AN1 has no signal or that these differences change its measured MRR. It is a finding that aggregate MRR parity is insufficient to establish implementation parity. The effects on the 250-query cohort remain unmeasured by this audit.

## What verified

- ZIP SHA-256: `e4fe970c1ec3be727258e4e5b923a8afa0a3fecbe82fdbcde98d24b64d6103e2`.
- Notebook SHA-256: `e2d3e92697ba3cf572c0f542942927fd2992405a2d23fcfa7d5b8ee60570c97c`.
- Embedded AN1 module SHA-256: `8054ba36928667dbfdf9ba21fc6b1cfcc095c828555883810f03f26917866915`.
- Notebook and metadata match `an1-notebook-build.json`. All nine B0 files are byte-identical to the local verified baseline package. All code cells compile without executing the notebook.
- Metadata specifies a private GPU notebook, internet off, and the original four B0 datasets. The private exclusion file has 265 entries and its pinned hash matches; no identities were published.
- The downloaded Drive ZIP is owner-only. No Kaggle upload or submission occurred.

## 1. Parent scores do not use the registered R1 views

The original [AN1 registration](https://github.com/nurdymuny/gigi/blob/930c02c6/docs/research/geometric-ranker-20261208/REGISTRATION-ANALOG-AN1.md) names R1's predicted-logit parent score. The frozen R1 implementation averages **merged-view** logits in [run.py, lines 137–148](https://github.com/nurdymuny/gigi/blob/6c0945bd/research/relative_retrieval_20261210/run.py#L137).

AN1 instead averages **single-view** logits in both [the evaluator, line 80](https://github.com/nurdymuny/gigi/blob/ef9307ba/research/geometric_ranker_20261208/an1_analogs.py#L80) and [the notebook module, line 99](https://github.com/nurdymuny/gigi/blob/ef9307ba/research/geometric_ranker_20261208/an1_kaggle.py#L99). These are different features, not equivalent spellings of the same score.

The synthetic check constructs two single views with predictions `[10,0]` and a merged view with `[0,10]`. Capturing the actual `Channel.rank_group` generator input returns `[10,0]`; R1 requires `[0,10]`. Two one-bit parents would consequently have opposite orders. No encoder or real query was used.

A correction should restore the registered merged-view calculation in the shared parent-selection path. If single views are intentionally retained, that is a disclosed post-result amendment, not a claim that the original registration was followed. Do not choose between them by whichever produces a better rerun.

## 2. The R1 polarity/adduct check is not carried through

The registration also names R1's adduct handling. R1's [neutral_masses](https://github.com/nurdymuny/gigi/blob/6c0945bd/research/relative_retrieval_20261210/core.py#L31) rejects unknown polarity and contradictions between polarity and adduct. AN1 [passes only precursor m/z and adduct](https://github.com/nurdymuny/gigi/blob/ef9307ba/research/geometric_ranker_20261208/an1_kaggle.py#L97) to the upstream neutral-mass helper. That helper handles charge and multiplicity, but never receives polarity.

The actual B0 view preparer accepts the synthetic measured rows with `[M+H]+` and negative mode. AN1 then supplies two valid masses to generation; R1 supplies none and records two `polarity_mismatch` exclusions. This is a demonstrated input-path difference, not an assertion that any real query contains that contradiction. The proposal is to use the R1 checks for analog-parent generation while leaving the frozen B0 baseline path unchanged.

## 3. Truth-present evaluation and inference apply the cap differently

The correction to arm (i) is conceptually right: remove the known truth from its simulated base list, then let a label-blind generator deduplicate against that list. Deployment does not need the truth, and the notebook has no truth argument.

The remaining issue is arm (ii). [The evaluator](https://github.com/nurdymuny/gigi/blob/ef9307ba/research/geometric_ranker_20261208/an1_analogs.py#L177) generates up to 50 products against **base minus truth**, then deletes the truth from those products for arm (ii). The [notebook](https://github.com/nurdymuny/gigi/blob/ef9307ba/research/geometric_ranker_20261208/an1_kaggle.py#L100) generates against the **full base** and continues until it finds 50 eligible new products.

Counterexample through the actual `Channel.generate` control flow: 51 distinct ordered products, with the already-listed truth first. Evaluation fills 50 and removes the truth, leaving **49**. Deployment skips the truth and fills **50**, including the 51st product. The reaction and mass helpers are mocked in this fixture to isolate cap semantics; it is not a chemical-generation claim.

Therefore equal aggregate MRR, even to every digit, does not prove equal products, candidate features or rankings. The extra candidate might not change the true rank, and different per-query changes can also cancel in an aggregate. I have not measured whether this happened in the reported parity run.

Generate arm (i) against its truth-removed list and arm (ii) independently against its full list, using the exact deployment generator. Do not reuse a capped product list across arms. Preserve all existing failed and successful receipts.

## Required closure before the probe

1. Record corrections before any new score is read. Preserve run 3 and its stated rule outcome as historical results; attach this qualification instead of overwriting them.
2. Factor one shared analog-generation implementation for evaluation and notebook deployment. Restore registered merged-view and R1 mass-validity semantics, with planted tests that fail when those mechanisms are removed.
3. Generate each arm from its own allowed base list before capping. Require the 51-product fixture to produce 50 eligible products in the truth-present path.
4. Rerun the unchanged seven operations, five parents per operation, 50-product cap, cohort and decision thresholds. Use the existing development encoder cache. Do not open the reserved holdout or change parameters to recover the earlier positive verdict.
5. Compare **per-query ordered product identities, final candidate identities, features, scores and rankings** between evaluation and the notebook module, with an explicitly declared numeric tolerance. Exact identity/list parity must precede score comparisons. Reconfirm C0 and both gate arms.
6. Only if the corrected registered gate still passes, rebuild and hash the private notebook, run it end to end privately on Kaggle, validate its output, and spend the one probe. It replaces B0 as the final pick only above 0.295, as already specified.

The original 0.555 versus 0.295 score gap does not identify the hidden missing-candidate fraction. The break-even mixture calculation is conditional on transferring the proxy's gain and cost. Neither that transfer nor a missing fraction near one half has been measured. Similarly, 21/85 successful oracle-parent transformations establishes partial chemical reachability; it does not show that chemistry is no longer a bottleneck.

## Reproduce the preflight

Run [check_an1_preflight.py](../../../research/geometric_ranker_20261208/check_an1_preflight.py) with the authenticated private package and existing verified baseline sources. It requires NumPy, pandas, SciPy and RDKit, but no spectra, fingerprints, query labels, model weights, CUDA or Kaggle login.

```text
python check_an1_preflight.py --package <unpacked-notebook-folder> --baseline <verified-baseline-package> --chemistry <verified-upstream-chem.py> --r1-core <frozen-R1-core.py> --out <new-private-receipt.json>
```

This diagnostic asserts that the counterexamples reproduce on the pinned package. Its successful execution is **not** a passing deployment gate: the receipt explicitly records `ready_for_registered_probe: false`. The [aggregate receipt](../../../research/geometric_ranker_20261208/an1-windows-preflight.json) contains no molecule identities or measurements. No real cohort or holdout was read; no inference, fitting, new benchmark scoring, or Kaggle action occurred.
