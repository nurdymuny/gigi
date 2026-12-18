# Revisions after the external referee report

Bee Rosa Davis · 17 December 2026 · version 1 of *When the Lattice Earns the Spectrum*.

The external referee report of 17 December 2026 recommended **revise, not a block**. It found no false estimate, no
hypothesis gap that breaks a proof, and no counterexample. This file lists every finding and what changed. It also lists
the review points I raised myself and the house-style pass.

Nothing was computed for this revision: no spectrum, no mesh and no receipt. The new citations were checked against
publisher, Crossref, repository or arXiv records. The theorem-level claims taken from Licht v2, Christiansen–Halvorsen
2012, Hanada et al., Carlsson and Tinarrage were read on the page.

## Numbering

The house style numbers statements within sections. The draft and the referee report use the old numbers.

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

## The referee's findings

| finding | change |
|---|---|
| **F1.** V2w rests on a receipt the packet cannot reproduce | V2w is taken out of Theorem 7.1, which now ends at the 600-cell. The degree argument becomes **Proposition 7.2**, with hypotheses (i)–(iii) and the checkable sum Σ(det Γ)²/(6\|det X\|³) < 4π². **Remark 7.3** applies it to V2w "according to receipt W0a". It states the receipt's limits: an unhashed run-time hull, per-cell arrays not archived, and volume endpoints in round-to-nearest arithmetic. It also states the exact check that would remove the condition, which was not run. The finiteness of preimages now comes before its use. |
| **F2.** Licht's theorem should be a visible hypothesis | Theorem 2.1 now assumes (G0)–(G2), **(P)** and (Q). **Proposition A.1** in a new Appendix A derives (P) from (G0)–(G2), checked against Licht v2: Thm 6.11 (p. 41); Thm 3.8 (pp. 14–15), whose derived constants depend only on n, C_κ, C_μ and C_ρ; (3.13); Thm 3.6; Thm 3.4; Remark 6.8; footnote d and Remark 3.1 for smooth simplices. Two sub-points: the global vertex order is now stated as what makes the radial maps a triangulation in Licht's sense, and the vertex-size convention is confirmed (p. 10). |
| **F2.3** (the referee says "(3.4)" is not a numbered display) | **Not adopted: the referee is wrong here.** Display (3.4), the higher-order constant, is numbered on p. 11 of v2, separately from Theorem 3.4. The citation stands. |
| **F3.** Precedents missing | Christiansen–Halvorsen 2012 is now cited by proposition (Props 2, 3 and 5, p. 15 and p. 17 of arXiv v4), with a sentence on what is new: the second variation at a fixed nonflat background, as relative bounds uniform over all discrete fields. Also added: Christiansen–Halvorsen 2011 (*SIAM J. Numer. Anal.* 49), on the Schrödinger eigenvalue problem in an electromagnetic field; Dobson–Pasciak 2001 (Bloch modes with Nédélec spaces), noting that the twist there is flat; and the discrete-compactness classics Kikuchi 1989, Boffi 2000 and Caorsi–Fernandes–Raffetto 2000. For the midpoint prescription, Hanada et al. 2018 (§2.3, Eq. (2.35)) and Carlsson 2003 (Eq. (3.11), the same 1/24) are cited, with the referee's exponential-coordinate remark, whose identity I re-derived. Tinarrage 2026 is cited for the sharp 2/k. **Not added:** Boffi–Conforti–Gastaldi 2006, because its metadata could not be retrieved. |
| **F4.** Reviewer instruction inside the manuscript | The reviewer-instruction sentence ("… should scrutinize …") was already removed on the branch. "Treat these as certificate inputs…" is replaced by "These are inputs from receipt W0a; they were not recomputed for this paper." |
| **F5.** Steps asserted rather than shown | Added a short justification for each item the referee listed. Lemma 3.2: the radial-gauge formula Ã(x) = ∫₀¹ t F(tx)(x,·) dt, and the definition of B^π_f as a formula. Lemma 3.3: a "scaling on a radial cell" paragraph with constants depending on (σ, d₀), and Prop 2 of Christiansen–Halvorsen for the face log. The polarization step. b₁(S³) = 0 in Lemma 5.1. And (Q) now says the transports U and V are exact. |
| **F6.** The lift is a proof device | New paragraph after Theorem 2.1: the eigenvalues and counts concern variant (c) alone; the endpoint lift gives only an O(1) bound but the same spectrum; and the L² gap statement holds for either lift. Section 8 adds that the registered endpoint miss concerns the comparison map, not the scheme. The subtitle is now "…transport-averaged simplicial Yang–Mills discretization…, proved through a midpoint lift". |
| **F7.** Asymptotic, names no mesh | Section 8 says no existing mesh is claimed to lie in the asymptotic regime. For orientation, the certified worst local errors give a_h + 3m_h ≥ (1 − e_E − 3e_M)N: at least 0.360 N on V2w, and not positive on level 1. |
| **F8.** W4 is truncation, not rounding | Reworded: the degree-seven rule's h⁶ term at h ≈ 0.63, shared by the exact-arithmetic rule. |
| **F9.** Provenance nits | The Code and data availability section says to take evidence from git (for example `git archive`), which keeps the LF line endings under which receipts were hashed. `SOURCE-AND-REPLAY.md` records the same. The truncated original V2w (c) log does not survive on the research machine either, so it cannot be added; the original JSON and the labelled replay are archived. |
| **F10.1** | Footnote to (G1): d_K ≥ d₀ is automatic for small h under shape regularity. |
| **F10.2** | Kept C_κ and C_ρ as hypotheses (G2), as the referee advised is safe. |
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
  c_e/ϑ² = 0.04258 at ϑ = 0.628, matching the referee's independent table.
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
