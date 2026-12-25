# What the Passage Remembers

**Reachability, capacity, rigidity and the geometry of return in the discrete cube**  
Bee Rosa Davis | Davis Geometric | 24 December 2026

This is a single manuscript with five parts. Open [passage.pdf](passage.pdf) for the
complete text. The [verification record](VERIFICATION.md) covers both route
tables, all eight imported figures, the limiting estimates and citation scope.
The page references below are for this edition.

| Pages | Record |
| --- | --- |
| 1 | Abstract and introduction |
| 2 | Four travelers, organization and scope |
| 3 | Contents |
| 4-20 | I. How Wide Is a Way Out? |
| 21-33 | II. Where the Doubling Comes From |
| 34-48 | III. What Comes Back? |
| 49-60 | IV. How Many Must Stay Home? |
| 61-72 | V. Borrowing a Corner |
| 73-77 | Conclusions, evidence, revisions, source concordance and references |

## Results and limits

Page 2 distinguishes deterministic proofs, high-probability statements, finite
observations and conjectures. Page 73 compares the loss bounds for all three
circuits. The application at density 4.2 concerns existing paths. It does not
determine the barrier height.

- Pages 38-40 give the minimal two-turn blocks, the one-lap classification
  by coordinate-permutation sign, and the nesting theorem. The sign is
  unavoidable across realizations; a particular reading may reveal more.
- Pages 43 and 46 prove that four travelers admit exactly eleven pairings
  between the specified squares, and all 24 in the four-turn product with
  one extra bit. The graph and terminals matter in both statements.
- Pages 49-50 show that at r = 2 the minimum all-home loss is one traveler in
  each family. Page 50 gives two four-turn packings. One visits an unused
  terminal; the other reaches the same count without visiting one.
- Theorem IV.3.1 (p. 52) attains the bit-error bound with one vacancy in
  even dimensions r >= 14 (consecutive minimal) and r >= 18 (short and
  balanced). These are sufficient dimensions, not minimum sizes. A balanced
  group of w bits has 24w slides. The archived proof reserved four bits.
- Pages 53-56 prove two-phase optima of 1/7, 1/10 and 1/19 in the limit.
  Pages 57-60 distinguish reference detours, local control changes and
  the net count for minimal circuits. The exact short-circuit optimum with
  locally fixed controls remains open.
- Part V proves strict improvements over 1/10 and 1/19 when temporary control
  changes are allowed. The proof of Lemma V.2.1 (p. 63) allows a further
  ordinary slide. Lemma V.3.1 (pp. 64-65) tracks the exchanged identities
  and gives the exact range for its pickup rule, including both endpoints;
  Section V.8 (pp. 70-72) bounds the cost of unfinished rows.
- No strict improvement over 1/7 is proved for the minimal circuit. The
  three unrestricted optima are open. The limits are not finite-size claims.

Appendices A-C identify earlier experiments, controls, losses and corrections.
The added circuit and routing arguments are deductions. No new experiment
was run, and the original registrations do not extend to those arguments.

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
editable inputs, this guide, the verification record, the snapshot ZIP and
the separate drafts. All
364 archived members matched the extracted source copies at assembly. All
313 entries in the ten source manifests matched, counting shared references
where they occur. These are file checks, not a new mathematical review or
a replay of the studies.
