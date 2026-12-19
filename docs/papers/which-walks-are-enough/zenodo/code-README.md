# Which Walks Are Enough? -- code and data, version 1

Author: Bee Rosa Davis, Davis Geometric, ORCID 0009-0009-8034-4308.

Manuscript and complete evidence pin: `44e050afdc06f43aca9a805d3c26f07b850989e9`.
Original research evidence commit: `156a530419190464bac03a3c4d1265838674f95d`.
See `docs/research/arithmetic-spectrum-20261219/README.md` for the registration and freeze chronology, and `docs/papers/which-walks-are-enough/README.md` for the paper's evidence map.

## Check the saved evidence without new research runs

From the extracted archive root, using Python 3.12:

```sh
python -B docs/papers/which-walks-are-enough/check_receipts.py
python -m pip install -r requirements.txt
python -B docs/papers/which-walks-are-enough/make_figures.py
```

The first command requires only the standard library and verifies 342 archived hashes, the paper's numerical tables and the exact rational witness. The last command redraws the two figures from saved receipts. With the pinned figure environment the PDF figures reproduce byte for byte. The deposit verification did not execute the scientific runners or rescore the experiments.

The archived research directories contain original source, input files, registers, frozen predictions, integer walk counts, exact polynomials, outcome receipts and original reproduction instructions. The Rust adapters include the original walk module and locked Cargo dependencies. Running the scientific programs afresh is separate from checking these receipts. Preserve the original files before invoking any runner that writes results.

The study is finite. The stronger atom-removal test is discussed analytically, not evaluated against the recorded sample. Nothing here identifies graph eigenvalues with the Riemann zeta zeros or establishes a runtime speedup. See `RIGHTS.md` for the separate manuscript and repository licenses.
