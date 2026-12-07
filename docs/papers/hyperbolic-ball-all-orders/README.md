# The First Dirichlet Eigenvalue of Hyperbolic Balls at All Orders

This is my draft paper (December 2026), a follow-up to *By the Length of Its Ends*.

It has three results:

- **Theorem A:** an exact phase condition, in every dimension.
- **Theorem B:** the convergent all-order expansion, with its coefficient rule and structure.
- **Theorem C:** certified enclosures of λ₁(R) for every R ≥ Rₙ, n = 2..10, with no eigenvalue solver.

## Rebuild

```
cd checks
python check-connection-formula.py
python coefficients-and-convergence.py
python certify-all-dimensions.py
python certify-all-radii.py
cd ..
python make_tables.py
python make_figures.py
lualatex paper.tex
```

The tables (`tables/`) and figures (`figures/`) are generated from the scripts in `checks/`. Nothing in them is typed by hand.

The working notes this grew from are in `../by-the-length-of-its-ends/drafts/disk-all-orders/`.
