# What the Passage Remembers

**Reachability, capacity, rigidity and the geometry of return in the discrete cube**  
Bee Rosa Davis | Davis Geometric | 24 December 2026

This is a single manuscript with five parts. Open [passage.pdf](passage.pdf) for the
complete text. The page references below are for this edition.

| Pages | Record |
| --- | --- |
| 1-3 | The four travelers, the questions and the contents |
| 4-20 | I. How Wide Is a Way Out? |
| 21-33 | II. Where the Doubling Comes From |
| 34-43 | III. What Comes Back? |
| 44-54 | IV. How Many Must Stay Home? |
| 55-66 | V. Borrowing a Corner |
| 67-71 | Conclusions, evidence, revisions, source concordance and references |

## Status and changes

The result in Part V is under review. Parts I-IV do not depend on it.
The density-4.2 application does not determine the barrier height.
This edition adds no new research runs. Archived observations, exact finite
checks, asymptotic statements and explicit constructions have different scopes.

- Theorem IV.3.1 (p. 47) corrects the balanced count to 24d slides per
  group. Reserving two coordinates gives a sufficient condition of even d >= 10.
  The archived draft uses the original four-coordinate marker and d >= 14.
- Corollary IV.7.2 (p. 52) treats almost all predicted detours. Section IV.8.1
  (p. 54) distinguishes this from keeping the controls fixed during their own
  blocks. The exact short-circuit optimum under local control remains open.
- Section V.3 (pp. 58-59) accounts for traveler identities; Section V.8
  (pp. 64-66) accounts for the cost of not finishing.
- Appendix A identifies the evidence behind the finite comparisons. Appendices
  B and C trace revisions and the original source files. References to the
  original studies do not assign their registrations to the later deductions.

## Rebuilding the manuscript

The editable source is [passage.tex](passage.tex), with seven inputs in
`parts/`, the supplied `dgstyle.tex`, and eight PDF figures in `figures/`.
Use PDFLaTeX with the packages named in the preamble and house style.
From the directory containing the master file, in a working copy:

```text
pdflatex -halt-on-error -interaction=nonstopmode passage.tex
pdflatex -halt-on-error -interaction=nonstopmode passage.tex
pdflatex -halt-on-error -interaction=nonstopmode passage.tex
```

The first pass creates references; repeat until the contents and references
are stable. No original archive extraction, model, endpoint, or experiment is
required to build the paper. A different PDFLaTeX version, build timestamp
or metadata can change the PDF bytes.

## Preserved sources

- `archive/Sources-36784f02.zip` is the unmodified 364-file snapshot of the
  study materials at Git commit `36784f026b3560c32136b1a18e71bb3be2de62bf`.
  It is a study snapshot, not a clone of the entire repository.
- `archive/Loss bounds/` and `archive/Control changes/` are separate drafts,
  retained with their original manifests. They are not part of that commit.
- To read the full underlying tree, extract the nested ZIP directly inside
  `archive/`, so that `docs/` and `research/` are siblings of the two later
  draft directories. The original relative paths and manifest references
  then resolve. The first three standalone manuscripts are under
  `docs/research/sat-hessian-rewrites/{how-wide,doubling,what-comes-back}/`.
- The original study index and registrations, failed controls, archived
  evidence, source logs and earlier notes remain in that tree. External
  literature is cited, not mirrored.

## Integrity

Check the top-level `SHA256SUMS` before rebuilding. It covers the PDF, all
editable inputs, this guide, the snapshot ZIP and the separate drafts. All
364 archived members matched the extracted source copies at assembly. All
313 entries in the ten source manifests matched, counting shared references
where they occur. These are file checks, not a new mathematical review or
a replay of the studies.
