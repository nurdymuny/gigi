# Manuscript validation

Review draft, December 19, 2026. The scientific evidence is pinned at
`156a530419190464bac03a3c4d1265838674f95d` on
`research/arithmetic-spectrum`. No new scientific experiments were
performed for this manuscript.

## Receipt and arithmetic checks

`python -B check_receipts.py` passed:

- 342 archived artifact hashes across the four exact research packets;
- all printed baseline, paired-graph, sector, prediction and sequential
  tables against the saved receipts;
- the worked polynomial exclusion witness in Section 4, independently
  evaluated using rational arithmetic. Its trace is
  `89873412/109099619 < 1`, and its shifted coefficients are
  `1`, `19068534/109099619`, `710822/109099619`.

The checker reads already recorded results. It neither executes the
spectral runners nor regenerates scientific observations. The figures
were drawn from those same archived results by `make_figures.py`.

## Document checks

- Two pdfLaTeX passes using the shared Davis Geometric style.
- Final manuscript: 15 pages, with no errors, undefined references,
  compilation warnings or overfull/underfull box diagnostics.
- Rendered pages reviewed, including the two receipt-driven figures,
  equation layout, tables, title page and bibliography.
- Literature comparison and the distinction between known moment
  inequalities and the present application are recorded in
  [LITERATURE.md](LITERATURE.md).

SHA-256 of the reviewed PDF artifacts:

```text
54fa00e8153d7ec412e3a588a93bb19d06443555c15e39b1423fac6397e7ec29  paper.pdf
7456b40f47b8891617de346f6e05cd329700877f23c866cc09ae88695487572c  figures/paired.pdf
0219eeB41BDA7F94F4474CD09AB9E405F0D95BB7CBE1A0FC76FEFCA05B522213  figures/coverage.pdf
```

The PDF is a review draft, not a new deposit. The verification above
is of the manuscript against archived evidence, not an independent
rerun of the entire research program.
