# Revisions after technical review

## Version 2 (19 December 2026)

Bee Rosa Davis. Version 1 is [10.5281/zenodo.25388355](https://doi.org/10.5281/zenodo.25388355) and stays unchanged.
Theorem 2.1, its hypotheses and its conclusions are unchanged.

| Change | Where | Record |
|---|---|---|
| The ideal rule integrates the energy blocks exactly. The radial factor g/√det g = (r²Γ − zzᵀ)/D_K is a quadratic polynomial, so M² and I have polynomial integrands of degree at most 4 and 5, and (Q) holds with no energy defect. The mass defect stays O(h⁶), now by an explicit expansion of r⁻² in powers of 1 − r² | §3.1 | quadrature note `cf084ea8`; independent replay `8d3aef6f` |
| W4's level-0 mass error is enclosed. The ideal rule's truncation is [4.4797980, 4.4797986]·10⁻⁶, the pinned rule's departure is at most 9.843·10⁻¹⁶, the isolated degree-8 error norm is about 0.750 of the full error norm in a floating diagnostic, and level 1 is at most 1.2801805·10⁻⁷. W4's verdict is unchanged | §8 | W4 split, registered `1fe9a904`, run `9d58bf01` |
| The incidence check is stated for the regenerated tetrahedron lists. Their identity with the receipts' unrecorded lists is a hypothesis, as in The Lattice Bridge | §8 | the exact incidence check `cedd755a` |
| The Lattice Bridge is cited by its DOI, [10.5281/zenodo.25390876](https://doi.org/10.5281/zenodo.25390876) | §1, §8, availability | — |
| Version line. The status list adds §3.1 as proved. The open problems note that the pinned-rule limit is now a question of rounding alone on the energy side | title, §1, §9 | — |

**Numbering.** Statement numbers are unchanged. The identity is the new display (2), so version 1's displays (2), (3)
and (4) are now (3), (4) and (5). The paper's own references follow automatically.

**Nothing new was computed for this version.** The W4 split and the replay are registered or replayed records on
`research/routeb-quadrature-note`, merged into this branch at `7b517690`. The build has no warnings: 21 pages.

### After external review (19 December 2026)

An external review of version 2 found the new quadrature proof correct, and recommended four refinements before upload.
All four are made here.

| Recommendation | Change | Record |
|---|---|---|
| Mention the exact energy integration in the abstract | One sentence: in exact arithmetic the degree-seven conical rule meets (Q), integrating the energy blocks exactly with a relative mass defect O(h⁶) | abstract |
| Account for the normalization defect of the stored binary64 barycentric coordinates | §3.1 states it (within 7.64·10⁻¹⁷; 936 of 1536 nodes are off) and that the implementation evaluates the nodes as stored, so it belongs to the pinned rule's departure. §8 says the W4 bound includes it | §3.1, §8; W4 results note |
| Make the W4 tail-radius conversion and the final bound division outward-rounded | An audit copy of the W4 script rounds all three float conversions up. Only μ^R and C2's bound move, each by one unit in the last place; every enclosure is identical, and every printed bound stands | `w4_split_outward.py`, receipt `w4_split_outward.json`, commit `65877070` |
| Label the three-quarters share of the degree-eight terms as a floating-point diagnostic | §8 now calls it a floating-point diagnostic, not part of the enclosure | §8; W4 results note, D1 |

The quadrature branch was merged again at `150f5514`. The evidence list has 377 entries.

The final proof pass explicitly derives the one-form numerator scales from
the unit-vertex identity and bounds the off-simplex stored-node defect
by normalizing the nodes analytically: the three integrands scale by
the first, third and fourth powers of their stored barycentric sum.
The rounding estimate now keeps both the moment and normalization
defects. The W4 statement uses an absolute change of error norm and
describes D1 as a ratio of norms, not an additive decomposition.
No theorem hypothesis, registered verdict, or original receipt changes.

## Version 1 (17 December 2026)

Bee Rosa Davis · 17 December 2026 · version 1 of *When the Lattice Earns the Spectrum*.

The technical review of 17 December 2026 recommended revisions. This file records the findings and what changed,
along with further review points and the house-style pass. It is a revision record, not a statement of formal peer review.

Nothing was computed for this revision: no spectrum, no mesh and no receipt. The new citations were checked against
publisher, Crossref, repository or arXiv records. The theorem-level claims taken from Licht v2, Christiansen–Halvorsen
2012, Hanada et al., Carlsson and Tinarrage were read on the page.

## Numbering

The house style numbers statements within sections. The draft and the initial technical review use the old numbers.

| draft and report | version 1 |
|---|---|
| Theorem 1 (spectral convergence) | Theorem 2.1 |
| Lemma 2 (exact edge cancellation) | Lemma 3.1 |
| Lemma 3 (face moments) | Lemma 3.2 |
| Lemma 4 (local consistency) | Lemma 3.3 |
| Lemma 5 (covariant-gradient estimate) | Lemma 4.1 |
| Lemma 6 (gauge coercivity) | Lemma 4.2 |
| Lemma 7 (ordinary discrete compactness) | Lemma 5.1 |
| Lemma 8 (compactness of lifted slices) | Lemma 5.2 |
| Lemma 9 (approximation inside the slice) | Lemma 6.1 |
| Theorem 10 (admissible radial subdivisions) | Theorem 7.1 |
| — | Proposition 7.2 (a certificate for a seed), new |
| — | Remark 7.3 (V2w), new |
| — | Proposition A.1 (Licht's hypotheses), new |

## Initial technical review findings

| finding | change |
|---|---|
| **F1.** V2w rests on a receipt the packet cannot reproduce | V2w is taken out of Theorem 7.1, which now ends at the 600-cell. The degree argument becomes **Proposition 7.2**, with hypotheses (i)–(iii) and the checkable sum Σ(det Γ)²/(6\|det X\|³) < 4π². **Remark 7.3** applies it to V2w "according to receipt W0a". It states the receipt's limits: an unhashed run-time hull, per-cell arrays not archived, and volume endpoints in round-to-nearest arithmetic. It also states the exact check that would remove the condition, which was not run. The finiteness of preimages now comes before its use. |
| **F2.** Licht's theorem should be a visible hypothesis | Theorem 2.1 now assumes (G0)–(G2), **(P)** and (Q). **Proposition A.1** in a new Appendix A derives (P) from (G0)–(G2), checked against Licht v2: Thm 6.11 (p. 41); Thm 3.8 (pp. 14–15), whose derived constants depend only on n, C_κ, C_μ and C_ρ; (3.13); Thm 3.6; Thm 3.4; Remark 6.8; footnote d and Remark 3.1 for smooth simplices. Two sub-points: the global vertex order is now stated as what makes the radial maps a triangulation in Licht's sense, and the vertex-size convention is confirmed (p. 10). |
| **F2.3** (the review says "(3.4)" is not a numbered display) | **Not adopted.** Display (3.4), the higher-order constant, is numbered on p. 11 of v2, separately from Theorem 3.4. The citation stands. |
| **F3.** Precedents missing | Christiansen–Halvorsen 2012 is now cited by proposition (Props 2, 3 and 5, p. 15 and p. 17 of arXiv v4), with a sentence on what is new: the second variation at a fixed nonflat background, as relative bounds uniform over all discrete fields. Also added: Christiansen–Halvorsen 2011 (*SIAM J. Numer. Anal.* 49), on the Schrödinger eigenvalue problem in an electromagnetic field; Dobson–Pasciak 2001 (Bloch modes with Nédélec spaces), noting that the twist there is flat; and the discrete-compactness classics Kikuchi 1989, Boffi 2000 and Caorsi–Fernandes–Raffetto 2000. For the midpoint prescription, Hanada et al. 2018 (§2.3, Eq. (2.35)) and Carlsson 2003 (Eq. (3.11), the same 1/24) are cited, with the exponential-coordinate remark, whose identity I re-derived. Tinarrage 2026 is cited for the sharp 2/k. **Not added:** Boffi–Conforti–Gastaldi 2006, because its metadata could not be retrieved. |
| **F4.** Reviewer instruction inside the manuscript | The reviewer-instruction sentence ("… should scrutinize …") was already removed on the branch. "Treat these as certificate inputs…" is replaced by "These are inputs from receipt W0a; they were not recomputed for this paper." |
| **F5.** Steps asserted rather than shown | Added a short justification for each item in the review. Lemma 3.2: the radial-gauge formula (with curvature in radial gauge), and the definition of B^π_f as a formula. Lemma 3.3: a "scaling on a radial cell" paragraph with constants depending on (σ, d₀), and Prop 2 of Christiansen–Halvorsen for the face log. The polarization step. b₁(S³) = 0 in Lemma 5.1. And (Q) now says the transports U and V are exact. |
| **F6.** The lift is a proof device | New paragraph after Theorem 2.1: the eigenvalues and counts concern variant (c) alone; the endpoint lift gives only an O(1) bound but the same spectrum; and the L² gap statement holds for either lift. Section 8 adds that the registered endpoint miss concerns the comparison map, not the scheme. The subtitle is now "…transport-averaged simplicial Yang–Mills discretization…, proved through a midpoint lift". |
| **F7.** Asymptotic, names no mesh | Section 8 says no existing mesh is claimed to lie in the asymptotic regime. For orientation, the certified worst local errors give a_h + 3m_h ≥ (1 − e_E − 3e_M)N: at least 0.360 N on V2w, and not positive on level 1. |
| **F8.** Interpret W4's error | Reworded initially in terms of the degree-seven rule's truncation. The subsequent precision pass below qualifies this as consistent with the O(h⁶) bound, not an isolation of the leading term or rounding contribution. |
| **F9.** Provenance nits | The Code and data availability section says to take evidence from git (for example `git archive`), which keeps the LF line endings under which receipts were hashed. `SOURCE-AND-REPLAY.md` records the same. The truncated original V2w (c) log does not survive on the research machine either, so it cannot be added; the original JSON and the labelled replay are archived. |
| **F10.1** | Footnote to (G1): d_K ≥ d₀ is automatic for small h under shape regularity. |
| **F10.2** | Kept C_κ and C_ρ as hypotheses (G2). |
| **F10.3** (an eigenvalue bound C_k η for the pinned rule) | **Not adopted.** It is unproved, and it states the kind of claim the author has ruled out: a moment-error bound read as an equally small eigenvalue error, especially near zero. The pinned-rule limit stays open. |
| **F11.** Bibliography completions | Journal data added for Holst–Stern, Arnold–Li, Christiansen–Hu, Droniou–Qian and Berchenko-Kogan–Stern, and pages for Christiansen–Winther. Arnold–Falk–Winther's 281–354 is confirmed against Crossref. |

## Points from my own review

- §9 attributed [2] (Halvorsen–Sørensen) to Christiansen and Halvorsen. Fixed.
- Edelsbrunner–Grayson's equal-volume result is the **Measuring** Lemma in the authors' scan, not a "Volume" Lemma. Fixed here and in the supplementary note.
- Theorem 7.1's "comparable to 1/k" now carries the co-Lipschitz inequality |ν(x) − ν(y)| ≥ d_P|x − y|. The holonomy condition now gives its O(h²) bound by the non-abelian Stokes estimate.
- The research record now cites the post-review corrections `d457de81`, merged into this branch at `985c6760`.

## Figures

The paper now has three figures, in the house figure style. `make_figures.py` builds them into `figures/`.
- **Figure 1, what the midpoint read cancels.** The edge defect of both reads against arc length, from the closed forms
  of Lemma 3.1, with the five meshes' longest edge arcs read from the Step 2b receipt. The quadrature gives
  c_e/ϑ² = 0.04258 at ϑ = 0.628, matching the earlier comparison table.
- **Figure 2, the geometry of the family.** Geometry only: the seventh child-edge vector in an edgewise subdivision
  with k = 2, and the unchanged cones under radial normalization.
- **Figure 3, the archived certificates of Table 1.** Energy and mass for both lifts, read from
  `routeB_L1_crime2b.json`, with the level 1 → V2w reductions rounded outward.

## A second reader's comments (17 December)

- **Adopted:**
  - Lemma 3.1 now says the expansion holds at any fixed s, with ϑ = φ at s = 1/2.
  - Lemma 5.2 now states the frame convention for f_h: pointwise values of the one-form, with the bracket of su(2) in
    the global left trivialization.
  - Section 8 now says when the coercivity bound carries information, e_E + 3e_M < 1, with the sums: 0.6395 on V2w and
    1.3107 on level 1.
- **Checked and not needed:** the list of typesetting glitches. Each was checked against the PDF's text layer. They are
  artifacts of an OCR reading, not errors in the source: ϑ read as "9", g as "8", κ as "k", and dropped symbols such as
  ρ_K, (∀ξ) and [α, β], which are present.

## The V2w seed certificate (after version 1)

The certificate was registered at `69f099e5`, run at `ff87d8e4` and merged into this branch at `d8a92638`. It is
geometry only.
- **K0.** The exact recipes reproduce the construction to 2.2·10⁻¹⁶.
- **K1.** SHA-256 `b4f8d318…` for the tetrahedron list and `d4769c56…` for the vertex recipes. The counts equal the
  earlier ones.
- **K2.** Every triangle lies in exactly two tetrahedra; a coherent orientation reaches all 84,000; and all 84,000 cone
  determinants are Arb-certified positive.
- **K3.** S ≤ 19.8226 < 4π².

What changed in the paper:
- Remark 7.3 now states the certificate in place of "according to receipt W0a".
- Theorem 7.1 names the certified V2w.
- The status list and the Code and data availability section are updated.

The hash identifies the certified list only, not the earlier, unrecorded one, and the paper says so.

## House style

The paper now uses the shared Davis Geometric style (`docs/papers/dgstyle.tex`):
- the fonts, small-caps headings and running heads;
- the title block with affiliation and ORCID, and "December 2026 (version 1)";
- statements numbered by section;
- Keywords and MSC 2020 lines;
- an "In plain words" section;
- \textsc{proved}/\textsc{computed} statuses;
- the Funding and Code and data availability sections;
- the house bibliography format, sorted alphabetically;
- the first-person voice.

The PDF builds with two pdfLaTeX passes, with no warnings, no overfull or underfull boxes and no undefined references.

## Final precision pass (17 December)

- Lemma 3.2: state the permuted face orientation inside the integral, restore the canonical orientation once, and identify the curvature in the radial-gauge formula as the transformed curvature.
- Theorem 7.1: retain (Q) when invoking Theorem 2.1 on the refinement family. Proposition 7.2 explicitly assumes a nonempty pure tetrahedral complex, so every preimage has an incident top simplex. The newly certified V2w list satisfies this requirement because the complex consists of the listed tetrahedra and their faces, using all 13,680 vertices.
- Figure 1: use the common vertical-axis label "edge operator defect" for both reads; neither curve nor the mesh markers change.
- W4: distinguish the measured error's consistency with the O(h⁶) mass truncation estimate from an enclosure of the leading coefficient or separate rounding contribution.
- Code and data availability: describe the technical reviews neutrally, without implying formal peer review. The existing evidence and the main convergence result are unchanged; the separately registered V2w certificate is incorporated with its fingerprint caveat.
