# Which Walks Are Enough?

**Exact symmetry-resolved Ramanujan certificates from mixed generator
moments** — Bee Rosa Davis, December 2026, version 1.

Published December 19, 2026: [Zenodo record and version DOI 10.5281/zenodo.25430518](https://doi.org/10.5281/zenodo.25430518).
All four published files match the verified local deposit by size and MD5;
see [publication record](zenodo/PUBLICATION.md).

- [Manuscript PDF](paper.pdf)
- [LaTeX source](paper.tex)
- [Read-only validation](VALIDATION.md)
- [Literature and scope](LITERATURE.md)

The paper consolidates the finite arithmetic Cayley graph studies and
their held-out tests. It includes the one-pair matched counterexample,
exact irreducible decomposition, the class-weighted mixed-word identity,
the frozen ten-step prediction comparison, and the sequential moment
certificate (including the worked exact quadratic exclusion witness).
It does not claim a general stopping rate, a runtime improvement, a
new theorem establishing Ramanujan graphs, or a result about the zeros
of the Riemann zeta function.

The positive-definite full atom-removal test from the moment-method
literature dominates the restricted witness used in the experiment.
Section 3.1 proves that comparison, without rescoring the observations.

## Exact evidence pin

The complete research packet is preserved on the same branch at
[`156a530419190464bac03a3c4d1265838674f95d`](https://github.com/nurdymuny/gigi/tree/156a530419190464bac03a3c4d1265838674f95d/research/arithmetic-spectrum-20261219).
The [index](../../research/arithmetic-spectrum-20261219/README.md)
records the sequence of registrations, retrospective copies of local
registrations, and the actual prospective freeze commits.

| Stage | Registration | Freeze / complete evidence |
|---|---|---|
| Irreducible decomposition | `4288f829` | `8194a101` |
| Mixed-product prediction | `79a35b2c` | `7b2e168a` before outcomes; `b7dbad70` complete |
| Sequential certificates | `36d46447` | `3c142e0b` before full length 60; `156a5304` complete |

The subdirectories under
`research/arithmetic-spectrum-20261219/` retain the packets with their
original paths relative to one another. The LPS, irreducible, mixed
and sequential packets each have an exact SHA256SUMS manifest.
The evidence directory has byte-preserving Git attributes so that
checking out the branch does not change the recorded LF or CRLF bytes.

## Review build, without scientific runs

From this manuscript directory, check the saved receipts and build the
figures and manuscript:

```powershell
python -B check_receipts.py
python -B make_figures.py
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
```

The graphs in the figures are generated from the archived JSON and
return-count files. The markup uses the shared Davis Geometric
`../dgstyle.tex`. The full scientific runners and raw receipts live
in the pinned evidence packet; the above four commands do not call them.
The published deposits of earlier papers were not modified.

## Teaching

The film can use the paper's planted four-root control and its actual
28-dimensional H-0/F02.1 certificate (Section 4), the matched return-count
comparison (Section 6), and the cumulative correct moment-only calls
(Section 8). These are finite graph spectral measurements. The graph
eigenvalues must not be drawn as Riemann zeta zero ordinates or the graph
returns described as integer primes. The short-walk predictor is
fallible; the certificate either proves a verdict or abstains.
