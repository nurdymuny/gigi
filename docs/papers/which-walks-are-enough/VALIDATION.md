# Manuscript validation

Version 1 manuscript prepared for deposit, December 19, 2026. The scientific evidence is pinned at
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
- Revised manuscript: 16 pages, with no errors, undefined references,
  compilation warnings or overfull/underfull box diagnostics.
- Rendered pages reviewed, including the two receipt-driven figures,
  equation layout, tables, title page and bibliography.
- Literature comparison and the distinction between known moment
  inequalities and the present application are recorded in
  [LITERATURE.md](LITERATURE.md).

SHA-256 of the reviewed PDF artifacts:

```text
b00cff11de69f1e26a68dc83d6b4005244cc2b729e9b35a73532f6b286dfdc99  paper.pdf
98bf979770ca7f326280de2d57c71eb1bc2803a1bb57246e990cdf80d730507b  figures/paired.pdf
c119962834d54162782df91cef84d5afa9fc3de888b14f41c4fe6e1f5dafe0f4  figures/coverage.pdf
```

## Review revisions

The comparison with the full atom-removal test is an analytic
addition: congruence yields the equivalent kernel inequality, and
Cauchy--Schwarz proves dominance over the restricted polynomial
witness at the same degree. Neither the registered tests nor their
thresholds have changed; no new comparator was evaluated. Babai,
Curto--Fialkow and Davidoff--Sarnak--Valette were checked against
their primary texts and added with precise attribution. The captions
and labels of both figures were reviewed after redrawing the same
saved data. The worked example is correctly identified as H-0
throughout. The receipt verifier passed again during revision.

The PDF is prepared for deposit, not a publication record. The verification above
is of the manuscript against archived evidence, not an independent
rerun of the entire research program.
