# Review-build validation

December 20, 2026. Review draft, not a publication release. No new simulator runs, sensor-model experiments, inference runs or research replays were performed to assemble this paper. The original records remain unchanged at the evidence pin.

## Manuscript checks

- Checked the common-displacement construction and the distinct fixed-world-frame ambiguity; no claim about invariance of unrelated autopilot health diagnostics.
- Checked the squared range-difference sign, positivity of each pair denominator, exact-before-rounding intersection, outward rounding, and the one-way nature of the rectangle inclusion.
- Checked the minimum/maximum squared-distance formulas, 1 cm reserve (mm truth rounding + cm report rounding), and strict distinction between physical truth containment and an arithmetic verdict.
- Checked the reverse triangle inequality for anchor uncertainty, signed translation correction, endpoint displacement error reserve, upper clock-age condition, interval transport, intersection and speed fallback. The hidden-frame and underestimated-anchor controls are explicitly assumption violations, not valid physical certificates.
- Checked the centered LS comparator's relaxed intercept and point-only decision against the recorded implementation. No claim of outperforming LS or RMS when their binary scores tie.
- Checked 126 archived evidence-manifest entries (22 + 33 + 71) from the three studies and the source tree index (164 Git blob entries). `make_artifacts.py` checked calls and hazardous calls of all archived rules at the 2 m scoring threshold against CSV rows: 690 + 690 + 2415 = 3795 scored observations. It also checked the primary totals, the LS/W2/RMS ties, the recorded containment failures, and the count of 238 healthy reports wrongly declared outside by the uncompensated slow-range ablation. The script does not invoke a research evaluator. The independent numerical and native replay receipts discussed in the paper are the preexisting completed study receipts.
- Confirmed citation metadata and scope against the linked primary and publisher records. The direct pairwise-difference precedent is Calafiore's 2026 work; no novelty claim for that construction, general interval-state estimation, or physical sensor independence is retained. See `LITERATURE-REVIEW.md` for the extent of source inspection.

## Reproduction and layout

- `make_artifacts.py` generated four LaTeX table fragments and two figure PDFs, with an independent repeat generation yielding all six files byte-identical.
- Two independent LaTeX builds (two passes each with fixed `SOURCE_DATE_EPOCH` and `FORCE_SOURCE_DATE`) completed; both final logs had no undefined references/citations, LaTeX or package warnings, overfull or underfull boxes. Both PDFs have 17 letter-size pages. They differ only in the PDF trailer identifier, not in page streams, content or extracted text. The stored PDF is the first final build.
- Rendered every final page with Poppler for review; additionally inspected title, examples/tables, theorem pages and both figures at readable scale. Fixed overlapping figure legend and the earlier float-only page before the final review. Verified title/author metadata and equation/figure references. No private workspace paths or extraneous attributions in the manuscript or companion files.
- Committed PDF SHA256: `119f765604bd5946482a9387e7732d6a4fd0e003b7494c1e4d0f7a5165096775`.

No Zenodo record, tags, website pages, or prior research records were modified.
