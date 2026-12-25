# What the Passage Remembers | Version 2

Bee Rosa Davis | Davis Geometric | 24 December 2026

[Full manuscript](passage.pdf) | [LaTeX master](passage.tex) | [Verification](VERIFICATION.md) | [Checksums](SHA256SUMS)

This single 96-page manuscript includes all six parts. The article is self-contained; the original source documents in the archive are retained for comparison. The five-part [Version 1](https://doi.org/10.5281/zenodo.25620624) is a separate, immutable reference. Its DOI identifies only that edition.

## Reading map

| Pages | Contents |
| --- | --- |
| 1-4 | Abstract, introduction, four travelers, scope and linked contents |
| 5-21 | I. How Wide Is a Way Out? |
| 22-34 | II. Where the Doubling Comes From |
| 35-49 | III. What Comes Back? |
| 50-61 | IV. How Many Must Stay Home? |
| 62-73 | V. Borrowing a Corner |
| 74-89 | VI. The Same Price, a Different Route |
| 90 | What survives the count |
| 91-94 | Evidence, circuit sources, source concordance and the translated trips |
| 95-96 | References |

## What changed

Part III asks which destinations can be prescribed. Part VI fixes two translated trips and asks whether one sequence of moves works for both. It includes the complete twelve-section argument, not an abstract of a separate paper. The opening diagram is Figure 23 on p. 74. Theorem VI.5.1 starts on p. 78 and its proof concludes on p. 82.

The comparison at density 4.2 is existential with high probability for each fixed positive integer r. It uses the satisfiability input cited at [7]. A fixed archive of twelve smaller formulas has density 50/12; the 2,703 observations are price comparisons, not independent instances or a census of synchronized routes. The linear cost in Theorem VI.12.1 is for a constructed family. None of these statements gives an ordinary linear barrier at 4.2.

## Rebuilding

Run the following in the directory containing this README with a standard TeX installation including TikZ and the packages in dgstyle.tex:

    pdflatex -interaction=nonstopmode -halt-on-error passage.tex
    pdflatex -interaction=nonstopmode -halt-on-error passage.tex
    pdflatex -interaction=nonstopmode -halt-on-error passage.tex

The master uses local files only. No solver, data generation, remote service or external archive extraction is needed for typesetting.

## Evidence and historical versions

- [Version 1](archive/Version-1/passage.pdf) and its complete original distribution, including its manifest and [verification notes](archive/Version-1/VERIFICATION.md). Historical page references there are to the 77-page edition.
- [Part VI source record](archive/Part-VI/README.md): original 16-page text, source, fixed inputs, checks and manifest. Standalone numbering and status refer to the original document. All 12 sections are typeset inside the main article.
- [Original snapshot](archive/Sources-36784f02.zip) and the Loss bounds and Control changes folders retain the earlier proofs, registrations and data. See Appendices A-C. The snapshot need only be extracted into archive/ to explore its internal tree. For long paths on Windows, extract in a short working directory.
- [Appendix D records](archive/Part-VI/records/): two CSVs and two JSONs. The check below uses only the local records. With Python 3.10 or newer:

    python -I -B archive/Part-VI/check_records.py

Compare with [checks.txt](archive/Part-VI/checks.txt), allowing for line endings. This is a consistency check of existing evidence, not a new study.
