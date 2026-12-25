# Verification record | Version 2

24 December 2026. Master: passage.tex. Output: passage.pdf, 96 letter-size pages.

PDF SHA-256: `cab832677e47e34973a326d335afcb852dd50d016e36849c62df18524cf5aa92`

## Source preservation

The source baseline is the five-part manuscript from the [pinned research tree](https://github.com/nurdymuny/gigi/tree/4e900c2a025c94d2029c860beaebd764f0b1c71f/docs/research/sat-hessian-rewrites/what-the-passage-remembers). Version 1 is cited at [24]. Original hash lists are retained without modification. The new top-level SHA256SUMS covers every other file in this distribution.

- Version 1: 27 entries, including the original PDF (SHA-256 b8ab0e4342431b9bb7f33719a89ee8a394182d78f5039a32b7e44f09afc41c41).
- Translation manuscript: 10 entries, including its original TeX and PDF, 4 inputs, arithmetic checker and output.
- Control changes: 2 entries. Loss bounds: 4 entries, including two relative references into the 36784f02 snapshot. The latter can be checked directly against the corresponding ZIP entries without extracting the tree.
- Five part files, eight external figures, house style and original evidence in the master directory are byte-for-byte copies of the five-part edition's inputs.

## Editorial checks

- PDFLaTeX: stable 96-page build without unresolved citations or references. Contents on pp. 3-4. The four-traveler example stays inside the introduction.
- Body comparison: Version 1 pp. 4-72 correspond to Version 2 pp. 5-73. After disregarding whitespace and page footers, the sole extracted-text change is the updated page pointer from 49 to 50 on the former p. 59.
- Visual review: pp. 1-4 and 74-96. Figure 23 identifies the differing orders. The two directions of the comparison, archived data and asymptotic theorem remain separate.
- The historical translation text's sections 1-12 are now VI.1-VI.12. Its numbered results 1-5 are VI.5.1-VI.5.5. Results 6-12 are VI.6.1, VI.7.1, VI.8.1, VI.9.1, VI.10.1, VI.11.1 and VI.12.1. The earlier separate text's page numbers are not the page numbers of the master.
- References [24]-[26] identify the five-part version, Ardila's construction and the graph family used in VI.12. Reference [7] supplies the stated satisfiability input.

## Fixed records

The existing check_records.py output matches the 10-entry distribution's checks.txt line for line. The checker verifies input digests and the saved arithmetical comparisons. It uses archived counts for completeness, not a fresh solver run. The price comparison count is 901 x 3 = 2,703. Of these, 60 have both prices positive; none has unequal prices. The shared-route obstruction is certified for a specified alignment of seed 631711, not for all 2,703 comparisons. The four 16-bit ring controls are structured examples.

These checks test preservation, typesetting and consistency of the supplied evidence. They do not constitute an independent proof review or a new experiment.
