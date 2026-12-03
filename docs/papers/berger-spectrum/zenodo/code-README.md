# The Floor Theorem, version 4: source and evidence

This release combines the manuscript and all four figures, the previous deposit's calculation
programs and numerical receipts, and the independent-check supplement for version 4.

## Build the manuscript

From `docs/papers/berger-spectrum/`, run `pdflatex paper.tex` twice. The shared style and the
referenced figure PDFs are included. The TeX source defaults to the clean text, with no data
computation required. The previous versions' built PDFs are not included in this ZIP.

## Read and verify the supplement

From the extracted archive root, run:

```sh
python -m pip install -r requirements.txt
python docs/papers/berger-spectrum/independent/verify_adjacent_level.py
```

This checks the symbolic block factorization, kernel, five principal minors, exact gap,
algebraic root enclosure and trial quotient. It does not run a grid or interval certificate suite.

See `docs/papers/berger-spectrum/independent/README.md` for the scope and hashes of the supplied
independent checks. Its script, log and receipt are included byte-for-byte. The deposited v3 program
and receipt files retain their original paths and bytes. The predecessor code README and Python
requirements are retained under `archive-v3/` for context. The root requirements add matplotlib
for the figure generators.

To repeat the supplied run with the paper's selected certificate replays from this combined archive:

```sh
python docs/papers/berger-spectrum/independent/floor_theorem_check.py --repo . --cert-sectors 0,4,37,1,2,52 --out floor-theorem-replay.json
```

Use a separate extraction for reruns. The historical review run took about 16 minutes. It did not
rerun the full certificate suites, and those suites were not rerun to assemble this release.
