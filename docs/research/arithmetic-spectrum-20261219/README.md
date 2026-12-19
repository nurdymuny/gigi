# Arithmetic spectrum registrations

December 19, 2026.

| Registration | Timing |
|---|---|
| [Abelian finite-model audit](01-abelian-registration.md) | Historical copy of the local registration, including its disclosed execution note |
| [Exact abelian walk counts](02-abelian-walk-registration.md) | Historical copy of the local registration for the independent count |
| [LPS and matched generator changes](03-lps-registration.md) | Historical copy of the local registration, preserved after that run |
| [Irreducible LPS symmetry sectors](04-irreducible-sector-registration.md) | Posted before execution of the new sector study |
| [The full atom-removal test as a comparator](07-kernel-comparator-registration.md) | Posted before computing; post hoc with respect to the already-known outcomes, as it states |

The first three documents record earlier local registrations. This commit
does not retroactively timestamp those studies before their execution.
The fourth registers the next study prospectively. No new sector outcomes
have been calculated at the time of this commit.

## Results and evidence

The following records were added after the corresponding runs concluded.
Each directory contains the methods, receipts and local reproduction
instructions. Native walk-module copies are included; no built targets
are tracked.

- [Abelian arithmetic spectrum revisit](../../../research/arithmetic-spectrum-20261219/arithmetic-spectrum-revisit-20261219/REVISIT.md)
- [Nonabelian LPS replay and matched perturbations](../../../research/arithmetic-spectrum-20261219/lps-arithmetic-study-20261219/RESULTS.md)
- [Irreducible-sector decomposition](../../../research/arithmetic-spectrum-20261219/lps-irreducible-sectors-20261219/RESULTS.md)
- [All 161 sector results](../../../research/arithmetic-spectrum-20261219/lps-irreducible-sectors-20261219/receipts/sector-table.csv)
- [Mixed-product held-out registration](05-mixed-product-registration.md)
- [Held-out predictions frozen before scoring](../../../research/arithmetic-spectrum-20261219/lps-mixed-product-study-20261219/receipts/PREDICTION.json)
- [Mixed-product results and validation](../../../research/arithmetic-spectrum-20261219/lps-mixed-product-study-20261219/RESULTS.md)
- [Sequential certificate registration](06-sequential-certificate-registration.md)
- [Sequential early ledger, frozen before the full outcome](../../../research/arithmetic-spectrum-20261219/lps-sequential-certification-20261219/receipts/EARLY.json)
- [Sequential results, worked example, and validation](../../../research/arithmetic-spectrum-20261219/lps-sequential-certification-20261219/RESULTS.md)
- [Exact sector stopping budgets](../../../research/arithmetic-spectrum-20261219/lps-sequential-certification-20261219/receipts/sector-stops.csv)
- [Which Walks Are Enough? (standalone version 1 manuscript)](../../papers/which-walks-are-enough/paper.pdf)
- [Published version 1 and evidence archive (Zenodo DOI 10.5281/zenodo.25430518)](https://doi.org/10.5281/zenodo.25430518)
- [Manuscript evidence, literature and validation guide](../../papers/which-walks-are-enough/README.md)
- [Full atom-removal comparator: results (X settles exactly what W settles, at the same budgets)](../../../research/arithmetic-spectrum-20261219/lps-kernel-comparator-20261219/RESULTS.md)

The LPS and sector directories contain SHA256SUMS manifests. Their sibling
directory layout preserves the pinned dependency of the sector replay on
the LPS receipts. Nothing here changes the original publications or
asserts a global L-function result.
