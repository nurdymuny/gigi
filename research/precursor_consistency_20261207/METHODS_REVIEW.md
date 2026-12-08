# What the precursor measurements can, and cannot, tell us

Bee Rosa Davis — 7 December 2026

This review supports [PROTOCOL.md](PROTOCOL.md). It is a methods review of the already-opened development experiment, not a correction to the submitted baseline. The important distinction is between detecting an inconsistent annotation and independently determining the precursor charge. The former is possible with the present records; the latter is often unresolved.

No fresh holdout measurements, competition evaluation rows, or full training archive were read for this review. The local evidence below is source code and the existing schema audit. The numerical example uses the development-case values supplied for this investigation. The proposed controls below have not been implemented or run as part of this methods review.

## 1. The most consequential local finding

The public FPNet helper removes peaks above `precursor_mz + 2.0` before it selects its strongest 160 peaks. This is explicit in `casmi/fpnet.py:24–29` in the verified public model asset. Our frozen adapter calls that same helper for both encoder inputs and fragment-coverage inputs:

- [inference_adapter.py:132](../casmi_submission_readiness_20261207/baseline-v1/inference_adapter.py#L132), encoder preprocessing;
- [inference_adapter.py:239](../casmi_submission_readiness_20261207/baseline-v1/inference_adapter.py#L239), coverage preprocessing.

Consequently, a finding that prepared FPNet peaks do not extend above the precursor is partly a consequence of the preprocessing rule. It cannot establish a singly charged precursor. A diagnostic must inspect the pre-FPNet MS2 arrays, explicitly distinguish them from instrument-raw data, and report what the cutoff discarded. Even those arrays may already have been filtered upstream; their acquisition range and upstream processing are not supplied here. Missing peaks are not proof that the corresponding ions were physically absent.

The frozen notebook must stay unchanged while we investigate this. Changing the cutoff, altering the encoder's adduct input, or regenerating fragment features changes the representation and requires a separately versioned comparison. The current diagnostic can quantify discarded signal without assuming that every discarded peak is genuine or useful.

The existing schema audit, `voracity-casmi26/evidence/data-intake/data-audit.json`, records precursor m/z, adduct, polarity, instrument type, collision energy and MS2 arrays. It does **not** record an MS1 isotope envelope, a separately measured precursor-charge field, isolation-window width, selected-isotope index, retention time, or a link to the originating precursor scan. An adduct string encodes a charge assumption; it is not an independent charge measurement.

## 2. The mass equation and the development example

Use an explicit ion hypothesis

\[
h=(n, |z|, \Delta, s),\qquad
q=\frac{nM+\Delta}{|z|},\qquad
M(h)=\frac{|z|q-\Delta}{n}.
\]

Here \(q\) is measured m/z, \(M\) is the neutral monoisotopic mass of one molecule, \(n\) is the number of molecules in the ion, \(\Delta\) is the signed mass change from adduction/loss including the electron correction, and \(s\) is polarity. Charge magnitude and molecular multiplicity are different variables: `[M+2H]2+` and `[2M+H]+` are different hypotheses.

This is also the convention implemented in the public `casmi/chem.py:38–46,118–125`: `mz * abs(z) = n_M * M + delta`. Its neutral-mass function ignores the separately stored polarity field when doing arithmetic. Therefore, a successful numerical conversion alone does not verify adduct/polarity consistency.

For the supplied development example, \(q=553.281\), the code's proton mass is \(1.00727645217\) Da. These two interpretations give:

| Interpretation | Neutral mass from the supplied m/z |
|---|---:|
| `[M+H]+` | 552.273723548 Da |
| `[M+2H]2+` | 1104.547447096 Da |

The supplied known structure mass, 1104.547311 Da, is approximately 0.1232 ppm from the second value. Conversely, that structure predicts \(q\approx553.280931952\) under the doubly protonated hypothesis. This is a useful retrospective annotation-consistency finding. It is **not** a measurement-only demonstration that the ion was doubly charged.

There is also a precision qualification: if 553.281 is only a value rounded to three decimal places, its rounding uncertainty alone is up to 0.0005 m/z. Under the doubly charged interpretation, that is up to 0.001 Da, or about 0.905 ppm here. The displayed 0.1232 ppm is arithmetic on the supplied values, not an instrument-accuracy claim. Any report of the actual residual must use the original full-precision record and state its ppm denominator.

The experimental precursor value must remain distinct from a theoretical value calculated from a candidate identity. HUPO-PSI explicitly separates selected-ion m/z, isolation-window target m/z, experimentally refined monoisotopic m/z and identity-derived theoretical monoisotopic m/z. A selected-ion value is not guaranteed to be monoisotopic. [HUPO-PSI mzSpecLib terminology](https://hupo-psi.github.io/mzSpecLib/guidelines/mz_terms.html)

## 3. What would establish charge more directly?

The most useful missing measurement is a sufficiently resolved MS1 isotope envelope associated with the ion actually isolated for this MS2 scan. For a carbon-isotope substitution,

\[
\Delta q\approx\frac{m(^{13}\mathrm C)-m(^{12}\mathrm C)}{|z|}
=\frac{1.00335483507}{|z|}.
\]

Thus a carbon-dominated envelope has approximately 1.003355 m/z spacing at charge one and 0.501677 m/z at charge two. These values follow from the isotope masses; nominal unit spacing should not be substituted for accurate isotope masses. Other isotopic substitutions and unresolved fine structure require an appropriate envelope model. [NIST carbon isotope masses](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=6)

The inference needs a *chain* of compatible peaks, resolution sufficient to separate the competing spacings, plausible intensities, and association with the isolation event. One convenient distance between two peaks is not enough. A charge-two envelope with missing intermediate peaks can resemble charge one; overlapping compounds can create accidental chains. Instrument-assigned charge is useful provenance but still needs a quality/ambiguity flag.

French and colleagues' Turbocharger is a relevant primary example: it searches the precursor region of survey scans, then scores candidate isotope chains using spacing, relative intensities and total intensity. It also explicitly handles ambiguous or coisolated precursors. Its peptide-specific tuning parameters should not be transplanted as validated thresholds for this heterogeneous small-molecule collection. [French et al., 2015](https://doi.org/10.1021/pr500886y)

A correctly associated series of different charge states or adducts can supply additional evidence through a common inferred neutral mass. The association needs evidence of common origin; coelution and precursor-scan context are useful where available. Repeated collision-energy acquisitions of the same precursor do not create independent measurements of its charge.

**MS2 isotope spacing estimates the charge of the ion producing those MS2 peaks. It does not, by itself, identify the precursor charge.** A charge-two precursor can produce singly charged fragments. If an intact precursor envelope survives fragmentation and can be independently identified as such, it may help, but that association cannot be assumed from a nearby peak. Deisotoped or charge-deconvoluted arrays have already changed the evidence. OpenMS documents both isotope removal and optional conversion to singly charged masses, illustrating why preprocessing provenance is necessary. [OpenMS Deisotoper documentation](https://openms.org/documentation/html/classOpenMS_1_1Deisotoper.html)

## 4. Peaks above precursor m/z: a conditional bound, not a charge classifier

For a simple, closed dissociation of the actual isolated ion, with no mass added by another reactant, a product's ion mass cannot exceed the precursor ion mass at ordinary analytical precision. Write those ion masses as \(|z_f|q_f\) and \(|z_p|q_p\). Then

\[
|z_f|q_f\le |z_p|q_p,
\qquad q_f\le\frac{|z_p|}{|z_f|}q_p.
\]

This is a mass-conservation deduction under the stated assumptions, not a fitted classifier. It does not say that every possible fragment must appear. Nor does it identify which observed peaks actually came from the isolated precursor.

For a singly charged precursor producing a singly charged fragment, the bound is approximately \(q_f\le q_p\). A doubly charged precursor can produce a singly charged fragment with \(q_p<q_f\lesssim2q_p\). For example, a precursor ion of mass 1000 Da at charge two has m/z 500; fragmentation into singly charged ions of masses 700 and 300 Da is compatible with conservation, although 700 is above the precursor m/z. A doubly charged product from that same precursor still has m/z no larger than about 500.

These are generous bounds. Specific charge carriers, elemental composition, cofragments, neutral losses and activation chemistry can tighten them. The numerical tolerance must allow measurement uncertainty and distinguish the actual isolated isotope from a reported monoisotopic or isolation-target value. Ion–molecule reactions, charge exchange and charge-reduction methods need their own reaction accounting. For example, ETD produces intact charge-reduced precursor species, so its high-m/z patterns require a different model. [Carvalho et al., 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2865572/)

An above-precursor peak can therefore flag incompatibility with a simple singly charged interpretation. It cannot uniquely select charge two: coisolation, contamination, an incorrect precursor label, isotope selection, or different reaction chemistry are alternatives. Conversely, the absence of above-precursor peaks cannot reject charge two. Its observed fragments may all be small, retain multiple charge, fall below detection, or lie outside the recorded scan range.

MS2-only charge prediction is possible as a calibrated statistical model, not a universal deduction from one peak rule. Klammer and colleagues used complementary-ion and intensity-distribution features for peptide charge prediction and retained an ambiguous category. Those results do not establish an error rate for our small-molecule spectra. [Klammer et al., 2005, author manuscript](https://noble-web.gs.washington.edu/proj/charge/charge.pdf)

## 5. Cross-view checks that the present cache does support

For every retained row, preserve the original precursor value, adduct, polarity and source-row identifier. Compute its neutral mass under the supplied annotation without replacing that annotation. Check polarity separately. Unknown or syntactically unsupported annotations are unresolved, rather than evidence for charge one.

For mass window half-width \(t_i\), row \(i\) implies an interval \([M_i-t_i,M_i+t_i]\). A shared neutral mass is consistent with all rows only if

\[
\max_i(M_i-t_i)\le\min_i(M_i+t_i).
\]

Two 10-ppm windows can overlap even when their centers differ by more than 10 ppm. Use the declared windows, including their boundary convention; do not confuse center-to-center separation with interval overlap. Window overlap is compatibility with the hypothesis, not confirmation of molecular identity or charge. If selected-isotope uncertainty is later modeled, retain it as an explicit hypothesis and its exact or approximate isotope-mass correction, not as an unexplained widening of the window.

Two existing summaries deserve separate diagnostics:

1. `prepare_views` merges retained rows by raw polarity string and uses the first row's precursor/adduct metadata for the merged view ([inference_adapter.py:186](../casmi_submission_readiness_20261207/baseline-v1/inference_adapter.py#L186)). This can combine different adduct or precursor interpretations within one polarity. The diagnostic should count these cases. A future representation should keep incompatible precursor species separate or explicitly condition the merge on their hypotheses.
2. The precursor-agreement feature takes the *minimum* mass error across views ([inference_adapter.py:245](../casmi_submission_readiness_20261207/baseline-v1/inference_adapter.py#L245)). One agreeing row can hide other disagreeing rows. Keep the full per-row residuals and a cross-view consistency flag for diagnosis; do not retroactively change the frozen score.

Cross-polarity views may support a common neutral mass when their anonymous molecule grouping is trustworthy. Their adduct mass changes and charge magnitudes must still be handled separately. Repeating one precursor at several collision energies must not multiply confidence in its annotation.

The existing relational graph builder is explicitly restricted to `[M+H]+` and `[M-H]-` (`voracity-casmi26/casmi/f2_fragment_graph.py:38–44`). Its nodes, roots and parent relationships are not a validated charge-two fragmentation model. Broadening candidate retrieval does not authorize feeding a charge-two hypothesis through this singly charged graph. An unsupported relationship path should remain a named refusal, not quietly become a graph with guessed charges.

## 6. A useful label-blind alternative to pretending we measured charge

The bounded probe in the protocol is scientifically reasonable: preserve the original interpretation and add a charge-two interpretation for every polarity-consistent protonated/deprotonated row, using the same rule for every opened query. Retrieve the union of candidate windows, retaining which hypothesis admitted each candidate. Do not pick a charge by counting catalog matches; catalog coverage is not an ion measurement. Do not increase the tolerance until a desired candidate appears.

This is hypothesis generation. A record can state `charge_unmeasured` while still listing two possible neutral-mass windows. Metadata conflicts, insufficient measurement availability and unsupported chemistry should have distinct reason codes. A flagged spectrum need not be discarded if a downstream method can explicitly carry the uncertainty.

Identity-derived mass is legitimate evidence when applied symmetrically to every candidate under declared hypotheses. It becomes circular when the known answer is used to select the charge or repair a precursor field before measuring retrieval/ranking performance. Separate those operations: hash the measurement-only decisions and candidate union first; join development answers afterward for auditing. `normalized_smiles`, molecular formula, InChIKey, answer masks and any identity-derived `precursor_error_ppm` are not inputs to the measurement-only decision.

A later ranker could jointly score candidates and their ion hypotheses, with an explicit prior or complexity adjustment and calibration. It must not call the winning hypothesis a directly measured charge. Greedy, Voracity and reference rankers must receive the same candidate union, evidence and computational budget. Report retrieval gains, ranking gains, extra distractors and cost separately. Enlarging the list may rescue an unavailable answer while making ranking harder; it is not inherently a Voracity improvement.

## 7. Controls needed before a charge-aware implementation claim

These are proposed decision tests, not a report of passed gates. Each protective mechanism needs a positive case and an adversarial case; an implementation that always refuses must fail the positive case. Source mutants should remove the actual decision, rather than merely change an error message.

| Mechanism | Planted test that must distinguish outcomes | Meaningful removal |
|---|---|---|
| Charge/multiplicity arithmetic | `[M+2H]2+` and `[2M+H]+` recover different planted neutral masses; singly charged controls still agree | Replace `abs(z)` or `n_M` with one |
| Polarity consistency | Valid positive and negative annotations accepted; mismatched polarity flagged without automatic repair | Skip the polarity check |
| Interval consistency | Overlapping 10-ppm windows accepted even with centers more than 10 ppm apart; disjoint windows flagged | Replace interval intersection with one-best-row agreement |
| View independence | Duplicating the same precursor across collision energies does not increase independent charge support | Count repeated spectra as independent precursor evidence |
| Preprocessing provenance | A planted high-m/z peak is counted before the FPNet cutoff; an already-clipped input cannot establish absence | Audit only post-cutoff peaks or omit the censoring flag |
| Non-inference from absence | A planted charge-two spectrum containing only low-m/z fragments remains compatible with charge two | Infer charge one whenever no peaks exceed precursor |
| Non-inference from one high peak | A coisolated high-m/z contaminant triggers review, not a definitive charge-two assignment | Promote an above-precursor flag to charge assignment |
| Isotope-envelope inference, if added | Resolved planted charge-one and charge-two MS1 envelopes distinguished; missing peaks, overlapping chains and inadequate resolution remain ambiguous | Remove spacing/association checks; test both successful assignments and refusals |
| Hypothesis preservation | Adding an alternative charge never deletes original candidates or annotations | Replace, rather than union, the original hypothesis |
| Independence from answers | Permuting or removing answer labels leaves hypothesis records and candidate unions byte-identical; renaming opaque IDs changes only keys | Consult answer mass or truth masks before selecting a hypothesis |
| Chemistry scope | Supported singly charged graph works; unsupported charge-two graph is explicitly unresolved | Coerce unsupported adduct to `[M+H]+` |

The present-data audit should remain small: mass arithmetic, cross-view consistency, discarded-intensity accounting and a bounded candidate-union probe. The missing MS1 evidence should be reported as missing. If the candidate-union probe is useful, the next method needs a hypothesis-aware representation and a fair ranking comparison; it does not need us to pretend the charge ambiguity has disappeared.

## Source and access notes

The evidence above uses primary research, official standards documentation, NIST isotope data and local implementation code. The French paper's relevant methods text and the Carvalho paper's relevant methods text were available through indexed full-text excerpts; direct publisher/PMC opening was intermittently blocked. The Klammer author-manuscript PDF and HUPO-PSI, NIST and OpenMS documentation were directly readable. No performance result from these peptide studies is transferred to CASMI, and no systematic prior-art claim is made.

Local public-helper files inspected: `C:/Users/nurdm/AppData/Local/DavisGeometric/voracity-casmi26/baseline/assets/casmi26-v3-models/code/casmi/{fpnet,chem}.py`. Local research files inspected: `C:/Users/nurdm/OneDrive/Documents/voracity-casmi26/evidence/data-intake/data-audit.json` and `casmi/f2_fragment_graph.py`. The frozen adapter is linked above. These source reads did not rerun the encoder or alter inference artifacts.
