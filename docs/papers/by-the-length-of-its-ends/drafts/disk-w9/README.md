# The next disk term

**Bee Rosa Davis · 7 December 2026 · Research draft.** An unpublished extension
to [*By the Length of Its Ends*, v1.0](https://doi.org/10.5281/zenodo.24950842).
Nothing in this folder replaces or modifies that deposit.

- [Draft PDF](disk-w9-draft.pdf) and [editable LaTeX](disk-w9-draft.tex).
- [Three-root comparison](disk-w9-rows.csv) and the [typeset table](disk-w9-table.tex).
- [Research note](../../../../research/the-ends-were-doing-some-of-the-work-2026-12-07.md).

The CSV columns are the radius, the published scaled value from the saved
first root, the two scaled predictions, their signed residuals (saved minus
prediction), and the ratio of absolute residuals. All three rows use the same
archived roots. No roots or fitted parameters are produced by the replay.

## Replay the comparison

Use the source-and-code ZIP from Zenodo record 24950842, not a later
manuscript. From this folder, with Python and mpmath installed:

```sh
python -B verify-disk-w9.py /path/to/by-the-length-of-its-ends-v1.0-source-and-code.zip
lualatex -interaction=nonstopmode -halt-on-error disk-w9-draft.tex
lualatex -interaction=nonstopmode -halt-on-error disk-w9-draft.tex
```

The verifier checks the ZIP and source-table hashes, reproduces the v1.0
predictions and residuals, and writes the CSV and LaTeX table with the new
term included. The derivation is in the draft, not inferred from those
three numerical rows.
